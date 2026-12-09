"""notes/keep.md 「문의」 — 줄 하나 = 테스트 하나. 기대값: tests/expected/contact.json (원본 출력)."""

from .base import KeepTestCase


class ContactTests(KeepTestCase):

    def test_contact_form_fields(self):
        """문의 화면 → 입력칸 5개가 이 순서, 모두 필수"""
        self.check("contact_form_fields")

    def test_contact_submit_thanks(self):
        """다섯 칸을 채워 보낸다 → 감사 화면"""
        self.check("contact_submit_thanks")

    def test_contact_submission_saved(self):
        """보낸 문의 → 저장된다(화면에는 안 보임)"""
        self.check("contact_submission_saved")

    def test_contact_required_missing(self):
        """필수 칸을 비우고 보낸다 → 문의 화면이 다시 뜨고 저장되지 않는다"""
        self.check("contact_required_missing")
