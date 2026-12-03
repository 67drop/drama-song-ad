"""From a checked take, build the lyric timing map, an SRT caption file and a timecoded script.

usage: python3 -I captions.py <check.json> <lyrics-sung.txt> <lyrics-display.txt> <out_dir> [--offset S] [--name NAME] [--song-length S]

- check.json: from check_take.py (its "words" are used, so older files work too).
- lyrics-sung.txt: what was sung (phrases separated by spaces, "[Section]" headers).
- lyrics-display.txt: the approved script as it should appear on screen, one line per sung line, same order,
  no headers. Spaces split caption chunks; "|" splits a chunk into phrases. The number of phrases on each line
  must equal the number of sung phrases on that line, e.g. sung "なにを ぬっても あさの かおが" ->
  display "何を|塗っても 朝の|顔が" (2 captions, 4 phrases).
- --offset: seconds cut from the start of the take (the song file used in the edit starts this much later).
Writes lyric-timing-map.md, <NAME>-captions.srt and script-timecode.md into out_dir.
A phrase that was not sung is kept as a caption in the gap where it belongs and marked in the files.
"""
import argparse, difflib, json, re
from pathlib import Path
import pykakasi

ap = argparse.ArgumentParser()
ap.add_argument("check"); ap.add_argument("sung"); ap.add_argument("display"); ap.add_argument("out_dir")
ap.add_argument("--offset", type=float, default=0.0); ap.add_argument("--name", default="song-ad")
ap.add_argument("--song-length", type=float, default=None)
a = ap.parse_args()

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
    s = re.sub(r"[「」、。？！?!\s　|]", "", s)
    return "".join(x["hira"] for x in kks.convert(s))

words = json.load(open(a.check, encoding="utf-8"))["words"]
sections, sung, cur = [], [], None
for l in open(a.sung, encoding="utf-8"):
    l = l.strip()
    if not l:
        continue
    if l.startswith("["):
        cur = l.strip("[]"); continue
    sung.append(l.split()); sections.append(cur)
disp = [l.strip() for l in open(a.display, encoding="utf-8") if l.strip()]
if len(disp) != len(sung):
    raise SystemExit(f"display has {len(disp)} lines, sung lyrics have {len(sung)}")

# align sung phrases to the transcript
tc, tt = [], []
for w in words:
    h = hira(w["w"])
    for i, c in enumerate(h):
        tc.append(c)
        tt.append((w["s"] + (w["e"] - w["s"]) * i / max(1, len(h)), w["s"] + (w["e"] - w["s"]) * (i + 1) / max(1, len(h))))
L, owner = [], []
for li, ps in enumerate(sung):
    for pi, p in enumerate(ps):
        for c in hira(p):
            L.append(c); owner.append((li, pi))
sm = difflib.SequenceMatcher(None, "".join(L), "".join(tc), autojunk=False)
times = {}
for x, y, n in sm.get_matching_blocks():
    for k in range(n):
        s, e = tt[y + k]; key = owner[x + k]
        r = times.setdefault(key, [s, e]); r[0] = min(r[0], s); r[1] = max(r[1], e)

# caption chunks
caps = []
for li, line in enumerate(disp):
    chunks = [c.split("|") for c in line.split()]
    if sum(len(c) for c in chunks) != len(sung[li]):
        raise SystemExit(f"line {li+1}: display has {sum(len(c) for c in chunks)} phrases, sung has {len(sung[li])}: {line}")
    pi = 0
    for c in chunks:
        ts = [times.get((li, pi + k)) for k in range(len(c))]
        pi += len(c)
        ts = [t for t in ts if t]
        caps.append({"line": li + 1, "section": sections[li], "text": "".join(c),
                     "start": max(0.0, ts[0][0] - a.offset) if ts else None,
                     "end": ts[-1][1] - a.offset if ts else None})
# unsung captions go into the gap before the next sung caption
for i, c in enumerate(caps):
    if c["start"] is None:
        prev = next((caps[j]["end"] for j in range(i - 1, -1, -1) if caps[j]["end"] is not None), 0.0)
        nxt = next((caps[j]["start"] for j in range(i + 1, len(caps)) if caps[j]["start"] is not None), prev + 1.5)
        c.update(start=prev, end=max(prev + 0.5, nxt), unsung=True)

def mmss(x): return f"{int(x // 60)}:{x % 60:05.2f}"
def hms(x): return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
def srt(x):
    ms = round(x * 1000); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
length = f"、{a.song_length:.2f}秒" if a.song_length else ""
tm = [f"# 歌詞タイミング表{length}", "",
      f"時間は Whisper（{Path(a.check).name}）、文字は承認済みの歌詞。冒頭を {a.offset:.2f} 秒切った曲の時間。", "",
      "| # | 開始 | 終了 | 字幕 | 行 | 区切り |", "|---|---|---|---|---|---|"]
sc = ["# 歌詞スクリプト（タイムコード付き）", "", "映像の0秒＝曲の0秒。時間は「開始 → 終了」。", ""]
sr, prev_sec = [], None
for n, c in enumerate(caps, 1):
    note = "（歌われていない）" if c.get("unsung") else ""
    tm.append(f"| {n} | {mmss(c['start'])} | {mmss(c['end'])} | {c['text']}{note} | {c['line']} | {c['section'] or ''} |")
    if c["section"] != prev_sec:
        sc += ["", f"## {c['section']}", ""]; prev_sec = c["section"]
    sc.append(f"{n:>2}. `{hms(c['start'])} → {hms(c['end'])}`　{c['text']}" + ("　※歌われていない（字幕だけで補う）" if note else ""))
    sr += [str(n), f"{srt(c['start'])} --> {srt(c['end'])}", c["text"], ""]
(out / "lyric-timing-map.md").write_text("\n".join(tm) + "\n", encoding="utf-8")
(out / "script-timecode.md").write_text("\n".join(sc) + "\n", encoding="utf-8")
(out / f"{a.name}-captions.srt").write_text("\n".join(sr), encoding="utf-8")
print(f"{len(caps)} captions, {sum(1 for c in caps if c.get('unsung'))} unsung -> {out}")
