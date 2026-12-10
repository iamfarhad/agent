#!/usr/bin/env bash
# Offline smoke tests; fake Claude CLI, temporary Git repository, no API use.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
mkdir -p "$tmp/bin" "$tmp/project with spaces" "$tmp/not-git" "$tmp/source/scripts"
cp "$root/scripts/bootstrap.sh" "$tmp/source/scripts/bootstrap.sh"
mkdir -p "$tmp/source/prompts"
cp "$root/prompts/CardWing-Claude-Code-Agent-Team-v3.md" "$tmp/source/prompts/"
git -C "$tmp/project with spaces" init -q
git -C "$tmp/project with spaces" -c user.name=Fixture -c user.email=fixture@example.invalid commit --allow-empty -qm fixture
export CAPTURE="$tmp/capture"
cat > "$tmp/bin/claude" <<'MOCK'
#!/usr/bin/env bash
case ${1:-} in
  --version) echo 'fixture 1.0';;
  --help) echo '--permission-mode --add-dir';;
  *) printf '%s\n' "$PWD" "$@" > "$CAPTURE";;
esac
MOCK
chmod +x "$tmp/bin/claude"
export PATH="$tmp/bin:$PATH"
script="$tmp/source/scripts/bootstrap.sh"
bash -n "$script"
bash "$script" --help >/dev/null
bash "$script" --check "$tmp/project with spaces" > "$tmp/check.log" 2>&1
grep -q 'Preflight passed' "$tmp/check.log"
[[ ! -e "$CAPTURE" ]]
bash "$script" "$tmp/project with spaces" > "$tmp/launch.log" 2>&1
grep -Fxq "$(cd "$tmp/project with spaces" && pwd -P)" "$CAPTURE"
grep -Fxq -- '--permission-mode' "$CAPTURE"
grep -Fxq 'plan' "$CAPTURE"
grep -Fxq -- '--add-dir' "$CAPTURE"
grep -Fxq "$(cd "$tmp/source/prompts" && pwd -P)" "$CAPTURE"
grep -Fq 'separate explicit authorization' "$CAPTURE"
if bash "$script" "$tmp/not-git" >/dev/null 2>&1; then echo 'FAIL: accepted non-Git target'; exit 1; fi
if bash "$script" "$tmp/absent" >/dev/null 2>&1; then echo 'FAIL: accepted missing target'; exit 1; fi
git -C "$tmp/source" init -q
git -C "$tmp/source" -c user.name=Fixture -c user.email=fixture@example.invalid commit --allow-empty -qm fixture
if bash "$script" "$tmp/source" >/dev/null 2>&1; then echo 'FAIL: accepted source repository'; exit 1; fi
rm "$tmp/source/prompts/CardWing-Claude-Code-Agent-Team-v3.md"
if bash "$script" --check "$tmp/project with spaces" >/dev/null 2>&1; then echo 'FAIL: accepted missing prompt'; exit 1; fi
[[ -z $(git -C "$tmp/project with spaces" status --porcelain) ]]
printf '%s\n' 'PASS: offline bootstrap smoke tests (not live Claude Code evaluations).'
