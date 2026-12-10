#!/usr/bin/env bash
# Open a reviewed plan-mode bootstrap; never install, approve or integrate silently.
set -euo pipefail
usage() {
  printf '%s\n' 'Usage: bash scripts/bootstrap.sh [--check] [--profile PROFILE] /path/to/project' \
    'Profiles: auto (default), core, full, fintech, growth, enterprise, ecommerce, saas, mobile, library.' \
    'Combine explicit profiles with commas. --check only inspects prerequisites.'
}
fail() { printf 'Error: %s\n' "$*" >&2; exit 1; }
check=0
profile=auto
while [[ $# -gt 0 ]]; do
  case "$1" in
    --help|-h) usage; exit 0 ;;
    --check) check=1; shift ;;
    --profile) [[ $# -ge 2 ]] || fail 'Missing profile value'; profile=$2; shift 2 ;;
    --) shift; break ;;
    -*) fail "Unknown option: $1" ;;
    *) break ;;
  esac
done
if [[ "$profile" != auto ]]; then
  [[ -n "$profile" && "$profile" != ,* && "$profile" != *, && "$profile" != *,,* ]] || fail 'Invalid profile list'
  IFS=, read -r -a hints <<< "$profile"
  for hint in "${hints[@]}"; do
    case "$hint" in core|full|fintech|growth|enterprise|ecommerce|saas|mobile|library) ;; *) fail "Unknown profile: $hint" ;; esac
  done
fi
[[ $# -eq 1 ]] || { usage >&2; exit 2; }
[[ -d "$1" ]] || fail 'Target directory does not exist'
command -v git >/dev/null 2>&1 || fail 'Install Git first'
command -v claude >/dev/null 2>&1 || fail 'Install Claude Code and reopen the terminal'
source_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
master="$source_root/prompts/AI-Agent-Team-Framework-v5.md"
inventory="$source_root/scripts/source-files.txt"
[[ -f "$inventory" && -s "$inventory" && ! -L "$inventory" ]] || fail 'Missing source dependency inventory'
while IFS= read -r path || [[ -n "$path" ]]; do
  [[ -n "$path" && "$path" != /* && "/$path/" != *'/../'* ]] || fail 'Invalid source dependency path'
  [[ -f "$source_root/$path" && -s "$source_root/$path" && ! -L "$source_root/$path" ]] || fail "Missing or invalid framework file: $path"
done < "$inventory"
grep -Fxq '<!-- END OF BOOTSTRAP SPECIFICATION -->' "$master" || fail 'Master prompt appears incomplete'
# Resolve the selected worktree independently of ambient Git repository/index overrides.
git_target() (
  for variable in ${!GIT_@}; do unset "$variable"; done
  export GIT_OPTIONAL_LOCKS=0
  git -c core.fsmonitor=false -c core.untrackedCache=false "$@"
)
target=$(git_target -C "$1" rev-parse --show-toplevel 2>/dev/null) || fail 'Use an existing Git working tree or see the manual local-only guide'
target=$(cd -- "$target" && pwd -P)
case "$target/" in "$source_root/"*) fail 'Select your project, not the framework checkout or a repository within it' ;; esac
case "$source_root/" in "$target/"*) fail 'Keep the framework checkout outside the target working tree' ;; esac
version=$(claude --version) || fail 'Claude Code version check failed'
help=$(claude --help) || fail 'Claude Code help check failed'
[[ "$help" == *--permission-mode* && "$help" == *--add-dir* ]] || fail 'Required CLI flags unavailable; see manual guide'
printf 'Claude Code: %s\nTarget: %s\nProfile hint: %s\nMaster: %s\n' "$version" "$target" "$profile" "$master"
if command -v agentctl >/dev/null 2>&1; then
  runtime_version=$(agentctl --version) || fail 'agentctl version check failed'
  printf 'Runtime: %s\n' "$runtime_version"
  if [[ "$runtime_version" != 5.1.1 ]]; then
    printf '%s\n' 'Note: runtime version differs from this V5.1.1 source. Review and reinstall the matching runtime before governed use.' >&2
  fi
else
  printf '%s\n' 'Note: agentctl not on PATH. Install the reviewed runtime separately before activating governed mode (docs/RUNTIME.md).'
fi
if ! git_target -C "$target" rev-parse --verify HEAD >/dev/null 2>&1; then printf '%s\n' 'Warning: no initial commit; greenfield discovery supported.' >&2; fi
if ! git_target -C "$target" remote get-url origin >/dev/null 2>&1; then printf '%s\n' 'Note: no origin; local-only work supported.' >&2; fi
status=$(git_target -C "$target" status --porcelain --untracked-files=normal) || fail 'Cannot verify target working-tree status'
if [[ -n "$status" ]]; then printf '%s\n' 'Warning: preserve existing local changes.' >&2; fi
if [[ "$check" -eq 1 ]]; then printf '%s\n' 'Preflight passed. No runtime, model, permission or domain evaluation has been established.'; exit 0; fi
instruction="Read the entire master at \"$master\" and its profiles, expertise, evaluations, runtime/design/architecture documentation and applicable templates in the reviewed source directory. Use the active V5 specification. Requested profile hint: $profile. Treat the current working directory as the owner-selected target. Discover actual project and capabilities; propose a read-only implementation/migration plan including the local runtime and required operator actions. Do not edit files, change settings, create branches, install dependencies, configure MCP, push, publish, spend, contact external parties or execute live actions until authorized. Wait for my local plan approval. Separate approval is required for remote integration, live actions and model evaluation costs. Treat the framework source as read-only. Report in my established/requested language."
printf '%s\n' 'Starting Claude Code in plan mode; review trust and permission prompts.'
cd -- "$target"
exec claude "$instruction" --permission-mode plan --add-dir "$source_root"
