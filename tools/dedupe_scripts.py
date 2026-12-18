"""중복된 줄(전체 파일 기준, 나중에 나온 쪽)을 지운다. 사용: python tools/dedupe_scripts.py [폴더]"""
import glob, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import script_pool as sp
d = sys.argv[1] if len(sys.argv) > 1 else sp.DIRS[0]
seen, removed = set(), 0
for p in sorted(glob.glob(os.path.join(d, "*.txt"))):
    out = []
    for raw in open(p, encoding="utf-8").read().splitlines():
        s = raw.strip()
        if s and not s.startswith("#"):
            if s in seen:
                removed += 1; continue
            seen.add(s)
        out.append(raw)
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
print("지운 중복 줄:", removed)
