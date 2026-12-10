#!/usr/bin/env bash
# Local, offline source validation. Install the reviewed runtime[test] first.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
cd -- "$root"
python -m pytest -q
bash scripts/test-bootstrap.sh
bash scripts/test-install.sh
tmp=$(mktemp)
trap 'rm -f -- "$tmp"' EXIT
PYTHONPATH=runtime python -m agentctl schema > "$tmp"
cmp "$tmp" examples/contracts.schema.json
printf '%s\n' 'PASS: generated contract schema matches implementation.'
