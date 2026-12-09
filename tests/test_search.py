"""notes/keep.md 「검색」 — 줄 하나 = 테스트 하나. 기대값: tests/expected/search.json (원본 출력)."""

from .base import KeepTestCase


class SearchTests(KeepTestCase):

    def test_search_results(self):
        """검색한다 → 결과 줄 앞에 Blog post: · Location: · Bread (원본 특이 동작: Bread 뒤 콜론 없음)"""
        self.check("search_results")

    def test_search_no_results(self):
        """결과 없는 말 → 「No results found」"""
        self.check("search_no_results")

    def test_search_empty(self):
        """검색어 없이 → 「You didn’t search for anything!」"""
        self.check("search_empty")

    def test_search_header_form(self):
        """위쪽 검색창 → 검색 결과 화면으로 간다"""
        self.check("search_header_form")

    def test_search_records_query(self):
        """검색하면 → 검색 기록이 남는다(화면에는 안 보임)"""
        self.check("search_records_query")
