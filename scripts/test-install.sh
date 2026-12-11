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
# The installer and the fixtures read one version source.
VERSION=$(sed -n 's/^version = "\(.*\)"$/\1/p' "$root/runtime/pyproject.toml")
[[ -n "$VERSION" && $(bash "$root/install.sh" --version) == "$VERSION" ]]
export VERSION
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
printf '%s\n' "$VERSION"
CTL
  chmod +x "$(dirname "$0")/agentctl"
  cp "$(dirname "$0")/agentctl" "$(dirname "$0")/agent-delivery"
elif [[ "$*" == '-I -m agentctl --version' || "$*" == '-I -m delivery --version' ]]; then
  [[ -x "$(dirname "$0")/agentctl" ]] || exit 77
  printf '%s\n' "$VERSION"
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
run --gui --profile full,fintech > "$tmp/out" 2> "$tmp/first-log"
[[ ! -s "$tmp/out" && ! -e "$LAUNCH" ]]
venv="$HOME/.venvs/agent-team-v5-$VERSION"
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
# The package is built from a private copy: the framework checkout is not the pip source.
if grep -Fq "pip install --disable-pip-version-check --no-input $root/runtime" "$CALLS"; then echo 'FAIL: built inside the framework checkout' >&2; exit 1; fi
grep -Fq 'venv python -I -m pip install --disable-pip-version-check --no-input ' "$CALLS"
# A new runtime next to an earlier one names it, so the operator can retire it deliberately.
grep -Fq "$HOME/.venvs/agent-team-v5" "$tmp/first-log"
# Failed runtime install must not launch Claude or replace clipboard; old env preserved.
mv "$venv" "$tmp/verified-venv"
cp "$CLIP" "$tmp/old-clip"
rm "$LAUNCH"
FAIL_PIP=1 reject --gui
cmp "$CLIP" "$tmp/old-clip"
[[ ! -e "$LAUNCH" && -e "$HOME/.venvs/agent-team-v5/keep" ]]
# The incomplete environment is moved aside, never deleted and never left blocking a retry.
[[ ! -e "$venv" ]]
failed=("$venv".failed-*)
[[ ${#failed[@]} -eq 1 && -x "${failed[0]}/bin/python" ]]
grep -Fq "${failed[0]}" "$tmp/log"
run --gui > "$tmp/out" 2> "$tmp/log"
[[ -x "$venv/bin/agentctl" && ! -e "$LAUNCH" ]]
if grep -Fq "${failed[0]}" "$tmp/log"; then echo 'FAIL: a failed environment listed as an earlier runtime' >&2; exit 1; fi
# An unusable runtime from another run stops the installer; --repair moves it aside and reinstalls.
rm "$venv/bin/agent-delivery"
reject --gui
grep -Fq -- '--repair' "$tmp/log"
[[ -e "$venv/bin/agentctl" ]]
reject --check --repair
run --repair --prompt-only > "$tmp/out" 2> "$tmp/log"
[[ -x "$venv/bin/agent-delivery" && $(wc -l < "$tmp/out") -eq 1 ]]
failed=("$venv".failed-*)
[[ ${#failed[@]} -eq 2 ]]
# A Python older than 3.10 as python3 (stock macOS) is skipped for a newer python3.x.
# python3.14 is the first versioned name tried, so no real interpreter on PATH is used.
mv "$venv" "$tmp/verified-venv-2"
mv "$tmp/bin/python3" "$tmp/bin/python3.14"
printf '%s\n' '#!/usr/bin/env bash' 'exit 1' > "$tmp/bin/python3"
chmod +x "$tmp/bin/python3"
: > "$CALLS"
run --prompt-only > "$tmp/out" 2> "$tmp/log"
grep -Fq 'python3 -I -m venv' "$CALLS"
grep -Fq "$tmp/bin/python3.14" "$tmp/log"
[[ -x "$venv/bin/agentctl" ]]
# An explicit interpreter that is unsuitable is an error, not a silent fallback.
mv "$venv" "$tmp/verified-venv-3"
AGENT_TEAM_PYTHON="$tmp/bin/python3" reject --prompt-only
[[ ! -e "$venv" ]]
AGENT_TEAM_PYTHON="$tmp/absent-python" reject --prompt-only
mv "$tmp/bin/python3.14" "$tmp/bin/python3"
# --update fast-forwards a clean framework checkout and continues with the NEW installer.
upstream="$tmp/upstream"
clone="$tmp/framework"
mkdir -p "$upstream/scripts"
while IFS= read -r path; do
  mkdir -p "$upstream/$(dirname "$path")"
  cp "$root/$path" "$upstream/$path"
done < "$root/scripts/source-files.txt"
cp "$root/install.sh" "$upstream/install.sh"
cp "$root/scripts/bootstrap.sh" "$root/scripts/source-files.txt" "$upstream/scripts/"
fixture_git() { git -C "$1" -c user.name=Fixture -c user.email=fixture@example.invalid "${@:2}"; }
git -C "$upstream" init -q -b main
fixture_git "$upstream" add -A
fixture_git "$upstream" commit -qm release
git clone -q "$upstream" "$clone"
update() { (cd "$project" && bash "$clone/install.sh" "$@"); }
update --update --check > "$tmp/out" 2> "$tmp/log"
grep -q 'already up to date' "$tmp/log"
grep -q 'Preflight passed' "$tmp/out"
printf '%s\n' '#!/usr/bin/env bash' 'printf "%s\n" "new installer: $*"' > "$upstream/install.sh"
fixture_git "$upstream" commit -qam 'next release'
update --update --check --profile full > "$tmp/out" 2> "$tmp/log"
grep -Fxq 'new installer: --check --profile full -- '"$project" "$tmp/out"
grep -q 'next release' "$tmp/log"
[[ $(git -C "$clone" rev-parse HEAD) == $(git -C "$upstream" rev-parse HEAD) ]]
# Local changes or a diverged checkout are never merged, stashed or discarded.
git -C "$clone" reset -q --hard HEAD~1
printf '%s\n' '# local edit' >> "$clone/install.sh"
if update --update --check > "$tmp/out" 2> "$tmp/log"; then echo 'FAIL: updated a modified checkout' >&2; exit 1; fi
grep -q 'local changes' "$tmp/log"
grep -Fxq '# local edit' "$clone/install.sh"
git -C "$clone" checkout -q -- install.sh
fixture_git "$clone" commit -q --allow-empty -m 'local commit'
if update --update --check > "$tmp/out" 2> "$tmp/log"; then echo 'FAIL: merged a diverged checkout' >&2; exit 1; fi
grep -q 'Fast-forward update failed' "$tmp/log"
[[ $(git -C "$clone" log -1 --format=%s) == 'local commit' ]]
# A plain download (no Git metadata) is told to update by hand.
rm -rf "$clone/.git"
if update --update --check > "$tmp/out" 2> "$tmp/log"; then echo 'FAIL: updated a non-Git folder' >&2; exit 1; fi
grep -q 'not a Git checkout' "$tmp/log"
echo 'PASS: offline easy-installer tests (no package downloads or live Claude/GUI)'
