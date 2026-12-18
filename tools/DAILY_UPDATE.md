# 매일 대본 업데이트 (예약 작업용 지침)

하루에 한 번, 새 대본 20주제 × 50줄(약 1,000줄)을 만들어 GitHub 저장소의 `updates/` 폴더에 올린다.
앱은 시작할 때 `대본_업데이트_주소`(예: `https://raw.githubusercontent.com/<소유자>/<저장소>/main/updates/`)의 `manifest.json`을 읽어 없는 파일만 받는다.

## 순서
1. 저장소를 최신으로 받는다. `updates/`와 `scripts/`의 기존 `## ` 제목을 모두 읽어 겹치지 않는 주제 20개를 정한다(최근 계절·날짜에 맞는 소재 환영).
2. 오늘 날짜로 `updates/daily-YYYYMMDD.txt` 한 개를 쓴다. 형식: `## 제목` 줄 + 한 줄에 한 마디씩 45~50줄, 주제 사이 빈 줄. 한 사람이 한 주제를 이어서 말하는 반말 대화체.
3. 줄 규칙: 3~28자, 한글·숫자·`. , ! ? ~ … ' " ( ) - : / % +`·공백만, 영어 알파벳 금지, 이름·호칭 금지, 기존 모든 줄과 중복 금지. 흔한 맺음 말투('너도 ~해?', '같이 가자')를 주제당 2줄 이하로.
4. 검사: `python tools/check_scripts.py scripts updates` (여러 폴더 지원) → 문제 0건이 될 때까지 고친다. 중복 줄은 `python tools/dedupe_scripts.py updates`.
5. `python tools/make_manifest.py updates` 로 `manifest.json`을 다시 만든다.
6. `updates/daily-YYYYMMDD.txt`와 `manifest.json`만 커밋·푸시한다(다른 파일 수정 금지).
7. 실패하면 푸시하지 말고 이유를 남긴다. 잘못된 파일은 앱이 해시·형식 검사에서 걸러 쓰지 않지만, 올라간 뒤에는 되돌려야 하니 검사를 꼭 먼저 한다.

## 참고
- 60일이 지나 `updates/`가 너무 커지면 앱은 manifest의 마지막 `대본_업데이트_최대파일수`(기본 400)개만 본다.
- 하루 1,000줄은 사용자 PC에 쌓여 풀이 커진다(앱은 이미 쓴 주제를 건너뛰고 새 주제부터 쓴다).
