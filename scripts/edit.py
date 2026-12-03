"""Stage 10 edit: cut the clips to the song slots, frame-accurate, never changing speed.

usage: python3 -I edit.py <run_dir> <version> [--name NAME] [--bad JSON] [--shift JSON] [--fps 24] [--dry-run]

Reads slots from <run_dir>/shot-plan.md headings like "### S01｜0:00.00–0:10.06｜...",
clips from <run_dir>/clips/C01.mp4 ..., the song from <run_dir>/song/song.mp3.
--bad   frames a clip must not use, e.g. '{"1": [[0, 15, "storyboard grid"]], "4": [[236, 257, "duplicate person"]]}'
        (source frame ranges, end exclusive). Each clip uses its first usable frames after these.
--shift moves a slot boundary to give a short clip frames from its neighbour, e.g. '{"1": -5, "3": 3}'
        (boundary after slot i moves by n frames: -n = the next clip starts earlier, +n = this clip plays longer).
The last clip runs to the end of the song. Exits with a message if a clip is too short.
Writes <run_dir>/edit/edl.md and <run_dir>/edit/<NAME>-v<version>.mp4 (1080x1920, crf 18, the song as the only audio).
"""
import argparse, json, math, re, subprocess, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("run_dir"); ap.add_argument("version")
ap.add_argument("--name", default="song-ad"); ap.add_argument("--bad", default="{}"); ap.add_argument("--shift", default="{}")
ap.add_argument("--fps", type=int, default=24); ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()
FPS, run = a.fps, Path(a.run_dir)
BAD = {int(k): [tuple(x) for x in v] for k, v in json.loads(a.bad).items()}
SHIFT = {int(k): v for k, v in json.loads(a.shift).items()}

def secs(x):
    m, s = x.split(":"); return int(m) * 60 + float(s)
plan = (run / "shot-plan.md").read_text(encoding="utf-8")
slots = [(int(m.group(1)), secs(m.group(2)), secs(m.group(3)))
         for m in re.finditer(r"### S(\d+)｜(\d+:\d+\.\d+)[–-](\d+:\d+\.\d+)", plan)]
if not slots:
    sys.exit("no slots found in shot-plan.md (expected '### S01｜0:00.00–0:10.06｜...')")
song = run / "song" / "song.mp3"
probe = lambda args: subprocess.run(["ffprobe", "-v", "error", *args], capture_output=True, text=True).stdout.strip()
song_len = float(probe(["-show_entries", "format=duration", "-of", "csv=p=0", str(song)]))
total = math.ceil(song_len * FPS)
nframes = lambda p: int(probe(["-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(p)]))

bounds = [round(s * FPS) for _, s, _ in slots] + [total]
for i, n in SHIFT.items():
    bounds[i] += n
segs, rows = [], []
for k, (n, s, e) in enumerate(slots):
    F = nframes(run / "clips" / f"C{n:02d}.mp4")
    need = bounds[k + 1] - bounds[k]
    bad = sorted(BAD.get(n, []))
    usable, pos = [], 0
    for bs, be, _ in bad:
        if bs > pos:
            usable.append((pos, bs))
        pos = max(pos, be)
    usable.append((pos, F))
    left, parts = need, []
    for us, ue in usable:
        take = min(left, ue - us)
        if take > 0:
            parts.append((us, us + take)); left -= take
    if left:
        sys.exit(f"C{n:02d}: {left} frames short. Borrow them from a neighbour with --shift.")
    segs += [(n, ps, pe) for ps, pe in parts]
    rows.append((n, bounds[k], bounds[k + 1], need, F, parts, bad))

lines = ["# 編集表（Stage 10）", "",
         f"{FPS}fps・1080×1920。曲 {song_len:.3f}秒 → 映像 {total}コマ（{total / FPS:.3f}秒）。速度変更なし、止め絵なし。", "",
         "| クリップ | 曲の位置（コマ） | 曲の位置（秒） | 使うコマ | 元のコマ数 | 使う部分（元のコマ） | 外した部分 |",
         "|---|---|---|---|---|---|---|"]
for n, s, e, need, F, parts, bad in rows:
    used = "、".join(f"{x}–{y - 1}" for x, y in parts)
    cut = "、".join(f"{x}–{y - 1}（{why}）" for x, y, why in bad) or "—"
    lines.append(f"| C{n:02d} | {s}–{e - 1} | {s / FPS:.3f}–{e / FPS:.3f} | {need} | {F} | {used} | {cut} |")
lines += ["", ("境目の調整：" + "、".join(f"S{slots[i-1][0]:02d}/S{slots[i][0]:02d} の境目 {n:+d}コマ" for i, n in SHIFT.items()) if SHIFT else "境目の調整なし") + "。最後のクリップは曲の終わりまで延ばす。"]
(run / "edit").mkdir(exist_ok=True)
(run / "edit" / "edl.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
if a.dry_run:
    sys.exit(0)

inputs, chains, labels, idx = [], [], [], {}
for n, _, _ in segs:
    if n not in idx:
        idx[n] = len(inputs) // 2; inputs += ["-i", str(run / "clips" / f"C{n:02d}.mp4")]
uses = {}
for n, _, _ in segs:
    uses[n] = uses.get(n, 0) + 1
srcs = {}
for n, c in uses.items():
    if c == 1:
        srcs[n] = [f"[{idx[n]}:v]"]
    else:
        outs = [f"[s{n}_{j}]" for j in range(c)]
        chains.append(f"[{idx[n]}:v]split={c}{''.join(outs)}"); srcs[n] = outs
for j, (n, s, e) in enumerate(segs):
    chains.append(f"{srcs[n].pop(0)}trim=start_frame={s}:end_frame={e},setpts=PTS-STARTPTS,fps={FPS},"
                  f"scale=1080:1920:flags=lanczos,setsar=1[v{j}]")
    labels.append(f"[v{j}]")
chains.append(f"{''.join(labels)}concat=n={len(labels)}:v=1:a=0[vout]")
out = run / "edit" / f"{a.name}-v{a.version}.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-i", str(song), "-filter_complex", ";".join(chains),
                "-map", "[vout]", "-map", f"{len(inputs) // 2}:a", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)],
               check=True)
print(out)
