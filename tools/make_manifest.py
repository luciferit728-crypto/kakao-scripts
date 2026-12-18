"""업데이트 폴더(기본 updates/)의 *.txt 로 manifest.json 을 만든다. 사용: python tools/make_manifest.py [폴더]"""
import glob, hashlib, json, os, sys
d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "updates")
files = []
for p in sorted(glob.glob(os.path.join(d, "*.txt"))):
    data = open(p, "rb").read()
    files.append({"name": os.path.basename(p), "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)})
json.dump({"files": files}, open(os.path.join(d, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"manifest.json: 파일 {len(files)}개")
