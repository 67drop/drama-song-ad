"""Count morae per section of Japanese lyrics (to match a reference song's density).

usage: python3 -I mora.py <lyrics.txt> [-v]
Section headers are lines starting with "## " or "[...]"; "<!--" and "- " lines are ignored.
-v also prints each line's count.
"""
import re, sys
import pykakasi

kks = pykakasi.kakasi()
SMALL = set("ゃゅょぁぃぅぇぉ")
def mora(t):
    t = re.sub(r"[「」、。？！?!・ 　|]", "", t)
    return sum(1 for c in "".join(x["hira"] for x in kks.convert(t)) if c not in SMALL)

verbose = "-v" in sys.argv
rows, tot = [], 0
for l in open(sys.argv[1], encoding="utf-8"):
    l = l.rstrip("\n")
    if not l.strip() or l.startswith(("<!--", "- ", "# ")):
        continue
    if l.startswith("## ") or re.match(r"^\[.*\]$", l.strip()):
        rows.append([l.strip("#[] "), 0, 0]); continue
    if not rows:
        rows.append(["(no section)", 0, 0])
    m = mora(l); rows[-1][1] += m; rows[-1][2] += 1; tot += m
    if verbose:
        print(f"  {m:3d}  {l}")
for s, m, n in rows:
    print(f"{s:40s} {n:2d} lines {m:4d} morae")
print("total", tot)
