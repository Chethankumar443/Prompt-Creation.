#!/usr/bin/env python3
"""Deterministic verification gate for standalone prompt-translator v1.1."""

from __future__ import annotations

import ast
import os
import py_compile
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "src"
TESTS_DIR = ROOT / "tests"


def main() -> int:
    """Run compile, AST typing/hygiene, unittest, and CLI smoke test."""
    py_files = sorted(list(SRC_DIR.rglob("*.py")) + list(TESTS_DIR.rglob("*.py")))
    for path in py_files:
        py_compile.compile(str(path), doraise=True)
    print(f"[PASS] py_compile checked {len(py_files)} files")

    violations: list[str] = []
    for path in sorted(SRC_DIR.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler) and node.type is None:
                violations.append(f"{path.name}:{node.lineno}: bare except forbidden")
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not node.name.startswith("_") and node.returns is None:
                    violations.append(f"{path.name}:{node.lineno}: `{node.name}` missing return type")
    if violations:
        for v in violations:
            print(f"[FAIL] {v}")
        return 1
    print("[PASS] AST static typing & hygiene gate")

    env = os.environ.copy()
    env["PYTHONPATH"] = str(SRC_DIR)
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(TESTS_DIR), "-v"],
        cwd=str(ROOT),
        env=env,
        check=False,
    )
    if proc.returncode != 0:
        return proc.returncode

    smoke = subprocess.run(
        [
            sys.executable,
            "-m",
            "prompt_translator",
            "translate",
            "--role",
            "frontend",
            "--prompt",
            "smooth scroll reveal with frosted glass",
            "--no-log",
            "--json",
        ],
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if smoke.returncode != 0 or "Glassmorphism" not in smoke.stdout:
        print(f"[FAIL] CLI smoke failed: {smoke.stdout}\n{smoke.stderr}")
        return 1
    print("[PASS] CLI translate smoke check")
    print("\nPROMPT-TRANSLATOR VERIFICATION PASSED (exit 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
