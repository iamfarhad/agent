#!/usr/bin/env bash
# Offline launcher tests; fake Claude CLI; no API use.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
mkdir -p "$tmp/bin" "$tmp/project with spaces" "$tmp/greenfield" "$tmp/non-git" "$tmp/source/scripts" "$tmp/unborn with files" "$tmp/unborn staged" "$tmp/unborn ignored"
while IFS= read -r path; do
  mkdir -p "$tmp/source/$(dirname "$path")"
  cp "$root/$path" "$tmp/source/$path"
done < "$root/scripts/source-files.txt"
cp "$root/scripts/bootstrap.sh" "$root/scripts/source-files.txt" "$tmp/source/scripts/"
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
for path in "$tmp/unborn with files" "$tmp/unborn staged" "$tmp/unborn ignored"; do git -C "$path" init -q; done
printf 'notes\n' > "$tmp/unborn with files/.notes"
printf 'staged\n' > "$tmp/unborn staged/staged.txt"
git -C "$tmp/unborn staged" add staged.txt
printf 'secret\n' > "$tmp/unborn ignored/.env"
printf '.env\n' >> "$tmp/unborn ignored/.git/info/exclude"
bash -n "$script"
bash "$script" --help >/dev/null
for profile in auto core full fintech growth enterprise ecommerce saas mobile library saas,growth,fintech; do
  bash "$script" --check --profile "$profile" "$target" > "$tmp/check" 2>&1
  grep -Fxq "Profile hint: $profile" "$tmp/check"
  grep -q 'Preflight passed' "$tmp/check"
  grep -Fxq 'Workflow: existing' "$tmp/check"
done
[[ ! -e "$CAPTURE" ]]
# An ambient GIT_DIR / GIT_WORK_TREE must not select a different repository.
GIT_DIR="$tmp/greenfield/.git" GIT_WORK_TREE="$tmp/greenfield" bash "$script" --check "$target" > "$tmp/check" 2>&1
grep -Fxq "Target: $(cd "$target" && pwd -P)" "$tmp/check"
bash "$script" --check "$tmp/greenfield" > "$tmp/check" 2>&1
grep -q 'no initial commit' "$tmp/check"
grep -Fxq 'Workflow: greenfield' "$tmp/check"
for path in "$tmp/unborn with files" "$tmp/unborn staged" "$tmp/unborn ignored"; do
  bash "$script" --check "$path" > "$tmp/check" 2>&1
  grep -Fxq 'Workflow: existing' "$tmp/check"
done
# Empty but already committed is existing by default; override explicitly when intended.
bash "$script" --check --workflow greenfield "$target" > "$tmp/check" 2>&1
grep -Fxq 'Workflow: greenfield' "$tmp/check"
bash "$script" --check --workflow existing "$tmp/greenfield" > "$tmp/check" 2>&1
grep -Fxq 'Workflow: existing' "$tmp/check"
[[ ! -e "$CAPTURE" ]]
mkdir -p "$target/nested"
bash "$script" --profile growth "$target/nested" > "$tmp/check" 2>&1
grep -Fxq "$(cd "$target" && pwd -P)" "$CAPTURE"
grep -Fxq -- '--permission-mode' "$CAPTURE"
grep -Fxq 'plan' "$CAPTURE"
grep -Fxq -- '--add-dir' "$CAPTURE"
grep -Fxq "$(cd "$tmp/source" && pwd -P)" "$CAPTURE"
grep -Fq 'AI-Agent-Team-Framework-v5.md' "$CAPTURE"
grep -Fq 'Requested profile hint: growth' "$CAPTURE"
grep -Fq 'prompts/workflows/existing.md' "$CAPTURE"
grep -Fq 'prompts/workflows/install-approval.md' "$CAPTURE"
bash "$script" --profile full,fintech "$tmp/greenfield" > "$tmp/check" 2>&1
grep -Fq 'prompts/workflows/greenfield.md' "$CAPTURE"
grep -Fq 'Team installation approval does not authorize product implementation' "$CAPTURE"
for flow in feature redesign bugfix review evaluate; do
  bash "$script" --workflow "$flow" "$target" > "$tmp/check" 2>&1
  grep -Fq "prompts/workflows/$flow.md" "$CAPTURE"
  grep -Fq 'actual installed V5 team' "$CAPTURE"
  grep -Fq 'Do not reload the entire one-time bootstrap specification' "$CAPTURE"
  if grep -Fq 'AI-Agent-Team-Framework-v5.md' "$CAPTURE"; then echo 'FAIL: daily workflow loads master' >&2; exit 1; fi
  grep -Fxq 'plan' "$CAPTURE"
done
# GUI prompt generation must not invoke even the CLI's version/help commands.
cp "$tmp/bin/claude" "$tmp/claude-original"
cat > "$tmp/bin/claude" <<'NOCLI'
#!/usr/bin/env bash
printf 'Unexpected CLI call\n' >&2
exit 91
NOCLI
rm -f "$CAPTURE"
bash "$script" --prompt-only --profile full,fintech "$tmp/greenfield" > "$tmp/gui" 2> "$tmp/gui-log"
grep -Fq 'prompts/workflows/greenfield.md' "$tmp/gui"
grep -Fq 'Requested profile hint: full,fintech' "$tmp/gui"
grep -Fq "Verify the primary project root is exactly \"$(cd "$tmp/greenfield" && pwd -P)\"" "$tmp/gui"
grep -Fxq 'Workflow: greenfield' "$tmp/gui-log"
[[ $(wc -l < "$tmp/gui") -eq 1 ]]
if grep -q 'Workflow: greenfield' "$tmp/gui"; then echo 'FAIL: diagnostics mixed with GUI prompt' >&2; exit 1; fi
[[ ! -e "$CAPTURE" ]]
bash "$script" --prompt-only --workflow feature "$target" > "$tmp/gui" 2> "$tmp/gui-log"
grep -Fq 'prompts/workflows/feature.md' "$tmp/gui"
if grep -Fq 'AI-Agent-Team-Framework-v5.md' "$tmp/gui"; then echo 'FAIL: GUI daily workflow loads master' >&2; exit 1; fi
mv "$tmp/claude-original" "$tmp/bin/claude"
chmod +x "$tmp/bin/claude"
reject() { if bash "$script" "$@" >/dev/null 2>&1; then echo "FAIL: accepted $*" >&2; exit 1; fi; }
reject --workflow unknown "$target"
reject --workflow
reject --workflow feature --profile full "$target"
reject --workflow evaluate --profile mobile "$target"
reject --check --prompt-only "$target"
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
for path in runtime/controller.py templates/agents/code-reviewer.md templates/skills/technical-seo/SKILL.md examples/contracts.schema.json prompts/workflows/greenfield.md prompts/workflows/install-approval.md prompts/workflows/evaluate.md docs/INTERFACES.md; do
  mv "$tmp/source/$path" "$tmp/missing-file"
  reject --check "$target"
  mv "$tmp/missing-file" "$tmp/source/$path"
done
mv "$tmp/source/scripts/source-files.txt" "$tmp/source-list"
reject --check "$target"
mv "$tmp/source-list" "$tmp/source/scripts/source-files.txt"
printf '%s\n' '# incomplete' > "$tmp/source/prompts/AI-Agent-Team-Framework-v5.md"
reject --check "$target"
[[ -z $(git -C "$target" status --porcelain) ]]
# A launch must not scaffold the empty target, even on the explicit product path.
[[ -z $(git -C "$tmp/greenfield" status --porcelain --untracked-files=all) ]]
[[ ! -e "$tmp/greenfield/.claude" ]]
echo 'PASS: offline launcher tests (not live Claude Code evaluations)'
