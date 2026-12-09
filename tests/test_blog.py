"""notes/keep.md 「블로그」 — 줄 하나 = 테스트 하나. 기대값: tests/expected/blog.json (원본 출력)."""

from .base import KeepTestCase


class BlogTests(KeepTestCase):

    def test_blog_index_order(self):
        """블로그 목록 → 글 6개가 최신 발행일부터"""
        self.check("blog_index_order")

    def test_blog_index_card_meta(self):
        """블로그 목록 카드 → 날짜와 글쓴이"""
        self.check("blog_index_card_meta")

    def test_blog_tag_buttons(self):
        """블로그 목록 위 → 글에 달린 태그 단추가 알파벳 순"""
        self.check("blog_tag_buttons")

    def test_blog_tag_pages(self):
        """태그를 누른다 → 그 태그의 글만 남고 안내 문구 (원본 특이 동작: 트리 순서)"""
        self.check("blog_tag_pages")

    def test_blog_unknown_tag(self):
        """없는 태그 주소 → 블로그 목록으로 돌아가고 안내 문구 · 글이 없는 태그(pie) → 빈 태그 화면 (원본 특이 동작)"""
        self.check("blog_unknown_tag")

    def test_blog_post_pages(self):
        """블로그 글 → 소개 · 글쓴이 · 발행일 · 본문 · 태그 단추"""
        self.check("blog_post_pages")
