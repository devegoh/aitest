"""notes/keep.md 「메뉴 · 공통」 — 줄 하나 = 테스트 하나. 기대값: tests/expected/common.json (원본 출력)."""

from .base import KeepTestCase


class CommonTests(KeepTestCase):

    def test_menu_top_items(self):
        """위 메뉴 → 항목 6개가 이 순서로 보이고 각 화면으로 간다"""
        self.check("menu_top_items")

    def test_menu_mobile_toggle(self):
        """좁은 화면 → ☰ 단추가 있고 메뉴는 처음에 접혀 있다 (여닫는 동작 자체는 브라우저에서 확인)"""
        self.check("menu_mobile_toggle")

    def test_logo_home(self):
        """로고 「The Wagtail Bakery」 → 홈으로 간다"""
        self.check("logo_home")

    def test_breadcrumbs(self):
        """하위 화면 → 이동 경로가 보이고 홈에서는 보이지 않는다"""
        self.check("breadcrumbs")

    def test_footer(self):
        """모든 화면 아래 → 푸터 글과 아이콘 줄이 보이고, 아이콘이 페이지 CSS에 정의되어 있다"""
        self.check("footer")

    def test_not_found(self):
        """없는 주소 → 404와 「Page not found」 화면"""
        self.check("not_found")
