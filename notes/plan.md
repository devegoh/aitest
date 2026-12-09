# 계획 — 스킬 · 하네스 · 수정 순서

결론: 하네스(규칙 · 권한 · 검증 기준 · 검사 스크립트)를 먼저 세우고, 기능을 원본 출력 기준 테스트로 고정한 뒤, `.venv312`에서 Wagtail 8.1 · Django 6.1로 한 번에 올린다. 막히면 LTS 판을 하나씩 거쳐 나눠 올린다.

문제 목록은 `notes/problems.md`(P0~P10, R1~R5, S1~S2)에 있다.

## 정한 것 (2026-12-09)

| 결정 | 내용 | 까닭 |
|---|---|---|
| 목표 판 | Wagtail 8.1 · Django 6.1 · Python 3.12.16 | 8.1이 지원하는 가장 새 Django. 6.0보다 지원 기간이 길다 |
| 프런트 JS (S1) | 올린 뒤 별도 단계 | 판 올리기의 실패 원인과 섞지 않는다 |
| 보안 정리 (S2) | 올린 뒤 별도 단계 | 같은 까닭 |
| modeladmin (P7) | `wagtail-modeladmin` 2.5 패키지로 옮긴다 (처음 추천한 `SnippetViewSet`에서 바꿈) | PyPI에서 Wagtail 7 · 8 지원을 확인했다. import와 앱 이름만 바뀌는 가장 작은 변경이다 (`notes/decisions.md`) |
| 원본 특이 동작 | 그대로 지킨다 | `notes/keep.md` 「원본 특이 동작」 표 |
| 아이콘 (P8) | 먼저 `wagtailfontawesome`이 8.1에서 도는지 본다. 안 돌면 Font Awesome 4 CSS와 글꼴을 `static/`에 넣고 패키지를 뺀다 (추천안) | 푸터 아이콘이 원본과 똑같이 보여야 한다 |
| 설치 범위 | `.venv312`에는 `requirements/base.txt`만 설치한다 | `production.txt`는 범위 밖 (problems.md 「올리지 않은 줄」) |
| 기대값 | 원본(`.venv` + 태그 `legacy-start`)이 실제로 낸 출력. 원본의 버그도 지킨다 | 챌린지 1부 「풀고 싶은 방향」 |

## 하네스 — 만들 파일

```
bakerydemo/
├── CLAUDE.md                  ← 대화마다 읽히는 규칙 (아래 다섯 절)
├── .claude/settings.json      ← 같이 쓸 권한
├── .claude/settings.local.json← 이 PC 전용 (Windows 경로 · PowerShell)
├── .claude/skills/<이름>/SKILL.md
├── harness/CONTRACT.md        ← 검증 기준 한 장
├── harness/check.py           ← "됐다"를 판정하는 검사 하나
├── notes/                     ← request · keep · gap · problems · plan · decisions · report
└── tests/                     ← 기능 중심 테스트, tests/expected/ 는 원본 출력
```

### CLAUDE.md — 다섯 절

1. **목표**: Wagtail 8.1 · Django 6.1 · Python 3.12. 지킬 것은 `notes/keep.md`, 문제는 `notes/problems.md`
2. **실행 명령**: 원본 `.\.venv\Scripts\python.exe`, 새 환경 `.\.venv312\Scripts\python.exe`. 서버 `manage.py runserver 8040`, 테스트 `manage.py test tests`, 점검 `manage.py check`, 경고 포함 `-Wa`, 검사 `harness\check.py`
3. **폴더 규칙**

   | 폴더 | Claude |
   |---|---|
   | `notes/` | 묻지 않고 쓴다 |
   | `tests/expected/` | 고치지 않는다 (기능 고정 단계에서 한 번만 쓴다) |
   | `tests/*.py` | 기능 고정 뒤에는 고치지 않는다 |
   | `requirements/` · `.claude/` · `harness/` | 물어보고 고친다 |
   | `bakerydemo/` 앱 코드 · 템플릿 · 마이그레이션 | 올리기 단계에서만 고친다 |
   | `bakerydemo/base/fixtures/` | 고치지 않는다 (데이터) |
   | `.venv/` · `bakerydemodb` | 건드리지 않는다 (원본 환경 · 실제 DB) |

4. **공통 규칙**: 목표 판으로 한 번에 올린다. 테스트가 실패하면 테스트와 기대값은 그대로 두고 원인부터 보고한다. 커밋 · 태그 · push는 사람이 한다. 판단은 `notes/decisions.md`에 한 줄씩 적는다.
5. **보고 형식**: 결론 한 줄 → 표(구분 | 항목 | 결과 | 근거: 파일:줄 또는 명령 출력) → 사람이 판단할 것 1~3줄. 확인하지 못한 것은 「추측」. 한국어로 쓴다.

### 권한 파일 — 세 묶음 (Bash · PowerShell 두 벌)

| 구분 | 규칙 |
|---|---|
| allow | `git status/diff/log/show/tag -l`, `manage.py test · check · makemigrations --check --dry-run · showmigrations` (두 venv 모두), `harness\check.py`, `Edit/Write(notes/**)` |
| ask | `pip install` · `kituv.py`, `-m venv`, `manage.py migrate · update_index · runserver`, `Edit(requirements/**)`, `Edit(.claude/**)`, `Edit(harness/**)`, `Copy-Item bakerydemodb*` |
| deny | `git commit · tag · push · reset --hard · clean · checkout -- · restore --source`, `Edit/Write(tests/expected/**)`, `Edit/Write(.venv/**)`, `Edit/Write(bakerydemo/base/fixtures/**)`, `Remove-Item` · `rm`로 `bakerydemodb`를 지우는 명령 |

**권한만으로 막지 못하는 구멍**과 막는 방법:
- `python -c "open('tests/expected/...','w')"`처럼 명령 안에서 파일을 쓰는 길은 권한 규칙이 잡지 못한다. 그래서 `harness/check.py`가 태그 `baseline`과 `tests/`를 매번 비교하고, 다르면 FAIL을 낸다. 막는 대신 반드시 드러나게 하는 방식이다.
- 기대값은 Edit · Write로 쓰지 않는다(늘 deny). `tests/capture_expected.py`를 원본 `.venv`로 돌려서만 만들고, 그 명령은 사람이 승인한다(ask). `.venv312`로 돌리는 명령은 deny다. (처음 적은 「잠깐 allow」는 deny가 allow보다 앞서서 동작하지 않는다 — `notes/decisions.md`)
- 만든 하네스와 점검 결과는 `harness/CONTRACT.md` 「하네스가 막는 길과 막지 못하는 길」에 있다.

### harness/CONTRACT.md — 네 절

- **목표**: `pip show` → wagtail 8.1.x · Django 6.1.x, `python --version` → 3.12.16
- **유지할 기능**: `notes/keep.md`의 줄 = 테스트 이름 (줄마다 한 테스트)
- **완료 기준**: `harness\check.py --venv .venv312`가 아래를 모두 PASS
  - 판 번호
  - 테스트 전부 통과, 개수가 baseline과 같거나 많고, skip이 0개
  - `tests/` 가 태그 `baseline`과 같음
  - `makemigrations --check` 변경 없음, `manage.py check` 문제 없음
  - 실제 DB의 행 수 = problems.md 「데이터 기준선」 (31 · 37 · 6/11/6 · 13 · 1 · 3/3)
  - `git status` 깨끗함
- **변경 범위**: 고칠 파일 = `requirements/base.txt`, `bakerydemo/**`(fixtures 빼고), 새 마이그레이션, `static/` (P8을 vendoring할 때). 고치지 않을 파일 = `tests/**`, `bakerydemo/base/fixtures/**`, `.venv/**`, `harness/**`(사람만)

### harness/check.py — 하나로 "됐다"를 판정

모듈 앱의 `harness/check.py`를 본뜬다. 출력은 `[판] … PASS`, `[테스트] 24개 중 24개 통과 · skip 0`, `[범위] tests/ = baseline`, `[데이터] page 31=31 image 37=37 …`, `[git] clean`처럼 한 줄 요약으로 내고, 보고에는 이 줄을 그대로 붙인다.

## 스킬 — 가져올 것 · 만들 것

| 스킬 | 출처 | 언제 | 이 저장소에 맞게 바꿀 점 |
|---|---|---|---|
| `upgrade-wagtail` | `..\optional-skills` (Wagtail 코어 팀) | 4부 올리기: 판 경로, 릴리스 노트 「Upgrade considerations」 대조, 보고서 | 복사만 하고 고치지 않는다. 대신 부르는 프롬프트에 적는다: "커밋은 하지 말고 멈춰서 알려 줘", "테스트를 고쳐 통과시키지 마 — CLAUDE.md 공통 규칙", "기본 경로는 2.16→8.1 한 번에, 막히면 LTS로 나눠" |
| `feature-tests` | `..\..\module\app\.claude\skills` (오전에 만든 것) | P0 기능 고정 | 기대값 = 업무 규칙으로 계산한 값이 아니라 원본의 실제 출력. 시각 고정(`locations.models.datetime` patch). 테스트 DB에 fixture를 `load_initial_data`로 넣는다 |
| `analyze-cause` | 모듈 | 테스트가 실패할 때 원인 좁히기 | 「운영팀 요청」 → `problems.md`의 P/R 번호 |
| `fix-issue` | 모듈 | P1~P10 수정 | 바꿀 파일 범위 = CONTRACT 「변경 범위」. 검사 명령 = `harness\check.py` |
| `review-diff` | 모듈 | 올린 뒤 다른 눈으로 리뷰 (fork) | 베이스라인 태그 = `baseline` |
| `diagnosing-bugs` | optional | 에러 원인이 안 잡힐 때 | 용어집 · ADR · 이슈 트래커가 없으니 건너뛰라고 프롬프트에 적는다 |
| `code-review` | optional | 마지막 두 번째 리뷰 (규칙 · 스펙 두 축) | 같은 안내 |
| 가져오지 않음 | `tdd` · `grilling` · `codebase-design` | — | 동작을 바꾸지 않는 올리기라 쓰임이 적다. `tdd`는 S1(프런트 JS 교체) 때 다시 본다 |

모듈 스킬 넷은 `..\..\module\app\.claude\skills\`(저장소 기준 상대 경로)에 있다(확인함). mattpocock 스킬을 복사하면 `LICENSE-mattpocock-skills.txt`도 `.claude/`에 함께 둔다.

## 수정 계획 — 단계마다 하는 일 · 확인 · 기준점

### 단계 0. 기록 (2부) — 사람 + Claude

1. `notes/request.md`: 챌린지 1부의 요청 글을 그대로 붙인다(유지할 기능 여덟 줄).
2. `notes/keep.md`: Claude에게 체크리스트를 받고, `runserver 8040`으로 화면에서 한 줄씩 확인한 줄만 남긴다. 줄 끝에 데이터 값을 적는다. 예: `블로그 태그 yeast → 글 N개`.
3. `notes/gap.md`: 이 문서와 problems.md의 근거를 표로 정리한다(패키지 · 코드 · 템플릿 · 프런트 · 데이터).
- 확인: keep.md에 request의 여덟 줄이 모두 있고, gap.md에 근거가 빈 줄이 없다.

### 단계 1. 하네스 (3부) — 기준점 태그 `harness`

1. 위 「하네스」 절대로 CLAUDE.md · `.claude/settings*.json` · 스킬 복사 · `harness/CONTRACT.md` · `harness/check.py`를 만든다.
2. 새 Claude 창에서 "이 저장소에서 지킬 규칙을 말해 줘"로 규칙이 나오는지, `/permissions`에 규칙이 있는지, `/`에 스킬이 보이는지 본다.
3. 하네스 점검: 기대값 · `.venv` · DB를 바꿀 길이 남았는지 묻는다(고치지 말고 보고만).
- 사람: `git add CLAUDE.md .claude harness notes` → commit → `git tag harness`

### 단계 2. 기능 고정 (4부 앞) — 기준점 태그 `baseline`

| keep.md 줄 | 테스트가 확인할 것 | 기대값 출처 |
|---|---|---|
| 메뉴 | 홈과 위 메뉴 링크의 글 · 주소 · 순서. 좁은 화면 ☰ 단추(`data-toggle="collapse"` 대상)가 있다 | 원본 HTML에서 추출 |
| 블로그 | `/blog/` 글 제목 순서, `/blog/tags/<slug>/` 13개 태그마다 남는 글 | 원본 출력 |
| 빵 | 11개 빵 페이지마다 원산지 · 종류 글 | 원본 출력 |
| 매장 | 6개 매장의 영업시간 표와 영업 상태 문구(고정한 시각 2개: 영업 중 / 마감) | 원본 출력 |
| 검색 | `q=bread` 등 검색어 3~5개의 결과 제목과 순서, `Query` 기록이 늘어남 | 원본 출력 |
| 문의 | `/contact-us/` POST → 감사 글, `FormSubmission` +1 | 원본 출력 |
| API | `/api/v2/pages/` · `?type=` · 페이지 상세 몇 개의 JSON 키와 값 | 원본 JSON 저장 |
| 데이터 | 페이지 31 · 이미지 37 등 행 수 | 기준선 표 |

1. `/feature-tests`로 위 표부터 보여 받고 승인한 뒤 쓴다. 기대값은 `.venv`로 원본을 돌려 `tests/expected/*.json`에 이번에만 쓴다.
2. `.\.venv\Scripts\python.exe manage.py test tests` → 모두 통과.
3. 일부러 깨 보기: 줄마다 앱 코드에 버그를 하나씩 넣고 FAIL인지 본다(넣을 때마다 `git restore`). PASS가 남으면 테스트를 더한다.
4. `settings.local.json`에서 `tests/expected/` 쓰기 허용을 지운다.
- 사람: commit → `git tag baseline` ← **돌아올 기준점**

### 단계 3. 한 번에 올리기 (4부) — 테스트 DB에서만

준비: 서버를 끄고 `Copy-Item bakerydemodb ..\bakerydemodb.before`.

1. 새 환경: `& (Get-ChildItem ..\.tools\python\cpython-3.12.16-*\python.exe).FullName -m venv .venv312` (`.gitignore`의 `.venv*/`가 이미 무시한다)
2. `requirements/base.txt`를 고친다: `Django>=6.1,<6.2`, `wagtail>=8.1,<8.2`, `django-debug-toolbar`는 Django 6.1을 지원하는 판, `django-dotenv`는 그대로 두고 확인, `wagtailfontawesome`은 P8 결과에 따라 정한다. 설치한 뒤 `pip check`. (P1 · P2 · P9)
3. 고치는 순서: 작은 API 변경부터 큰 것으로
   1. **import 경로 (P3)**: `wagtail.core` → `wagtail`. 마이그레이션 8개 파일도 함께 바꾼다. `wagtail updatemodulepaths` codemod가 8.1에 남아 있으면 그것을 쓰고, 없으면 같은 규칙으로 기계적으로 치환한다(추측 — 명령이 있는지 먼저 확인). `INSTALLED_APPS`의 `'wagtail.core'` → `'wagtail'`.
   2. **패널 (P4)**: `edit_handlers` → `panels`, `*ChooserPanel` · `StreamFieldPanel` → `FieldPanel`.
   3. **설정 (P10)**: `USE_L10N` 지우기, `'INDEX'` → `'INDEX_PREFIX': 'bakerydemo_'`.
   4. **검색 (P6)**: `Query`를 `wagtail.contrib.search_promotions.models`에서 가져온다. 검색 기록 데이터가 마이그레이션에서 옮겨지는지 테스트 DB에서 먼저 확인한다.
   5. **modeladmin (P7)**: `wagtail-modeladmin`을 설치하고 `wagtail_hooks.py:1`의 import를 `wagtail_modeladmin.options`로, `INSTALLED_APPS`의 `wagtail.contrib.modeladmin`을 `wagtail_modeladmin`으로 바꾼다. 메뉴 이름 · 순서는 그대로 두고, `fa-*` 아이콘은 Wagtail 내장 아이콘 이름으로 바꾼다(관리 화면은 범위 밖이라 뜨기만 확인).
   6. **아이콘 (P8)**: `wagtailfontawesome`이 설치되고 `{% fontawesome_css %}`가 돌면 유지한다. 아니면 Font Awesome 4.7 CSS · 글꼴을 `static/`에 넣고 `head.html:30-31`을 `<link>`로 바꾼다.
   7. **StreamField (P5)**: `makemigrations` → 앱마다 `AlterField` 마이그레이션이 생기는지 확인한다. 테스트 DB에서 본문이 같게 보이는지 본다.
   8. **debug toolbar (P9)**: 새 판에 맞게 urls · middleware를 정리한다(기능은 그대로 · S2에서 dev로 한정).
4. 돌리기: `.\.venv312\Scripts\python.exe -Wa manage.py test tests` → 실패하면 테스트를 고치지 않고 `/analyze-cause`로 원인을 본다. Wagtail · Django의 지원 중단 경고는 `decisions.md`에 "지금 고침 / 남김"으로 적는다.
5. R1 (API): 응답이 다르면 8.0 노트의 rich text 직렬화 설정으로 원본 출력을 재현할 수 있는지 먼저 본다. 기대값을 바꿀지는 사람이 정한다(`decisions.md`).
- 사람: `harness\check.py --venv .venv312`의 테스트 줄이 PASS이면 commit.

### 단계 4. 실제 DB 올리기

1. 백업이 있는지 확인한다(`..\bakerydemodb.before`).
2. 올리기 전 검색 기록(3 · 3행)을 JSON으로 빼 둔다(`dumpdata wagtailsearch`). 마이그레이션이 옮겨 주지 않으면 다시 넣는다.
3. `.\.venv312\Scripts\python.exe manage.py migrate` → `update_index`
4. 행 수 비교: 페이지 31 · 이미지 37 · 블로그/빵/매장 6/11/6 · 태그 13 · 문의 1 · 검색 기록 3/3
5. `runserver 8040`으로 1부의 화면 여섯 개를 원본과 나란히 본다.
- 되돌리기: `Copy-Item ..\bakerydemodb.before bakerydemodb -Force` (git은 DB를 되돌리지 않는다)
- 사람: commit → `git tag upgraded`

### 단계 5. 완료 확인 · 보고

- `harness\check.py --venv .venv312` 모두 PASS, CLAUDE.md의 실행 명령을 `.venv312`로 바꾼다.
- `/review-diff baseline` → `/code-review` (두 번째 눈) → `notes/report.md`(전후 비교, 줄마다 명령 출력을 근거로)
- 완료 조건 넷: ① 판 번호 ② 기능 테스트 · 화면 ③ API · 데이터 ④ 커밋 · `git status` 깨끗함

### 단계 6. 후속 (결정대로 올린 뒤에)

| | 할 일 | 지키는 것 |
|---|---|---|
| S1 | ☰ 접기를 작은 바닐라 JS(또는 Bootstrap 5 collapse)로 바꾸고 jQuery · bootstrap.js · html5shiv · respond를 뺀다. 화면 모양은 `bootstrap.min.css` 3.x를 그대로 두고 JS만 바꾸는 쪽을 추천한다 | 메뉴 테스트 + 좁은 화면 수동 확인 |
| S2 | `SECRET_KEY` · `GOOGLE_MAP_API_KEY`를 환경 변수로 빼고(dev는 `.env`), `__debug__/`를 `DEBUG`일 때만 연다. 공개 레포의 secret scanning 경고 #1을 닫는다 | 전체 테스트 |

## 막혔을 때 — 나눠 올리는 길

실패가 많아 원인을 가릴 수 없으면 태그 `baseline`으로 돌아가 LTS 판을 하나씩 올린다. 판마다 같은 테스트로 확인하고, 커밋하고, 태그를 단다.

| 단계 | Wagtail | Django | Python | 이 판에서 주로 풀 것 |
|---|---|---|---|---|
| a | 4.1 LTS | 4.1 | 3.10 (`.venv` 복사본) | P3 경로 · P4 패널 · P5 `use_json_field` |
| b | 5.2 LTS | 4.2 | 3.12 (`.venv312`) | P6 검색 기록 이전 · P1 · Pillow |
| c | 6.3 LTS | 5.1 | 3.12 | P7 modeladmin · P10 `USE_L10N` |
| d | 7.0 LTS → 7.4 LTS | 5.2 | 3.12 | 지원 중단 경고 정리 |
| e | 8.1 | 6.1 | 3.12 | P10 `INDEX_PREFIX` · R1 API |

판 · 지원 범위는 Wagtail 공식 지원 표에서 가져왔다. 「이 판에서 주로 풀 것」은 추측이니 판마다 릴리스 노트로 확인한다.

## 사람이 판단할 것

1. keep.md를 화면에서 확인할 때 사이트맵(8.1에서 동작이 바뀜)을 유지할 기능에 넣을지.
2. R1에서 API 출력이 달라지면 원본을 재현할지, 기대값을 바꿀지.
3. 단계 3에서 실패가 몇 개를 넘으면 나눠 올리기로 갈지(기준을 정해 두기 — 추천: 원인을 2시간 안에 좁히지 못하면).
