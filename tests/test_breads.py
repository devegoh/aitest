"""notes/keep.md 「빵」 — 줄 하나 = 테스트 하나. 기대값: tests/expected/breads.json (원본 출력)."""

from .base import KeepTestCase


class BreadsTests(KeepTestCase):

    def test_breads_index(self):
        """빵 목록 → 11개가 처음 발행일 최신부터, 카드마다 Origin · Type"""
        self.check("breads_index")

    def test_breads_pages(self):
        """빵 화면 → Origin · Type (Ingredients 칸은 나오지 않는다)"""
        self.check("breads_pages")

    def test_breads_pagination(self):
        """빵 목록 아래 → 페이지 나누기"""
        self.check("breads_pagination")
