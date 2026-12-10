#!/usr/bin/env bash
# Launch a project-scoped AI team bootstrap; no automatic edits or remote integration.
set -euo pipefail

usage() {
  printf '%s\n' 'Usage: bash scripts/bootstrap.sh [--check] [--profile PROFILE] /path/to/project' \
    '  --check    Check local prerequisites; do not start a Claude session.' \
    '  --profile  auto (default), core, full, fintech, growth, enterprise,' \
    '             ecommerce, saas, mobile, library. Comma-separated overlays allowed.' \
    '  Default    Start an interactive, plan-mode Claude Code session.'
}
fail() { printf 'Error: %s\n' "$*" >&2; exit 1; }
check_only=0
profile=auto
while [[ $# -gt 0 ]]; do
  case "$1" in
    --help|-h) usage; exit 0 ;;
    --check) check_only=1; shift ;;
    --profile) [[ $# -ge 2 ]] || fail 'Missing profile value.'; profile=$2; shift 2 ;;
    --) shift; break ;;
    -*) fail "Unknown option: $1" ;;
    *) break ;;
  esac
done
if [[ "$profile" != auto ]]; then
  [[ "$profile" != ,* && "$profile" != *, && "$profile" != *,,* && -n "$profile" ]] || fail 'Invalid profile list.'
  IFS=, read -r -a hints <<< "$profile"
  for hint in "${hints[@]}"; do
    case "$hint" in
      core|full|fintech|growth|enterprise|ecommerce|saas|mobile|library) ;;
      *) fail "Unknown profile: $hint" ;;
    esac
  done
fi
[[ $# -eq 1 ]] || { usage >&2; exit 2; }
[[ -d "$1" ]] || fail 'Target directory does not exist.'
command -v git >/dev/null 2>&1 || fail 'Install Git first.'
command -v claude >/dev/null 2>&1 || fail 'Install Claude Code and reopen your terminal.'
source_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
prompt_dir="$source_root/prompts"
prompt_file="$prompt_dir/AI-Agent-Team-Framework-v4.md"
[[ -s "$prompt_file" ]] || fail 'Master prompt is missing or empty. Check out the complete source repository.'
grep -Fxq '# AI Agent Team Framework — V4' "$prompt_file" || fail 'Unexpected master prompt header.'
grep -Fxq '<!-- END OF BOOTSTRAP SPECIFICATION -->' "$prompt_file" || fail 'Master prompt appears incomplete.'
for companion in profiles.md expertise.md evaluations.md; do
  [[ -s "$prompt_dir/$companion" ]] || fail "Missing companion: $companion"
done
target_root=$(git -C "$1" rev-parse --show-toplevel 2>/dev/null) || fail 'Target must be a Git working tree. See the greenfield/manual guide.'
target_root=$(cd -- "$target_root" && pwd -P)
case "$target_root/" in "$source_root/"*) fail 'Select your project, not the framework checkout or a repository within it.' ;; esac
case "$source_root/" in "$target_root/"*) fail 'Keep the framework checkout outside the target working tree.' ;; esac
version=$(claude --version) || fail 'Claude Code version check failed.'
cli_help=$(claude --help) || fail 'Claude Code help check failed.'
[[ "$cli_help" == *--permission-mode* && "$cli_help" == *--add-dir* ]] || fail 'Required CLI flags are unavailable; update Claude Code or follow the manual guide.'
printf 'Claude Code: %s\nTarget: %s\nProfile hint: %s\nPrompt: %s\n' "$version" "$target_root" "$profile" "$prompt_file"
if ! git -C "$target_root" rev-parse --verify HEAD >/dev/null 2>&1; then
  printf '%s\n' 'Warning: no initial commit. Discover greenfield requirements; do not invent conventions or create history without approval.' >&2
fi
if ! git -C "$target_root" remote get-url origin >/dev/null 2>&1; then
  printf '%s\n' 'Note: origin is missing; a local-only project is supported. Do not invent a remote or integration policy.' >&2
fi
status=$(git --no-optional-locks -C "$target_root" status --porcelain --untracked-files=normal)
if [[ -n "$status" ]]; then
  printf '%s\n' 'Warning: target has local changes. Preserve them; do not reset, stash, or overwrite them automatically.' >&2
fi
if [[ $check_only -eq 1 ]]; then
  printf '%s\n' 'Preflight passed. Runtime behavior, permissions, project profile, MCP and evaluations are not yet verified.'
  exit 0
fi
instruction="Read the entire master prompt at \"$prompt_file\" (all sections, including the end) and all three companion files (profiles.md, expertise.md, evaluations.md). This is the AI Agent Team Framework V4 bootstrap specification, not permanent global context. The current directory is the owner-selected target. Requested profile hint: $profile. Discover the actual project and applicable rules; validate the hint and propose any needed profile combinations. Begin with a read-only compatibility/discovery audit and proposed implementation plan. Do not edit files, change settings, create branches, push, publish, spend, contact external parties, or execute live actions during planning. Wait for my approval of the plan before implementing; even after implementation, obtain separate explicit authorization before pushing or integrating into the default/protected branch. Treat the prompt source as read-only. Use my established or requested reporting language; ask or use English if none is known."
printf '%s\n' 'Starting Claude Code in plan mode. Review workspace trust and permissions; do not bypass approvals.'
cd -- "$target_root"
exec claude "$instruction" --permission-mode plan --add-dir "$prompt_dir"
