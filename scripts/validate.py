#!/usr/bin/env python3
"""Validate all BeatArXiv papers, SHA-256 baseline pins, verifier self-tests, and privacy rules.

Zero third-party dependencies (Python 3.10+ standard library only).
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import schema_lite

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = REPO_ROOT / "schemas" / "paper.schema.json"
PROFILE_SCHEMA_PATH = REPO_ROOT / "schemas" / "profile.schema.json"


def _load_schema_enums(schema_path: Path = SCHEMA_PATH) -> dict[str, set[str]]:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    props = schema["properties"]
    return {
        "statuses": set(props["status"]["enum"]),
        "difficulties": set(props["difficulty"]["enum"]),
        "directions": set(props["bound"]["properties"]["direction"]["enum"]),
        "verif_kinds": set(props["verification"]["properties"]["kind"]["enum"]),
    }


def _load_profile_rules(schema_path: Path = PROFILE_SCHEMA_PATH) -> tuple[re.Pattern[str], dict[str, re.Pattern[str]], dict[str, Any]]:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    handle_re = re.compile(schema["properties"]["handle"]["pattern"])
    link_res = {
        k: re.compile(v["pattern"])
        for k, v in schema["properties"]["links"]["properties"].items()
    }
    return handle_re, link_res, schema["properties"]["bio"]


_ENUMS = _load_schema_enums()
VALID_STATUSES = _ENUMS["statuses"]
VALID_DIFFICULTIES = _ENUMS["difficulties"]
VALID_DIRECTIONS = _ENUMS["directions"]
VALID_VERIF_KINDS = _ENUMS["verif_kinds"]
PROFILE_HANDLE_RE, PROFILE_LINK_PATTERNS, PROFILE_BIO_RULE = _load_profile_rules()

ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{2,63}$")
ARXIV_ID_RE = re.compile(r"^[0-9]{4}\.[0-9]{4,5}(v[0-9]+)?$")
ARXIV_URL_RE = re.compile(r"^https://arxiv\.org/abs/[0-9]{4}\.[0-9]{4,5}(v[0-9]+)?$")
CAT_RE = re.compile(r"^[a-z-]+(\.[A-Za-z-]+)?$")
TAG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,31}$")
URL_RE = re.compile(r"^https?://\S+$")
HTTPS_URL_RE = re.compile(r"^https://\S+$")
DOI_RE = re.compile(r"^10\.[0-9]{4,9}/\S+$")
DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
PY_PATH_RE = re.compile(r"^[A-Za-z0-9_./-]+\.py$")
JSON_PATH_RE = re.compile(r"^[A-Za-z0-9_./-]+\.json$")
METRIC_ARG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_,.=-]{0,63}$|^--[a-z][a-z0-9-]{0,31}$")

FORBIDDEN_PRIVACY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("personal Linux home path", re.compile(r"/" + "home" + r"/[a-z0-9_.-]+", re.IGNORECASE)),
    ("personal macOS home path", re.compile(r"/" + "Users" + r"/[a-z0-9_.-]+")),
    ("HPC scratch path", re.compile(r"/" + "scratch" + r"/[a-z0-9_.-]+", re.IGNORECASE)),
    ("GitHub personal token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9_]{20,}\b")),
    ("OpenAI/Anthropic API key", re.compile(r"\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{20,}\b")),
    ("private key header", re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----")),
]

TEXT_EXTENSIONS = {
    ".md", ".txt", ".json", ".jsonl", ".csv", ".tsv", ".yaml", ".yml",
    ".py", ".html", ".css", ".js", ".cff", ".toml", ".sh", "",
}


class StrictJSONError(ValueError):
    """Raised on duplicate JSON keys or non-finite numbers."""


def _no_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj: dict[str, Any] = {}
    for k, v in pairs:
        if k in obj:
            raise StrictJSONError(f"duplicate JSON key {k!r}")
        obj[k] = v
    return obj


def _reject_nonfinite_constant(token: str) -> Any:
    raise StrictJSONError(f"non-standard JSON numeric constant {token!r}")


def _parse_finite_float(token: str) -> float:
    val = float(token)
    if not math.isfinite(val):
        raise StrictJSONError(f"non-finite JSON float {token!r}")
    return val


def load_json_strict(text: str) -> Any:
    """Parse JSON while rejecting duplicate keys and NaN/Infinity/overflow floats."""
    return json.loads(
        text,
        object_pairs_hook=_no_duplicate_keys,
        parse_constant=_reject_nonfinite_constant,
        parse_float=_parse_finite_float,
    )


def _is_num(x: Any) -> bool:
    if isinstance(x, bool):
        return False
    if isinstance(x, int):
        return True
    if isinstance(x, float):
        return math.isfinite(x)
    return False


def _is_valid_date(val: Any) -> bool:
    if not isinstance(val, str) or not DATE_RE.match(val):
        return False
    try:
        datetime.date.fromisoformat(val)
    except ValueError:
        return False
    return True


def _is_safe_rel_json(val: Any) -> bool:
    if not isinstance(val, str) or not JSON_PATH_RE.match(val):
        return False
    p = Path(val)
    return not p.is_absolute() and ".." not in p.parts


def _safe_relpath(rel: str, pdir: Path) -> Path | None:
    p = Path(rel)
    if p.is_absolute() or ".." in p.parts:
        return None
    resolved = (pdir / p).resolve()
    try:
        resolved.relative_to(pdir.resolve())
    except ValueError:
        return None
    return resolved


def validate_paper_data(data: Any, expected_id: str, check_frontier_fields: bool = True) -> list[str]:
    """Validate a paper record. With check_frontier_fields=False, skip check_frontier."""
    if not isinstance(data, dict):
        return ["root must be a JSON object"]

    schema_dir = str(SCHEMA_PATH.parent)
    schema = schema_lite.load_schema("paper.schema.json", schema_dir)
    errors: list[str] = schema_lite.validate(data, schema, "", schema, schema_dir)

    pid = data.get("id")
    if not isinstance(pid, str) or not ID_RE.match(pid):
        errors.append(f"invalid id: {pid!r}")
    elif pid != expected_id:
        errors.append(f"id {pid!r} does not match folder name {expected_id!r}")

    aid = data.get("arxiv_id")
    aurl = data.get("arxiv_url")
    if isinstance(aid, str) and isinstance(aurl, str) and not aurl.endswith(aid):
        errors.append(f"arxiv_url {aurl!r} does not match arxiv_id {aid!r}")

    pdate = data.get("published_date")
    if not _is_valid_date(pdate):
        errors.append(f"published_date must be a valid YYYY-MM-DD calendar date, got {pdate!r}")

    status = data.get("status")
    if not isinstance(status, str) or status not in VALID_STATUSES:
        errors.append(f"invalid status: {status!r}")

    diff = data.get("difficulty")
    if diff is not None and (not isinstance(diff, str) or diff not in VALID_DIFFICULTIES):
        errors.append(f"invalid difficulty: {diff!r} (expected one of {sorted(VALID_DIFFICULTIES)})")

    bound = data.get("bound")
    if isinstance(bound, dict):
        direction = bound.get("direction")
        if not isinstance(direction, str) or direction not in VALID_DIRECTIONS:
            errors.append(f"bound.direction invalid: {direction!r}")
        for nk in ("paper_baseline", "best_verified", "next_target"):
            if nk in bound and not _is_num(bound[nk]):
                errors.append(f"bound.{nk} must be a finite number")
        opp = bound.get("opposite_bound")
        if opp is not None:
            if not _is_num(opp):
                errors.append("bound.opposite_bound must be a finite number")
            elif _is_num(bound.get("best_verified")):
                if direction == "maximize" and opp < bound["best_verified"]:
                    errors.append("bound.opposite_bound must be >= best_verified for maximize")
                elif direction == "minimize" and opp > bound["best_verified"]:
                    errors.append("bound.opposite_bound must be <= best_verified for minimize")
        step = bound.get("target_step")
        if step is not None and (not _is_num(step) or step <= 0):
            errors.append("bound.target_step must be a positive finite number")

    verif = data.get("verification")
    if isinstance(verif, dict):
        margs = verif.get("metric_args")
        if margs is not None and (
            not isinstance(margs, list) or any(not isinstance(a, str) or not METRIC_ARG_RE.match(a) for a in margs)
        ):
            errors.append("verification.metric_args must be a list of simple CLI tokens")
        vkind = verif.get("kind")
        if not isinstance(vkind, str) or vkind not in VALID_VERIF_KINDS:
            errors.append(f"verification.kind invalid: {vkind!r}")
        if verif.get("pins") is not None and not _is_safe_rel_json(verif["pins"]):
            errors.append(f"verification.pins invalid: {verif.get('pins')!r}")
        if verif.get("witness_example") is not None and not _is_safe_rel_json(verif["witness_example"]):
            errors.append(f"verification.witness_example invalid: {verif.get('witness_example')!r}")

    tags = data.get("tags")
    if (
        not isinstance(tags, list)
        or not (1 <= len(tags) <= 10)
        or any(not isinstance(t, str) or not TAG_RE.match(t) for t in tags)
        or len(set(tags)) != len(tags)
    ):
        errors.append("tags must be 1..10 unique kebab-case strings")

    for role_field in ("scouted_by", "formalized_by", "audited_by"):
        rc = data.get(role_field)
        if rc is not None:
            if not isinstance(rc, dict) or set(rc.keys()) != {"contributor", "handle", "date"}:
                errors.append(f"{role_field} must have keys contributor, handle, date")
            elif not _is_valid_date(rc.get("date")):
                errors.append(f"{role_field}.date must be a valid YYYY-MM-DD calendar date")

    fsi = data.get("first_stated_in")
    if isinstance(fsi, dict):
        rb = fsi.get("reported_by")
        if isinstance(rb, dict) and not _is_valid_date(rb.get("date")):
            errors.append("first_stated_in.reported_by.date must be a valid YYYY-MM-DD calendar date")

    rels = data.get("relations")
    if isinstance(rels, list):
        for idx, rel in enumerate(rels):
            if isinstance(rel, dict):
                rb = rel.get("reported_by")
                if isinstance(rb, dict) and not _is_valid_date(rb.get("date")):
                    errors.append(f"relations[{idx}].reported_by.date must be a valid YYYY-MM-DD calendar date")

    anote = data.get("author_note")
    if isinstance(anote, dict):
        if not _is_valid_date(anote.get("date")):
            errors.append("author_note.date must be a valid YYYY-MM-DD calendar date")
        atext = anote.get("text")
        if isinstance(atext, str) and (not atext.strip() or len(atext) > 500):
            errors.append("author_note.text must be non-empty plain text (<= 500 chars)")
        aurl = anote.get("url")
        if aurl is not None and (not isinstance(aurl, str) or not HTTPS_URL_RE.match(aurl)):
            errors.append("author_note.url must be an https:// URL")
        ahandle = anote.get("handle")
        if ahandle is not None and (not isinstance(ahandle, str) or not PROFILE_HANDLE_RE.match(ahandle)):
            errors.append(f"author_note.handle invalid: {ahandle!r}")

    sources = data.get("sources")
    if isinstance(sources, list):
        valid_kinds = {"arxiv", "zenodo", "doi", "journal", "preprint", "oeis", "other"}
        for idx, src in enumerate(sources):
            if not isinstance(src, dict):
                continue
            skind = src.get("kind")
            if not isinstance(skind, str) or skind not in valid_kinds:
                errors.append(f"sources[{idx}].kind invalid: {skind!r}")

    lit = data.get("literature_records")
    if isinstance(lit, list):
        seen_lit_artifacts: set[str] = set()
        seen_lit_doi_val: set[tuple[str, Any]] = set()
        seen_lit_url_val: set[tuple[str, Any]] = set()
        seen_lit_author_date_val: set[tuple[str, str, Any]] = set()
        for idx, rec in enumerate(lit):
            if not isinstance(rec, dict):
                continue
            if not _is_num(rec.get("metric_value")):
                errors.append(f"literature_records[{idx}].metric_value must be a finite number")
            if not _is_valid_date(rec.get("date")):
                errors.append(f"literature_records[{idx}].date must be a valid YYYY-MM-DD calendar date")
            if rec.get("source_url") is not None and (
                not isinstance(rec["source_url"], str) or not URL_RE.match(rec["source_url"])
            ):
                errors.append(f"literature_records[{idx}].source_url invalid")
            if rec.get("doi") is not None and (not isinstance(rec["doi"], str) or not DOI_RE.match(rec["doi"])):
                errors.append(f"literature_records[{idx}].doi invalid")
            rb = rec.get("reported_by")
            if rb is not None and (
                not isinstance(rb, dict)
                or set(rb.keys()) != {"contributor", "handle", "date"}
                or not _is_valid_date(rb.get("date"))
            ):
                errors.append(f"literature_records[{idx}].reported_by invalid")
            has_url = isinstance(rec.get("source_url"), str) and bool(rec["source_url"].strip())
            has_doi = isinstance(rec.get("doi"), str) and bool(rec["doi"].strip())
            if not has_url and not has_doi:
                errors.append(f"literature_records[{idx}] needs a source_url or doi")
            art = rec.get("artifact")
            if not _is_safe_rel_json(art):
                errors.append(f"literature_records[{idx}] needs an artifact (a replayable relative JSON witness file)")
            else:
                norm_art = Path(art).as_posix()
                if norm_art in seen_lit_artifacts:
                    errors.append(f"literature_records[{idx}] duplicates artifact {norm_art!r}")
                else:
                    seen_lit_artifacts.add(norm_art)
            mval = rec.get("metric_value")
            if _is_num(mval):
                if has_doi:
                    key_doi = (rec["doi"].strip().lower(), mval)
                    if key_doi in seen_lit_doi_val:
                        errors.append(f"literature_records[{idx}] duplicates existing record for doi {rec['doi']!r} and value {mval}")
                    else:
                        seen_lit_doi_val.add(key_doi)
                if has_url:
                    key_url = (rec["source_url"].strip(), mval)
                    if key_url in seen_lit_url_val:
                        errors.append(f"literature_records[{idx}] duplicates existing record for source_url {rec['source_url']!r} and value {mval}")
                    else:
                        seen_lit_url_val.add(key_url)
                if isinstance(rec.get("author"), str) and isinstance(rec.get("date"), str):
                    key_ad = (rec["author"].strip().lower(), rec["date"], mval)
                    if key_ad in seen_lit_author_date_val:
                        errors.append(f"literature_records[{idx}] duplicates existing record for author/date/value {key_ad!r}")
                    else:
                        seen_lit_author_date_val.add(key_ad)

    vi = data.get("verified_improvements")
    if isinstance(vi, list):
        for idx, item in enumerate(vi):
            if not isinstance(item, dict):
                continue
            if not _is_num(item.get("metric_value")):
                errors.append(f"verified_improvements[{idx}].metric_value must be a finite number")
            if not _is_valid_date(item.get("date")):
                errors.append(f"verified_improvements[{idx}].date must be a valid YYYY-MM-DD calendar date")
            if item.get("code_url") is not None and (
                not isinstance(item["code_url"], str) or not HTTPS_URL_RE.match(item["code_url"])
            ):
                errors.append(f"verified_improvements[{idx}].code_url must be an https:// URL")
            if not _is_safe_rel_json(item.get("artifact")):
                errors.append(f"verified_improvements[{idx}] needs an artifact (a replayable witness file)")

    if "problem" not in data:
        errors.append("missing problem (family + params); see docs/rfcs/0002-problem-identity.md")

    errors = list(dict.fromkeys(errors))
    if not errors and check_frontier_fields:
        errors.extend(check_frontier(data))
    return errors


# --- Problem identity (RFC 0002) -------------------------------------------------

# Fields checked against their paper.schema.json subschemas by schema_lite.
IDENTITY_FIELDS = ("problem", "aliases", "xrefs", "first_stated_in", "relations")


def validate_identity_fields(data: dict[str, Any], schema_dir: Path = SCHEMA_PATH.parent) -> list[str]:
    """Validate the identity fields of one paper record against the paper schema."""
    schema = schema_lite.load_schema("paper.schema.json", str(schema_dir))
    errors: list[str] = []
    if "problem" not in data:
        errors.append("missing problem (family + params); see docs/rfcs/0002-problem-identity.md")
    for field in IDENTITY_FIELDS:
        if field in data:
            errors.extend(schema_lite.validate(data[field], schema["properties"][field], field, schema, str(schema_dir)))
    return errors


def _is_string_param(p: dict[str, Any]) -> bool:
    return p.get("type") == "string" or "enum" in p


def derive_problem_id(problem: dict[str, Any], family: dict[str, Any]) -> str:
    """<family>-<name><int>-<enum>... in the family's declared parameter order."""
    parts = [family["family"]]
    for p in family["params"]:
        val = problem["params"][p["name"]]
        parts.append(str(val) if _is_string_param(p) else f"{p['name']}{val}")
    return "-".join(parts)


def msc_ancestors(code: str) -> list[str]:
    """MSC2020 hierarchy is positional: 05D10 -> 05Dxx -> 05-XX."""
    if code.endswith("-XX"):
        return []
    top = f"{code[:2]}-XX"
    if code[2] == "-" or code.endswith("xx"):
        return [top]
    return [f"{code[:3]}xx", top]


def load_families(root: Path = REPO_ROOT) -> tuple[dict[str, dict[str, Any]], list[str]]:
    """Load and validate families/<family>.json files."""
    schema_dir = str(root / "schemas")
    schema = schema_lite.load_schema("family.schema.json", schema_dir)
    families: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    for path in sorted((root / "families").glob("*.json")):
        rel = path.relative_to(root)
        try:
            fam = load_json_strict(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, StrictJSONError) as exc:
            errors.append(f"{rel}: invalid JSON ({exc})")
            continue
        errs = schema_lite.validate(fam, schema, "", schema, schema_dir)
        if not errs and fam["family"] != path.stem:
            errs.append(f"family {fam['family']!r} does not match file name")
        if not errs:
            int_params = {p["name"] for p in fam["params"] if not _is_string_param(p)}
            for idx, c in enumerate(fam.get("constraints") or []):
                refs = [c["param"], c["of"], *c.get("when_equal", [])]
                if any(name not in int_params for name in refs):
                    errs.append(f"constraints[{idx}] must reference integer params in {sorted(int_params)}")
        errors.extend(f"{rel}: {e}" for e in errs)
        if not errs:
            families[fam["family"]] = fam
    return families, errors


def check_identity(papers: dict[str, dict[str, Any]], families: dict[str, dict[str, Any]]) -> list[str]:
    """Cross-benchmark identity checks.

    papers maps folder name to paper record. Checks that each id is derived from its
    problem, that ids and aliases are globally unique, that each outside identifier names
    at most one benchmark, and that relations point at existing benchmarks.
    """
    errors: list[str] = []
    owner: dict[str, str] = {}  # id or alias -> folder
    for folder, data in papers.items():
        if not isinstance(data, dict):
            continue
        prob = data.get("problem")
        if not isinstance(prob, dict):
            continue
        fam_name = prob.get("family")
        fam = families.get(fam_name) if isinstance(fam_name, str) else None
        if fam is None:
            errors.append(f"{folder}: unknown problem family {fam_name!r} (add families/<family>.json)")
            continue
        want = [p["name"] for p in fam["params"]]
        params = prob.get("params", {})
        if not isinstance(params, dict):
            errors.append(f"{folder}: problem.params must be an object")
            continue
        if sorted(params) != sorted(want):
            errors.append(f"{folder}: params {sorted(params)} must be exactly {want} for family {fam['family']!r}")
            continue
        param_type_err = False
        for p in fam["params"]:
            val = params[p["name"]]
            if _is_string_param(p):
                if not isinstance(val, str) or ("enum" in p and val not in p["enum"]):
                    errors.append(f"{folder}: param {p['name']}={val!r} must be one of {p.get('enum')}")
                    param_type_err = True
            else:
                if not (isinstance(val, int) and not isinstance(val, bool)):
                    errors.append(f"{folder}: param {p['name']}={val!r} must be an integer")
                    param_type_err = True
                    continue
                if "minimum" in p and val < p["minimum"]:
                    errors.append(f"{folder}: param {p['name']}={val} is below its minimum {p['minimum']}")
                parity = p.get("parity")
                if parity == "even" and val % 2 != 0:
                    errors.append(f"{folder}: param {p['name']}={val} must be even (normalized)")
                elif parity == "odd" and val % 2 == 0:
                    errors.append(f"{folder}: param {p['name']}={val} must be odd (normalized)")
        if not param_type_err:
            for c in fam.get("constraints") or []:
                tie = c.get("when_equal")
                if tie and params[tie[0]] != params[tie[1]]:
                    continue
                lhs, rhs = params[c["param"]], params[c["of"]]
                kind = c["kind"]
                ok = (lhs <= rhs) if kind == "lte" else (lhs < rhs) if kind == "lt" else (2 * lhs <= rhs)
                if not ok:
                    note = f" ({c['note']})" if c.get("note") else ""
                    errors.append(
                        f"{folder}: param {c['param']}={lhs} violates constraint {kind} {c['of']}={rhs}{note}"
                    )
            derived = derive_problem_id(prob, fam)
            if data.get("id") != derived:
                errors.append(f"{folder}: id {data.get('id')!r} must be the derived problem id {derived!r}")
        raw_aliases = data.get("aliases")
        alias_names = [a for a in raw_aliases if isinstance(a, str)] if isinstance(raw_aliases, list) else []
        pid_val = data.get("id")
        names = ([pid_val] if isinstance(pid_val, str) else []) + alias_names
        for name in names:
            if name in owner and owner[name] != folder:
                errors.append(f"{folder}: id or alias {name!r} is already used by {owner[name]}")
            owner.setdefault(name, folder)

    seen_xref: dict[tuple[str, str], str] = {}
    for folder, data in papers.items():
        if not isinstance(data, dict):
            continue
        prob = data.get("problem")
        fam_name = prob.get("family") if isinstance(prob, dict) else None
        fam = families.get(fam_name) if isinstance(fam_name, str) else None
        fam_xrefs = (fam.get("xrefs") or {}) if fam else {}
        xrefs = data.get("xrefs")
        if isinstance(xrefs, dict):
            for key, value in xrefs.items():
                if not isinstance(key, str) or not isinstance(value, str):
                    continue
                if fam_xrefs.get(key) == value:
                    errors.append(
                        f"{folder}: xrefs.{key}={value!r} already names the whole family "
                        f"(families/{fam['family']}.json); a benchmark xref must name this one instance"
                    )
                    continue
                other = seen_xref.setdefault((key, value), folder)
                if other != folder:
                    errors.append(f"{folder}: xrefs.{key}={value!r} already names {other}; one outside id, one benchmark")
        rels = data.get("relations")
        if isinstance(rels, list):
            for idx, rel in enumerate(rels):
                if not isinstance(rel, dict):
                    continue
                tval = rel.get("target")
                target = owner.get(tval) if isinstance(tval, str) else None
                if target is None:
                    errors.append(f"{folder}: relations[{idx}].target {tval!r} is not a known benchmark")
                elif target == folder:
                    errors.append(f"{folder}: relations[{idx}] points at itself")
    return errors


def resolve_paper_id(root: Path, name: str) -> str | None:
    """Map a benchmark id or a former id (alias) to the current folder name."""
    if ID_RE.match(name) and (root / "papers" / name / "paper.json").is_file():
        return name
    for pjson in sorted((root / "papers").glob("*/paper.json")):
        try:
            data = load_json_strict(pjson.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, StrictJSONError):
            continue
        if isinstance(data, dict) and isinstance(data.get("aliases"), list) and name in data["aliases"]:
            return pjson.parent.name
    return None


def _better(direction: str, a: float, b: float) -> bool:
    """True when value a strictly beats value b in the given direction."""
    return a > b if direction == "maximize" else a < b


def derive_frontier(data: dict[str, Any]) -> dict[str, Any]:
    """Derive best_verified, next_target and status from the recorded results.

    best_verified is the best of paper_baseline, literature_records and
    verified_improvements. next_target is best_verified moved by bound.target_step
    (default 1) in the bound's direction. status is "beaten" once best_verified
    differs from the baseline, "open" otherwise; a "closed" status is kept.
    """
    b = data["bound"]
    direction = b["direction"]
    base = b["paper_baseline"]
    best = base
    for rec in [*(data.get("literature_records") or []), *(data.get("verified_improvements") or [])]:
        if _better(direction, rec["metric_value"], best):
            best = rec["metric_value"]
    step = b.get("target_step", 1)
    if data.get("status") == "closed":
        status = "closed"
        next_target = best
    else:
        status = "beaten" if best != base else "open"
        next_target = best + step if direction == "maximize" else best - step
    return {"best_verified": best, "next_target": next_target, "status": status}


def apply_frontier(data: dict[str, Any]) -> bool:
    """Write the derived frontier into a paper record. Returns True if anything changed."""
    want = derive_frontier(data)
    b = data["bound"]
    changed = (b["best_verified"], b["next_target"], data["status"]) != (
        want["best_verified"], want["next_target"], want["status"]
    )
    b["best_verified"] = want["best_verified"]
    b["next_target"] = want["next_target"]
    data["status"] = want["status"]
    return changed


def check_frontier(data: dict[str, Any]) -> list[str]:
    """Check that the published frontier equals the one derived from the records.

    See derive_frontier. Also, each verified improvement must strictly beat every
    verified improvement recorded before it and every literature record already
    known on the board on or before its date (using reported_by.date when present,
    falling back to date). Backfilling an older published record raises
    best_verified and next_target without retroactively invalidating historical
    append-only verified improvements. `scripts/sync_frontier.py` fixes the
    derived fields in place.
    """
    b = data["bound"]
    direction = b["direction"]
    base = b["paper_baseline"]
    lit = data.get("literature_records") or []
    imps = data.get("verified_improvements") or []
    errs: list[str] = []

    want = derive_frontier(data)
    hint = " (run scripts/sync_frontier.py)"
    if b["best_verified"] != want["best_verified"]:
        errs.append(f"bound.best_verified {b['best_verified']} != best recorded value {want['best_verified']}{hint}")
    if b["next_target"] != want["next_target"]:
        if want["status"] == "closed":
            errs.append(
                f"bound.next_target {b['next_target']} != best_verified ({want['next_target']}) for closed benchmark{hint}"
            )
        else:
            errs.append(
                f"bound.next_target {b['next_target']} != best_verified moved by target_step "
                f"({want['next_target']}){hint}"
            )
    if data["status"] != want["status"]:
        errs.append(f"status {data['status']!r} disagrees with frontier (baseline {base}, best {want['best_verified']}){hint}")

    for idx, imp in enumerate(imps):
        prior = base
        for rec in lit:
            intake_date = (rec.get("reported_by") or {}).get("date") or rec["date"]
            if intake_date <= imp["date"] and _better(direction, rec["metric_value"], prior):
                prior = rec["metric_value"]
        for j, other in enumerate(imps):
            if j == idx:
                continue
            if (other["date"] < imp["date"] or (other["date"] == imp["date"] and j < idx)) and _better(
                direction, other["metric_value"], prior
            ):
                prior = other["metric_value"]
        if not _better(direction, imp["metric_value"], prior):
            errs.append(
                f"verified_improvements[{idx}] value {imp['metric_value']} does not strictly beat "
                f"the best value already recorded on or before {imp['date']} ({prior}); "
                "record it under literature_records instead"
            )
    return errs


def run_verifier(vpath: Path, cwd: Path, args: list[str], timeout: int) -> tuple[int, str, str, bool]:
    """Run a verifier in isolated mode (-I drops the script directory from sys.path).

    Returns (returncode, stdout, stderr, timed_out) with stdout and stderr kept separate.
    """
    try:
        proc = subprocess.run(
            [sys.executable, "-I", "-O", str(vpath), *args],
            cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False,
        )
    except subprocess.TimeoutExpired:
        return -1, "", "", True
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip(), False


def parse_verifier_metric(stdout: str) -> tuple[Any, str]:
    """Read the verifier output contract: stdout alone must parse as one JSON object
    with verified=true and a finite numeric metric_value."""
    text = stdout.strip()
    if not text:
        return None, "verifier printed no JSON summary on stdout"
    try:
        doc = load_json_strict(text)
    except (json.JSONDecodeError, StrictJSONError):
        return None, "verifier stdout is not a single valid JSON object"
    if not isinstance(doc, dict) or doc.get("verified") is not True:
        return None, "verifier summary lacks verified=true"
    if not _is_num(doc.get("metric_value")):
        return None, "verifier summary lacks a numeric metric_value"
    return doc["metric_value"], ""


def check_frontier_submission(paper_data: dict[str, Any], metric_value: float) -> tuple[bool, str]:
    """Compare a verified candidate's metric_value against the live record.

    The live record is derived from the recorded results (derive_frontier), so a
    stale hand-edited best_verified cannot make a non-improvement look like a beat.
    """
    best = derive_frontier(paper_data)["best_verified"]
    if _better(paper_data["bound"]["direction"], metric_value, best):
        return True, f"Valid witness ({metric_value}) strictly beats current best ({best})."
    return False, f"Valid witness ({metric_value}), but {best} is already known."


def check_witness(pdir: Path, witness: Path, timeout: int = 60) -> dict[str, Any]:
    """Run a paper's verifier on a witness and compare the result with the live record.

    Returns a verdict dict: verified, metric_value, best_verified, beats_record, message.
    """
    data = load_json_strict((pdir / "paper.json").read_text(encoding="utf-8"))
    verif = data["verification"]
    vpath = _safe_relpath(verif["verifier"], pdir)
    best = derive_frontier(data)["best_verified"]
    verdict: dict[str, Any] = {
        "paper": data["id"],
        "metric_name": data["bound"]["metric_name"],
        "direction": data["bound"]["direction"],
        "verified": False,
        "metric_value": None,
        "best_verified": best,
        "beats_record": False,
    }
    if vpath is None or not vpath.is_file():
        verdict["message"] = f"missing verifier {verif['verifier']!r}"
        return verdict
    rc, stdout, stderr, timed_out = run_verifier(
        vpath, pdir, [*verif.get("metric_args", []), str(witness.resolve())], timeout
    )
    if timed_out:
        verdict["message"] = f"verifier timed out after {timeout}s"
        return verdict
    if rc != 0:
        diag = stderr or stdout
        verdict["message"] = f"verifier rejected the witness: {diag}"
        return verdict
    value, reason = parse_verifier_metric(stdout)
    if reason:
        verdict["message"] = reason
        return verdict
    beats, message = check_frontier_submission(data, value)
    verdict.update(verified=True, metric_value=value, beats_record=beats, message=message)
    return verdict


def check_pins_file(pdir: Path, pins_rel: str) -> list[str]:
    pins_path = _safe_relpath(pins_rel, pdir)
    if pins_path is None or not pins_path.is_file():
        return [f"{pdir.name}: missing or unsafe pins file {pins_rel!r}"]
    try:
        payload = load_json_strict(pins_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, StrictJSONError) as exc:
        return [f"{pdir.name}/{pins_rel}: invalid JSON ({exc})"]
    if not isinstance(payload, dict) or not isinstance(payload.get("files"), dict) or not payload["files"]:
        return [f"{pdir.name}/{pins_rel}: must contain non-empty 'files' mapping"]
    errors: list[str] = []
    for rel_file, exp_sha in payload["files"].items():
        if not isinstance(rel_file, str) or not isinstance(exp_sha, str) or not SHA256_RE.match(exp_sha):
            errors.append(f"{pdir.name}/{pins_rel}: invalid entry {rel_file!r}")
            continue
        target = _safe_relpath(rel_file, pdir)
        if target is None or not target.is_file():
            errors.append(f"{pdir.name}/{pins_rel}: missing or unsafe file {rel_file!r}")
            continue
        act_sha = hashlib.sha256(target.read_bytes()).hexdigest()
        if act_sha != exp_sha:
            errors.append(f"{pdir.name}/{pins_rel}: SHA-256 mismatch for {rel_file}")
    return errors


def validate_profile_data(data: Any, expected_handle: str) -> list[str]:
    if not isinstance(data, dict):
        return ["profile root must be a JSON object"]
    required = {"handle", "display_name", "links"}
    allowed = required | {"affiliation", "bio"}
    errors: list[str] = []
    missing = sorted(required - set(data.keys()))
    extra = sorted(set(data.keys()) - allowed)
    if missing:
        errors.append(f"missing required keys: {missing}")
    if extra:
        errors.append(f"unexpected extra keys: {extra}")

    handle = data.get("handle")
    if not isinstance(handle, str) or not PROFILE_HANDLE_RE.match(handle):
        errors.append(f"invalid handle: {handle!r}")
    elif handle != expected_handle:
        errors.append(f"handle {handle!r} does not match filename {expected_handle!r}")

    for field in ("display_name", "affiliation"):
        val = data.get(field)
        if val is None and field == "affiliation":
            continue
        if not isinstance(val, str) or not (2 <= len(val) <= 80) or "\n" in val or "\r" in val:
            errors.append(f"{field} must be a single-line string (2..80 chars)")

    if "bio" in data:
        bio = data["bio"]
        max_length = PROFILE_BIO_RULE["maxLength"]
        if not isinstance(bio, str) or not bio.strip() or len(bio) > max_length or not re.fullmatch(PROFILE_BIO_RULE["pattern"], bio):
            errors.append(f"bio must be a nonempty single-line string (at most {max_length} chars)")

    links = data.get("links")
    if not isinstance(links, dict):
        errors.append("links must be an object")
    else:
        bad_keys = sorted(set(links.keys()) - set(PROFILE_LINK_PATTERNS.keys()))
        if bad_keys:
            errors.append(f"unsupported profile link keys: {bad_keys}")
        for k, pat in PROFILE_LINK_PATTERNS.items():
            if k in links:
                val = links[k]
                if not isinstance(val, str) or not pat.match(val):
                    errors.append(f"links.{k} invalid: {val!r}")
    return errors


def check_privacy_and_secrets(root: Path) -> list[str]:
    errors: list[str] = []
    skip_dirs = {".git", ".pytest_cache", "__pycache__", ".venv", "venv"}
    for path in sorted(root.rglob("*")):
        if any(part in skip_dirs for part in path.parts) or not path.is_file():
            continue
        if path.suffix.lower() not in TEXT_EXTENSIONS:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rel = path.relative_to(root)
        for label, pattern in FORBIDDEN_PRIVACY_PATTERNS:
            m = pattern.search(text)
            if m:
                line = text.count("\n", 0, m.start()) + 1
                errors.append(f"{rel}:{line}: potential {label} leak (redacted, {len(m.group(0))} chars)")
    return errors


def validate_repo(root: Path = REPO_ROOT, run_verifiers: bool = False) -> list[str]:
    errors: list[str] = []
    schema_file = root / "schemas" / "paper.schema.json"
    if not schema_file.is_file():
        errors.append("missing schemas/paper.schema.json")
    else:
        try:
            load_json_strict(schema_file.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, StrictJSONError) as exc:
            errors.append(f"schemas/paper.schema.json invalid JSON: {exc}")

    papers_dir = root / "papers"
    if not papers_dir.is_dir():
        return errors + ["missing papers/ directory"]

    paper_dirs = sorted(p for p in papers_dir.iterdir() if p.is_dir())
    if not paper_dirs:
        errors.append("no paper directories found under papers/")

    seen_ids: set[str] = set()
    loaded: dict[str, dict[str, Any]] = {}
    for pdir in paper_dirs:
        pjson = pdir / "paper.json"
        readme = pdir / "README.md"
        if not pjson.is_file():
            errors.append(f"{pdir.relative_to(root)}: missing paper.json")
            continue
        if not readme.is_file():
            errors.append(f"{pdir.relative_to(root)}: missing README.md")
        try:
            data = load_json_strict(pjson.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, StrictJSONError) as exc:
            errors.append(f"{pjson.relative_to(root)}: invalid JSON ({exc})")
            continue

        for err in validate_paper_data(data, pdir.name):
            errors.append(f"{pjson.relative_to(root)}: {err}")
        if not isinstance(data, dict):
            continue
        loaded[pdir.name] = data

        pid = data.get("id")
        if isinstance(pid, str):
            if pid in seen_ids:
                errors.append(f"duplicate paper id: {pid}")
            seen_ids.add(pid)

        verif = data.get("verification") if isinstance(data.get("verification"), dict) else {}
        vrel = verif.get("verifier")
        vpath: Path | None = None
        if isinstance(vrel, str):
            vpath = _safe_relpath(vrel, pdir)
            if vpath is None or not vpath.is_file():
                errors.append(f"{pdir.relative_to(root)}: missing verifier {vrel}")
            elif run_verifiers:
                rc, stdout, stderr, timed_out = run_verifier(vpath, pdir, ["--self-test"], timeout=30)
                if timed_out:
                    errors.append(f"{vpath.relative_to(root)} --self-test timed out")
                elif rc != 0:
                    diag = stderr or stdout
                    errors.append(f"{vpath.relative_to(root)} --self-test failed: {diag}")

        pins_rel = verif.get("pins")
        if verif.get("kind") == "executable-verifier" and not isinstance(pins_rel, str):
            errors.append(f"{pdir.relative_to(root)}: executable verifiers need verification.pins")
        elif isinstance(pins_rel, str):
            errors.extend(check_pins_file(pdir, pins_rel))

        raw_margs = verif.get("metric_args")
        metric_args = [a for a in raw_margs if isinstance(a, str)] if isinstance(raw_margs, list) else []
        wex = verif.get("witness_example")
        if verif.get("kind") == "executable-verifier" and not (isinstance(wex, str) and verif.get("witness_format")):
            errors.append(f"{pdir.relative_to(root)}: executable verifiers need verification.witness_format and witness_example")
        if isinstance(wex, str):
            wpath = _safe_relpath(wex, pdir)
            if wpath is None or not wpath.is_file():
                errors.append(f"{pdir.relative_to(root)}: missing witness_example {wex}")
            elif run_verifiers and vpath is not None and vpath.is_file():
                rc, stdout, stderr, timed_out = run_verifier(vpath, pdir, [*metric_args, str(wpath)], timeout=60)
                _, parse_reason = parse_verifier_metric(stdout) if rc == 0 and not timed_out else (None, "")
                if timed_out or rc != 0 or parse_reason:
                    diag = parse_reason or stderr or stdout
                    errors.append(f"{pdir.relative_to(root)}: verifier does not accept witness_example {wex}: {diag}")
        raw_vi = data.get("verified_improvements")
        raw_lit = data.get("literature_records")
        records = [
            item
            for seq in (raw_vi, raw_lit)
            if isinstance(seq, list)
            for item in seq
            if isinstance(item, dict)
        ]
        for item in records:
            art = item.get("artifact")
            if not isinstance(art, str):
                continue
            apath = _safe_relpath(art, pdir)
            if apath is None or not apath.is_file():
                errors.append(f"{pdir.relative_to(root)}: missing verified artifact {art}")
                continue
            if not (run_verifiers and vpath is not None and vpath.is_file()):
                continue
            rc, stdout, stderr, timed_out = run_verifier(vpath, pdir, [*metric_args, str(apath)], timeout=60)
            if timed_out:
                errors.append(f"{vpath.relative_to(root)} timed out on artifact {art}")
                continue
            if rc != 0:
                diag = stderr or stdout
                errors.append(f"{vpath.relative_to(root)} failed on artifact {art}: {diag}")
                continue
            verified_value, reason = parse_verifier_metric(stdout)
            if reason:
                errors.append(f"{pdir.relative_to(root)}: artifact {art}: {reason}")
            elif verified_value != item.get("metric_value"):
                errors.append(
                    f"{pdir.relative_to(root)}: artifact {art} verified {verified_value} != claimed {item.get('metric_value')}"
                )

    families, fam_errors = load_families(root)
    errors.extend(fam_errors)
    errors.extend(check_identity(loaded, families))

    profiles_dir = root / "profiles"
    if profiles_dir.is_dir():
        for prof_file in sorted(profiles_dir.glob("*.json")):
            try:
                pdata = load_json_strict(prof_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, StrictJSONError) as exc:
                errors.append(f"{prof_file.relative_to(root)}: invalid JSON ({exc})")
                continue
            for err in validate_profile_data(pdata, prof_file.stem):
                errors.append(f"{prof_file.relative_to(root)}: {err}")

    errors.extend(check_privacy_and_secrets(root))
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate BeatArXiv repository.")
    parser.add_argument("--root", type=Path, default=REPO_ROOT)
    parser.add_argument("--verifiers", action="store_true", help="Run `verify.py --self-test` under python -O.")
    args = parser.parse_args(argv)

    errors = validate_repo(root=args.root, run_verifiers=args.verifiers)
    if errors:
        print(f"VALIDATION FAILED ({len(errors)} error(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    count = len([p for p in (args.root / "papers").iterdir() if p.is_dir()])
    print(f"OK: validated {count} arXiv papers, SHA-256 pins, verifiers, and safety rules.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
