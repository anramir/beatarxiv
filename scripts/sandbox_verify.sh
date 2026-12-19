#!/usr/bin/env bash
# Run BeatArXiv AST static audit followed by locked-down Docker verification.
#
# Usage:
#   bash scripts/sandbox_verify.sh
#       Audit all papers/*/verify.py, then run `scripts/validate.py --verifiers`
#       inside a `--network=none --read-only` python:3.12-slim container.
#
#   bash scripts/sandbox_verify.sh papers/<id>/verify.py [args...]
#       Audit a single verifier, then execute it under `python3 -B -I -O`
#       inside the same locked-down container (useful for vetting untrusted
#       Tier 2 benchmark PRs locally).
#
# Optional environment overrides:
#   BEATARXIV_SANDBOX_IMAGE   Docker image (default: python:3.12-slim)
#   BEATARXIV_SANDBOX_MEMORY  Container memory limit (default: 512m)

set -euo pipefail

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  sed -n '2,17p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
  exit 0
fi

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SANDBOX_IMAGE="${BEATARXIV_SANDBOX_IMAGE:-python:3.12-slim}"
SANDBOX_MEMORY="${BEATARXIV_SANDBOX_MEMORY:-512m}"

if ! command -v docker >/dev/null 2>&1; then
  echo "ERROR: docker is required to run sandbox_verify.sh" >&2
  exit 1
fi

DOCKER_ARGS=(
  run --rm
  --network=none
  --read-only
  --tmpfs /tmp:rw,noexec,nosuid,size=64m
  --cap-drop=ALL
  --security-opt=no-new-privileges
  --pids-limit=64
  "--memory=${SANDBOX_MEMORY}"
  --user "$(id -u):$(id -g)"
  -e PYTHONDONTWRITEBYTECODE=1
  -e HOME=/tmp
  -v "${REPO_ROOT}:/repo:ro"
  -w /repo
  "${SANDBOX_IMAGE}"
)

if [[ $# -eq 0 ]]; then
  python3 -I -B "${REPO_ROOT}/scripts/ast_audit.py" --root "${REPO_ROOT}"
  exec docker "${DOCKER_ARGS[@]}" python3 -B scripts/validate.py --verifiers
fi

VERIFIER_ARG="$1"
shift

VERIFIER_REL="$(
  python3 -I -B - "${REPO_ROOT}" "${VERIFIER_ARG}" <<'PY'
from pathlib import Path
import sys

repo = Path(sys.argv[1]).resolve()
raw = Path(sys.argv[2])
candidate = raw.resolve() if raw.is_absolute() else (Path.cwd() / raw).resolve()
try:
    rel = candidate.relative_to(repo)
except ValueError:
    print(f"ERROR: verifier path must live inside repository root: {raw}", file=sys.stderr)
    raise SystemExit(2)
if not candidate.is_file():
    print(f"ERROR: verifier file not found: {raw}", file=sys.stderr)
    raise SystemExit(2)
print(rel.as_posix())
PY
)"

python3 -I -B "${REPO_ROOT}/scripts/ast_audit.py" --root "${REPO_ROOT}" "${REPO_ROOT}/${VERIFIER_REL}"

FORWARD_ARGS=()
for arg in "$@"; do
  if [[ "$arg" == "${REPO_ROOT}/"* ]]; then
    FORWARD_ARGS+=("/repo/${arg#"${REPO_ROOT}/"}")
  else
    FORWARD_ARGS+=("$arg")
  fi
done

exec docker "${DOCKER_ARGS[@]}" python3 -B -I -O "/repo/${VERIFIER_REL}" "${FORWARD_ARGS[@]}"
