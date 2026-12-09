"""notes/keep.md 「외부 연동 API」 — 줄 하나 = 테스트 하나. 기대값: tests/expected/api.json (원본 출력)."""

from .base import KeepTestCase


class ApiTests(KeepTestCase):

    def test_api_pages_list(self):
        """/api/v2/pages/ → 항목 이름과 값이 그대로 (30개)"""
        self.check("api_pages_list")

    def test_api_pages_type_filter(self):
        """종류로 거른다 → 그 종류만 (blog.BlogPage 6개)"""
        self.check("api_pages_type_filter")

    def test_api_unknown_field(self):
        """모델에 없는 필드 요청 → 400과 오류 문구 (원본 특이 동작: api_fields 없음)"""
        self.check("api_unknown_field")

    def test_api_page_detail(self):
        """페이지 하나 → id · meta · title만, 본문 없음"""
        self.check("api_page_detail")

    def test_api_url_hosts(self):
        """API가 내주는 주소 → Site 레코드의 http://127.0.0.1:8000 (원본 특이 동작)"""
        self.check("api_url_hosts")

    def test_api_images_list(self):
        """/api/v2/images/ → 이미지 목록 (37개)"""
        self.check("api_images_list")

    def test_api_documents_list(self):
        """/api/v2/documents/ → 빈 목록"""
        self.check("api_documents_list")
