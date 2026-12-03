"""Find the beat phase and which beat is bar 1 from a drum stem.

usage: python3 -I find_bar_start.py <drums.wav> <bpm>
"""
import sys
import numpy as np
import librosa

y, sr = librosa.load(sys.argv[1], sr=22050); hop = 128
P = 60 / float(sys.argv[2])
S = np.abs(librosa.stft(y, hop_length=hop)); f = librosa.fft_frequencies(sr=sr)
def env(lo, hi):
    e = S[(f >= lo) & (f < hi)].mean(axis=0); return np.maximum(0, np.diff(e, prepend=e[0]))
kick, snare = env(30, 120), env(150, 400)
tot = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
fr = lambda t: np.clip((np.asarray(t) * sr / hop).astype(int), 0, len(tot) - 1)
n = int(len(y) / sr / P)
best = max(np.arange(0, P, 0.005), key=lambda ph: tot[fr(ph + P * np.arange(n))].sum())
print(f"beat phase {best:.3f}s")
for k in range(4):
    beats = best + k * P + 4 * P * np.arange(n // 4)
    print(f"bar start {best + k*P:.3f}s: kick on 1&3 {kick[fr(beats)].mean() + kick[fr(beats + 2*P)].mean():.2f}, "
          f"snare on 2&4 {snare[fr(beats + P)].mean() + snare[fr(beats + 3*P)].mean():.2f}")
