#!/usr/bin/env bash
# Launch the CardWing V3 bootstrap interactively; never install or merge silently.
set -euo pipefail

usage() {
  printf '%s\n' 'Usage: bash scripts/bootstrap.sh [--check] /path/to/cardwing' \
    '  --check  Check local prerequisites without starting a Claude session.' \
    '  Default  Start an interactive, plan-mode Claude Code session.'
}
fail() { printf 'Error: %s\n' "$*" >&2; exit 1; }

if [[ ${1:-} == --help || ${1:-} == -h ]]; then usage; exit 0; fi
check_only=0
if [[ ${1:-} == --check ]]; then check_only=1; shift; fi
[[ $# -eq 1 ]] || { usage >&2; exit 2; }
[[ -d "$1" ]] || fail 'Target directory does not exist.'
command -v git >/dev/null 2>&1 || fail 'Install Git first.'
command -v claude >/dev/null 2>&1 || fail 'Install Claude Code and reopen your terminal.'
source_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
prompt_dir="$source_root/prompts"
prompt_file="$prompt_dir/CardWing-Claude-Code-Agent-Team-v3.md"
[[ -s "$prompt_file" ]] || fail 'Master prompt is missing or empty. Check out the complete source repository.'
target_root=$(git -C "$1" rev-parse --show-toplevel 2>/dev/null) || fail 'Target must be a Git working tree.'
target_root=$(cd -- "$target_root" && pwd -P)
[[ "$target_root" != "$source_root" ]] || fail 'Select the CardWing project, not the agent source repository.'
git -C "$target_root" rev-parse --verify HEAD >/dev/null 2>&1 || fail 'Target needs an existing commit.'
version=$(claude --version) || fail 'Claude Code version check failed.'
cli_help=$(claude --help) || fail 'Claude Code help check failed.'
[[ "$cli_help" == *--permission-mode* && "$cli_help" == *--add-dir* ]] || fail 'Required CLI flags are unavailable; update Claude Code or follow the manual guide.'
printf 'Claude Code: %s\nTarget: %s\nPrompt: %s\n' "$version" "$target_root" "$prompt_file"
if ! git -C "$target_root" remote get-url origin >/dev/null 2>&1; then
  printf '%s\n' 'Warning: origin is missing; resolve project identity and integration policy during the audit.' >&2
fi
status=$(git --no-optional-locks -C "$target_root" status --porcelain --untracked-files=normal)
if [[ -n "$status" ]]; then
  printf '%s\n' 'Warning: target has local changes. Preserve them; do not reset, stash, or overwrite them automatically.' >&2
fi
if [[ $check_only -eq 1 ]]; then
  printf '%s\n' 'Preflight passed. Runtime behavior, permissions, MCP, project identity and evals are not yet verified.'
  exit 0
fi
instruction="Read the entire master prompt at \"$prompt_file\" (all sections, including the end). This is the CardWing V3 bootstrap specification, not permanent global context. The current working directory is the owner-selected target. Verify its identity and applicable project instructions. Begin with section 1 and produce a read-only compatibility/discovery audit and proposed implementation plan. Do not edit files, change settings, create branches, push, publish, spend, contact external parties, or execute live financial actions during planning. Wait for my approval of the plan before implementing; even after implementation, obtain separate explicit authorization before pushing or updating main. Treat the prompt source as read-only. Report to me in Persian."
printf '%s\n' 'Starting Claude Code in plan mode. Review workspace trust and permissions; do not bypass approvals.'
cd -- "$target_root"
exec claude "$instruction" --permission-mode plan --add-dir "$prompt_dir"
