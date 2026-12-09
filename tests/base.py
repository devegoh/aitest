"""기능 중심 테스트의 바탕 — 클래스마다 예제 데이터를 테스트 DB에 넣고, probe 결과를 원본 출력과 견준다."""

from django.test import TestCase, override_settings

from . import support


class KeepTestCase(TestCase):
    """notes/keep.md 한 줄 = 테스트 메서드 하나 = support.PROBES의 키 하나."""

    maxDiff = None

    @classmethod
    def setUpClass(cls):
        cls._media_override = override_settings(MEDIA_ROOT=support.media_root())
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()

    @classmethod
    def setUpTestData(cls):
        support.load_site_data()

    def check(self, key):
        area, probe_fn = support.PROBES[key]
        expected = support.load_expected(key)
        actual = support.jsonable(probe_fn(self.client))
        self.assertEqual(
            actual, expected,
            "keep.md 줄 [%s]의 결과가 원본 출력(tests/expected/%s.json)과 다르다" % (key, area))
