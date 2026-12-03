"""Transcribe a sung take with faster-whisper and check it against the lyrics, line by line and phrase by phrase.

usage: python3 -I check_take.py <audio> <lyrics-sung.txt> <out.json> [model=medium] [language=ja]
Run it on the separated vocal stem (see check_vocal.sh): on the full mix Whisper misses words.
Lyric lines: every non-empty line not starting with "["; phrases are separated by spaces.
Digits in the transcript (10分, 49歳, 13,800円) are turned into kanji numbers before matching,
so number lines are not reported missing just because Whisper wrote digits.
Prints a summary and every lyric phrase that has no match in the transcript (MISSING).
"""
import difflib, json, re, subprocess, sys
import numpy as np
import pykakasi
from faster_whisper import WhisperModel

audio, lyrics_path, out_path = sys.argv[1:4]
model_name = sys.argv[4] if len(sys.argv) > 4 else "medium"
language = sys.argv[5] if len(sys.argv) > 5 else "ja"
kks = pykakasi.kakasi()
D = "〇一二三四五六七八九"

def kan(n):
    if n == 0:
        return "〇"
    out = ""
    for unit, name in ((10000, "万"), (1000, "千"), (100, "百"), (10, "十")):
        q, n = divmod(n, unit)
        if q:
            out += (kan(q) if unit == 10000 else ("" if q == 1 else D[q])) + name
    return out + (D[n] if n else "")

def hira(s):
    s = re.sub(r"(?<=\d),(?=\d{3})", "", s)
    s = s.replace("10分", "じゅっぷん").replace("十分", "じゅっぷん").replace("1日", "いちにち").replace("一日", "いちにち")
    s = re.sub(r"\d+", lambda m: kan(int(m.group())), s)
    s = re.sub(r"[「」、。？！?!\s　]", "", s)
    return "".join(x["hira"] for x in kks.convert(s))

lines = [l.strip() for l in open(lyrics_path, encoding="utf-8") if l.strip() and not l.startswith("[")]
pcm = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", audio, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                     capture_output=True, check=True).stdout
samples = np.frombuffer(pcm, dtype=np.float32)
duration = len(samples) / 16000
m = WhisperModel(model_name, device="cpu", compute_type="int8")
segs, _ = m.transcribe(samples, language=language, word_timestamps=True, vad_filter=False,
                       condition_on_previous_text=False)
words = [w for s in segs for w in (s.words or [])]

# transcript as hiragana characters, each carrying a slice of its word's time span
t_chars, t_times = [], []
for w in words:
    h = hira(w.word)
    for i, c in enumerate(h):
        t_chars.append(c)
        t_times.append((w.start + (w.end - w.start) * i / max(1, len(h)), w.start + (w.end - w.start) * (i + 1) / max(1, len(h))))
T = "".join(t_chars)

# lyric characters tagged with (line, phrase)
l_chars, owner = [], []
for li, l in enumerate(lines):
    for pi, p in enumerate(l.split()):
        for c in hira(p):
            l_chars.append(c); owner.append((li, pi))
sm = difflib.SequenceMatcher(None, "".join(l_chars), T, autojunk=False)
l_to_t = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        l_to_t[a + k] = b + k

rows, phrases = [], []
for li, l in enumerate(lines):
    idx = [j for j, o in enumerate(owner) if o[0] == li]
    hit = [l_to_t[j] for j in idx if j in l_to_t]
    rows.append({"n": li + 1, "line": l, "coverage": round(len(hit) / max(1, len(idx)), 2),
                 "start": round(t_times[min(hit)][0], 2) if hit else None,
                 "end": round(t_times[max(hit)][1], 2) if hit else None})
    for pi, p in enumerate(l.split()):
        pidx = [j for j in idx if owner[j][1] == pi]
        ph = [l_to_t[j] for j in pidx if j in l_to_t]
        phrases.append({"line": li + 1, "phrase": pi + 1, "text": p,
                        "start": round(t_times[min(ph)][0], 2) if ph else None,
                        "end": round(t_times[max(ph)][1], 2) if ph else None})

summary = {"audio": audio, "duration": round(duration, 1),
           "first_vocal": round(words[0].start, 2) if words else None,
           "last_vocal": round(words[-1].end, 2) if words else None,
           "lines": len(lines), "ok_lines": sum(r["coverage"] >= 0.6 for r in rows),
           "weak_lines": [r["n"] for r in rows if 0.3 <= r["coverage"] < 0.6],
           "missing_lines": [r["n"] for r in rows if r["coverage"] < 0.3],
           "missing_phrases": [f'{p["line"]}.{p["phrase"]} {p["text"]}' for p in phrases if p["start"] is None],
           "overall_match": round(sm.ratio(), 3)}
json.dump({"summary": summary, "rows": rows, "phrases": phrases,
           "words": [{"w": w.word, "s": round(w.start, 2), "e": round(w.end, 2)} for w in words]},
          open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(summary, ensure_ascii=False))
for p in phrases:
    if p["start"] is None:
        print(f'  MISSING {p["line"]}.{p["phrase"]} {p["text"]}')
