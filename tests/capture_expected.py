"""기대값 수집 — 원본(.venv: Wagtail 2.16.3 · Django 4.0.10)이 실제로 낸 출력을 tests/expected/에 쓴다.

    .\\.venv\\Scripts\\python.exe tests\\capture_expected.py

- 원본 판이 아니면 거절한다(.venv312로 기대값을 다시 만들지 않는다 — harness/CONTRACT.md 「하지 말 것」).
- 메모리 안의 테스트 DB와 임시 MEDIA_ROOT를 쓴다. 실제 DB(bakerydemodb)와 bakerydemo/media는 건드리지 않는다.
- probe마다 savepoint로 되돌려, 앞의 probe(검색 · 문의)가 남긴 기록이 뒤의 probe에 섞이지 않게 한다.
- 이 명령은 사람이 승인해서 돌린다(.claude/settings.local.json ask). 태그 baseline 뒤로는 돌리지 않는다.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bakerydemo.settings.dev")

import django  # noqa: E402

django.setup()

import wagtail  # noqa: E402
from django.db import connection, transaction  # noqa: E402
from django.test import Client  # noqa: E402
from django.test.utils import override_settings, setup_test_environment, teardown_test_environment  # noqa: E402

from tests import support  # noqa: E402

ORIGINAL = {"python": "3.10.22", "django": "4.0.10", "wagtail": "2.16.3"}


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    found = {"python": sys.version.split()[0], "django": django.get_version(), "wagtail": wagtail.__version__}
    if found != ORIGINAL:
        print("거절: 기대값은 원본 판에서만 수집한다. 지금 %s, 원본 %s" % (found, ORIGINAL))
        sys.exit(2)

    setup_test_environment(debug=False)
    old_name = connection.creation.create_test_db(verbosity=0, autoclobber=True, keepdb=False)
    test_db = connection.settings_dict["NAME"]
    if "bakerydemodb" in str(test_db) and "memory" not in str(test_db):
        print("거절: 테스트 DB가 실제 DB를 가리킨다 (%s)" % test_db)
        sys.exit(2)

    results, failures = {}, []
    try:
        with override_settings(MEDIA_ROOT=support.media_root()):
            with transaction.atomic():
                report = support.load_site_data()
                print("적재: 건너뜀 %s · 옮김 %s" % (report["skipped"] or "없음", report["moved"] or "없음"))
                for key, (area, probe_fn) in support.PROBES.items():
                    savepoint = transaction.savepoint()
                    try:
                        results.setdefault(area, {})[key] = support.jsonable(probe_fn(Client()))
                        print("  수집 %-28s → expected/%s.json" % (key, area))
                    except Exception as exc:  # 수집 실패는 모아서 알린다
                        failures.append((key, repr(exc)))
                        print("  실패 %-28s %r" % (key, exc))
                    finally:
                        transaction.savepoint_rollback(savepoint)
                transaction.set_rollback(True)
    finally:
        connection.creation.destroy_test_db(old_name, verbosity=0)
        teardown_test_environment()

    if failures:
        print("수집 실패 %d개 — 기대값을 쓰지 않았다" % len(failures))
        sys.exit(1)

    support.EXPECTED_DIR.mkdir(exist_ok=True)
    for area, values in results.items():
        support.expected_path(area).write_text(
            json.dumps(values, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    meta = {"captured_with": found, "git_head": head, "probes": list(support.PROBES)}
    (support.EXPECTED_DIR / "_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("기대값 %d개 파일(%d줄)을 tests/expected/에 썼다" % (len(results), len(support.PROBES)))


if __name__ == "__main__":
    main()
