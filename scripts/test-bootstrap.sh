#!/usr/bin/env bash
# Offline smoke tests; fake Claude CLI, temporary Git repositories, no API use.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
mkdir -p "$tmp/bin" "$tmp/project with spaces" "$tmp/greenfield" "$tmp/not-git" "$tmp/source/scripts" "$tmp/source/prompts"
cp "$root/scripts/bootstrap.sh" "$tmp/source/scripts/bootstrap.sh"
cp "$root/prompts/"*.md "$tmp/source/prompts/"
git -C "$tmp/project with spaces" init -q
git -C "$tmp/project with spaces" -c user.name=Fixture -c user.email=fixture@example.invalid commit --allow-empty -qm fixture
git -C "$tmp/greenfield" init -q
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
target="$tmp/project with spaces"
bash -n "$script"
bash "$script" --help >/dev/null
bash "$script" --check "$target" > "$tmp/check.log" 2>&1
grep -q 'Preflight passed' "$tmp/check.log"
grep -q 'Profile hint: auto' "$tmp/check.log"
[[ ! -e "$CAPTURE" ]]
for profile in auto core full fintech growth enterprise ecommerce saas mobile library saas,growth,fintech; do
  bash "$script" --check --profile "$profile" "$target" > "$tmp/check.log" 2>&1
  grep -Fxq "Profile hint: $profile" "$tmp/check.log"
done
bash "$script" --check "$tmp/greenfield" > "$tmp/greenfield.log" 2>&1
grep -q 'no initial commit' "$tmp/greenfield.log"
mkdir -p "$target/nested"
bash "$script" --profile growth "$target/nested" > "$tmp/launch.log" 2>&1
grep -Fxq "$(cd "$target" && pwd -P)" "$CAPTURE"
grep -Fxq -- '--permission-mode' "$CAPTURE"
grep -Fxq 'plan' "$CAPTURE"
grep -Fxq -- '--add-dir' "$CAPTURE"
grep -Fxq "$(cd "$tmp/source/prompts" && pwd -P)" "$CAPTURE"
grep -Fq 'Requested profile hint: growth' "$CAPTURE"
grep -Fq 'separate explicit authorization' "$CAPTURE"
grep -Fq 'expertise.md' "$CAPTURE"
reject() { if bash "$script" "$@" >/dev/null 2>&1; then echo "FAIL: accepted $*"; exit 1; fi; }
reject --profile invalid "$target"
reject --profile auto,growth "$target"
reject --profile growth, "$target"
reject --profile ,growth "$target"
reject --profile growth,,saas "$target"
reject --profile ''
reject --profile
reject --unknown "$target"
reject "$tmp/not-git"
reject "$tmp/absent"
git -C "$tmp/source" init -q
git -C "$tmp/source" -c user.name=Fixture -c user.email=fixture@example.invalid commit --allow-empty -qm fixture
reject "$tmp/source"
mkdir -p "$target/embedded-framework/scripts" "$target/embedded-framework/prompts"
cp "$script" "$target/embedded-framework/scripts/"
cp "$root/prompts/"*.md "$target/embedded-framework/prompts/"
if bash "$target/embedded-framework/scripts/bootstrap.sh" --check "$target" >/dev/null 2>&1; then echo 'FAIL: accepted embedded source'; exit 1; fi
rm -rf -- "$target/embedded-framework"
mv "$tmp/source/prompts/expertise.md" "$tmp/expertise.md"
reject --check "$target"
mv "$tmp/expertise.md" "$tmp/source/prompts/expertise.md"
printf '%s\n' '# AI Agent Team Framework — V4' > "$tmp/source/prompts/AI-Agent-Team-Framework-v4.md"
reject --check "$target"
rm "$tmp/source/prompts/AI-Agent-Team-Framework-v4.md"
reject --check "$target"
[[ -z $(git -C "$target" status --porcelain) ]]
printf '%s\n' 'PASS: offline bootstrap smoke tests (not live Claude Code evaluations).'
