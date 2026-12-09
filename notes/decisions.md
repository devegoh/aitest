# 판단 기록 — 한 줄에 하나, 까닭과 함께

| 날짜 | 판단 | 까닭 | 정한 사람 |
|---|---|---|---|
| 2026-12-09 | 목표 Django는 6.1 | Wagtail 8.1이 지원하는 가장 새 판. 6.0보다 지원 기간이 길다 | 사람 |
| 2026-12-09 | 프런트 JS 교체(S1)는 올린 뒤 별도 단계 | 판 올리기의 실패 원인과 섞지 않는다 | 사람 |
| 2026-12-09 | 보안 정리(S2)는 올린 뒤 별도 단계 | 같은 까닭 | 사람 |
| 2026-12-09 | 원본 특이 동작은 그대로 지킨다: 태그 화면 트리 순서 · 검색 "Bread" 콜론 없음 · 갤러리 순서 미정(집합 비교) · 현지 시각 기준 영업 상태 · API `api_fields` 없음(`fields=` → 400) · API 주소가 Site 레코드의 8000 포트 | 챌린지 원칙 — "옳은 동작"이 아니라 "지금 동작"을 지킨다 | 사람 |
| 2026-12-09 | modeladmin(P7)은 `wagtail-modeladmin` 2.5 패키지로 옮긴다 (처음 추천은 `SnippetViewSet`이었다) | PyPI에서 2.5.0이 Wagtail 7 · 8을 지원한다고 확인했다(`Wagtail>=7.0`, 2026-09-25). import와 앱 이름만 바뀌는 가장 작은 변경이다. 관리 화면은 범위 밖이다. `SnippetViewSet` 이전은 나중 일로 남긴다 | Claude 추천 (사람이 맡긴 대로) |
| 2026-12-09 | 아이콘(P8): `wagtailfontawesome`이 `.venv312`에서 안 돌면 Font Awesome 4 CSS와 글꼴을 `static/`에 넣고 패키지를 뺀다 | 마지막 배포가 2020-01이다. 푸터 아이콘이 원본과 같게 보여야 한다 | Claude 추천 |
| 2026-12-09 | `.venv312`에는 `requirements/base.txt`만 설치한다 | `production.txt`는 운영 배포용이고 범위 밖이다 | Claude 추천 |
| 2026-12-09 | 기대값(`tests/expected/`)은 손으로 쓰지 않고 `tests/capture_expected.py`를 원본 `.venv`로 돌려서만 만든다. Edit · Write는 늘 막고(deny), `.venv312`로 수집하는 명령도 막는다 | Claude Code는 deny가 allow보다 앞서서, plan.md에 적었던 「기능 고정 때만 잠깐 허용」이 동작하지 않는다. 명령 안에서 쓰는 길은 `harness\check.py`의 `[범위]`가 잡는다 | Claude 추천 |
| 2026-12-09 | 원본 `.venv`의 `[마이그레이션]` FAIL(P11)은 원본 상태로 받아들인다. 완료 기준은 `.venv312`에만 적용한다 | 원본은 고치지 않는다 | Claude 추천 |
| 2026-12-09 | `git commit` · `git tag`를 deny에서 ask로 옮긴다. `push` · `commit --amend` · `--no-verify` · `tag -a/-d/-f` · `reset --hard` · `clean`은 deny로 둔다 | 사람이 커밋을 Claude에게 맡기기로 했다. 확인 창에서 매번 승인하므로 「커밋은 사람이 정한다」는 지킨다. 되돌리기 어렵거나 바깥으로 나가는 일은 계속 막는다 | 사람 (Claude 추천안) |
| 2026-12-09 | D1: 테스트 준비 코드(`tests/support.py` `load_site_data`)가 fixture를 읽어, 지금 판에 없는 모델은 옮겨 간 자리(`wagtailsearch.query` → `wagtailsearchpromotions.query`, `querydailyhits`도 같이 — 자리 이름은 추측)로 넣고, 어느 자리도 없으면 그 행만 건너뛰고 `data_counts` 결과에 건너뛴 모델을 남긴다. fixture 파일은 고치지 않는다 | 원본(2.16)에서는 건너뜀 · 옮김이 없다(수집 출력 「건너뜀 없음 · 옮김 없음」). 목표 판에서 검색 기록이 사라지면 `test_data_counts` · `test_search_records_query`가 알린다 | Claude 추천 |
| 2026-12-09 | 시각 고정: `bakerydemo.locations.models.datetime`을 바꿔 수 10:00 · 수 23:00 · 토 10:00 · 일 10:00(2026-12-09~13)으로 본다 | 영업 상태가 이 PC 현지 시각에 달려 있다(원본 특이 동작) | Claude 추천 |
| 2026-12-09 | keep.md 「없는 태그」 줄을 바로잡는다: `pie`처럼 DB에 있지만 글이 없는 태그는 빈 태그 화면(200), DB에 없는 태그만 목록으로 돌아가며 안내한다. 둘 다 지킨다. 새로 찾은 특이 동작 셋(빈 태그 화면 · 태그 단추 주소 301 · 검색 어간 없음 `circus`)도 그대로 지킨다 | 기대값 수집에서 원본 출력으로 확인(`blog/models.py:184-189`). 초안이 코드를 잘못 읽었다 | Claude (사람이 정한 「특이 동작은 지킨다」를 따름) |
