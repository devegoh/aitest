"""notes/keep.md 「매장」 — 줄 하나 = 테스트 하나. 기대값: tests/expected/locations.json (원본 출력)."""

from .base import KeepTestCase


class LocationsTests(KeepTestCase):

    def test_locations_index(self):
        """매장 목록 → 6개가 이름순, 주소와 Map 단추"""
        self.check("locations_index")

    def test_locations_hours(self):
        """매장 화면 → Opening hours 요일 7줄, 쉬는 날은 Closed"""
        self.check("locations_hours")

    def test_locations_open_status(self):
        """매장 화면 맨 위 → 영업 상태 문구 (원본 특이 동작: 현지 시각 기준, 시각 고정)"""
        self.check("locations_open_status")

    def test_locations_pages(self):
        """매장 화면 → 주소(여러 줄)와 본문"""
        self.check("locations_pages")
