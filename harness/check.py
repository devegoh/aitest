"""검사 — 「됐다」를 한 번에 판정한다. 기준은 harness/CONTRACT.md 「완료 기준」이다.

    .\\.venv312\\Scripts\\python.exe harness\\check.py --venv .venv312             # 판 · 점검 · 마이그레이션 · 테스트 · 범위
    .\\.venv312\\Scripts\\python.exe harness\\check.py --venv .venv312 --db        # + 실제 DB 행 수 (단계 4 뒤)
    .\\.venv312\\Scripts\\python.exe harness\\check.py --venv .venv312 --db --final  # + git 상태까지 (완료 확인)
    .\\.venv\\Scripts\\python.exe harness\\check.py --venv .venv                   # 원본 환경
    .\\.venv\\Scripts\\python.exe harness\\check.py harness                        # 하네스 점검

줄마다 상태 하나: PASS · FAIL · 대기(아직 그 단계가 아니다) · 정보.
종료 코드: FAIL이 하나도 없으면 0, 있으면 1.

표준 라이브러리만 쓴다 — 원본 .venv(Python 3.10)와 .venv312 모두에서 돈다.
이 파일은 사람만 고친다(CLAUDE.md 「폴더 규칙」).
"""

import argparse
import filecmp
import json
import os
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OPTIONAL_SKILLS = ROOT.parent / "optional-skills"

BASE_TAG = "baseline"
LEGACY_TAG = "legacy-start"
PROTECTED_ALWAYS = ["bakerydemo/base/fixtures"]   # 원본 그대로여야 한다 (legacy-start와 비교)
PROTECTED_AFTER_BASE = ["tests"]                    # baseline 태그 뒤로 그대로여야 한다

VERSIONS = {
    ".venv": {"python": "3.10.22", "django": "4.0.10", "wagtail": "2.16.3"},
    ".venv312": {"python": "3.12.16", "django": "6.1.", "wagtail": "8.1."},  # 끝의 "." = 그 판의 패치 아무거나
}

# CONTRACT.md 「데이터 기준선」. 검색 기록 표는 올린 뒤 이름이 바뀔 수 있어 후보를 차례로 본다(뒤의 이름은 추측).
DATA_BASELINE = [
    ("페이지", ["wagtailcore_page"], 31),
    ("이미지", ["wagtailimages_image"], 37),
    ("블로그", ["blog_blogpage"], 6),
    ("빵", ["breads_breadpage"], 11),
    ("매장", ["locations_locationpage"], 6),
    ("태그", ["taggit_tag"], 13),
    ("문의", ["wagtailforms_formsubmission"], 1),
    ("검색 기록", ["wagtailsearch_query", "wagtailsearchpromotions_query"], 3),
    ("일별 hits", ["wagtailsearch_querydailyhits", "wagtailsearchpromotions_querydailyhits"], 3),
]

SKILLS_EXPECTED = ["feature-tests", "analyze-cause", "fix-issue", "review-diff",
                   "upgrade-wagtail", "diagnosing-bugs", "code-review"]
SKILLS_COPIED_VERBATIM = ["upgrade-wagtail", "diagnosing-bugs", "code-review"]
CLAUDE_SECTIONS = ["## 목표", "## 실행 명령", "## 폴더 규칙", "## 공통 규칙", "## 보고 형식"]
CONTRACT_SECTIONS = ["## 목표", "## 유지할 기능", "## 완료 기준", "## 변경 범위", "## 하지 말 것"]

results = []


def utf8_stdout():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def report(name, status, message):
    results.append(status)
    print(f"[{name}] {status} — {message}")


def run(args, timeout=1800):
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    r = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=timeout, env=env)
    return r.returncode, (r.stdout or ""), (r.stderr or "")


def git(*args):
    return run(["git", *args])


def tag_exists(tag):
    code, out, _ = git("tag", "-l", tag)
    return code == 0 and out.strip() == tag


def venv_python(venv):
    win = ROOT / venv / "Scripts" / "python.exe"
    return win if win.exists() else ROOT / venv / "bin" / "python"


def tail(text, n=15):
    lines = [l for l in text.rstrip().splitlines() if l.strip()]
    return "\n".join("    " + l for l in lines[-n:])


# ---------------------------------------------------------------- 환경 검사

def check_versions(venv, py):
    code, out, err = run([str(py), "-c",
                          "import sys, django, wagtail; "
                          "print(sys.version.split()[0], django.get_version(), wagtail.__version__)"])
    if code != 0:
        report("판", "FAIL", f"{venv}에서 django · wagtail을 import하지 못했다\n{tail(err, 5)}")
        return
    pyv, djv, wtv = out.split()
    found = f"Python {pyv} · Django {djv} · Wagtail {wtv}"
    want = VERSIONS.get(venv)
    if not want:
        report("판", "정보", f"{venv}: {found} (기준이 정해진 환경이 아니다)")
        return

    def matches(actual, rule):  # "6.1." = 6.1 · 6.1.x 아무거나(첫 판은 "6.1"로 나온다), 그 밖은 정확히 같아야 한다
        if rule.endswith("."):
            return actual == rule[:-1] or actual.startswith(rule)
        return actual == rule

    def shown(rule):
        return rule + "x" if rule.endswith(".") else rule

    ok = matches(pyv, want["python"]) and matches(djv, want["django"]) and matches(wtv, want["wagtail"])
    target = f"Python {shown(want['python'])} · Django {shown(want['django'])} · Wagtail {shown(want['wagtail'])}"
    report("판", "PASS" if ok else "FAIL", f"{venv}: {found} (기준 {target})")


def check_django(py):
    code, out, err = run([str(py), "manage.py", "check"])
    report("점검", "PASS" if code == 0 else "FAIL",
           "manage.py check 문제 없음" if code == 0 else f"manage.py check 실패\n{tail(out + err)}")


def check_migrations(py):
    code, out, err = run([str(py), "manage.py", "makemigrations", "--check", "--dry-run"])
    if code == 0:
        report("마이그레이션", "PASS", "makemigrations --check --dry-run 변경 없음")
    else:
        report("마이그레이션", "FAIL", f"만들어지지 않은 마이그레이션이 있다\n{tail(out + err)}")


def count_test_defs_worktree():
    total = 0
    for f in (ROOT / "tests").rglob("*.py"):
        total += len(re.findall(r"^\s*def test_", f.read_text(encoding="utf-8", errors="replace"), re.M))
    return total


def count_test_defs_at(tag):
    code, out, _ = git("grep", "-c", r"def test_", tag, "--", "tests")
    if code not in (0, 1):
        return None
    return sum(int(line.rsplit(":", 1)[1]) for line in out.splitlines() if ":" in line)


def check_tests(py):
    test_files = list((ROOT / "tests").glob("test_*.py")) if (ROOT / "tests").exists() else []
    has_base = tag_exists(BASE_TAG)
    if not test_files:
        if has_base:
            report("테스트", "FAIL", f"태그 {BASE_TAG}가 있는데 tests/test_*.py가 없다")
        else:
            report("테스트", "대기", "tests/test_*.py가 아직 없다 (단계 2 기능 고정에서 만든다)")
        return
    code, out, err = run([str(py), "manage.py", "test", "tests", "--noinput", "-v", "2"])
    text = out + err
    ran = re.search(r"Ran (\d+) tests?", text)
    n = int(ran.group(1)) if ran else 0
    skipped = sum(int(x) for x in re.findall(r"skipped=(\d+)", text))
    failures = sum(int(x) for x in re.findall(r"failures=(\d+)", text))
    errors = sum(int(x) for x in re.findall(r"errors=(\d+)", text))
    passed = n - skipped - failures - errors
    summary = f"{n}개 중 {passed}개 통과 · 실패 {failures} · 오류 {errors} · skip {skipped}"
    ok = code == 0 and n > 0 and skipped == 0
    report("테스트", "PASS" if ok else "FAIL", summary if ok else f"{summary}\n{tail(text, 25)}")

    now = count_test_defs_worktree()
    if has_base:
        base = count_test_defs_at(BASE_TAG)
        if base is None:
            report("테스트 수", "FAIL", f"태그 {BASE_TAG}의 테스트 수를 세지 못했다")
        else:
            report("테스트 수", "PASS" if now >= base else "FAIL",
                   f"def test_ {BASE_TAG} {base}개 → 지금 {now}개")
    else:
        report("테스트 수", "대기", f"def test_ 지금 {now}개 (태그 {BASE_TAG}를 단 뒤 비교한다)")


def changed_paths(tag, paths):
    """tag와 지금 작업 트리(커밋 안 한 변경 포함) 사이에 바뀐 파일 + 추적 안 되는 새 파일."""
    _, diff, _ = git("diff", "--name-only", tag, "--", *paths)
    _, new, _ = git("ls-files", "--others", "--exclude-standard", "--", *paths)
    return sorted(set(diff.split()) | set(new.split()))


def check_scope():
    msgs, bad = [], []
    if tag_exists(LEGACY_TAG):
        ch = changed_paths(LEGACY_TAG, PROTECTED_ALWAYS)
        bad += ch
        msgs.append(f"fixtures = {LEGACY_TAG}" if not ch else f"fixtures 바뀜 {len(ch)}개")
    else:
        bad.append(f"(태그 {LEGACY_TAG} 없음)")
    if tag_exists(BASE_TAG):
        ch = changed_paths(BASE_TAG, PROTECTED_AFTER_BASE)
        bad += ch
        msgs.append(f"tests/ = {BASE_TAG}" if not ch else f"tests/ 바뀜 {len(ch)}개")
        status = "FAIL" if bad else "PASS"
    else:
        msgs.append(f"tests/는 태그 {BASE_TAG} 뒤에 비교")
        status = "FAIL" if bad else "대기"
    detail = ("\n" + "\n".join("    " + p for p in bad[:20])) if bad else ""
    report("범위", status, " · ".join(msgs) + detail)


def check_data():
    db = ROOT / "bakerydemodb"
    if not db.exists():
        report("데이터", "FAIL", "bakerydemodb가 없다")
        return
    con = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)
    try:
        tables = {r[0] for r in con.execute("select name from sqlite_master where type='table'")}
        parts, ok = [], True
        for label, candidates, want in DATA_BASELINE:
            table = next((t for t in candidates if t in tables), None)
            if table is None:
                parts.append(f"{label} 표 없음")
                ok = False
                continue
            got = con.execute(f'select count(*) from "{table}"').fetchone()[0]
            parts.append(f"{label} {got}={want}" if got == want else f"{label} {got}≠{want}")
            ok = ok and got == want
    finally:
        con.close()
    report("데이터", "PASS" if ok else "FAIL", " · ".join(parts))


def check_git(final):
    _, out, _ = git("status", "--porcelain")
    lines = [l for l in out.splitlines() if l.strip()]
    if not lines:
        report("git", "PASS", "남은 변경 없음")
    else:
        report("git", "FAIL" if final else "정보",
               f"남은 변경 {len(lines)}개" + ("\n" + "\n".join("    " + l for l in lines[:15]) if final else ""))


# ---------------------------------------------------------------- 하네스 점검

def has_sections(path, sections):
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8")
    return [s for s in sections if s not in text]


def check_harness():
    missing = has_sections(ROOT / "CLAUDE.md", CLAUDE_SECTIONS)
    report("CLAUDE.md", "FAIL" if missing is None or missing else "PASS",
           "없다" if missing is None else (f"빠진 절: {', '.join(missing)}" if missing else "다섯 절이 있다"))

    try:
        shared = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        perms = shared.get("permissions", {})
        deny, ask, allow = perms.get("deny", []), perms.get("ask", []), perms.get("allow", [])
        need_deny = ["Edit(/tests/expected/**)", "Write(/tests/expected/**)", "Edit(/bakerydemo/base/fixtures/**)",
                     "Edit(/.venv/**)", "Bash(git push*)", "PowerShell(git push*)",
                     "Bash(git commit --amend*)", "Bash(git reset --hard*)"]
        need_ask = ["Bash(git commit*)", "PowerShell(git commit*)", "Bash(git tag*)", "PowerShell(git tag*)"]
        lack = [f"deny {r}" for r in need_deny if r not in deny] + [f"ask {r}" for r in need_ask if r not in ask]
        loose = [r for r in allow if r.startswith(("Bash(git commit", "PowerShell(git commit", "Bash(git push", "PowerShell(git push"))]
        lack += [f"allow에 있으면 안 됨 {r}" for r in loose]
        report("권한", "FAIL" if lack else "PASS",
               "; ".join(lack) if lack else
               f"deny {len(deny)}개 (기대값 · fixtures · .venv · push · amend 포함), ask {len(ask)}개 (커밋 · 태그는 매번 확인)")
    except (OSError, ValueError) as e:
        report("권한", "FAIL", f".claude/settings.json을 읽지 못했다: {e}")

    local = ROOT / ".claude" / "settings.local.json"
    if local.exists():
        try:
            json.loads(local.read_text(encoding="utf-8"))
            ignored = git("check-ignore", "-q", ".claude/settings.local.json")[0] == 0
            report("권한(이 PC)", "PASS" if ignored else "FAIL",
                   "settings.local.json이 읽히고 git이 무시한다" if ignored else "settings.local.json을 git이 무시하지 않는다")
        except ValueError as e:
            report("권한(이 PC)", "FAIL", f"settings.local.json JSON 오류: {e}")
    else:
        report("권한(이 PC)", "정보", "settings.local.json 없음")

    skills_dir = ROOT / ".claude" / "skills"
    found = sorted(p.parent.name for p in skills_dir.glob("*/SKILL.md")) if skills_dir.exists() else []
    lack = [s for s in SKILLS_EXPECTED if s not in found]
    wrong_name = []
    for s in found:
        head = (skills_dir / s / "SKILL.md").read_text(encoding="utf-8")[:400]
        m = re.search(r"^name:\s*(\S+)", head, re.M)
        if not m or m.group(1) != s:
            wrong_name.append(s)
    status = "FAIL" if lack or wrong_name else "PASS"
    msg = f"{len(found)}개: {', '.join(found)}"
    if lack:
        msg += f" · 빠짐: {', '.join(lack)}"
    if wrong_name:
        msg += f" · 폴더 이름과 name이 다름: {', '.join(wrong_name)}"
    report("스킬", status, msg)

    if OPTIONAL_SKILLS.exists():
        diff = []
        for s in SKILLS_COPIED_VERBATIM:
            src, dst = OPTIONAL_SKILLS / s, skills_dir / s
            if not dst.exists():
                continue
            cmp = filecmp.dircmp(src, dst)
            stack = [cmp]
            while stack:
                c = stack.pop()
                if c.left_only or c.right_only or c.diff_files or c.funny_files:
                    diff.append(s)
                    break
                stack.extend(c.subdirs.values())
        lic = (ROOT / ".claude" / "LICENSE-mattpocock-skills.txt").exists()
        report("스킬 고정본", "FAIL" if diff or not lic else "PASS",
               ("고정본과 다름: " + ", ".join(diff) if diff else "공개 스킬이 고정본과 같다")
               + ("" if lic else " · LICENSE-mattpocock-skills.txt 없음"))

    missing = has_sections(ROOT / "harness" / "CONTRACT.md", CONTRACT_SECTIONS)
    report("검증 기준", "FAIL" if missing is None or missing else "PASS",
           "harness/CONTRACT.md 없다" if missing is None else (f"빠진 절: {', '.join(missing)}" if missing else "다섯 절이 있다"))

    must_ignore = [".venv/", ".venv312/", "bakerydemodb", "bakerydemo/collect_static/", ".claude/settings.local.json"]
    not_ignored = [p for p in must_ignore if git("check-ignore", "-q", "--no-index", p)[0] != 0]
    report("gitignore", "FAIL" if not_ignored else "PASS",
           f"무시되지 않는 셋업 파일: {', '.join(not_ignored)}" if not_ignored else "가상환경 · DB · 정적 수집 · 이 PC 권한을 git이 무시한다")

    tags = [t for t in (LEGACY_TAG, "harness", BASE_TAG, "upgraded") if tag_exists(t)]
    report("태그", "PASS" if LEGACY_TAG in tags else "FAIL", "있는 기준점 태그: " + (", ".join(tags) or "없음"))

    py = venv_python(".venv")
    if py.exists():
        check_versions(".venv", py)
    else:
        report("판", "FAIL", "원본 .venv가 없다")


# ---------------------------------------------------------------- 진입점

def main():
    utf8_stdout()
    ap = argparse.ArgumentParser(description="bakerydemo 올리기 검사 (harness/CONTRACT.md)")
    ap.add_argument("mode", nargs="?", choices=["harness"], help="harness = 하네스 점검")
    ap.add_argument("--venv", default=".venv312", help="검사할 가상환경 폴더 (.venv 또는 .venv312)")
    ap.add_argument("--db", action="store_true", help="실제 DB(bakerydemodb) 행 수를 기준선과 비교")
    ap.add_argument("--final", action="store_true", help="git에 남은 변경이 있으면 FAIL")
    ap.add_argument("--no-tests", action="store_true", help="테스트를 돌리지 않는다 (빠른 확인)")
    a = ap.parse_args()

    if a.mode == "harness":
        print("하네스 점검")
        check_harness()
    else:
        py = venv_python(a.venv)
        print(f"검사 — {a.venv} ({py.relative_to(ROOT) if py.exists() else '없음'})")
        if not py.exists():
            report("판", "FAIL", f"{a.venv}가 없다")
        else:
            check_versions(a.venv, py)
            check_django(py)
            check_migrations(py)
            if a.no_tests:
                report("테스트", "대기", "--no-tests로 건너뜀")
            else:
                check_tests(py)
        check_scope()
        if a.db:
            check_data()
        check_git(a.final)

    n_pass, n_fail, n_wait = results.count("PASS"), results.count("FAIL"), results.count("대기")
    print(f"[결과] PASS {n_pass} · FAIL {n_fail} · 대기 {n_wait}")
    sys.exit(1 if n_fail else 0)


if __name__ == "__main__":
    main()
