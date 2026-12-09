# 문제 정의 — bakerydemo를 Wagtail 8.1 · Django 6.1 · Python 3.12로

결론: 올리기를 막는 문제 11개와 기능을 깨뜨릴 수 있는 위험 5개를 찾았다. 모두 `.venv312`에서 한 번에 풀어야 하는 한 묶음이고, 풀기 전에 테스트 0개(P0)부터 해결해야 한다.

- 범위: 유저가 쓰는 화면과 외부 연동 API `/api/v2/pages/`. 관리 화면(`/admin/`)은 기능 범위 밖이다. 다만 관리 화면 코드가 import에서 실패하면 사이트 전체가 뜨지 않으므로 "뜨기만" 하게 고친다.
- 목표: Wagtail 8.1 · Django 6.1 · Python 3.12 (Django 6.1은 2026-12-09에 정했다)
- 근거 출처: 코드(`파일:줄`), `..\setup\lock-2022.txt`, 읽기 전용으로 센 `bakerydemodb`, Wagtail 공식 지원 표(docs.wagtail.org 「Upgrading Wagtail」) · 8.0/8.1 릴리스 노트
- 확인하지 못한 것은 「추측」이라고 적었다. `notes/gap.md`(차이 분석)를 만들면 그 줄 번호를 근거에 더한다.

## 지금 판과 목표 판

| 구성 | 지금 (`.venv`) | 목표 (`.venv312`) | 근거 |
|---|---|---|---|
| Python | 3.10.22 | 3.12.16 (키트 `..\.tools\python\cpython-3.12.16-*`) | Wagtail 8.1이 Python 3.10 지원을 끊었다(8.1 릴리스 노트). Django 6.x는 3.12부터 |
| Django | 4.0.10 | 6.1.x | `requirements/base.txt:1` `Django>=4.0,<4.1` |
| Wagtail | 2.16.3 | 8.1.x | `requirements/base.txt:3` `wagtail>=2.16,<2.17` |
| Pillow | 9.5.0 | Wagtail 8.1이 요구하는 판 | `lock-2022.txt` `pillow==9.5.0`. Python 3.12용 wheel이 없다 |

나눠 올려야 할 때 거칠 LTS 판: 2.16 → 4.1 → 5.2 → 6.3 → 7.0 → 7.4 → 8.1 (공식 지원 표)

## 먼저 풀 문제 — P0

| | 내용 |
|---|---|
| 문제 | 테스트가 0개다. 올리다 기능이 깨져도 알려 줄 것이 없다 |
| 근거 | `git ls-files`에 `tests` · `test_*.py`가 없다 |
| 완료 상태 | `notes/keep.md`의 기능 한 줄마다 테스트가 하나 있고, 원본(`.venv`, 태그 `legacy-start`)에서 모두 통과한다. 줄마다 일부러 넣은 버그를 FAIL로 잡는다 |
| 확인 방법 | `.\.venv\Scripts\python.exe manage.py test` → 모두 OK. 뮤테이션 표에서 PASS(못 잡음)가 0줄 |
| 함정 | 매장 영업 상태는 지금 시각에 따라 바뀐다. `locations/models.py:185-186`이 `datetime.now()`(시간대 없음)를 쓰고, `settings/base.py:154`가 `USE_TZ=True`라서 PC의 현지 시각(KST)이 기준이 된다. 테스트는 시각을 고정해야 한다 |

## 올리기를 막는 문제 — P1~P10 (모두 얽혀 있어 함께 푼다)

| # | 문제 | 근거 (파일:줄) | 완료 상태 | 확인 방법 |
|---|---|---|---|---|
| P1 | Python 3.10에서는 목표 판을 깔 수 없다 | `lock-2022.txt` 머리말. Wagtail 8.1 릴리스 노트 "Drop support for Python 3.10" | `.venv312`가 Python 3.12.16이다 | `.\.venv312\Scripts\python.exe --version` |
| P2 | 묶인 의존성: 판 상한이 목표 판을 막는다 | `requirements/base.txt:1-5` (`Django<4.1` · `wagtail<2.17` · `wagtailfontawesome<1.2` · `django-debug-toolbar<4`). Pillow 9.5에는 cp312 wheel이 없다 | `base.txt`의 상한이 목표 판을 허용하고 설치가 충돌 없이 끝난다 | `pip check` → 충돌 없음. `pip show wagtail django` → 8.1 · 6.1 |
| P3 | `wagtail.core` 옛 import 경로 | `base/models.py:16-17` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9,11` · `base/blocks.py:3` · `base/templatetags/navigation_tags.py:3` · `base/management/commands/load_initial_data.py:8` · `search/views.py:5` · `urls.py:9` · `settings/base.py:60` · 마이그레이션 8개 파일. Wagtail 3.0에서 `wagtail`로 이름이 바뀌었다(옛 경로가 없어진 판은 추측 — 5.0. 3.0 노트로 확인) | `git grep "wagtail.core"` 결과가 0줄 | 같은 명령, `manage.py check` |
| P4 | 옛 편집 패널 | `wagtail.admin.edit_handlers` · `ImageChooserPanel` · `StreamFieldPanel` · `SnippetChooserPanel` 34곳 (`base/models.py:8,19` · `blog/models.py:13,16,18` · `breads/models.py:7,14` · `locations/models.py:10,13`) | `wagtail.admin.panels`의 `FieldPanel`로 바뀌고, 옛 이름이 0줄 | `git grep -E "edit_handlers|ChooserPanel|StreamFieldPanel"` → 0줄 |
| P5 | StreamField 저장 형식 (text → JSON) | 모델 7곳 (`base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142`). 실제 DB `base_homepage.body`의 `typeof`가 `text`다 | 마이그레이션으로 JSON 열로 바뀌고 모든 페이지 본문이 원본과 같게 보인다 | `makemigrations --check --dry-run` → 변경 없음. 본문 테스트 통과 |
| P6 | 검색 기록 `Query`의 위치가 바뀐다 | `search/views.py:6` `from wagtail.search.models import Query`, `:37-40` `Query.get(...).add_hit()`. 실제 DB에 `wagtailsearch_query` 3행 · `wagtailsearch_querydailyhits` 3행이 있다. `wagtail.contrib.search_promotions`로 옮겨졌다(5.0 — 추측, 5.0 노트로 확인) | 검색 화면이 원본과 같은 결과를 내고, 기록 3행 · 3행이 새 테이블에 남는다 | 검색 테스트, 올리기 전후 행 수 비교 |
| P7 | `modeladmin`이 Wagtail 코어에서 빠졌다 | `base/wagtail_hooks.py:1-80` (`ModelAdmin` · `ModelAdminGroup` · `modeladmin_register`), `settings/base.py:57`. 6.0에서 제거(추측 — 6.0 노트로 확인). 대안 `wagtail-modeladmin` 2.5.0이 Wagtail 7 · 8 지원(PyPI 확인) | import 오류 없이 사이트가 뜨고, 관리 메뉴의 Bread Categories · Bakery Misc가 그대로 열린다 | `manage.py check`, `/admin/` 열어 보기 |
| P8 | `wagtailfontawesome`이 `pkg_resources`(setuptools)에 기댄다 | `requirements/base.txt:4`, `templates/includes/head.html:30-31` `{% fontawesome_css %}`, `templates/includes/footer.html:9-27` 푸터 아이콘(`fa fa-github` 등), `base/wagtail_hooks.py:43,51,64` `menu_icon='fa-*'`. 패키지의 `wagtail_hooks.py:2`가 `from pkg_resources import parse_version`을 한다(`harness\check.py --venv .venv` 경고로 확인). `lock-2022.txt`가 setuptools를 81로 묶은 까닭이다. 마지막 배포는 2020-01(PyPI) | 푸터 아이콘이 원본과 같게 보인다 | 화면 비교, 푸터 테스트 |
| P9 | `django-debug-toolbar`가 늘 import된다 | `urls.py:5` `import debug_toolbar`, `:24` `__debug__/`. `base.txt:5` `<4` | Django 6.1을 지원하는 판이 깔려 있고 서버가 뜬다 | `manage.py check`, `runserver` |
| P10 | 없어진 설정 | `settings/base.py:152` `USE_L10N`(Django 5.0에서 제거), `settings/base.py:183` `'INDEX'`(Wagtail 8.0에서 `INDEX_PREFIX`로 바뀜), `settings/base.py:60` `'wagtail.core'` 앱 이름 | `-Wa`로 돌린 테스트에 이 설정의 경고가 없다 | `.\.venv312\Scripts\python.exe -Wa manage.py test` |
| P11 | 원본에도 만들지 않은 마이그레이션이 있다 | `.venv`에서 `makemigrations --check --dry-run` → `blog/migrations/0004_alter_blogpagetag_tag.py` · "Alter field tag on blogpagetag" (2026-12-09 `harness\check.py --venv .venv`). django-taggit 2.1이 바꾼 필드 정의를 2022년 원본이 마이그레이션으로 만들지 않았다 | `.venv312`에서 `[마이그레이션]`이 PASS (단계 3에서 새 마이그레이션으로 함께 만든다) | `harness\check.py --venv .venv312` |

## 올리면 깨질 수 있는 기능 — R1~R5 (테스트로 지킨다)

| # | 위험 | 근거 | 지키는 테스트 |
|---|---|---|---|
| R1 | API 응답이 달라진다 | `api.py:13-15`. 모델에 `api_fields`가 0곳이라 본문은 API에 나오지 않는다(원본 GET 확인). 그래서 8.0의 rich text 직렬화 변경은 영향이 없다. 남는 위험은 `meta` 키(지금 상세 11개)가 늘거나 주는 것이다 | `/api/v2/pages/`(30개)의 항목 이름과 값이 `tests/expected/`와 같다 |
| R2 | 페이지 본문이 다르게 보인다 | P5의 JSON 변환 | 페이지마다 보이는 글과 순서가 같다 |
| R3 | 검색 결과가 달라진다 | `search/views.py:13-40` (DB 백엔드는 모델별로 검색한 뒤 합친다), `settings/base.py:179-184` | `q=bread` 등 정한 검색어의 결과 제목과 순서가 같다 |
| R4 | 블로그 태그 필터 · 순서 | `blog/models.py:172-173` `order_by('-date_published')`, `:181-182` `@route(r'^tags/...')` (RoutablePage) | 목록 순서와 태그별 결과가 같다 |
| R5 | 문의 폼 | `base/models.py:330-355` `FormPage(AbstractEmailForm)` | POST → 감사 화면, `FormSubmission`이 1건 늘어난다 |

## 테스트를 막을 수 있는 데이터 문제 — D1

| | 내용 |
|---|---|
| 문제 | fixture `bakerydemo/base/fixtures/bakerydemo.json`에 `wagtailsearch.query` 3행 · `wagtailsearch.querydailyhits` 3행이 있다. 목표 판에 이 모델이 없으면 테스트 DB에 fixture를 넣는 단계(`loaddata`)가 멈춘다 |
| 근거 | fixture 모델 집계, `base/management/commands/load_initial_data.py:41`, `notes/gap.md` 「5. 데이터」 |
| 완료 상태 | `.venv312`에서 테스트 DB에 fixture가 들어가고, 페이지 31 · 이미지 37이 된다. fixture 파일은 그대로다 |
| 확인 방법 | `.venv312`로 테스트를 돌렸을 때 테스트 준비 단계에서 오류가 없다. `git diff baseline -- bakerydemo/base/fixtures/` → 없음 |

## 데이터 기준선 (올리기 전 · 2026-12-09, `bakerydemodb` 읽기 전용)

| 테이블 | 행 수 |
|---|---|
| `wagtailcore_page` (모두 live) | 31 |
| `wagtailimages_image` | 37 |
| `blog_blogpage` · `breads_breadpage` · `locations_locationpage` | 6 · 11 · 6 |
| `taggit_tag` | 13 |
| `wagtailforms_formsubmission` | 1 |
| `wagtailsearch_query` · `wagtailsearch_querydailyhits` | 3 · 3 |

fixture `bakerydemo/base/fixtures/bakerydemo.json`의 수와 같다.

## 올리지 않은 줄 (이번 범위 밖, 이유)

| 줄 | 이유 | 언제 |
|---|---|---|
| S1 jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond (`templates/base.html:42-43`, `includes/head.html:46-47`) | 판 올리기를 막지 않는다. 함께 바꾸면 실패 원인을 가리기 어렵다 | 올린 뒤 별도 단계 (2026-12-09 결정) |
| S2 `SECRET_KEY` · Google Maps API 키 하드코딩 (`settings/base.py:23,176`), `__debug__/` 경로가 운영에서도 열림 (`urls.py:24`) | 기능 범위 밖. 공개 레포 secret scanning 경고 #1 | 올린 뒤 별도 단계 (2026-12-09 결정) |
| `requirements/production.txt` (elasticsearch 5.5.3, boto3 1.9, whitenoise 5.0 등)과 `settings/production.py`의 `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`(Django 5.1에서 `STORAGES`로) · `elasticsearch5` 백엔드 | 실습은 `dev` 설정과 `base.txt`로만 돈다. 운영 배포는 범위 밖 | 운영 배포를 할 때 |
| 8.1 사이트맵이 모든 언어의 페이지를 넣는다 (`WAGTAIL_I18N_ENABLED=True`, `base.py:189`) | 유지할 기능 목록에 사이트맵이 없다 | keep.md에 넣기로 하면 R로 올린다 |
| v2 API가 8.2부터 경고, 9.0에서 제거 | 8.1에는 영향이 없다 | 다음 올리기 |
| 관리 화면 기능 | 챌린지 범위 밖 (P7은 "뜨기만") | — |
