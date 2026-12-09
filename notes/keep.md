# 지킬 기능 체크리스트 — 초안 (화면 확인 중)

이 목록이 4부 기능 중심 테스트의 기준이다. **한 줄 = 테스트 하나**이고, 줄 끝의 값이 기대값의 씨앗이다.

- 꼴: `- [ ] 유저가 하는 일 → 보이는 결과 — 값` · 출처 [요청] = notes/request.md의 여덟 줄, [추가] = 코드에서 찾아 더한 줄
- 값은 2026-12-09에 `bakerydemodb`를 **읽기 전용으로 조회**하고 템플릿을 읽어 꺼낸 **예상값**이다. 「(원본 GET 확인)」이 붙은 값은 원본 서버(`.venv`, 8040)에 GET 요청만 보내 받은 실제 출력이다. 화면에서 같게 보이면 `[x]`로 바꾸고, 다르면 화면 값으로 고친다. 실제로 그렇게 되지 않는 줄은 지운다.
- 범위: 유저 화면과 `/api/v2/`. 관리 화면(`/admin/`)은 넣지 않는다.
- **원본 특이 동작은 그대로 지킨다** (2026-12-09 결정, `notes/decisions.md`). 본문에 「원본 특이 동작」으로 표시한 줄이다.

## 화면 확인 전에 — 실제 DB가 바뀐다

문의를 보내면 `wagtailforms_formsubmission`이 1 → 2가 되고, 검색할 때마다 `wagtailsearch_query`와 hits가 늘어난다. 그러면 problems.md 「데이터 기준선」과 어긋난다. 확인하기 전에 백업하고, 끝나면 되돌린다.

```powershell
# 명령 창, modernize\bakerydemo — 서버를 켜기 전에
Copy-Item bakerydemodb ..\bakerydemodb.before
.\.venv\Scripts\python.exe manage.py runserver 8040
# 확인이 끝나면 Ctrl+C로 서버를 끄고 되돌린다
Copy-Item ..\bakerydemodb.before bakerydemodb -Force
```

## 메뉴 · 공통

- [ ] [요청] 위 메뉴 → 항목 6개가 이 순서로 보이고 각 화면으로 간다 — Breads `/breads/` · Locations `/locations/` · Blog `/blog/` · Gallery `/gallery/` · Contact Us `/contact-us/` · About `/about/`. 순서는 페이지 트리 순서다(화면에서 확인)
- [ ] [요청] 창을 좁힌다 → 메뉴가 접히고, ☰ 단추를 누르면 펼쳐지고, 다시 누르면 접힌다 — `#main-navigation` · `data-toggle="collapse"`(jQuery + bootstrap.js)
- [ ] [추가] 로고 「The Wagtail Bakery」를 누른다 → 홈으로 간다 — `/`
- [ ] [추가] 하위 화면에서 → 이동 경로(breadcrumb)가 보인다. 홈에서는 보이지 않는다 — `/breads/anpan/`에서 Home · Breads · Anpan (원본 GET 확인)
- [ ] [추가] 어느 화면이든 아래쪽 → 푸터 글과 아이콘 줄이 보인다 — "Copyright The Wagtail Bakery, 2019. All rights reserved." · "If you read a lot you're well read / If you eat a lot you're well bread." · GitHub · Twitter 등 Font Awesome 아이콘
- [ ] [추가] 없는 주소를 연다 → 상태 코드 404와 사이트 꼴의 HTML 화면 — `/no-such-page/` (원본 GET 확인: 404. 화면 내용은 브라우저에서 확인)

## 홈 `/`

- [ ] [추가] 홈을 연다 → 제목과 소개 문구, 버튼이 보이고, 버튼을 누르면 About으로 간다 — "Welcome to the Wagtail Bakery!" · "A sample site designed to demonstrate the capabilities of the Wagtail Content Management System." · 「Learn more about Wagtail」 → `/about/`
- [ ] [추가] 홈 중간 → 프로모 블록이 보인다 — 「Our most excellent bread」
- [ ] [추가] 홈의 특집 섹션 셋 → Breads(빵 4개) · Locations(매장 3개) · Blog 순으로 보이고, 카드를 누르면 그 화면으로 간다 — Breads 섹션 = Anadama · Anpan · Appam · Arepa (트리 순서 앞 4개)

## 블로그 `/blog/`

- [ ] [요청] 블로그 목록을 연다 → 글 6개가 발행일이 최신인 것부터 이 순서로 보인다 — The Great Icelandic Baking Show (2019-03-21) · Desserts with Benefits (02-24) · Bread and Circuses (02-14) · The Joy of (Baking) Soda (02-08) · The Greatest Thing Since Sliced Bread (02-02) · Tracking Wild Yeast (01-12)
- [ ] [추가] 블로그 목록 카드 → 날짜와 글쓴이가 보인다 — 첫 카드 "March 21, 2019 by Lightnin' Hopkins" (원본 GET 확인). Bread and Circuses = Olivia Ava. Sliced Bread = Roberta Johnson, Lightnin' Hopkins
- [ ] [추가] 블로그 목록 위쪽 → 태그 단추가 알파벳 순으로 보인다 — 글에 달린 태그만 나온다: baking · dessert · fermentation · fire · grain · sandwich · soda · yeast (태그 13개 가운데 bike · economics · europe · pie · pineapple은 글이 없어 나오지 않는다)
- [ ] [요청] 태그 yeast를 누른다 → 그 태그의 글 3개만 남고 "Viewing all blog posts by yeast"가 보인다 — `/blog/tags/yeast/` · Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda. **원본 특이 동작**: 태그 화면은 날짜순이 아니라 트리 순서다(`blog/models.py:207`의 `get_posts`에 `order_by`가 없다)
- [ ] [추가] 없는 태그 주소를 연다 → 블로그 목록으로 돌아가고 안내 문구가 보인다 — `/blog/tags/no-such-tag/` → `/blog/` · "There are no blog posts tagged with "no-such-tag"" (`blog/models.py:186-189`). **원본 특이 동작**: DB에 있지만 글이 없는 태그(`/blog/tags/pie/`)는 돌아가지 않고 빈 태그 화면(200)이 뜬다 (2026-12-09 기대값 수집 때 바로잡음 — 처음 초안은 pie가 돌아간다고 잘못 적었다)
- [ ] [추가] 블로그 글을 연다 → 소개 · 글쓴이(사진과 이름) · 발행일 · 본문 · 「Tagged with」 태그 단추가 보이고, 태그를 누르면 태그 화면으로 간다 — 예: `/blog/wild-yeast/` 태그 yeast · fermentation

## 빵 `/breads/`

- [ ] [요청] 빵 목록을 연다 → 빵 11개가 처음 발행일이 최신인 것부터 보이고, 카드마다 Origin과 Type이 보인다 — Bolani · Black bread · Bhakri · Bazin · Bammy · Baguette · Bagel · Arepa · Appam · Anpan · Anadama (`breads/models.py:35` `-first_published_at`)
- [ ] [요청] 빵 화면을 연다 → Origin · Type이 보인다. Ingredients 칸은 11개 모두 나오지 않는다(재료가 연결되어 있지 않음 — 원본 GET 확인) — Anadama: United States (New England) / Yeast bread · Anpan: Japan / Sweet bun · Appam: India (Kerala), Sri Lanka / Varies widely · Arepa: South America (Northern) / Cornbread · Bagel: Polish/Ashkenazi Jewish / Yeast bread · Baguette: France / Yeast bread · Bammy: Jamaica / Flatbread · Bazin: Libya / Unleavened bread · Bhakri: India, Pakistan / Unleavened Flatbread · Black bread: Scandinavia / Rye bread · Bolani: Afghanistan / Flatbread
- [ ] [추가] 빵 목록 아래 → 페이지 나누기가 보인다(한 쪽에 12개라 1쪽뿐) — 원본은 `paginator.count > 1`이면 보인다(`breads_index_page.html`)

## 매장 `/locations/`

- [ ] [추가] 매장 목록을 연다 → 매장 6개가 이름순으로 보이고, 주소와 Map 단추가 있다 — Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik. Map → `https://google.com/maps/?q=<lat_long>`
- [ ] [요청] 매장 화면을 연다 → 「Opening hours」에 요일 7줄이 보이고, 쉬는 날은 Closed다 — Reykjavik: MON 9-18 · TUES 9-20 · WED 6-18 · THUR 9-22 · FRI 9-18 · SAT 9-13 · SUN Closed. Hof: SAT · SUN Closed. Vik: FRI Closed. Selfoss: TUES · SUN Closed. 표기 꼴: "MON: 9 a.m. - 6 p.m." · "SUN: Closed" (원본 GET 확인)
- [ ] [요청] 매장 화면 맨 위 → 영업 상태 문구가 보인다 — 영업 중 "This location is currently open" / 아니면 "Sorry, this location is currently closed". **원본 특이 동작**: 시간대 없는 `datetime.now()`라서 이 PC의 현지 시각(KST)으로 판단한다(`locations/models.py:185-186`). 테스트는 시각을 고정한다 (예: 수요일 10:00 → Reykjavik open, Hof도 open / 토요일 10:00 → Hof closed)
- [ ] [추가] 매장 화면 → 주소(여러 줄)와 지도 영역이 보인다 — 예: Reykjavik "Laugavegur 36, 101 Reykjavík, Iceland". 지도는 Google Maps 키에 달려 있어 화면에서는 오류가 날 수 있다 — 지도가 뜨는지는 기능 목록에 넣지 않는다(화면에서 보고 정한다)

## 검색 `/search/`

- [ ] [요청] `bread`로 검색한다 → "You searched for “bread”"와 결과가 보인다. 블로그 글은 「Blog post:」, 매장은 「Location:」, 빵은 「Bread」가 앞에 붙는다 — 결과 목록과 순서는 화면에서 채운다. **원본 특이 동작**: 빵 앞에는 콜론이 없다("Bread" — `search_results.html`)
- [ ] [추가] 결과가 없는 말로 검색한다 → "No results found" — 예: `/search/?q=zzzz`
- [ ] [추가] 검색어 없이 연다 → "You didn’t search for anything!" — `/search/`
- [ ] [추가] 위쪽 검색창에 입력하고 Enter → 검색 결과 화면으로 간다 — 폼 action이 `/search`(끝 `/` 없음)라 `/search/?q=…`로 넘어간다(화면에서 확인)
- [ ] [추가] 검색하면 → 검색 기록이 남는다(화면에는 안 보임) — `wagtailsearch_query`의 그 검색어 hits +1 (`search/views.py:37-40`). 기존 기록: chocolate · london · circus

## 문의 `/contact-us/`

- [ ] [추가] 문의 화면을 연다 → 입력칸 5개가 이 순서로 보이고 모두 필수(*)다 — Subject · Your Name · Your Email(이메일) · Purpose(Comment / Question / Feedback) · Body(여러 줄)
- [ ] [요청] 다섯 칸을 채워 보낸다 → 감사 화면이 뜬다 — "Thanks!" · "We've received your message and will get back to you shortly."
- [ ] [추가] 보낸 문의 → 저장된다(화면에는 안 보임) — `wagtailforms_formsubmission` +1 (지금 1건)
- [ ] [추가] 필수 칸을 비우고 보낸다 → 문의 화면이 다시 뜨고 감사 화면으로 가지 않는다 — 오류 표시 꼴은 화면에서 확인

## 갤러리 · About

- [ ] [추가] 갤러리를 연다 → Bakeries 모음의 이미지 11개가 보인다 — Breads 1~6 · Yeast · Bedouins · Ølandshvedebrød · Soda Bread · Sandwich Bread. **원본 특이 동작**: 정렬이 정해져 있지 않다(`gallery_tags.py` — `order_by` 없음). 테스트는 순서가 아니라 집합으로 본다
- [ ] [추가] About을 연다 → 제목과 본문이 보인다 — `/about/`

## 외부 연동 API `/api/v2/`

- [ ] [요청] `/api/v2/pages/`를 연다 → JSON의 항목 이름과 값이 그대로다 — `meta.total_count` **30**(루트 페이지는 빠진다). `items[]` 키 = `id` · `meta` · `title`, `meta` 키 = `type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale` (원본 GET 확인. 값 전체는 기능 고정 때 `tests/expected/`에 저장)
- [ ] [추가] 종류로 거른다 → 그 종류만 나온다 — `/api/v2/pages/?type=blog.BlogPage` → 6개 (원본 GET 확인)
- [ ] [추가] 모델에 없는 필드를 요청한다 → 400과 오류 문구 — `/api/v2/pages/?type=blog.BlogPage&fields=date_published` → `{"message": "unknown fields: date_published"}`. **원본 특이 동작**: 모델에 `api_fields`가 없어 본문 · 날짜를 API로 내보내지 않는다 (원본 GET 확인)
- [ ] [추가] 페이지 하나를 연다 → `id` · `meta` · `title`만 나오고 본문은 나오지 않는다 — `/api/v2/pages/68/`(Bread and Circuses). `meta` 키 = `type` · `detail_url` · `html_url` · `slug` · `show_in_menus` · `seo_title` · `search_description` · `first_published_at` · `alias_of` · `parent` · `locale` (원본 GET 확인)
- [ ] [추가] API가 내주는 주소 → 접속한 포트(8040)가 아니라 Site 레코드의 `http://127.0.0.1:8000/…`이다 — 예: `"html_url": "http://127.0.0.1:8000/blog/bread-circuses/"`. **원본 특이 동작** (원본 GET 확인)
- [ ] [추가] `/api/v2/images/` → 이미지 목록이 나온다 — `meta.total_count` 37 (원본 GET 확인)
- [ ] [추가] `/api/v2/documents/` → 빈 목록이 나온다 — `meta.total_count` 0 (원본 GET 확인)

## 데이터

- [ ] [요청] DB의 페이지와 이미지 → 수와 내용이 그대로다 — 페이지 31(모두 live) · 이미지 37 · 블로그 6 · 빵 11 · 매장 6 · 태그 13 · 문의 1 · 검색 기록 3/3 · 사람 4(Roberta Johnson · Olivia Ava · Lightnin' Hopkins · Muddy Waters)

---

## 요청 여덟 줄 대응

| request.md의 줄 | 이 문서의 줄 |
|---|---|
| 메뉴 | 메뉴 · 공통 1~2 |
| 블로그 | 블로그 목록 순서 · 태그 yeast |
| 빵 | 빵 목록 · 빵 화면 |
| 매장 | 매장 영업시간 · 영업 상태 |
| 검색 | `bread` 검색 |
| 문의 | 다섯 칸을 채워 보낸다 |
| 외부 연동 API | `/api/v2/pages/` |
| 데이터 | 데이터 |

## 원본 특이 동작 — 그대로 지킨다 (2026-12-09 결정)

| 특이 동작 | 근거 |
|---|---|
| 태그 화면은 날짜순이 아니라 트리 순서 | `blog/models.py:207` (`order_by` 없음) |
| 검색 결과에서 빵 앞에만 콜론이 없다 ("Bread") | `templates/search/search_results.html` |
| 갤러리 이미지 순서가 정해져 있지 않다 (테스트는 집합으로) | `base/templatetags/gallery_tags.py` |
| 영업 상태를 이 PC의 현지 시각으로 판단한다 (테스트는 시각 고정) | `locations/models.py:185-186` |
| API가 본문 · 날짜를 내보내지 않는다 (`fields=` → 400) | 모델에 `api_fields` 없음 (원본 GET 확인) |
| API 주소가 Site 레코드의 `127.0.0.1:8000`으로 나온다 | `wagtailcore_site` (hostname 127.0.0.1, port 8000) |
| 글이 없는 태그(pie)는 목록으로 돌아가지 않고 빈 태그 화면이 뜬다 (없는 태그만 돌아간다) | `blog/models.py:184-189` (기대값 수집에서 발견) |
| 태그 단추 주소 끝에 `/`가 없어 먼저 301로 `/`가 붙은 주소로 간다 | `blog/models.py:118-122` (기대값 수집에서 발견) |
| 검색이 어간을 다루지 않는다: `circus`는 "Bread and Circuses"를 찾지 못한다 | SQLite 검색 백엔드 (기대값 수집에서 발견) |

## 화면 확인 때 사람이 정할 것

1. 지도(Google Maps)를 기능에 넣을지 — 키가 공개 키라 화면에서 오류가 날 수 있다
2. `/admin/`이 뜨는지만 확인하는 줄을 넣을지 — 범위 밖이지만 P7(modeladmin 이전) 뒤에 "뜨기만" 확인할 수 있다
