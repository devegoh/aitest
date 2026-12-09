"""notes/keep.md 「홈」 — 줄 하나 = 테스트 하나. 기대값: tests/expected/home.json (원본 출력)."""

from .base import KeepTestCase


class HomeTests(KeepTestCase):

    def test_home_hero(self):
        """홈 → 제목 · 소개 문구 · 버튼, 버튼은 About으로 간다"""
        self.check("home_hero")

    def test_home_promo(self):
        """홈 중간 → 프로모 블록 「Our most excellent bread」"""
        self.check("home_promo")

    def test_home_featured_sections(self):
        """홈 특집 섹션 셋 → 섹션 제목과 카드, 카드는 그 화면으로 간다"""
        self.check("home_featured_sections")
