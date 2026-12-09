"""notes/keep.md 「데이터」 — 줄 하나 = 테스트 하나. 기대값: tests/expected/data.json (원본 출력)."""

from .base import KeepTestCase


class DataTests(KeepTestCase):

    def test_data_counts(self):
        """DB의 페이지와 이미지 → 수와 내용이 그대로"""
        self.check("data_counts")
