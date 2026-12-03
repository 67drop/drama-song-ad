"""Music analysis of a reference song or a generated take.

usage: python3 -I music_analyze.py <audio> [--bpm BPM]
Prints: tempo (beat tracker + long-lag autocorrelation), key overall and per 10 s,
percussive share, and a per-5-second table of loudness, brightness, onset rate.
"""
import sys
import numpy as np
import librosa

path = sys.argv[1]
y, sr = librosa.load(path, sr=22050, mono=True)
dur = len(y) / sr
print(f"duration {dur:.2f}s")

# tempo: beat tracker, then a steadier estimate from 4/8/16-beat autocorrelation lags
oenv = librosa.onset.onset_strength(y=y, sr=sr)
tempo, beats = librosa.beat.beat_track(onset_envelope=oenv, sr=sr)
print(f"tempo (beat_track) {float(np.atleast_1d(tempo)[0]):.1f} BPM")
hop = 128
oe = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
x = oe - oe.mean()
ac = np.correlate(x, x, "full")[len(x) - 1:]
lags = np.arange(len(ac)) * hop / sr
guess = 60 / float(np.atleast_1d(tempo)[0])
for k in (4, 8, 16):
    m = (lags > k * guess * 0.93) & (lags < k * guess * 1.07)
    if m.any():
        L = lags[m][np.argmax(ac[m])]
        print(f"  {k:2d}-beat lag {L:.3f}s -> {60 * k / L:.2f} BPM")

# key (Krumhansl-Schmuckler on the harmonic part)
yh, yp = librosa.effects.hpss(y)
MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
N = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def key(seg):
    p = librosa.feature.chroma_cqt(y=seg, sr=sr).mean(axis=1)
    s = [(np.corrcoef(p, np.roll(MAJ, i))[0, 1], N[i] + " major") for i in range(12)]
    s += [(np.corrcoef(p, np.roll(MIN, i))[0, 1], N[i] + " minor") for i in range(12)]
    return sorted(s, reverse=True)
k = key(yh)
print("key:", "; ".join(f"{n} {v:.2f}" for v, n in k[:3]))
print("key per 10 s:", " ".join(f"{a}s:{key(yh[int(a*sr):int(min(a+10, dur)*sr)])[0][1].replace(' major','').replace(' minor','m')}"
                                for a in range(0, int(dur), 10) if (min(a + 10, dur) - a) > 3))
eh, ep = np.mean(yh ** 2), np.mean(yp ** 2)
print(f"percussive share of energy {ep / (eh + ep):.2f}")

hop = 512
rms = librosa.feature.rms(y=y, hop_length=hop)[0]
cent = librosa.feature.spectral_centroid(y=y, sr=sr, hop_length=hop)[0]
on = librosa.onset.onset_detect(onset_envelope=oenv, sr=sr, units="time")
t = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop)
print("\nsec   loud_dB  bright_Hz  onsets/s")
for a in np.arange(0, dur, 5):
    m = (t >= a) & (t < a + 5)
    if m.any():
        print(f"{a:4.0f}  {20*np.log10(np.mean(rms[m])+1e-9):7.1f}  {np.mean(cent[m]):9.0f}  {np.sum((on>=a)&(on<a+5))/5:8.1f}")
