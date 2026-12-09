# 차이 분석 — 지금(2022) → Wagtail 8.1 · Django 6.1 · Python 3.12

결론: 바로 막는 것은 패키지 판 상한 · `wagtail.core` 경로 · modeladmin · 검색 `Query` 네 갈래다. 가장 큰 함정은 **fixture에 들어 있는, 목표 판에는 없는 모델(`wagtailsearch.query`) 6행**이다. 테스트 DB를 만들 때 그대로는 안 들어갈 가능성이 높다.

- 아무것도 고치거나 설치하지 않고 찾기만 했다(2026-12-09).
- 근거 출처: 코드 `파일:줄` · `..\setup\lock-2022.txt`(지금 설치된 판) · PyPI JSON(2026-12-09 조회, 패키지가 요구하는 범위) · Wagtail 공식 지원 표와 8.0/8.1 릴리스 노트 · `bakerydemodb` 읽기 전용 조회 · 원본 서버(8040)에 보낸 GET 요청
- 「확인」 = 위 출처로 직접 봤다. 「추측」 = 직접 확인하지 못했다 — 올리기 전에 해당 릴리스 노트나 설치로 확인한다.
- 「막음」 = 그대로 두면 목표 판에서 설치 · import · 실행이 안 된다. 「위험」 = 돌아가지만 keep.md 기능의 결과가 달라질 수 있다.

## 1. 패키지

`wagtail 8.1.1`(PyPI 최신, 2026-12-07)의 요구: Python `>=3.11`, `Django>=5.2`(분류자 5.2 · 6.0 · 6.1).

| 패키지 | 지금 | 목표가 요구하는 범위 | 구분 | 근거 | 확인 |
|---|---|---|---|---|---|
| Python | 3.10.22 | Wagtail 8.1 `>=3.11`, Django 6.1 `>=3.12` | 막음 | PyPI `requires_python`, 8.1 노트 "Drop support for Python 3.10" | 확인 |
| Django | 4.0.10 | 6.1.x (Wagtail 8.1은 5.2 ~ 6.1) | 막음 | `requirements/base.txt:1` `Django>=4.0,<4.1` | 확인 |
| wagtail | 2.16.3 | 8.1.x | 막음 | `requirements/base.txt:3` `wagtail>=2.16,<2.17` | 확인 |
| Pillow | 9.5.0 | Wagtail 8.1은 `>=9.1.0`만 요구한다. 9.5에는 cp312 wheel이 없어 Python 3.12에서 설치가 안 된다. 최신 13.0.0(`>=3.11`) | 막음 | lock-2022, PyPI, 챌린지 교안 「묶인 의존성」 | 확인 |
| django-modelcluster | 5.3 | `>=6.5,<7` | 막음 | wagtail 8.1.1 requires_dist | 확인 |
| django-taggit | 2.1.0 | `>=5.0,<7` (최신 7.0.0은 Wagtail 8.1이 못 쓴다) | 막음 | 같음 | 확인 |
| django-treebeard | 4.7.1 | `>=4.8,<6` | 막음 | 같음 | 확인 |
| djangorestframework | 3.15.1 | `>=3.18.0,<4` | 막음 | 같음 | 확인 |
| draftjs_exporter | 2.1.7 | `>=7.3.0,<8` | 막음 | 같음 | 확인 |
| beautifulsoup4 | 4.9.3 | `>=4.13.3,<5` | 막음 | 같음 | 확인 |
| Willow | 1.4.1 | `Willow[heif]>=1.11.0,<2` | 막음 · 위험 | 같음. 이미지 변환 결과(렌디션 파일)가 달라질 수 있다 → 이미지 주소는 테스트에서 비교하지 않는다 | 확인 · 결과 차이는 추측 |
| django-filter | 21.1 | `>=23.3` | 막음 | 같음 | 확인 |
| 새로 들어오는 것 | — | `django-ninja` · `pydantic` · `django-tasks` · `modelsearch>=1.3.2,<1.4` · `swapper` · `laces` · `django-permissionedforms` | 위험 | 같음. `modelsearch`는 검색 엔진이 분리된 패키지로 보인다 → R3(검색) | 확인 · 역할은 추측 |
| django-debug-toolbar | 3.8.1 | 9.0.0 (`django>=5.2`, 분류자 5.2 · 6.0 · 6.1) | 막음 | `base.txt:5` `<4`, `urls.py:5` 늘 import | 확인 |
| wagtailfontawesome | 1.1.4 | 최신 1.2.1이 **2020-01-20** 배포이고 Django · Wagtail 분류자가 없다. `wagtail_hooks.py:2`가 `pkg_resources`를 import한다 — setuptools가 없으면 import 오류 | 막음 | `base.txt:4` `<1.2`, PyPI, `.venv` 실행 경고 "pkg_resources is deprecated … pin to Setuptools<81" | 확인 (pkg_resources 의존). 8.1 API와 맞는지는 추측 |
| setuptools | 81.0.0 (원본에만 고정) | Python 3.12 venv에는 기본으로 깔리지 않는다 | 위험 | `lock-2022.txt` 머리말 "이 버전이 있어야 2022 원본 서버가 뜬다" — 까닭이 위 줄이다 | 확인 |
| wagtail-modeladmin | 없음 | 2.5.0 (`Wagtail>=7.0`, 분류자 Wagtail 7 · 8) | 대안 | PyPI. P7을 가장 작게 푸는 길 | 확인 |
| django-dotenv | 1.4.1 | 최신 1.4.2(2017). 범위 표시 없음 | 위험(낮음) | `base.txt:2` | 추측 — 설치해서 확인 |
| production.txt 묶음 | elasticsearch 5.5.3 · boto3 1.9 · whitenoise 5.0 등 | — | 범위 밖 | `requirements/production.txt`, problems.md 「올리지 않은 줄」 | 확인 |

## 2. 코드

| 항목 | 지금 | 목표에서 | 구분 | 근거 (파일:줄) | 확인 |
|---|---|---|---|---|---|
| `wagtail.core` 경로 | 코드 11곳 + 마이그레이션 8개 | `wagtail` (3.0에서 이름이 바뀜) | 막음 | `base/models.py:16-17` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9,11` · `base/blocks.py:3` · `navigation_tags.py:3` · `load_initial_data.py:8` · `search/views.py:5` · `urls.py:9` · `settings/base.py:60` | 경로는 확인 · 없어진 판(5.0)은 추측 |
| 편집 패널 | `edit_handlers` · `*ChooserPanel` · `StreamFieldPanel` 34곳 | `wagtail.admin.panels.FieldPanel` | 막음 | `base/models.py:8,19` · `blog/models.py:13,16,18` · `breads/models.py:7,14` · `locations/models.py:10,13` | 개수는 확인 · 없어진 판은 추측 |
| StreamField 정의 | 7곳, `use_json_field` 없음 | JSON 열 | 위험 | `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142` | 확인 |
| 검색 기록 | `wagtail.search.models.Query` | `wagtail.contrib.search_promotions.models.Query` | 막음 | `search/views.py:6,37-40` | 이동은 추측(5.0) |
| 검색 백엔드 | `wagtail.search.backends.database` + SQLite FTS5 | `modelsearch`로 옮겨졌을 수 있다 | 위험 | `settings/base.py:179-184`, DB에 `wagtailsearch_indexentry_fts*` 표 | 추측 — 7.x · 8.x 노트로 확인 |
| 검색 설정 키 | `'INDEX': 'bakerydemo'` | `'INDEX_PREFIX'` | 막음 | `settings/base.py:183`, 8.0 노트 | 확인 |
| modeladmin | `ModelAdmin` · `ModelAdminGroup` · `modeladmin_register` | 코어에서 빠짐 → `wagtail_modeladmin` 패키지 또는 `SnippetViewSet` | 막음 | `base/wagtail_hooks.py:1-80`, `settings/base.py:57` | 빠진 판(6.0)은 추측 |
| 관리 메뉴 아이콘 | `menu_icon='fa-suitcase'` 등 | Font Awesome 글꼴 아이콘이 안 나올 수 있다 | 범위 밖(관리 화면) | `base/wagtail_hooks.py:43,51,64` | 추측 |
| 설정 `USE_L10N` | 있음 | Django 5.0에서 제거 | 막음(추측) | `settings/base.py:152` | 제거는 확인 · 남겨 두면 오류인지 경고인지는 추측 |
| 설정 `DEFAULT_AUTO_FIELD` | `AutoField`로 명시 | Django 6.0 기본값이 바뀌어도 영향 없음 | 없음 | `settings/base.py:91` | 확인 |
| debug toolbar | `import debug_toolbar` · `__debug__/`를 늘 연다 | 9.x의 설정 방식 | 막음 | `urls.py:5,24`, `settings/dev.py` | 추측 — 9.x 문서로 확인 |
| 영업 상태 | `datetime.now()` (시간대 없음) + `USE_TZ=True` | 그대로 돈다 | 위험(테스트) | `locations/models.py:185-186`, `settings/base.py:154` | 확인 |
| 블로그 태그 화면 | `RoutablePageMixin` · `@route` · 순서 없는 `get_posts` | 같은 API로 돌 것 | 위험(낮음) | `blog/models.py:181-182,207-211` | 추측 |
| 문의 폼 | `AbstractEmailForm` · `AbstractFormField` | 같은 API. 폼 HTML(필드 속성)은 Django 5.x에서 바뀔 수 있다 → 테스트는 라벨 · 순서 · 감사 문구로 본다 | 위험 | `base/models.py:330-355` | 추측 |
| API | `PagesAPIViewSet` 등 3개, `api_fields` 0곳 | 8.1에서 v2 API는 그대로. 8.2부터 경고, 9.0에서 제거 | 위험 | `api.py:13-15`, 8.1 노트 | 확인 |
| 초기 데이터 명령 | `wagtail.core.models` import | 경로 변경 | 막음 | `load_initial_data.py:8` | 확인 |
| 만들지 않은 마이그레이션 (P11) | 원본에서도 `blog.BlogPageTag.tag` 변경이 마이그레이션으로 안 만들어져 있다 | 단계 3에서 새 마이그레이션과 함께 만든다 | 막음(완료 기준) | `.venv` `makemigrations --check --dry-run` → `0004_alter_blogpagetag_tag.py` | 확인 |

## 3. 템플릿

| 항목 | 지금 | 목표에서 | 구분 | 근거 | 확인 |
|---|---|---|---|---|---|
| Font Awesome CSS | `{% load wagtailfontawesome %}` `{% fontawesome_css %}` | 패키지가 없으면 템플릿 오류로 **모든 화면**이 깨진다 | 막음(추측) | `templates/includes/head.html:30-31` | 추측 |
| 푸터 아이콘 | `fa fa-github` 등 | 위 CSS가 없으면 아이콘이 안 보인다 | 위험 | `templates/includes/footer.html:9-27` | 확인 |
| Wagtail 템플릿 태그 | `wagtailcore_tags` · `wagtailimages_tags` · `wagtailuserbar` · `pageurl` · `image` · `richtext` | 이름은 그대로 | 위험(낮음) | `{% load %}` 집계 34곳 | 추측 |
| 이미지 렌디션 | `fill-850x450-c50` 등 | 필터 문법은 그대로. 생성 파일 이름 · 크기 계산이 달라질 수 있다 | 위험 | 블로그 · 빵 · 매장 · 홈 템플릿 | 추측 |
| 검색 결과 | 빵 앞 "Bread"(콜론 없음) | 템플릿을 그대로 두면 유지 | 지킴 | `templates/search/search_results.html` | 확인 |
| 검색창 폼 | `action="/search"` (끝 `/` 없음) | `APPEND_SLASH`로 넘어가는지 | 위험(낮음) | `templates/includes/header.html` | 추측 |

## 4. 프런트

| 항목 | 지금 | 목표에서 | 구분 | 근거 | 확인 |
|---|---|---|---|---|---|
| jQuery · bootstrap.js | 1.12.4 · 3.3.7 (정적 파일) | 판 올리기와 무관하게 그대로 돈다 | 범위 밖(S1) | `templates/base.html:42-43` | 확인 |
| html5shiv · respond | IE8용 | 같음 | 범위 밖(S1) | `templates/includes/head.html:46-47` | 확인 |
| ☰ 메뉴 접기 | `data-toggle="collapse"` | S1 전까지 그대로 | 지킴 | `templates/includes/header.html` | 확인 |
| Google Maps | 하드코딩된 키로 외부 스크립트 | 판과 무관 | 범위 밖(S2) | `locations/location_page.html:109`, `settings/base.py:176` | 확인 |

## 5. 데이터

| 항목 | 지금 | 목표에서 | 구분 | 근거 | 확인 |
|---|---|---|---|---|---|
| **fixture의 사라진 모델** | `bakerydemo.json`에 `wagtailsearch.query` 3행 · `wagtailsearch.querydailyhits` 3행 | 목표 판의 `wagtailsearch`에 이 모델이 없으면 `loaddata`가 "Invalid model identifier"로 멈춘다 → 테스트 DB를 만들 수 없다 | **막음(테스트)** | fixture 모델 집계, `load_initial_data.py:41` `loaddata` | 행은 확인 · 실패는 추측. fixture는 고치지 않는 파일이다(plan.md) → 테스트 준비 코드에서 이 모델을 걸러 넣는 길을 기능 고정 때 정한다 |
| fixture의 필드 | 2.16 스키마 | 없어진 필드가 있으면 `loaddata`가 실패한다 | 위험(테스트) | 같음 | 추측 |
| StreamField 저장 | `base_homepage.body`의 typeof가 `text` | JSON 열로 바꾸는 마이그레이션 | 위험 | DB 조회 | 확인 |
| 검색 기록 | `wagtailsearch_query` 3 · `querydailyhits` 3 (chocolate · london · circus) | search_promotions 표로 옮겨지는지 | 위험 | DB 조회 | 이전 방식은 추측 |
| 검색 색인 | `wagtailsearch_indexentry` + FTS5 표 | 올린 뒤 `update_index`로 다시 만든다 | 위험 | DB 표 목록 | 확인 |
| Site 레코드 | `127.0.0.1:8000`, 기본 사이트 | API 주소가 이것을 따른다 — 그대로 둔다 | 지킴 | `wagtailcore_site`, 원본 GET | 확인 |
| 언어 | locale `en` 하나, 설정은 en · de · ar | 8.1 사이트맵이 모든 언어를 넣지만 페이지가 en뿐이라 결과가 같을 것 | 위험(낮음) | `settings/base.py:189-195`, DB | 결과는 추측 |
| 이미지 형식 | jpg 33 · JPG 3 · jpeg 2 · png 1 | 8.0의 AVIF/WebP 변환 변경과 무관 | 없음 | fixture media 확장자 | 확인 |
| 행 수 기준선 | 페이지 31 · 이미지 37 · 블로그/빵/매장 6/11/6 · 태그 13 · 문의 1 · 검색 기록 3/3 | 같아야 한다 | 지킴 | problems.md 「데이터 기준선」 | 확인 |

## keep.md 기능마다의 위험

| keep.md 기능 | 위험 | 왜 (위 표의 줄) |
|---|---|---|
| 메뉴 · 공통 | 중 | 템플릿 `fontawesome_css`가 깨지면 모든 화면이 깨진다. 푸터 아이콘 |
| 홈 | 낮음 | StreamField 본문 JSON 변환, 이미지 렌디션 |
| 블로그 목록 · 태그 | 낮음 | RoutablePage, `order_by` 없는 태그 화면(트리 순서 유지) |
| 블로그 글 | 중 | StreamField 본문 JSON 변환 |
| 빵 | 낮음 | 외래키 표시만. 목록 정렬은 `-first_published_at` |
| 매장 | 낮음 | 영업 상태는 시각 고정으로 테스트. 영업시간 표기("9 a.m.")는 Django 날짜 형식에 달림 |
| 검색 | **높음** | `Query` 이동, 검색 엔진이 `modelsearch`로 바뀌었을 가능성, FTS 색인 재생성 → 맞는 페이지 집합이 달라질 수 있다. 결과 순서는 `Page` 기본 순서라 엔진과 무관 |
| 문의 | 중 | 폼 HTML 변화(Django 5.x), `FormSubmission` 저장 |
| 갤러리 | 낮음 | 이미지 집합으로 비교 |
| API | 중 | `meta` 키가 늘거나 줄 수 있다(지금 11개). `api_fields`가 없어 본문 직렬화 변경은 영향 없음 |
| 데이터 | **높음** | fixture의 사라진 모델(테스트), StreamField 변환, 검색 기록 이전 |

## 올리기 전에 확인할 추측 (순서대로)

1. 3.0 · 5.0 · 6.0 릴리스 노트: `wagtail.core` · 패널 · `Query` · modeladmin이 없어진 판
2. 7.x · 8.x 노트: `wagtail.search.backends.database`와 `modelsearch`의 관계
3. 테스트 DB에서 fixture를 넣을 때 `wagtailsearch.query`를 어떻게 다룰지 (기능 고정 단계, fixture는 고치지 않는다)
4. `wagtailfontawesome`: `pkg_resources` 의존은 확인했다. setuptools를 `.venv312`에 깔아 살릴지, Font Awesome CSS를 직접 넣고 뺄지(추천 — `notes/decisions.md`)
5. debug toolbar 9.x 설정 방식
