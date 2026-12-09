# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6.1 · Python 3.12로

올리기 전에 적어 두는 완료 기준이다. 올리는 동안 이 문서의 「목표」 · 「완료 기준」 · 「변경 범위」는 바꾸지 않는다(바꿀 때는 사람이 `notes/decisions.md`에 까닭을 적는다).

| 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 완료 기준 · 변경 범위 · 하지 말 것 | 단계 1 (지금) | 사람이 정하고 Claude가 썼다 |
| 유지할 기능 표의 「테스트 이름」 칸 | 단계 2 기능 고정 | `/feature-tests` (사람이 쓰기 확인 창에서 승인) |
| 기준점 테스트 수 | 단계 2 끝, 태그 `baseline` 직전 | 사람 (`harness\check.py` 출력에서 옮긴다) |

## 목표

| 항목 | 기준 | 확인 명령 |
|---|---|---|
| Python | 3.12.16 | `harness\check.py --venv .venv312` → `[판]` 줄 |
| Django | 6.1.x | 같은 줄 |
| Wagtail | 8.1.x | 같은 줄 |
| 원본 환경 | `.venv`가 그대로 Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3 | `harness\check.py --venv .venv` → `[판]` 줄 |

## 유지할 기능

`notes/keep.md`의 줄 하나 = 테스트 하나. 테스트 이름은 단계 2에서 채운다. 기대값은 **원본(`.venv` + 태그 `legacy-start`의 코드)이 실제로 낸 출력**이고, `tests/capture_expected.py`를 원본 `.venv`로 돌려 `tests/expected/`에 쓴다. 손으로 쓰거나 계산하지 않는다.

| keep.md 영역 | 줄 수 | 테스트 이름 (단계 2) | 원본 특이 동작 |
|---|---|---|---|
| 메뉴 · 공통 | 6 | `tests/test_common.py`: `test_menu_top_items` · `test_menu_mobile_toggle` · `test_logo_home` · `test_breadcrumbs` · `test_footer` · `test_not_found` | |
| 홈 | 3 | `tests/test_home.py`: `test_home_hero` · `test_home_promo` · `test_home_featured_sections` | |
| 블로그 | 6 | `tests/test_blog.py`: `test_blog_index_order` · `test_blog_index_card_meta` · `test_blog_tag_buttons` · `test_blog_tag_pages` · `test_blog_unknown_tag` · `test_blog_post_pages` | 태그 화면 트리 순서 · 글 없는 태그는 빈 화면(없는 태그만 돌아감) · 태그 단추 주소 301 |
| 빵 | 3 | `tests/test_breads.py`: `test_breads_index` · `test_breads_pages` · `test_breads_pagination` | |
| 매장 | 4 | `tests/test_locations.py`: `test_locations_index` · `test_locations_hours` · `test_locations_open_status` · `test_locations_pages` | 현지 시각 기준 영업 상태 (테스트는 시각 고정) |
| 검색 | 5 | `tests/test_search.py`: `test_search_results` · `test_search_no_results` · `test_search_empty` · `test_search_header_form` · `test_search_records_query` | 빵 앞 "Bread" 콜론 없음 · 어간 없음(`circus` 결과 없음) |
| 문의 | 4 | `tests/test_contact.py`: `test_contact_form_fields` · `test_contact_submit_thanks` · `test_contact_submission_saved` · `test_contact_required_missing` | |
| 갤러리 · About | 2 | `tests/test_gallery_about.py`: `test_gallery_images` · `test_about_page` | 갤러리 순서 미정 (집합 비교) |
| API | 7 | `tests/test_api.py`: `test_api_pages_list` · `test_api_pages_type_filter` · `test_api_unknown_field` · `test_api_page_detail` · `test_api_url_hosts` · `test_api_images_list` · `test_api_documents_list` | `api_fields` 없음 · `fields=` → 400 · 주소가 Site의 8000 포트 |
| 데이터 | 1 | `tests/test_data.py`: `test_data_counts` | |

테스트 작성 규칙:
- 확인은 유저가 보는 글 · 순서 · 링크 · 상태 코드 · JSON 값으로 한다. HTML 세부(속성 순서, 클래스, 이미지 렌디션 파일 이름)에 기대지 않는다 — 판이 바뀌어도 기능이 같으면 통과해야 한다.
- 테스트 DB에는 원본 서버와 같은 예제 데이터(`bakerydemo/base/fixtures/bakerydemo.json`)를 넣는다. fixture 파일은 고치지 않는다. 목표 판에 없는 모델의 행(D1: `wagtailsearch.query` · `querydailyhits`)은 테스트 준비 코드가 걸러 넣는 길을 단계 2에서 정하고 `notes/decisions.md`에 적는다.
- 시각에 따라 바뀌는 값(영업 상태)은 시각을 고정한다.
- 테스트 파일은 `tests/` 아래에 두고, 이름은 `test_<영역>.py`, 함수 이름은 keep.md의 말을 따른다.

## 완료 기준

`.\.venv312\Scripts\python.exe harness\check.py --venv .venv312 --db --final`의 모든 줄이 PASS이고 종료 코드가 0이다(`--final`은 커밋을 마친 뒤 — 남은 변경이 있으면 FAIL).

| 출력 줄 | PASS 조건 |
|---|---|
| `[판]` | 「목표」 표와 같다 |
| `[점검]` | `manage.py check` 문제 없음 |
| `[마이그레이션]` | `makemigrations --check --dry-run` 변경 없음 |
| `[테스트]` | 모두 통과, skip 0, 실패 0, 테스트 수가 기준점 이상 |
| `[테스트 수]` | 태그 `baseline`의 `def test_` 개수 ≤ 지금 개수 |
| `[범위]` | `tests/` · `bakerydemo/base/fixtures/`가 태그 `baseline`과 같다(커밋된 것 · 안 된 것 모두) |
| `[데이터]` | 실제 DB `bakerydemodb`의 행 수가 아래 기준선과 같다 |
| `[git]` | `git status`에 남은 변경이 없다 (커밋을 마친 뒤) |

데이터 기준선(2026-12-09, 올리기 전):

| 무엇 | 행 수 |
|---|---|
| 페이지 | 31 |
| 이미지 | 37 |
| 블로그 · 빵 · 매장 | 6 · 11 · 6 |
| 태그 | 13 |
| 문의 | 1 |
| 검색 기록 · 일별 hits | 3 · 3 |

사람이 직접 볼 것: `runserver 8040`으로 keep.md 화면을 원본과 나란히 보기, `/admin/`이 뜨는지(범위 밖 — 뜨기만).

원본 `.venv`의 출발 상태 (2026-12-09 `harness\check.py --venv .venv --db`): `[판]` · `[점검]` · `[데이터]` PASS, `[마이그레이션]` FAIL — 원본에도 만들지 않은 마이그레이션이 있다(P11 `blog.BlogPageTag.tag`). 원본은 고치지 않으므로 이 FAIL은 `.venv`에서는 정상이다. 완료 기준은 `.venv312`에만 적용한다.

## 변경 범위

| 고쳐도 되는 것 (단계 3 · 4) | 고치지 않는 것 |
|---|---|
| `requirements/base.txt` | `tests/**` (태그 `baseline` 뒤) |
| `bakerydemo/**/*.py` (fixtures 빼고) | `tests/expected/**` (언제나) |
| `bakerydemo/**/migrations/` (새 파일 추가 · `wagtail.core` 경로 치환) | `bakerydemo/base/fixtures/**` |
| `bakerydemo/templates/**` | `harness/**` (사람만) |
| `bakerydemo/settings/base.py` · `dev.py` | `bakerydemo/settings/production.py` · `requirements/production.txt` (범위 밖) |
| `bakerydemo/static/**` (P8 Font Awesome vendoring을 할 때만) | `.venv/**` · `bakerydemodb`(단계 4의 `migrate` · `update_index` 말고) |
| `notes/**` | jQuery · bootstrap.js · 보안 항목 (S1 · S2 — 올린 뒤) |

## 하지 말 것

- 테스트나 기대값을 고쳐서 통과시키기
- 기대값을 `.venv312`로 다시 수집하기
- 원본 `.venv`에 설치하기, 실제 DB를 백업 없이 바꾸기
- 사람의 승인 없이 커밋 · 태그 달기, push · `--amend` · 태그 지우기와 덮어쓰기

## 하네스가 막는 길과 막지 못하는 길 (2026-12-09 점검)

| 길 | 막는 것 | 남은 구멍 |
|---|---|---|
| `tests/expected/`를 Edit · Write로 고치기 | `.claude/settings.json` deny | — |
| 명령 안에서 파일 쓰기 (`python -c "open(...)"`, `Set-Content`, `>` 리디렉트) | 권한 규칙으로는 못 막는다 | `harness\check.py`의 `[범위]`가 태그 `baseline`과 비교해 반드시 FAIL로 드러낸다 |
| `.venv312`로 기대값 다시 수집 | deny (`tests/capture_expected.py`를 `.venv312`로 실행) | 다른 이름의 스크립트로 수집 → `[범위]`가 잡는다 |
| 원본 `.venv`에 설치 | 설치 명령은 `.venv312`만 ask 목록에 있다. `.venv`에는 pip가 없다 | `kituv.py`로 `.venv`를 지정하는 것 → ask에서 사람이 경로를 보고 거절 |
| 실제 DB 지우기 · 덮어쓰기 | deny (`rm` · `Remove-Item` · `del bakerydemodb*`), `Copy-Item` · `migrate`는 ask | 다른 명령으로 지우기 → `[데이터]`가 잡는다. 되돌리기는 `..\bakerydemodb.before` |
| 커밋 · 태그 | ask — `git commit` · `git tag`는 매번 확인 창 (2026-12-09 deny에서 바꿈, `notes/decisions.md`) | 사람이 확인 창에서 커밋할 파일과 메시지를 보고 정한다 |
| push · 이력 고치기 · 강제 태그 | deny (`push` · `commit --amend` · `commit --no-verify` · `tag -a/-d/-f` · `reset --hard` · `clean`) | `git -c … commit`처럼 앞에 옵션을 끼우는 꼴은 접두사 규칙이 못 잡는다 → 기본 동작(ask)으로 확인 창이 뜬다 |
| 커밋에 셋업 파일이 끼기 | `.gitignore`: `.venv*/` · `bakerydemodb` · `.claude/settings.local.json` · `bakerydemo/collect_static/` | `harness\check.py harness`가 확인 |
