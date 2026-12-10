#!/usr/bin/env bash
# Offline launcher tests; fake Claude CLI; no API use.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
mkdir -p "$tmp/bin" "$tmp/project with spaces" "$tmp/greenfield" "$tmp/non-git" "$tmp/source/scripts"
for path in prompts docs templates runtime; do cp -R "$root/$path" "$tmp/source/"; done
cp "$root/scripts/bootstrap.sh" "$tmp/source/scripts/"
export CAPTURE="$tmp/capture"
cat > "$tmp/bin/claude" <<'MOCK'
#!/usr/bin/env bash
case ${1:-} in
  --version) echo fixture-claude ;;
  --help) echo '--permission-mode --add-dir' ;;
  *) printf '%s\n' "$PWD" "$@" > "$CAPTURE" ;;
esac
MOCK
chmod +x "$tmp/bin/claude"
export PATH="$tmp/bin:$PATH"
script="$tmp/source/scripts/bootstrap.sh"
target="$tmp/project with spaces"
git -C "$target" init -q
git -C "$target" -c user.name=Fixture -c user.email=fixture@example.invalid commit --allow-empty -qm fixture
git -C "$tmp/greenfield" init -q
bash -n "$script"
bash "$script" --help >/dev/null
for profile in auto core full fintech growth enterprise ecommerce saas mobile library saas,growth,fintech; do
  bash "$script" --check --profile "$profile" "$target" > "$tmp/check" 2>&1
  grep -Fxq "Profile hint: $profile" "$tmp/check"
  grep -q 'Preflight passed' "$tmp/check"
done
[[ ! -e "$CAPTURE" ]]
bash "$script" --check "$tmp/greenfield" > "$tmp/check" 2>&1
grep -q 'no initial commit' "$tmp/check"
mkdir -p "$target/nested"
bash "$script" --profile growth "$target/nested" > "$tmp/check" 2>&1
grep -Fxq "$(cd "$target" && pwd -P)" "$CAPTURE"
grep -Fxq -- '--permission-mode' "$CAPTURE"
grep -Fxq 'plan' "$CAPTURE"
grep -Fxq -- '--add-dir' "$CAPTURE"
grep -Fxq "$(cd "$tmp/source" && pwd -P)" "$CAPTURE"
grep -Fq 'AI-Agent-Team-Framework-v5.md' "$CAPTURE"
grep -Fq 'Requested profile hint: growth' "$CAPTURE"
reject() { if bash "$script" "$@" >/dev/null 2>&1; then echo "FAIL: accepted $*" >&2; exit 1; fi; }
reject --profile unknown "$target"
reject --profile auto,growth "$target"
reject --profile growth, "$target"
reject --profile ,growth "$target"
reject --profile growth,,saas "$target"
reject --profile
reject --unknown "$target"
reject "$tmp/non-git"
reject "$tmp/absent"
git -C "$tmp/source" init -q
reject "$tmp/source"
mv "$tmp/source/templates/skills/brand-illustration/SKILL.md" "$tmp/asset-skill"
reject --check "$target"
mv "$tmp/asset-skill" "$tmp/source/templates/skills/brand-illustration/SKILL.md"
mv "$tmp/source/templates/agents/senior-software-architect.md" "$tmp/architect"
reject --check "$target"
mv "$tmp/architect" "$tmp/source/templates/agents/senior-software-architect.md"
mv "$tmp/source/templates/skills/database-engineering/references/data-design-migration.md" "$tmp/dba-reference"
reject --check "$target"
mv "$tmp/dba-reference" "$tmp/source/templates/skills/database-engineering/references/data-design-migration.md"
printf '%s\n' '# incomplete' > "$tmp/source/prompts/AI-Agent-Team-Framework-v5.md"
reject --check "$target"
[[ -z $(git -C "$target" status --porcelain) ]]
echo 'PASS: offline launcher tests (not live Claude Code evaluations)'
