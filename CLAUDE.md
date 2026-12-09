# bakerydemo — 2022년 원본을 Wagtail 8.1 · Django 6.1 · Python 3.12로 올린다

Wagtail 공식 예제 빵집 사이트(태그 `legacy-start` = 2022-04-11 원본 64a1021)를 현행 판으로 한 번에 올린다. 유저가 쓰는 기능과 외부 연동 API는 그대로 둔다.

## 목표

- 목표 판: Wagtail 8.1.x · Django 6.1.x · Python 3.12.16. 새 가상환경 `.venv312`에 올린다. 원본 `.venv`(Python 3.10 · Wagtail 2.16.3 · Django 4.0.10)는 비교 기준이라 그대로 둔다.
- 지킬 것: `notes/keep.md`의 줄 하나하나(= 테스트 하나). 원본 특이 동작도 지킨다 — "옳은 동작"이 아니라 "지금 동작"이다.
- 문제와 근거: `notes/problems.md`(P0~P10 · R1~R5 · D1) · `notes/gap.md` · 순서는 `notes/plan.md`
- 완료 기준과 변경 범위: `harness/CONTRACT.md`
- 범위 밖: 관리 화면(`/admin/`) 기능, 프런트 JS 교체(S1), 보안 정리(S2), `requirements/production.txt`

## 실행 명령

가상환경을 활성화하지 않고 Python을 경로로 부른다. 셸은 이미 저장소 맨 위(`modernize\bakerydemo`)에 있으니 `cd …&&`를 붙이지 않는다. 명령은 한 줄에 하나씩 실행한다(`;` · `&&`로 이으면 권한 규칙과 맞지 않는다).

| 하는 일 | PowerShell | Git Bash |
|---|---|---|
| 검사 (완료 기준을 한 번에) | `.\.venv312\Scripts\python.exe harness\check.py --venv .venv312` | `.venv312/Scripts/python.exe harness/check.py --venv .venv312` |
| 원본 검사 | `.\.venv\Scripts\python.exe harness\check.py --venv .venv` | `.venv/Scripts/python.exe harness/check.py --venv .venv` |
| 하네스 점검 | `.\.venv\Scripts\python.exe harness\check.py harness` | `.venv/Scripts/python.exe harness/check.py harness` |
| 테스트 | `.\.venv312\Scripts\python.exe manage.py test tests` | `.venv312/Scripts/python.exe manage.py test tests` |
| 경고까지 보며 테스트 | `.\.venv312\Scripts\python.exe -Wa manage.py test tests` | `.venv312/Scripts/python.exe -Wa manage.py test tests` |
| Django 점검 | `.\.venv312\Scripts\python.exe manage.py check` | `.venv312/Scripts/python.exe manage.py check` |
| 빠진 마이그레이션 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` | 같은 꼴 |
| 서버 (사람이 명령 창에서) | `.\.venv\Scripts\python.exe manage.py runserver 8040` | — |

- `.venv312`가 아직 없으면 같은 명령을 `.venv`로 친다(단계 0~2).
- 원본 `.venv`에는 pip가 없다. 판은 `harness\check.py`의 `[판]` 줄로 본다.
- 설치(`pip install` · `..\setup\kituv.py`), 가상환경 만들기, `migrate` · `update_index` · `runserver`는 검사 명령이 아니다. 할 때마다 사람에게 묻는다.

## 폴더 규칙

| 자리 | 무엇 | Claude |
|---|---|---|
| `notes/` | 기록: request · keep · gap · problems · plan · decisions · analysis-* · report | 묻지 않고 쓴다 |
| `tests/expected/` | 원본이 실제로 낸 출력 (기대값) | **고치지 않는다.** 원본 `.venv`로 수집 스크립트를 돌릴 때만 생긴다(사람이 승인). `.venv312`로는 수집하지 않는다 |
| `tests/` (그 밖) | 기능 중심 테스트 · 수집 스크립트 | 단계 2(기능 고정)에서만 쓴다. 태그 `baseline` 뒤로는 고치지 않는다 |
| `bakerydemo/base/fixtures/` | 예제 데이터 | 고치지 않는다 |
| `bakerydemo/` (그 밖) · `requirements/base.txt` | 앱 코드 · 템플릿 · 마이그레이션 · 의존성 | 단계 3(올리기)에서만 고친다. 범위는 `harness/CONTRACT.md` 「변경 범위」 |
| `harness/` · `.claude/` · `CLAUDE.md` | 하네스 | 고칠 때마다 사람에게 묻는다 |
| `.venv/` · `.venv312/` · `bakerydemodb` | 가상환경 · 실제 DB | 파일을 직접 고치지 않는다. 실제 DB는 단계 4에서 백업한 뒤에만 `migrate`한다(사람 승인) |

## 공통 규칙

1. 목표 판으로 한 번에 올린다. 막혀서 판을 나눠 올릴지는 사람이 정한다(`notes/plan.md` 「막혔을 때」).
2. 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다. 원인부터 보고한다(`/analyze-cause`).
3. 새 판이 원본과 다른 결과를 내면 원본 동작을 재현하는 쪽으로 고친다. 기대값을 바꿀지는 사람이 정한다.
4. 커밋과 태그는 사람이 승인할 때만 한다(권한 ask — 매번 확인 창). 커밋할 때가 되면 멈추고 커밋할 파일과 메시지를 먼저 보인다. `--amend` · push · 태그 지우기와 덮어쓰기는 하지 않는다(deny).
5. 사람이 내린 판단은 `notes/decisions.md`에 까닭과 함께 한 줄씩 적는다.
6. 업무 범위 밖의 정리(포매팅 · 리팩터링 · 스타일)는 하지 않는다.
7. 확인용 임시 스크립트를 저장소 안에 만들지 않는다. 확인은 `harness\check.py`와 테스트로 한다.

## 보고 형식

1. 결론 한 줄
2. 표 하나: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 읽을 곳: 이번에 바꾼 기록 · 파일과 그 안의 절
4. 사람이 판단할 것: 1~3줄, 마음에 들지 않을 때 다시 요청하는 말 한 줄

- 테스트 결과는 명령 출력에서만 옮기고, `harness\check.py`의 요약 줄(`[판] …` · `[테스트] …` · `[범위] …`)을 그대로 붙인다.
- 직접 확인하지 못한 것은 「추측」이라고 쓴다. 답과 보고는 한국어로 쓴다.
