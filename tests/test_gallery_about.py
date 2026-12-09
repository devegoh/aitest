"""notes/keep.md 「갤러리 · About」 — 줄 하나 = 테스트 하나. 기대값: tests/expected/gallery_about.json (원본 출력)."""

from .base import KeepTestCase


class GalleryAboutTests(KeepTestCase):

    def test_gallery_images(self):
        """갤러리 → Bakeries 모음의 이미지 11개 (원본 특이 동작: 순서 미정 → 집합 비교)"""
        self.check("gallery_images")

    def test_about_page(self):
        """About → 제목과 본문"""
        self.check("about_page")
