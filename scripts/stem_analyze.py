"""Stem analysis of a reference song: energy per stem per 4 bars, vocal range, drum grid, chord per bar.

usage: python3 -I stem_analyze.py <stems_dir> <bpm> <first_bar_start_s>
<stems_dir> holds vocals.wav drums.wav bass.wav other.wav (python3 -m demucs -n htdemucs <audio>).
"""
import sys
from pathlib import Path
import numpy as np
import librosa

d = Path(sys.argv[1]); bpm = float(sys.argv[2]); t0 = float(sys.argv[3])
sr = 22050
st = {n: librosa.load(d / f"{n}.wav", sr=sr, mono=True)[0] for n in ["vocals", "drums", "bass", "other"]}
dur = len(st["vocals"]) / sr
bar = 4 * 60 / bpm
hop = 512
print(f"bar = {bar:.3f}s")

rms = {n: librosa.feature.rms(y=y, hop_length=hop)[0] for n, y in st.items()}
t = librosa.frames_to_time(np.arange(len(rms["vocals"])), sr=sr, hop_length=hop)
ref = max(np.mean(r ** 2) for r in rms.values())
print("\nbars        sec        voc   drm   bas   oth  (dB rel. loudest)")
for b0 in range(0, int((dur - t0) / bar) + 1, 4):
    a, e = t0 + b0 * bar, t0 + (b0 + 4) * bar
    m = (t >= a) & (t < e)
    if m.any():
        vals = [10 * np.log10(np.mean(rms[n][m] ** 2) / ref + 1e-9) for n in ["vocals", "drums", "bass", "other"]]
        print(f"{b0+1:3d}-{b0+4:3d}  {a:6.1f}-{e:6.1f}  " + "  ".join(f"{v:5.1f}" for v in vals))

yv = st["vocals"]
f0, vf, _ = librosa.pyin(yv, fmin=80, fmax=1000, sr=sr, hop_length=hop)
notes = librosa.hz_to_midi(f0[vf & ~np.isnan(f0)])
print(f"\nvocal: voiced {vf.mean():.2f}, median {librosa.midi_to_note(np.median(notes))}, "
      f"5-95% range {librosa.midi_to_note(np.percentile(notes, 5))}–{librosa.midi_to_note(np.percentile(notes, 95))}")

S = np.abs(librosa.stft(st["drums"], hop_length=hop)); f = librosa.fft_frequencies(sr=sr)
nbars = max(1, int((dur - t0) / bar))
print("\ndrum hits on a 16th grid (share of bars with a hit), positions 1 e & a 2 e & a ...")
for name, (lo, hi) in {"kick(<120Hz)": (30, 120), "snare(150-400)": (150, 400), "hat(>7kHz)": (7000, 11000)}.items():
    env = S[(f >= lo) & (f < hi)].mean(axis=0)
    env = np.maximum(0, np.diff(env, prepend=env[0]))
    on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, units="time")
    grid = np.zeros(16)
    for o in on:
        if o >= t0:
            pos = ((o - t0) % bar) / (bar / 16)
            if abs(pos - round(pos)) < 0.35:
                grid[int(round(pos)) % 16] += 1
    print(f"{name:15s} " + " ".join(f"{g / nbars:.1f}" for g in grid))

N = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
tmpl = []
for r in range(12):
    for q, iv in (("", (0, 4, 7)), ("m", (0, 3, 7))):
        v = np.zeros(12); v[[(r + i) % 12 for i in iv]] = 1
        tmpl.append((N[r] + q, v / np.linalg.norm(v)))
ch = librosa.feature.chroma_cqt(y=st["bass"] + st["other"], sr=sr, hop_length=hop)
bch = librosa.feature.chroma_cqt(y=st["bass"], sr=sr, hop_length=hop)
tc = librosa.frames_to_time(np.arange(ch.shape[1]), sr=sr, hop_length=hop)
row = []
for b in range(nbars):
    m = (tc >= t0 + b * bar) & (tc < t0 + (b + 1) * bar)
    v = ch[:, m].mean(axis=1); v = v / (np.linalg.norm(v) + 1e-9)
    row.append(f"{max(tmpl, key=lambda x: float(v @ x[1]))[0]}[{N[int(np.argmax(bch[:, m].mean(axis=1)))]}]")
print("\nchord per bar (bass note in brackets):")
for i in range(0, len(row), 8):
    print(f"bars {i+1:3d}-{min(i+8, len(row)):3d} ({t0 + i * bar:5.1f}s): " + " | ".join(row[i:i + 8]))
