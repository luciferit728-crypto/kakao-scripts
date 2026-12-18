"""미리 써 둔 대본 풀. 파일 형식: `## 제목` 줄 다음에 한 줄에 한 마디씩(주제 하나 = 이어지는 이야기 하나).
scripts/ (설치 파일에 들어 있음) 와 scripts-update/ (GitHub에서 받은 것) 의 *.txt 를 모두 읽는다."""
import glob, json, os, random, re, sys, threading

HERE = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
DIRS = [os.path.join(HERE, "scripts"), os.path.join(HERE, "scripts-update")]
STATE = os.path.join(HERE, "pool-state.json")
HANGUL = re.compile(r"^[가-힣ㄱ-ㅎㅏ-ㅣ0-9 .,!?~…'\"()\-:/%+]+$")


def parse(text):
    """-> [(제목, [줄...])]"""
    out, title, lines = [], None, []
    for raw in text.splitlines():
        s = raw.strip()
        if s.startswith("## "):
            if title is not None and lines:
                out.append((title, lines))
            title, lines = s[3:].strip(), []
        elif s and title is not None and not s.startswith("#"):
            lines.append(s)
    if title is not None and lines:
        out.append((title, lines))
    return out


ENG_WORD = re.compile(r"[A-Za-z]{4,}")


def validate_topics(topics):
    """[(제목, 줄들)] 의 규칙 위반 목록. 받은 대본 파일을 쓰기 전에 검사하는 데 쓴다(전체 중복 검사는 tools/check_scripts.py)."""
    errs = []
    for title, lines in topics:
        if not 30 <= len(lines) <= 60:
            errs.append(f"[{title}] 줄 수 {len(lines)}")
        for i, l in enumerate(lines, 1):
            if not 3 <= len(l) <= 28 or not HANGUL.match(l) or ENG_WORD.search(l):
                errs.append(f"[{title}] {i}행 '{l}'")
    return errs


def load_topics(dirs=None):
    topics, seen = [], set()
    for d in (dirs or DIRS):
        for p in sorted(glob.glob(os.path.join(d, "*.txt"))):
            try:
                for title, lines in parse(open(p, encoding="utf-8").read()):
                    key = os.path.basename(p) + "|" + title
                    if key not in seen:
                        seen.add(key); topics.append((key, title, lines))
            except OSError:
                pass
    return topics


class PoolFeeder:
    """LineFeeder와 같은 사용법(next_line). 방마다 안 쓴 주제를 차례로 이어 붙여 방의 대본을 미리 정한다. 모델도 기다림도 없다."""

    def __init__(self, counts, stop, on_progress=None, cap=None, log_fn=None, topics=None, state_path=STATE):
        self.counts, self.stop, self.log_fn = list(counts), stop, log_fn
        self.error, self.consumed = None, [0] * len(counts)
        self.topics = topics if topics is not None else load_topics()
        if not self.topics:
            raise SystemExit("대본 파일(scripts/*.txt)이 없습니다.")
        self.state_path = state_path
        used = set()
        try:
            used = set(json.load(open(state_path, encoding="utf-8")).get("used", []))
        except (OSError, ValueError):
            pass
        keys = {t[0] for t in self.topics}
        used &= keys
        free = [t for t in self.topics if t[0] not in used]
        random.shuffle(free)
        self.rooms, self.room_topics = [], []
        for c in self.counts:
            lines, names = [], []
            while len(lines) < c:
                if not free:  # 다 썼으면 처음부터 다시
                    used = set(); free = random.sample(self.topics, len(self.topics))
                key, title, ls = free.pop()
                used.add(key); names.append(title); lines += ls
            self.rooms.append(lines[:c] if c else []); self.room_topics.append(names)
        self.produced = sum(len(r) for r in self.rooms)
        self.gen_secs, self.timed_lines = 0.0, 0
        try:
            json.dump({"used": sorted(used)}, open(state_path, "w", encoding="utf-8"), ensure_ascii=False)
        except OSError:
            pass
        if on_progress:
            on_progress(self.produced, 0.0)

    def start(self):
        return self

    def next_line(self, room_index, k):
        if self.stop.is_set():
            return None
        mine = self.rooms[room_index]
        self.consumed[room_index] += 1
        return mine[k % len(mine)] if mine else None
