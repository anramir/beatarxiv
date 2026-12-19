#!/usr/bin/env python3
"""Static AST allow-list audit for BeatArXiv verifiers (`papers/*/verify.py`).

Runs *before* any verifier executes (zero third-party dependencies, Python 3.10+
stdlib only). Enforces a strict pure-math/data/CLI stdlib import allow-list and
rejects dangerous builtins, dynamic code execution, `assert` statements (which
are stripped under `python3 -O`), and obvious filesystem write calls.
"""

from __future__ import annotations

import argparse
import ast
import sys
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

ALLOWED_IMPORTS: frozenset[str] = frozenset({
    "__future__",
    "argparse",
    "array",
    "base64",
    "bisect",
    "cmath",
    "collections",
    "copy",
    "csv",
    "dataclasses",
    "decimal",
    "enum",
    "fractions",
    "functools",
    "hashlib",
    "heapq",
    "itertools",
    "json",
    "math",
    "numbers",
    "operator",
    "pathlib",
    "re",
    "statistics",
    "string",
    "struct",
    "sys",
    "typing",
    "zlib",
})

FORBIDDEN_CALL_NAMES: frozenset[str] = frozenset({
    "__import__",
    "breakpoint",
    "compile",
    "eval",
    "exec",
    "globals",
    "input",
    "locals",
    "vars",
})

FORBIDDEN_NAME_LOADS: frozenset[str] = frozenset({
    "__builtins__",
    "__import__",
    "breakpoint",
    "compile",
    "eval",
    "exec",
})

FORBIDDEN_DUNDER_ATTRS: frozenset[str] = frozenset({
    "__builtins__",
    "__closure__",
    "__code__",
    "__globals__",
    "__import__",
    "__loader__",
    "__subclasses__",
})

FORBIDDEN_SYS_ATTRS: frozenset[str] = frozenset({
    "_current_frames",
    "_getframe",
    "addaudithook",
    "audit",
    "meta_path",
    "modules",
    "path_hooks",
    "path_importer_cache",
    "setprofile",
    "settrace",
})

FORBIDDEN_WRITE_METHODS: frozenset[str] = frozenset({
    "chmod",
    "hardlink_to",
    "lchmod",
    "mkdir",
    "rmdir",
    "symlink_to",
    "touch",
    "unlink",
    "write_bytes",
    "write_text",
})

READ_ONLY_MODE_CHARS: frozenset[str] = frozenset({"r", "b", "t"})


@dataclass(frozen=True)
class AuditFinding:
    path: Path
    lineno: int
    col: int
    rule: str
    message: str

    def format(self, root: Path | None = None) -> str:
        display = self.path
        if root is not None:
            try:
                display = self.path.resolve().relative_to(root.resolve())
            except ValueError:
                display = self.path
        return f"{display}:{self.lineno}: [{self.rule}] {self.message}"


class _VerifierAuditor(ast.NodeVisitor):
    def __init__(self, path: Path, tree: ast.AST) -> None:
        self.path = path
        self.findings: list[AuditFinding] = []
        self._sys_aliases: set[str] = {"sys"}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "sys":
                        self._sys_aliases.add(alias.asname or "sys")
        self._checked_call_funcs: set[int] = set()

    def _add(self, node: ast.AST, rule: str, message: str) -> None:
        self.findings.append(
            AuditFinding(
                path=self.path,
                lineno=getattr(node, "lineno", 1),
                col=getattr(node, "col_offset", 0),
                rule=rule,
                message=message,
            )
        )

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            top = alias.name.split(".", 1)[0]
            if top not in ALLOWED_IMPORTS:
                self._add(
                    node,
                    "forbidden-import",
                    f"import {alias.name!r} is not in the verifier stdlib allow-list",
                )
            elif alias.name == "sys":
                self._sys_aliases.add(alias.asname or "sys")
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.level > 0:
            self._add(node, "relative-import", "relative imports are forbidden in verifiers")
            return
        module = node.module or ""
        top = module.split(".", 1)[0]
        if top not in ALLOWED_IMPORTS:
            self._add(
                node,
                "forbidden-import",
                f"from {module!r} import ... is not in the verifier stdlib allow-list",
            )
        elif top == "sys":
            for alias in node.names:
                if alias.name == "*" or alias.name in FORBIDDEN_SYS_ATTRS:
                    self._add(
                        node,
                        "forbidden-sys-attr",
                        f"importing {alias.name!r} from 'sys' is forbidden",
                    )
        self.generic_visit(node)

    def visit_Assert(self, node: ast.Assert) -> None:
        self._add(
            node,
            "forbidden-assert",
            "assert statements are forbidden (verifiers run under python3 -O)",
        )
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        func = node.func
        if isinstance(func, ast.Name):
            if func.id in FORBIDDEN_CALL_NAMES:
                self._checked_call_funcs.add(id(func))
                self._add(
                    node,
                    "forbidden-builtin",
                    f"call to {func.id}() is forbidden in verifiers",
                )
            elif func.id == "open":
                self._check_open_call(node, "open")
        elif isinstance(func, ast.Attribute):
            if func.attr in FORBIDDEN_WRITE_METHODS:
                self._add(
                    node,
                    "forbidden-write",
                    f"filesystem write/mutation call .{func.attr}() is forbidden in verifiers",
                )
            elif func.attr == "open":
                self._check_open_call(node, ".open")
        self.generic_visit(node)

    def visit_Name(self, node: ast.Name) -> None:
        if (
            isinstance(node.ctx, ast.Load)
            and id(node) not in self._checked_call_funcs
            and node.id in FORBIDDEN_NAME_LOADS
        ):
            self._add(
                node,
                "forbidden-builtin",
                f"reference to {node.id!r} is forbidden in verifiers",
            )
        self.generic_visit(node)

    def visit_Attribute(self, node: ast.Attribute) -> None:
        if node.attr in FORBIDDEN_DUNDER_ATTRS:
            self._add(
                node,
                "forbidden-dunder",
                f"attribute access .{node.attr} is forbidden in verifiers",
            )
        elif (
            isinstance(node.value, ast.Name)
            and node.value.id in self._sys_aliases
            and node.attr in FORBIDDEN_SYS_ATTRS
        ):
            self._add(
                node,
                "forbidden-sys-attr",
                f"access to {node.value.id}.{node.attr} is forbidden in verifiers",
            )
        self.generic_visit(node)

    def _check_open_call(self, node: ast.Call, label: str) -> None:
        mode_node: ast.AST | None = None
        if label == "open":
            if len(node.args) >= 2:
                mode_node = node.args[1]
        else:
            # Path.open(mode='r', ...)
            if len(node.args) >= 1:
                mode_node = node.args[0]

        for kw in node.keywords:
            if kw.arg is None:
                self._add(
                    node,
                    "forbidden-write",
                    f"{label}(**kwargs) is forbidden; pass an explicit read-only mode",
                )
                return
            if kw.arg == "mode":
                mode_node = kw.value

        if mode_node is None:
            return  # Default mode is 'r' (read-only).

        if not isinstance(mode_node, ast.Constant) or not isinstance(mode_node.value, str):
            self._add(
                node,
                "forbidden-write",
                f"{label}() mode must be a read-only string literal",
            )
            return

        mode = mode_node.value
        if not mode or not (set(mode) <= READ_ONLY_MODE_CHARS):
            self._add(
                node,
                "forbidden-write",
                f"{label}() with non-read-only mode {mode!r} is forbidden in verifiers",
            )


def audit_source(source: str, path: Path) -> list[AuditFinding]:
    """Statically audit verifier Python source text without executing it."""
    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as exc:
        return [
            AuditFinding(
                path=path,
                lineno=exc.lineno or 1,
                col=exc.offset or 0,
                rule="syntax-error",
                message=exc.msg or "invalid Python syntax",
            )
        ]

    auditor = _VerifierAuditor(path, tree)
    auditor.visit(tree)
    auditor.findings.sort(key=lambda f: (f.lineno, f.col, f.rule))
    return auditor.findings


def audit_file(path: Path) -> list[AuditFinding]:
    """Read and statically audit a single Python verifier file."""
    try:
        source = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [AuditFinding(path=path, lineno=1, col=0, rule="read-error", message=str(exc))]
    return audit_source(source, path)


def discover_verifiers(root: Path = REPO_ROOT) -> list[Path]:
    """Return sorted `papers/*/verify.py` paths under `root`."""
    papers_dir = root / "papers"
    if not papers_dir.is_dir():
        return []
    return sorted(p for p in papers_dir.glob("*/verify.py") if p.is_file())


def audit_paths(paths: list[Path]) -> list[AuditFinding]:
    """Audit all given verifier paths and return all findings."""
    findings: list[AuditFinding] = []
    for path in paths:
        findings.extend(audit_file(path))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=REPO_ROOT,
        help="Repository root used when discovering papers/*/verify.py (default: repo root).",
    )
    parser.add_argument(
        "paths",
        nargs="*",
        type=Path,
        help="Specific verifier file(s) to audit; defaults to all papers/*/verify.py under --root.",
    )
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if args.paths:
        targets = [p if p.is_absolute() else (Path.cwd() / p) for p in args.paths]
    else:
        targets = discover_verifiers(root)
        if not targets:
            print(f"AST AUDIT FAILED: no verifiers found under {root / 'papers'}", file=sys.stderr)
            return 1

    findings = audit_paths(targets)
    if findings:
        print(f"AST AUDIT FAILED ({len(findings)} violation(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding.format(root=root)}", file=sys.stderr)
        return 1

    print(f"OK: AST audit passed for {len(targets)} verifier(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
