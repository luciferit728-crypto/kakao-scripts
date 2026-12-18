"""대본 파일 검사. 사용: python tools/check_scripts.py [폴더 ...] (기본 scripts/). 문제가 있으면 목록을 보이고 종료코드 1."""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import script_pool as sp
BAD_RE = re.compile(r"(?<![날글])씨(?![가-힣])|님아|쌤|ㅋㅋㅋㅋㅋ")
def main(dirs):
    errs, seen, n_topics, n_lines = [], {}, 0, 0
    for d in dirs:
        import glob
        for p in sorted(glob.glob(os.path.join(d, "*.txt"))):
            for title, lines in sp.parse(open(p, encoding="utf-8").read()):
                n_topics += 1; n_lines += len(lines); w = f"{os.path.basename(p)} [{title}]"
                if not 30 <= len(lines) <= 60: errs.append(f"{w}: 줄 수 {len(lines)} (30~60이어야 함)")
                for i, l in enumerate(lines, 1):
                    if not 3 <= len(l) <= 28: errs.append(f"{w} {i}행: 길이 {len(l)} '{l}'")
                    if not sp.HANGUL.match(l): errs.append(f"{w} {i}행: 허용 안 되는 문자 '{l}'")
                    if re.search(r"[A-Za-z]{4,}", l): errs.append(f"{w} {i}행: 영어 단어 '{l}'")
                    if BAD_RE.search(l): errs.append(f"{w} {i}행: 호칭/반복 표현 '{l}'")
                    if l in seen: errs.append(f"{w} {i}행: 중복(처음 {seen[l]}) '{l}'")
                    else: seen[l] = w
    print(f"주제 {n_topics}개, {n_lines}줄, 문제 {len(errs)}건")
    for e in errs[:200]: print(" ", e)
    return 1 if errs else 0
if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or [sp.DIRS[0]]))
