#!/usr/bin/env python3
"""Static hygiene gate for public MIT repository AFK-surf/pion-auth.

Checks:
1. Required root files exist (README.md, LICENSE, TOOLCHAIN, TOOLCHAIN.sha256).
2. Zero personal absolute paths (/(Users|home)/, C:\\Users\\) across source, docs,
   scripts, and optional git commit range (--commits).
3. Zero `debug_assert` in `.pion` files (use explicit `require(cond, msg)`).
4. Root `pion.lock` stays pure headless library (no `host`, `film`, or `invar` deps).
"""

import argparse
import os
import re
import subprocess
import sys

PERSONAL_PATH_PATTERNS = [
    (r"(?<![A-Za-z0-9_])/(?:Users|home)/[A-Za-z0-9._-]+", "personal Unix home path"),
    (r"[A-Za-z]:\\Users\\[A-Za-z0-9._-]+", "personal Windows home path"),
]

DEBUG_ASSERT_RE = re.compile(r"\bdebug_assert\b")
LOCK_PKG_NAME_RE = re.compile(r'^\s*name\s*=\s*"([^"]+)"\s*$')

REQUIRED_ROOT_FILES = ("README.md", "LICENSE", "TOOLCHAIN", "TOOLCHAIN.sha256")
FORBIDDEN_ROOT_LOCK_PKGS = frozenset({"host", "film", "invar", "ui", "view"})

SKIP_DIRS = {".git", ".pion", "out", "__pycache__"}
SKIP_FILES = {"check-hygiene.py", "pion.lock"}
BINARY_EXTS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".mp4",
    ".bundle",
    ".gz",
    ".tar",
    ".wasm",
    ".o",
    ".a",
}


def check_text(label: str, text: str, check_debug_assert: bool) -> list[str]:
    errors: list[str] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for pat, desc in PERSONAL_PATH_PATTERNS:
            if re.search(pat, line):
                errors.append(f"{label}:{lineno}: forbidden {desc}")
        if check_debug_assert and DEBUG_ASSERT_RE.search(line):
            errors.append(
                f"{label}:{lineno}: `debug_assert` is forbidden; use explicit `require(cond, msg)`"
            )
    return errors


def check_root_lock(root: str) -> list[str]:
    lock_path = os.path.join(root, "pion.lock")
    if not os.path.isfile(lock_path):
        return ["pion.lock: missing root lockfile"]
    errors: list[str] = []
    with open(lock_path, "r", encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            m = LOCK_PKG_NAME_RE.match(line)
            if m and m.group(1) in FORBIDDEN_ROOT_LOCK_PKGS:
                errors.append(
                    f"pion.lock:{lineno}: root workspace must not depend on `{m.group(1)}`"
                )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".", help="Repository root directory")
    parser.add_argument(
        "--commits", default="", help="Optional git revision range to check commit messages"
    )
    args = parser.parse_args()

    root = os.path.abspath(args.root)
    errors: list[str] = []

    for req in REQUIRED_ROOT_FILES:
        if not os.path.isfile(os.path.join(root, req)):
            errors.append(f"{req}: required repository file is missing")

    errors.extend(check_root_lock(root))

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in sorted(filenames):
            if fn in SKIP_FILES:
                continue
            ext = os.path.splitext(fn)[1].lower()
            if ext in BINARY_EXTS:
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root)
            try:
                with open(full, "r", encoding="utf-8") as f:
                    content = f.read()
            except (UnicodeDecodeError, OSError):
                continue
            errors.extend(check_text(rel, content, check_debug_assert=(ext == ".pion")))

    if args.commits:
        res = subprocess.run(
            ["git", "-C", root, "log", "--format=%H%n%B", args.commits],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0:
            errors.extend(
                check_text(f"git-log({args.commits})", res.stdout, check_debug_assert=False)
            )

    if errors:
        for err in errors:
            print(f"HYGIENE FAIL: {err}", file=sys.stderr)
        return 1

    print("hygiene: ok (0 personal paths, 0 debug_assert, pure root lockfile)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
