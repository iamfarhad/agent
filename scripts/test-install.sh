#!/usr/bin/env bash
# Offline tests: fake Python package installation and fake Claude / clipboard.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
export HOME="$tmp/home"
mkdir -p "$HOME" "$tmp/bin" "$tmp/project with spaces"
project="$tmp/project with spaces"
export CALLS="$tmp/calls" CLIP="$tmp/clip" LAUNCH="$tmp/launch"
export PATH="$tmp/bin:$PATH"
cat > "$tmp/bin/python3" <<'MOCK'
#!/usr/bin/env bash
set -eu
printf 'python3 %s\n' "$*" >> "$CALLS"
case "$*" in
  '-I -c '*) exit 0 ;;
  '-I -m venv '*) dest=$4 ;;
  *) exit 88 ;;
esac
mkdir -p "$dest/bin"
cat > "$dest/bin/python" <<'PY'
#!/usr/bin/env bash
printf 'venv python %s\n' "$*" >> "$CALLS"
if [[ "$*" == '-I -m pip install '* ]]; then
  [[ "${FAIL_PIP:-0}" == 0 ]] || exit 55
  cat > "$(dirname "$0")/agentctl" <<'CTL'
#!/usr/bin/env bash
printf '5.2.0\n'
CTL
  chmod +x "$(dirname "$0")/agentctl"
  cp "$(dirname "$0")/agentctl" "$(dirname "$0")/agent-delivery"
elif [[ "$*" == '-I -m agentctl --version' || "$*" == '-I -m delivery --version' ]]; then
  [[ -x "$(dirname "$0")/agentctl" ]] || exit 77
  printf '5.2.0\n'
else
  exit 88
fi
PY
chmod +x "$dest/bin/python"
MOCK
cat > "$tmp/bin/claude" <<'MOCK'
#!/usr/bin/env bash
case ${1:-} in
  --version) echo fixture-claude ;;
  --help) echo '--permission-mode --add-dir' ;;
  *) printf '%s\n' "$PWD" "$@" > "$LAUNCH" ; command -v agentctl >> "$LAUNCH" ;;
esac
MOCK
cat > "$tmp/bin/pbcopy" <<'MOCK'
#!/usr/bin/env bash
cat > "$CLIP"
MOCK
chmod +x "$tmp/bin/"*
git -C "$project" init -q -b main
git -C "$project" -c user.name=Fixture -c user.email=fixture@example.invalid commit --allow-empty -qm initial
run() { (cd "$project" && bash "$root/install.sh" "$@"); }
reject() { if run "$@" > "$tmp/out" 2> "$tmp/log"; then echo "FAIL: accepted $*" >&2; exit 1; fi; }
run --help >/dev/null
run --check > "$tmp/out" 2> "$tmp/log"
grep -q 'Preflight passed' "$tmp/out"
[[ ! -e "$CALLS" && ! -e "$LAUNCH" && ! -e "$HOME/.venvs" ]]
# Wrong branch / invalid flags fail before any runtime or clipboard writes.
git -C "$project" switch -qc feature/setup
reject --gui
reject --profile unknown
reject --gui --prompt-only
reject --workflow feature
[[ ! -e "$CALLS" && ! -e "$CLIP" && ! -e "$HOME/.venvs" ]]
git -C "$project" switch -q main
mkdir -p "$HOME/.venvs/agent-team-v5/bin"
printf 'old runtime\n' > "$HOME/.venvs/agent-team-v5/keep"
# GUI preparation installs one matching version and includes its absolute executable path.
run --gui --profile full,fintech > "$tmp/out" 2> "$tmp/log"
[[ ! -s "$tmp/out" && ! -e "$LAUNCH" ]]
venv="$HOME/.venvs/agent-team-v5-5.2.0"
grep -Fq "$venv/bin/agentctl" "$CLIP"
grep -Fq 'approved installation branch is exactly "main"' "$CLIP"
grep -Fq 'Requested profile hint: full,fintech' "$CLIP"
[[ $(grep -c 'venv python -I -m pip install' "$CALLS") -eq 1 ]]
[[ $(cat "$HOME/.venvs/agent-team-v5/keep") == 'old runtime' ]]
# Repeat is idempotent and outputs only the prompt in prompt-only mode.
run --prompt-only > "$tmp/out" 2> "$tmp/log"
[[ $(wc -l < "$tmp/out") -eq 1 ]]
grep -Fq "$venv/bin/agentctl" "$tmp/out"
[[ $(grep -c 'venv python -I -m pip install' "$CALLS") -eq 1 ]]
run > "$tmp/out" 2> "$tmp/log"
grep -Fxq "$venv/bin/agentctl" "$LAUNCH"
grep -Fxq 'plan' "$LAUNCH"
[[ -z $(git -C "$project" status --porcelain) ]]
# Failed runtime install must not launch Claude or replace clipboard; old env preserved.
mv "$venv" "$tmp/verified-venv"
cp "$CLIP" "$tmp/old-clip"
rm "$LAUNCH"
FAIL_PIP=1 reject --gui
cmp "$CLIP" "$tmp/old-clip"
[[ ! -e "$LAUNCH" && -e "$HOME/.venvs/agent-team-v5/keep" ]]
reject --gui
[[ ! -e "$LAUNCH" ]]
echo 'PASS: offline easy-installer tests (no package downloads or live Claude/GUI)'
