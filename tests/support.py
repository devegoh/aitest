"""기능 중심 테스트의 공용 부품 — 데이터 적재 · 화면 값 꺼내기(probe) · 기대값 읽기.

규칙 (harness/CONTRACT.md 「테스트 작성 규칙」):
- probe 하나 = notes/keep.md 한 줄. 유저가 보는 글 · 순서 · 링크 · 상태 코드 · JSON 값만 꺼낸다.
  HTML 세부(속성 순서 · 클래스 · 이미지 렌디션 파일 이름)에는 기대지 않는다.
- 원본(Wagtail 2.16 · Django 4.0)과 목표(Wagtail 8.1 · Django 6.1) 양쪽에서 돌아야 한다.
  그래서 Wagtail · Django 내부 경로를 import하지 않고 모델은 apps.get_model로만 찾는다.
- 기대값은 tests/capture_expected.py가 원본 .venv로 같은 probe를 돌려 만든다. 손으로 쓰지 않는다.
- 태그 baseline 뒤로 이 파일은 고치지 않는다.
"""

import atexit
import datetime as _datetime
import json
import re
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path
from unittest import mock
from urllib.parse import urlsplit

from bs4 import BeautifulSoup
from django.apps import apps
from django.conf import settings
from django.core import serializers
from django.core.management import call_command
from django.db import connection

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "bakerydemo" / "base" / "fixtures" / "bakerydemo.json"
FIXTURE_MEDIA = FIXTURE.parent / "media"
EXPECTED_DIR = Path(__file__).resolve().parent / "expected"

# ---------------------------------------------------------------- 데이터 적재 (D1)

# fixture의 모델이 지금 판에 없으면, 목표 판에서 같은 데이터가 옮겨 간 자리로 넣는다.
# (D1 — fixture는 고치지 않는다. 옮겨 간 자리 이름은 추측이며, 어느 후보도 없으면 그 행은 건너뛰고 적재 보고에 남긴다.)
MODEL_FALLBACKS = {
    "wagtailsearch.query": ["wagtailsearchpromotions.query"],
    "wagtailsearch.querydailyhits": ["wagtailsearchpromotions.querydailyhits"],
}


def resolve_model(label):
    """'app.model' → (모델 클래스, 실제로 쓴 이름). 없으면 (None, None)."""
    for candidate in [label] + MODEL_FALLBACKS.get(label, []):
        app_label, model_name = candidate.split(".")
        try:
            return apps.get_model(app_label, model_name), candidate
        except LookupError:
            continue
    return None, None


LAST_LOAD_REPORT = {}


def load_site_data():
    """원본 서버와 같은 예제 데이터를 지금 DB(테스트 DB)에 넣는다 — load_initial_data 명령과 같은 순서.

    돌려주는 값(LAST_LOAD_REPORT에도 남긴다): {"skipped": [지금 판에 자리가 없어 건너뛴 모델], "moved": {원래 모델: 넣은 모델}}
    """
    Site = apps.get_model("wagtailcore", "Site")
    Page = apps.get_model("wagtailcore", "Page")

    raw = json.loads(FIXTURE.read_text(encoding="utf-8"))
    kept, skipped, moved = [], set(), {}
    for obj in raw:
        model, label = resolve_model(obj["model"])
        if model is None:
            skipped.add(obj["model"])
            continue
        if label != obj["model"]:
            moved[obj["model"]] = label
        kept.append(dict(obj, model=label))

    # Wagtail이 설치 때 만드는 기본 사이트 · 첫 페이지를 지운다(load_initial_data.py:35-38과 같은 일).
    Site.objects.all().delete()
    Page.objects.filter(depth__gt=1).delete()

    with connection.constraint_checks_disabled():
        for item in serializers.deserialize("json", json.dumps(kept), ignorenonexistent=True):
            item.save()
    connection.check_constraints()
    call_command("update_index", verbosity=0)
    LAST_LOAD_REPORT.clear()
    LAST_LOAD_REPORT.update({"skipped": sorted(skipped), "moved": moved})
    return dict(LAST_LOAD_REPORT)


_MEDIA_ROOT = None


def media_root():
    """fixture 이미지를 복사한 임시 MEDIA_ROOT. 프로세스마다 하나, 끝나면 지운다. 실제 bakerydemo/media는 건드리지 않는다."""
    global _MEDIA_ROOT
    if _MEDIA_ROOT is None:
        _MEDIA_ROOT = tempfile.mkdtemp(prefix="bakerydemo-test-media-")
        shutil.copytree(FIXTURE_MEDIA, _MEDIA_ROOT, dirs_exist_ok=True)
        atexit.register(shutil.rmtree, _MEDIA_ROOT, True)
    return _MEDIA_ROOT


# ---------------------------------------------------------------- 시각 고정

FIXED_TIMES = {
    "수 10:00": _datetime.datetime(2026, 12, 9, 10, 0),
    "수 23:00": _datetime.datetime(2026, 12, 9, 23, 0),
    "토 10:00": _datetime.datetime(2026, 12, 12, 10, 0),
    "일 10:00": _datetime.datetime(2026, 12, 13, 10, 0),
}


@contextmanager
def frozen_now(moment):
    """locations/models.py의 datetime.now()를 고정한다(원본 특이 동작: 시간대 없는 현지 시각).

    앱 코드가 다른 방식(예: timezone.now)으로 바뀌면 여기서 오류가 나거나 결과가 달라져 테스트가 알려 준다.
    """
    module = __import__("bakerydemo.locations.models", fromlist=["datetime"])
    real = module.datetime

    class Fixed(real):
        @classmethod
        def now(cls, tz=None):
            return moment if tz is None else moment.replace(tzinfo=tz)

    with mock.patch.object(module, "datetime", Fixed):
        yield


# ---------------------------------------------------------------- 화면 읽기 도구

def soup_of(response):
    return BeautifulSoup(response.content.decode("utf-8"), "html.parser")


def text(node):
    """유저가 보는 글 — 공백을 하나로 줄인다."""
    if node is None:
        return None
    return " ".join(node.get_text(" ", strip=True).split())


def main_text(soup):
    """<main> 안의 보이는 글(스크립트 · 스타일 빼고)."""
    main = soup.find("main")
    if main is None:
        return None
    for tag in main.find_all(["script", "style", "noscript"]):
        tag.decompose()
    return text(main)


def first_string(node):
    """요소 안의 첫 글자 덩어리 — 안에 다른 링크가 끼어 있어도 제목만 꺼낸다."""
    return next((s.strip() for s in node.strings if s.strip()), "")


def path_of(url):
    parts = urlsplit(url)
    return parts.path + (("?" + parts.query) if parts.query else "")


def page_snapshot(client, path):
    response = client.get(path)
    return {"path": path, "status": response.status_code, "main_text": main_text(soup_of(response))}


def api_get(client, path):
    response = client.get(path)
    try:
        body = json.loads(response.content.decode("utf-8"))
    except ValueError:
        body = None
    return {"status": response.status_code, "json": body}


def jsonable(value):
    return json.loads(json.dumps(value, ensure_ascii=False, sort_keys=True))


def live_paths(app_label, model_name):
    """그 종류의 live 페이지 주소(트리 순서). 주소는 url_path에서 사이트 루트 '/home'을 뗀 것."""
    model = apps.get_model(app_label, model_name)
    return [p.url_path[len("/home"):] for p in model.objects.filter(live=True).order_by("path")]


# ---------------------------------------------------------------- probe 등록

PROBES = {}   # 키 → (영역, 함수). 순서 = keep.md 순서


def probe(area, key):
    def register(fn):
        PROBES[key] = (area, fn)
        return fn
    return register


# ---- 메뉴 · 공통 -----------------------------------------------------------

@probe("common", "menu_top_items")
def _(client):
    soup = soup_of(client.get("/"))
    nav = soup.find(id="main-navigation")
    items = []
    for li in nav.find("ul").find_all("li", recursive=False):
        a = li.find("a")
        href = a.get("href")
        items.append({"title": first_string(a), "href": href, "status": client.get(href).status_code})
    return items


@probe("common", "menu_mobile_toggle")
def _(client):
    soup = soup_of(client.get("/"))
    button = soup.find("button", attrs={"aria-label": "Mobile menu"})
    nav = soup.find(id="main-navigation")
    return {
        "button": button is not None,
        "button_text": text(button),
        "nav": nav is not None,
        "nav_folded_on_load": nav is not None and "collapse" in (nav.get("class") or []),
    }


@probe("common", "logo_home")
def _(client):
    soup = soup_of(client.get("/blog/"))
    logo = soup.find("a", class_="logo")
    home = client.get(logo.get("href"))
    return {"text": text(logo), "href": logo.get("href"), "status": home.status_code,
            "h1": text(soup_of(home).find("h1"))}


@probe("common", "breadcrumbs")
def _(client):
    result = {}
    for path in ["/", "/breads/", "/breads/anpan/", "/blog/wild-yeast/", "/locations/reykjavik/", "/about/", "/contact-us/"]:
        soup = soup_of(client.get(path))
        nav = soup.find(attrs={"aria-label": "breadcrumb"})
        crumbs = [{"text": text(li), "href": (li.find("a") or {}).get("href") if li.find("a") else None}
                  for li in (nav.find_all("li") if nav else [])]
        result[path] = crumbs
    return result


def _stylesheet_text(soup):
    """페이지가 거는 스타일시트 파일의 내용(정적 파일을 찾아 읽는다, @import 한 단계까지)."""
    from django.contrib.staticfiles import finders
    texts = []

    def read(href):
        if not href or not href.startswith(settings.STATIC_URL):
            return ""
        found = finders.find(href[len(settings.STATIC_URL):].split("?")[0])
        return Path(found).read_text(encoding="utf-8", errors="replace") if found else ""

    for link in soup.find_all("link"):
        if "stylesheet" not in (link.get("rel") or []):
            continue
        href = link.get("href")
        css = read(href)
        texts.append(css)
        for imported in re.findall(r"@import\s+(?:url\()?['\"]?([^'\")]+)", css):
            base = href.rsplit("/", 1)[0] + "/"
            texts.append(read(imported if imported.startswith("/") else base + imported))
    return "\n".join(texts)


@probe("common", "footer")
def _(client):
    soup = soup_of(client.get("/"))
    footer = soup.find("footer")
    icons = []
    for i in footer.find_all("i"):
        names = [c for c in (i.get("class") or []) if c.startswith("fa-") and not c.startswith("fa-stack") and c not in ("fa-lg", "fa-inverse")]
        icons.extend(names)
    css = _stylesheet_text(soup)
    return {
        "text": text(footer),
        "links": [a.get("href") for a in footer.find_all("a")],
        "icons": icons,
        "icons_defined_in_page_css": {name: (("." + name + ":before") in css or ("." + name + "::before") in css) for name in sorted(set(icons))},
    }


@probe("common", "not_found")
def _(client):
    response = client.get("/no-such-page/")
    soup = soup_of(response)
    return {"status": response.status_code, "h1": text(soup.find("h1")), "h2": text(soup.find("h2"))}


# ---- 홈 ------------------------------------------------------------------

@probe("home", "home_hero")
def _(client):
    soup = soup_of(client.get("/"))
    main = soup.find("main")
    cta = main.find("a", class_="hero-cta-link")
    target = client.get(cta.get("href"))
    return {"h1": text(main.find("h1")), "lead": text(main.find("p", class_="lead")),
            "cta_text": text(cta), "cta_href": cta.get("href"), "cta_status": target.status_code}


@probe("home", "home_promo")
def _(client):
    soup = soup_of(client.get("/"))
    promo = soup.find("main").find(class_="promo-text")
    return {"title": text(promo.find("h3")) if promo else None, "text": text(promo)}


@probe("home", "home_featured_sections")
def _(client):
    main = soup_of(client.get("/")).find("main")
    sections, current = [], None
    for node in main.find_all(["h2", "h3"]):
        if node.name == "h2":
            current = {"title": text(node), "items": []}
            sections.append(current)
        elif current is not None:
            a = node.find("a")
            current["items"].append({"title": text(node), "href": a.get("href") if a else None})
    for section in sections:
        for item in section["items"]:
            if item["href"]:
                item["status"] = client.get(item["href"]).status_code
    return sections


# ---- 블로그 ----------------------------------------------------------------

@probe("blog", "blog_index_order")
def _(client):
    main = soup_of(client.get("/blog/")).find("main")
    return [text(h) for h in main.select("h2.blog-list-title")]


@probe("blog", "blog_index_card_meta")
def _(client):
    main = soup_of(client.get("/blog/")).find("main")
    return [text(div) for div in main.select("div.small.footer")]


@probe("blog", "blog_tag_buttons")
def _(client):
    main = soup_of(client.get("/blog/")).find("main")
    return [{"text": text(a), "href": a.get("href")} for a in main.select("ul.blog-tags a")]


@probe("blog", "blog_tag_pages")
def _(client):
    """태그마다 남는 글(원본 특이 동작: 트리 순서)과 안내 문구. keep.md의 yeast 줄을 태그 전체로 넓힌 것.

    원본의 태그 단추 주소는 끝에 '/'가 없어(blog/models.py:118-122) 먼저 301로 '/'가 붙은 주소로 간다 — 그것도 기록한다.
    """
    main = soup_of(client.get("/blog/")).find("main")
    result = {}
    for a in main.select("ul.blog-tags a"):
        href = a.get("href")
        first = client.get(href)
        final = client.get(href, follow=True)
        page = soup_of(final).find("main")
        viewing = next((text(p) for p in page.find_all("p") if "Viewing all blog posts by" in (text(p) or "")), None)
        result[href] = {"first_status": first.status_code, "redirect_to": path_of(first.get("Location", "")),
                        "status": final.status_code, "final_path": final.request["PATH_INFO"], "viewing": viewing,
                        "titles": [text(h) for h in page.select("h2.blog-list-title")]}
    return result


@probe("blog", "blog_unknown_tag")
def _(client):
    """원본 특이 동작(blog/models.py:186-189): DB에 없는 태그만 목록으로 돌려보내며 안내한다.
    DB에 있지만 글이 없는 태그(pie)는 빈 태그 화면이 뜬다."""
    result = {}
    for path in ["/blog/tags/no-such-tag/", "/blog/tags/pie/"]:
        final = client.get(path, follow=True)   # 한 번만 요청한다 — 두 번 부르면 안내 문구가 두 번 쌓인다
        chain = final.redirect_chain
        soup = soup_of(final)
        main = soup.find("main")
        result[path] = {
            "status": chain[0][1] if chain else final.status_code,
            "redirect_to": path_of(chain[0][0]) if chain else "",
            "final_path": final.request["PATH_INFO"],
            "messages": [text(li) for li in soup.select("ul.messages li")],
            "titles": [text(h) for h in main.select("h2.blog-list-title")] if main else None,
        }
    return result


@probe("blog", "blog_post_pages")
def _(client):
    result = {}
    for path in live_paths("blog", "BlogPage"):
        response = client.get(path)
        main = soup_of(response).find("main")
        tags = [{"text": text(a), "href": a.get("href")} for a in main.select("a.btn")]
        result[path] = {"status": response.status_code, "tags": tags, "main_text": main_text(soup_of(response))}
    return result


# ---- 빵 -------------------------------------------------------------------

@probe("breads", "breads_index")
def _(client):
    response = client.get("/breads/")
    main = soup_of(response).find("main")
    cards = []
    for h2 in main.find_all("h2"):
        meta = h2.find_next("ul", class_="bread-meta")
        cards.append({"title": text(h2), "meta": [text(li) for li in meta.find_all("li")] if meta else []})
    return {"status": response.status_code, "h1": text(main.find("h1")), "cards": cards}


@probe("breads", "breads_pages")
def _(client):
    result = {}
    for path in live_paths("breads", "BreadPage"):
        response = client.get(path)
        main = soup_of(response).find("main")
        meta = []
        for li in main.select("ul.bread-meta > li"):
            heading = li.find("h4")
            values = [text(x) for x in li.find_all("li")] or [text(li.find("p"))]
            meta.append({"label": text(heading), "values": values})
        result[path] = {"status": response.status_code, "h1": text(main.find("h1")), "meta": meta,
                        "main_text": main_text(soup_of(response))}
    return result


@probe("breads", "breads_pagination")
def _(client):
    main = soup_of(client.get("/breads/")).find("main")
    pagination = main.find("ul", class_="pagination")
    return {"present": pagination is not None, "text": text(pagination)}


# ---- 매장 ------------------------------------------------------------------

@probe("locations", "locations_index")
def _(client):
    response = client.get("/locations/")
    main = soup_of(response).find("main")
    cards = []
    for title in main.select("h1.location-list-title"):
        link = title.find_parent("a")
        address = title.find_next("address")
        map_link = address.find_next("a") if address else None
        cards.append({"title": text(title.find("span", class_="title")) or text(title),
                      "href": link.get("href") if link else None,
                      "address": text(address), "map": map_link.get("href") if map_link else None})
    return {"status": response.status_code, "cards": cards}


@probe("locations", "locations_hours")
def _(client):
    result = {}
    with frozen_now(FIXED_TIMES["수 10:00"]):
        for path in live_paths("locations", "LocationPage"):
            main = soup_of(client.get(path)).find("main")
            result[path] = [{"day": text(t.find(class_="day")), "hours": text(t.find(class_="hours"))}
                            for t in main.find_all("time")]
    return result


@probe("locations", "locations_open_status")
def _(client):
    result = {}
    for label, moment in FIXED_TIMES.items():
        with frozen_now(moment):
            for path in live_paths("locations", "LocationPage"):
                main = soup_of(client.get(path)).find("main")
                status = next((text(p) for p in main.find_all("p") if "currently" in (text(p) or "")), None)
                result.setdefault(path, {})[label] = status
    return result


@probe("locations", "locations_pages")
def _(client):
    result = {}
    with frozen_now(FIXED_TIMES["수 10:00"]):
        for path in live_paths("locations", "LocationPage"):
            response = client.get(path)
            soup = soup_of(response)
            result[path] = {"status": response.status_code,
                            "address": text(soup.find("main").find("address")),
                            "main_text": main_text(soup)}
    return result


# ---- 검색 ------------------------------------------------------------------

SEARCH_WORDS = ["bread", "yeast", "iceland", "circus"]


def _search_results(client, query, page=None):
    url = "/search/?q=" + query + ("&page=%d" % page if page else "")
    response = client.get(url)
    main = soup_of(response).find("main")
    items = []
    for h4 in main.find_all("h4"):
        a = h4.find("a")
        items.append({"line": text(h4), "href": a.get("href") if a else None})
    searched = next((text(p) for p in main.find_all("p") if "You searched" in (text(p) or "")), None)
    return {"status": response.status_code, "searched": searched, "items": items}


@probe("search", "search_results")
def _(client):
    return {word: {"page1": _search_results(client, word, 1), "page2": _search_results(client, word, 2)}
            for word in SEARCH_WORDS}


@probe("search", "search_no_results")
def _(client):
    response = client.get("/search/?q=zzqxwvnothing")
    return {"status": response.status_code, "main_text": main_text(soup_of(response))}


@probe("search", "search_empty")
def _(client):
    response = client.get("/search/")
    return {"status": response.status_code, "main_text": main_text(soup_of(response))}


@probe("search", "search_header_form")
def _(client):
    soup = soup_of(client.get("/"))
    form = soup.find("form", attrs={"role": "search"})
    field = form.find("input")
    action = form.get("action")
    first = client.get(action, {field.get("name"): "bread"})
    final = client.get(action, {field.get("name"): "bread"}, follow=True)
    return {"action": action, "field": field.get("name"), "method": (form.get("method") or "").lower(),
            "first_status": first.status_code, "redirect_to": path_of(first.get("Location", "")),
            "final_path": final.request["PATH_INFO"], "final_query": final.request.get("QUERY_STRING"),
            "final_h1": text(soup_of(final).find("h1"))}


def _search_record_models():
    query_model, _ = resolve_model("wagtailsearch.query")
    hits_model, _ = resolve_model("wagtailsearch.querydailyhits")
    return query_model, hits_model


@probe("search", "search_records_query")
def _(client):
    query_model, hits_model = _search_record_models()

    def bread_hits():
        return sum(h.hits for h in hits_model.objects.filter(query__query_string="bread"))

    before = {"queries": query_model.objects.count(), "bread_hits": bread_hits()}
    client.get("/search/?q=bread")
    after = {"queries": query_model.objects.count(), "bread_hits": bread_hits()}
    return {"before": before, "after": after,
            "existing": sorted(q.query_string for q in query_model.objects.exclude(query_string="bread"))}


# ---- 문의 ------------------------------------------------------------------

def _contact_form(client):
    soup = soup_of(client.get("/contact-us/"))
    return soup, soup.find("main").find("form")


def _filled_data(form):
    data = {}
    for wrapper in form.select("div.fieldWrapper"):
        widget = wrapper.find(["input", "select", "textarea"])
        name = widget.get("name")
        if widget.name == "select":
            data[name] = widget.find_all("option")[0].get("value")
        elif widget.get("type") == "email":
            data[name] = "tester@example.com"
        else:
            data[name] = "Test message"
    return data


@probe("contact", "contact_form_fields")
def _(client):
    _, form = _contact_form(client)
    fields = []
    for wrapper in form.select("div.fieldWrapper"):
        widget = wrapper.find(["input", "select", "textarea"])
        kind = widget.name if widget.name != "input" else "input:" + (widget.get("type") or "text")
        fields.append({
            "label": text(wrapper.find("label")),
            "required_mark": wrapper.find(class_="required") is not None,
            "widget": kind,
            "options": [text(o) for o in widget.find_all("option")] if widget.name == "select" else None,
        })
    return {"method": (form.get("method") or "").upper(), "fields": fields,
            "submit": [i.get("type") for i in form.find_all("input") if i.get("type") == "submit"]}


@probe("contact", "contact_submit_thanks")
def _(client):
    _, form = _contact_form(client)
    response = client.post("/contact-us/", _filled_data(form))
    return {"status": response.status_code, "main_text": main_text(soup_of(response))}


@probe("contact", "contact_submission_saved")
def _(client):
    submission = apps.get_model("wagtailforms", "FormSubmission")
    before = submission.objects.count()
    _, form = _contact_form(client)
    client.post("/contact-us/", _filled_data(form))
    return {"before": before, "after": submission.objects.count()}


@probe("contact", "contact_required_missing")
def _(client):
    submission = apps.get_model("wagtailforms", "FormSubmission")
    before = submission.objects.count()
    response = client.post("/contact-us/", {})
    soup = soup_of(response)
    form = soup.find("main").find("form")
    return {"status": response.status_code,
            "thanks_shown": "We've received your message" in (main_text(soup) or ""),
            "form_shown_again": form is not None,
            "fields_shown": len(form.select("div.fieldWrapper")) if form else 0,
            "saved": submission.objects.count() - before}


# ---- 갤러리 · About ---------------------------------------------------------

@probe("gallery_about", "gallery_images")
def _(client):
    response = client.get("/gallery/")
    main = soup_of(response).find("main")
    captions = sorted(text(c) for c in main.find_all("figcaption"))   # 원본 특이 동작: 순서 미정 → 집합으로 비교
    return {"status": response.status_code, "h1": text(main.find("h1")), "captions": captions}


@probe("gallery_about", "about_page")
def _(client):
    return page_snapshot(client, "/about/")


# ---- 외부 연동 API ---------------------------------------------------------

@probe("api", "api_pages_list")
def _(client):
    return {"default": api_get(client, "/api/v2/pages/"), "offset20": api_get(client, "/api/v2/pages/?offset=20")}


@probe("api", "api_pages_type_filter")
def _(client):
    return api_get(client, "/api/v2/pages/?type=blog.BlogPage")


@probe("api", "api_unknown_field")
def _(client):
    return api_get(client, "/api/v2/pages/?type=blog.BlogPage&fields=date_published")


@probe("api", "api_page_detail")
def _(client):
    page = apps.get_model("wagtailcore", "Page").objects.get(slug="bread-circuses")
    return api_get(client, "/api/v2/pages/%d/" % page.pk)


@probe("api", "api_url_hosts")
def _(client):
    hosts = set()
    for path in ["/api/v2/pages/", "/api/v2/pages/?offset=20", "/api/v2/images/"]:
        for item in api_get(client, path)["json"]["items"]:
            for key in ("detail_url", "html_url", "download_url"):
                url = item["meta"].get(key)
                if url and "://" in url:
                    parts = urlsplit(url)
                    hosts.add(parts.scheme + "://" + parts.netloc)
    return sorted(hosts)


@probe("api", "api_images_list")
def _(client):
    return {"default": api_get(client, "/api/v2/images/"), "offset20": api_get(client, "/api/v2/images/?offset=20")}


@probe("api", "api_documents_list")
def _(client):
    return api_get(client, "/api/v2/documents/")


# ---- 데이터 ----------------------------------------------------------------

@probe("data", "data_counts")
def _(client):
    query_model, hits_model = _search_record_models()
    counts = {}
    plain = {
        "pages": ("wagtailcore", "Page"), "images": ("wagtailimages", "Image"),
        "collections": ("wagtailcore", "Collection"), "blog_pages": ("blog", "BlogPage"),
        "bread_pages": ("breads", "BreadPage"), "location_pages": ("locations", "LocationPage"),
        "tags": ("taggit", "Tag"), "people": ("base", "People"), "footer_texts": ("base", "FooterText"),
        "countries": ("breads", "Country"), "bread_types": ("breads", "BreadType"),
        "ingredients": ("breads", "BreadIngredient"), "form_submissions": ("wagtailforms", "FormSubmission"),
        "location_hours": ("locations", "LocationOperatingHours"),
    }
    for label, (app_label, model_name) in plain.items():
        counts[label] = apps.get_model(app_label, model_name).objects.count()
    counts["live_pages"] = apps.get_model("wagtailcore", "Page").objects.filter(live=True).count()
    counts["search_queries"] = query_model.objects.count() if query_model else None
    counts["search_daily_hits"] = hits_model.objects.count() if hits_model else None
    titles = sorted(p.title for p in apps.get_model("wagtailcore", "Page").objects.all())
    people = sorted("%s %s" % (p.first_name, p.last_name) for p in apps.get_model("base", "People").objects.all())
    return {"counts": counts, "page_titles": titles, "people": people,
            "fixture_models_skipped": LAST_LOAD_REPORT.get("skipped")}


# ---------------------------------------------------------------- 기대값

def expected_path(area):
    return EXPECTED_DIR / ("%s.json" % area)


def load_expected(key):
    area, _ = PROBES[key]
    data = json.loads(expected_path(area).read_text(encoding="utf-8"))
    return data[key]
