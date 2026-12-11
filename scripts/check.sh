#!/usr/bin/env bash
# Local, offline source validation. Install the reviewed runtime[test] first.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
cd -- "$root"
bash -n install.sh
for script in scripts/*.sh; do bash -n "$script"; done
if command -v shellcheck >/dev/null 2>&1; then
  shellcheck -S warning install.sh scripts/*.sh
  printf '%s\n' 'PASS: ShellCheck.'
else
  printf '%s\n' 'SKIPPED: ShellCheck is not installed (CI runs it).' >&2
fi
python -m pytest -q
bash scripts/test-bootstrap.sh
bash scripts/test-install.sh
tmp=$(mktemp)
trap 'rm -f -- "$tmp"' EXIT
PYTHONPATH=runtime python -m agentctl schema > "$tmp"
cmp "$tmp" examples/contracts.schema.json
printf '%s\n' 'PASS: generated contract schema matches implementation.'
# The runtime imports only its declared dependency: the test-only reference validator is blocked.
PYTHONPATH=runtime python -c 'import sys; sys.modules["jsonschema"] = None; import agentctl, delivery; sys.exit(agentctl.main(["validate", "policy", "examples/policy.example.json"]))' > /dev/null
printf '%s\n' 'PASS: runtime works without the test-only reference validator.'
