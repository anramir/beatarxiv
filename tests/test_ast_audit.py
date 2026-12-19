"""Unit tests for the static AST verifier allow-list gate (`scripts/ast_audit.py`)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import ast_audit  # noqa: E402


def test_repo_verifiers_pass_ast_audit() -> None:
    verifiers = ast_audit.discover_verifiers(REPO_ROOT)
    assert verifiers, "expected at least one verifier under papers/*/verify.py"
    findings = ast_audit.audit_paths(verifiers)
    assert findings == [], "\n".join(f.format(REPO_ROOT) for f in findings)


def test_valid_pure_math_verifier_passes() -> None:
    source = """
from __future__ import annotations

import argparse
import collections
import decimal
import fractions
import hashlib
import itertools
import json
import math
import pathlib
import sys
from typing import Any


def load(path: pathlib.Path) -> Any:
    with open(path, "rb") as fh:
        raw = fh.read()
    with path.open("rb") as fh2:
        _ = fh2.read()
    text = raw.decode("utf-8").replace("a", "b")
    return json.loads(text)


def main() -> int:
    _ = (argparse, collections, decimal, fractions, hashlib, itertools, math, sys.stderr)
    return 0
"""
    assert ast_audit.audit_source(source, Path("papers/demo/verify.py")) == []


@pytest.mark.parametrize(
    ("label", "snippet", "expected_rule"),
    [
        ("import os", "import os\n", "forbidden-import"),
        ("import subprocess", "import subprocess\n", "forbidden-import"),
        ("import urllib.request", "import urllib.request\n", "forbidden-import"),
        ("from socket import socket", "from socket import socket\n", "forbidden-import"),
        ("from importlib import import_module", "from importlib import import_module\n", "forbidden-import"),
        ("import builtins", "import builtins\n", "forbidden-import"),
        ("relative import", "from . import helper\n", "relative-import"),
        ("eval call", "x = eval('1 + 1')\n", "forbidden-builtin"),
        ("exec call", "exec('x = 1')\n", "forbidden-builtin"),
        ("compile call", "compile('x = 1', '<x>', 'exec')\n", "forbidden-builtin"),
        ("__import__ call", "__import__('os')\n", "forbidden-builtin"),
        ("eval alias", "f = eval\nf('1')\n", "forbidden-builtin"),
        ("globals call", "g = globals()\n", "forbidden-builtin"),
        ("assert statement", "assert x == 1\n", "forbidden-assert"),
        ("Path.write_text", "from pathlib import Path\nPath('out.txt').write_text('x')\n", "forbidden-write"),
        ("Path.write_bytes", "from pathlib import Path\nPath('out.bin').write_bytes(b'x')\n", "forbidden-write"),
        ("Path.unlink", "from pathlib import Path\nPath('out.txt').unlink()\n", "forbidden-write"),
        ("Path.mkdir", "from pathlib import Path\nPath('out').mkdir()\n", "forbidden-write"),
        ("open write mode", "open('out.txt', 'w')\n", "forbidden-write"),
        ("open append mode", "open('out.txt', mode='a')\n", "forbidden-write"),
        ("open r+ mode", "open('out.txt', 'r+')\n", "forbidden-write"),
        ("open dynamic mode", "m = 'w'\nopen('out.txt', m)\n", "forbidden-write"),
        ("Path.open write mode", "from pathlib import Path\nPath('out.txt').open('wb')\n", "forbidden-write"),
        ("sys.modules access", "import sys\n_ = sys.modules['os']\n", "forbidden-sys-attr"),
        ("aliased sys.modules access", "def f():\n    return s.modules\nimport sys as s\n", "forbidden-sys-attr"),
        ("dunder subclasses escape", "().__class__.__subclasses__()\n", "forbidden-dunder"),
    ],
)
def test_ast_audit_rejects_disallowed_constructs(
    label: str, snippet: str, expected_rule: str
) -> None:
    findings = ast_audit.audit_source(snippet, Path("papers/bad/verify.py"))
    assert findings, f"expected violation for {label}"
    assert any(f.rule == expected_rule for f in findings), (
        f"expected rule {expected_rule!r} for {label}, got {findings}"
    )


def test_ast_audit_cli_exit_codes(tmp_path: Path) -> None:
    bad = tmp_path / "verify.py"
    bad.write_text("import subprocess\n", encoding="utf-8")
    proc_bad = subprocess.run(
        [sys.executable, "-I", "-B", str(REPO_ROOT / "scripts" / "ast_audit.py"), str(bad)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc_bad.returncode == 1
    assert "forbidden-import" in proc_bad.stderr

    good = tmp_path / "verify_ok.py"
    good.write_text("import json\nimport math\n", encoding="utf-8")
    proc_good = subprocess.run(
        [sys.executable, "-I", "-B", str(REPO_ROOT / "scripts" / "ast_audit.py"), str(good)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc_good.returncode == 0


def test_ci_workflow_runs_ast_audit_and_docker_sandbox() -> None:
    ci_text = (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    ast_idx = ci_text.find("scripts/ast_audit.py")
    val_idx = ci_text.find("scripts/validate.py --verifiers")
    assert ast_idx != -1 and val_idx != -1
    assert ast_idx < val_idx, "AST audit must run before verifier execution"
    assert "--network=none" in ci_text
    assert "--read-only" in ci_text
    assert "--cap-drop=ALL" in ci_text
    assert "--security-opt=no-new-privileges" in ci_text
    assert (REPO_ROOT / "scripts" / "sandbox_verify.sh").is_file()
