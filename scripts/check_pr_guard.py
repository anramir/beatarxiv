#!/usr/bin/env python3
"""Zero-trust PR guard for BeatArXiv.

CI runs this file from the protected base commit, never from the PR checkout.
It uses an allow-list: an outside PR may only touch the paths listed below,
and may not change the contract fields of existing papers.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

# Stable GitHub account IDs for queelius and piiiico, respectively.
MAINTAINER_IDS = frozenset({"1896674", "264682515"})
SLUG = r"[a-z0-9][a-z0-9-]{2,63}"
FILE = r"[A-Za-z0-9_.-]+"

# Paths an outside PR may add or modify in any paper folder.
ALLOW_ANY_PAPER = [
    re.compile(rf"^papers/{SLUG}/paper\.json\Z"),
    re.compile(rf"^papers/{SLUG}/README\.md\Z"),
    re.compile(r"^CONTRIBUTORS\.md\Z"),
]
# Paths allowed only inside a papers/<id>/ folder that does not exist on the base/merge-base.
ALLOW_NEW_PAPER = [
    re.compile(rf"^papers/{SLUG}/verify\.py\Z"),
    re.compile(rf"^papers/{SLUG}/data/{FILE}\.json\Z"),
]
# Files an outside PR may add (status A) but never modify (append-only witnesses & registries).
ALLOW_NEW_FILE = [
    re.compile(rf"^papers/{SLUG}/submissions/{FILE}\.json\Z"),
    re.compile(rf"^families/{SLUG}\.json\Z"),
]

# Fields of an existing paper.json that outside PRs must not change (dotted paths).
PROTECTED_PAPER_FIELDS = (
    "arxiv_id",
    "arxiv_url",
    "primary_doi",
    "title",
    "authors",
    "published_date",
    "verification",
    "non_claims",
    "bound.paper_baseline",
    "bound.direction",
    "bound.metric_name",
    "problem",
    "aliases",
    "scouted_by",
    "formalized_by",
    "audited_by",
    # The other side of the bound, and whether the problem is settled.
    "bound.opposite_bound",
    "bound.opposite_bound_label",
    "bound.known_exact",
    # Maintainer-vetted author commentary.
    "author_note",
)
# Record lists on an existing paper.json that outside PRs may only append to verbatim.
APPEND_ONLY_RECORD_FIELDS = (
    "verified_improvements",
    "literature_records",
)
# `status` moves between "open" and "beaten" with the records (see derive_frontier in
# validate.py), so it is not locked as a whole. "closed" is the exception: nothing derives
# it, so an outside PR may neither set it nor clear it on an existing paper.
CLOSED_STATUS = "closed"
REGULAR_FILE_MODE = "100644"


def _git(repo: Path, *args: str) -> str:
    proc = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True)
    return proc.stdout


def _merge_base(repo: Path, base_sha: str, head_sha: str) -> str:
    """Return git merge-base(base_sha, head_sha), falling back to base_sha if unavailable."""
    proc = subprocess.run(
        ["git", "merge-base", base_sha, head_sha],
        cwd=repo, capture_output=True, text=True,
    )
    if proc.returncode == 0 and proc.stdout.strip():
        return proc.stdout.strip()
    return base_sha


def _no_dup_pairs(pairs: list[tuple[str, object]]) -> dict:
    obj: dict = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"duplicate JSON key {k!r}")
        obj[k] = v
    return obj


def _json_exact_equal(a, b) -> bool:
    """Strict structural equality distinguishing bool from int and int from float."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_json_exact_equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(_json_exact_equal(x, y) for x, y in zip(a, b))
    return a == b


def _dotted(doc: dict, path: str):
    cur = doc
    for part in path.split("."):
        if not isinstance(cur, dict):
            return None
        cur = cur.get(part)
    return cur


def _read_json_doc(repo: Path, rev: str, rel_path: str) -> tuple[bool, object]:
    """Read and strictly parse JSON at rev:rel_path. Returns (found, doc_or_sentinel)."""
    proc = subprocess.run(["git", "show", f"{rev}:{rel_path}"], cwd=repo, capture_output=True, text=True)
    if proc.returncode != 0:
        return False, None
    try:
        doc = json.loads(proc.stdout, object_pairs_hook=_no_dup_pairs)
    except (json.JSONDecodeError, ValueError):
        return True, {"__invalid_json__": True}
    return True, doc


def _extract_protected_fields(doc: object) -> dict:
    if not isinstance(doc, dict) or doc.get("__invalid_json__"):
        return {"__invalid_json__": True}
    fields = {k: _dotted(doc, k) for k in PROTECTED_PAPER_FIELDS}
    fields["status is closed"] = doc.get("status") == CLOSED_STATUS
    return fields


def _read_protected_fields(repo: Path, rev: str, rel_path: str) -> dict | None:
    found, doc = _read_json_doc(repo, rev, rel_path)
    if not found:
        return None
    return _extract_protected_fields(doc)


def _check_append_only_records(base_doc: object, head_doc: object, rel_path: str) -> list[str]:
    """Ensure existing verified_improvements and literature_records remain an unmodified prefix."""
    if not isinstance(base_doc, dict) or base_doc.get("__invalid_json__"):
        return []
    if not isinstance(head_doc, dict) or head_doc.get("__invalid_json__"):
        return [f"{rel_path}: invalid JSON cannot preserve existing records"]
    errs: list[str] = []
    for field in APPEND_ONLY_RECORD_FIELDS:
        base_raw = base_doc.get(field)
        base_entries = base_raw if isinstance(base_raw, list) else []
        head_raw = head_doc.get(field)
        if not base_entries:
            if head_raw is not None and not isinstance(head_raw, list):
                errs.append(f"{rel_path}: {field} must be a list")
            continue
        if not isinstance(head_raw, list) or len(head_raw) < len(base_entries):
            errs.append(
                f"{rel_path}: existing {field} entries are append-only and must not be deleted or modified"
            )
            continue
        for idx, orig in enumerate(base_entries):
            if not _json_exact_equal(orig, head_raw[idx]):
                errs.append(
                    f"{rel_path}: existing {field}[{idx}] was modified or reordered; "
                    f"{field} is append-only for outside PRs"
                )
                break
    return errs


def changed_files(repo: Path, base_sha: str, head_sha: str) -> list[tuple[str, str]]:
    """(status, path) pairs from the merge base, with renames split and paths unquoted."""
    out = _git(repo, "diff", "--name-status", "--no-renames", "-z", f"{base_sha}...{head_sha}")
    fields = out.split("\0")
    if fields and fields[-1] == "":
        fields.pop()
    return list(zip(fields[0::2], fields[1::2]))


def _file_mode(repo: Path, rev: str, path: str) -> str:
    out = _git(repo, "ls-tree", rev, "--", path).split()
    return out[0] if out else ""


def _collect_paper_owners(repo: Path, rev: str) -> dict[str, str]:
    """Map every benchmark id and alias under papers/*/paper.json at rev to its benchmark id."""
    owners: dict[str, str] = {}
    proc = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", rev, "--", "papers/"],
        cwd=repo, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        return owners
    for rel_path in proc.stdout.splitlines():
        if not rel_path.endswith("/paper.json"):
            continue
        folder = rel_path.split("/")[1]
        show = subprocess.run(["git", "show", f"{rev}:{rel_path}"], cwd=repo, capture_output=True, text=True)
        doc = None
        if show.returncode == 0:
            try:
                doc = json.loads(show.stdout)
            except json.JSONDecodeError:
                doc = None
        if not isinstance(doc, dict):
            owners.setdefault(folder, folder)
            continue
        pid = doc.get("id") if isinstance(doc.get("id"), str) else folder
        owners.setdefault(pid, pid)
        for alias in doc.get("aliases") or []:
            if isinstance(alias, str):
                owners.setdefault(alias, pid)
    return owners


def check_alias_immutability(repo: Path, base_sha: str, head_sha: str) -> list[str]:
    """Every paper id and alias on the merge base must still name the same benchmark on head_sha.

    A name may never stop resolving, and it may never be moved to a different benchmark.
    "The same benchmark" follows renames and merges: a name is fine if it resolves to
    whatever its former benchmark's id resolves to now.
    """
    mb = _merge_base(repo, base_sha, head_sha)
    base = _collect_paper_owners(repo, mb)
    head = _collect_paper_owners(repo, head_sha)
    errors: list[str] = []
    dropped = sorted(set(base) - set(head))
    if dropped:
        errors.append(f"Existing paper ids or aliases must never stop resolving (dropped: {dropped})")
    moved = sorted(
        f"{name}: {base[name]} -> {head[name]}"
        for name in base
        if name in head and base[name] in head and head[name] != head[base[name]]
    )
    if moved:
        errors.append(
            f"Existing paper ids or aliases must keep naming the same benchmark (retargeted: {moved})"
        )
    if mb != base_sha:
        current_base = _collect_paper_owners(repo, base_sha)
        collisions = sorted(
            f"{name}: {current_base[name]} vs {head[name]}"
            for name in head
            if name not in base and name in current_base and head[name] != current_base[name]
        )
        if collisions:
            errors.append(
                f"New paper ids or aliases conflict with existing benchmarks on base (conflicts: {collisions})"
            )
    return errors


def check_protected_paths(
    repo: Path,
    base_sha: str,
    head_sha: str,
    is_owner_internal: bool = False,
    pr_author: str = "",
) -> list[str]:
    if is_owner_internal:
        return check_alias_immutability(repo, base_sha, head_sha)

    errors: list[str] = []
    mb = _merge_base(repo, base_sha, head_sha)
    mb_paths = _git(repo, "ls-tree", "-r", "--name-only", mb, "--", "papers/").splitlines()
    base_paths = _git(repo, "ls-tree", "-r", "--name-only", base_sha, "--", "papers/").splitlines()
    existing_papers = {
        p.split("/")[1] for p in [*mb_paths, *base_paths] if p.count("/") >= 2
    }
    own_profile = f"profiles/{pr_author.lower()}.json" if pr_author else None
    changes = changed_files(repo, base_sha, head_sha)

    for status, path in changes:
        if status not in ("A", "M"):
            errors.append(f"{path}: only additions and modifications are allowed (got status {status})")
            continue
        mode = _file_mode(repo, head_sha, path)
        if mode != REGULAR_FILE_MODE:
            errors.append(f"{path}: only regular non-executable files are allowed (mode {mode or 'missing'})")
            continue
        if any(r.fullmatch(path) for r in ALLOW_ANY_PAPER):
            continue
        if own_profile and path == own_profile:
            continue
        if any(r.fullmatch(path) for r in ALLOW_NEW_PAPER) and path.split("/")[1] not in existing_papers:
            continue
        if status == "A" and any(r.fullmatch(path) for r in ALLOW_NEW_FILE):
            continue
        errors.append(f"{path}: outside the paths an outside PR may touch")

    bad_contracts: list[str] = []
    mb_paper_set = {p for p in mb_paths if p.endswith("/paper.json")}
    base_paper_set = {p for p in base_paths if p.endswith("/paper.json")}
    touched_papers = {p for _, p in changes if p.endswith("/paper.json")}

    # Compare every paper.json present on merge_base against head_sha.
    for p in sorted(mb_paper_set):
        found_b, doc_b = _read_json_doc(repo, mb, p)
        found_h, doc_h = _read_json_doc(repo, head_sha, p)
        if not found_b:
            continue
        if not found_h or not _json_exact_equal(_extract_protected_fields(doc_b), _extract_protected_fields(doc_h)):
            bad_contracts.append(p)
        errors.extend(_check_append_only_records(doc_b, doc_h, p))

    # Also guard any paper.json added on base_sha after merge_base that the PR touches.
    for p in sorted((touched_papers & base_paper_set) - mb_paper_set):
        found_b, doc_b = _read_json_doc(repo, base_sha, p)
        found_h, doc_h = _read_json_doc(repo, head_sha, p)
        if found_b:
            if not found_h or not _json_exact_equal(_extract_protected_fields(doc_b), _extract_protected_fields(doc_h)):
                bad_contracts.append(p)
            errors.extend(_check_append_only_records(doc_b, doc_h, p))

    if bad_contracts:
        errors.append(f"External PRs must not change protected fields of existing papers: {bad_contracts}")
    errors.extend(check_alias_immutability(repo, base_sha, head_sha))
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-sha", required=True)
    parser.add_argument("--head-sha", required=True)
    parser.add_argument("--head-repo", default="")
    parser.add_argument("--base-repo", default="")
    parser.add_argument("--pr-author", default="")
    args = parser.parse_args(argv)

    author_id = os.environ.get("PR_AUTHOR_ID")
    trusted = bool(
        author_id in MAINTAINER_IDS
        and args.head_repo and args.base_repo
        and (args.head_repo == args.base_repo or os.environ.get("HEAD_OWNER_ID") == author_id)
    )
    errors = check_protected_paths(
        Path.cwd(), args.base_sha, args.head_sha,
        is_owner_internal=trusted, pr_author=args.pr_author,
    )
    if errors:
        for err in errors:
            print(f"::error::{err}", file=sys.stderr)
        return 1
    if trusted:
        print("OK: maintainer PR; benchmark aliases verified.")
    else:
        print("OK: PR only touches allowed paths and keeps existing paper contracts.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
