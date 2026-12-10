#!/usr/bin/env bash
# Open a reviewed plan-mode bootstrap; never install, approve or integrate silently.
set -euo pipefail
usage() {
  printf '%s\n' 'Usage: bash scripts/bootstrap.sh [--check | --prompt-only] [--profile PROFILE] [--workflow WORKFLOW] /path/to/project' \
    'Profiles: auto (default), core, full, fintech, growth, enterprise, ecommerce, saas, mobile, library.' \
    'Workflows: auto (default), greenfield, existing, feature, redesign, bugfix, review, evaluate.' \
    'Profiles apply to bootstrap workflows only. --check reports the selection without launching Claude.' \
    '--prompt-only prints the launch instruction for a GUI session; no Claude CLI is required or started.'
}
fail() { printf 'Error: %s\n' "$*" >&2; exit 1; }
check=0
prompt_only=0
profile=auto
workflow=auto
while [[ $# -gt 0 ]]; do
  case "$1" in
    --help|-h) usage; exit 0 ;;
    --check) check=1; shift ;;
    --prompt-only) prompt_only=1; shift ;;
    --profile) [[ $# -ge 2 ]] || fail 'Missing profile value'; profile=$2; shift 2 ;;
    --workflow) [[ $# -ge 2 ]] || fail 'Missing workflow value'; workflow=$2; shift 2 ;;
    --) shift; break ;;
    -*) fail "Unknown option: $1" ;;
    *) break ;;
  esac
done
[[ "$check" -eq 0 || "$prompt_only" -eq 0 ]] || fail 'Use either --check or --prompt-only, not both'
case "$workflow" in
  auto|greenfield|existing) ;;
  feature|redesign|bugfix|review|evaluate) [[ "$profile" == auto ]] || fail 'Profiles apply to bootstrap workflows only' ;;
  *) fail "Unknown workflow: $workflow" ;;
esac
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
if [[ "$prompt_only" -eq 0 ]]; then
  command -v claude >/dev/null 2>&1 || fail 'Install Claude Code and reopen the terminal; use --prompt-only for a GUI session'
else
  # Keep stdout exclusively for the copyable launch instruction.
  exec 3>&1 1>&2
fi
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
# Classify conservatively: an uncommitted project may already contain real code,
# ignored/hidden files or docs. Only a genuinely empty unborn worktree is auto-greenfield.
has_head=0
if git_target -C "$target" rev-parse --verify HEAD >/dev/null 2>&1; then has_head=1; fi
if [[ "$workflow" == auto ]]; then
  workflow=existing
  if [[ "$has_head" -eq 0 ]]; then
    empty_worktree() (
      shopt -s dotglob nullglob
      for entry in "$target"/*; do
        [[ "$entry" == "$target/.git" ]] || return 1
      done
    )
    if empty_worktree; then workflow=greenfield; fi
  fi
fi
workflow_prompt="$source_root/prompts/workflows/$workflow.md"
[[ -f "$workflow_prompt" && -s "$workflow_prompt" && ! -L "$workflow_prompt" ]] || fail "Missing workflow prompt: $workflow"
if [[ "$prompt_only" -eq 0 ]]; then
  version=$(claude --version) || fail 'Claude Code version check failed'
  help=$(claude --help) || fail 'Claude Code help check failed'
  [[ "$help" == *--permission-mode* && "$help" == *--add-dir* ]] || fail 'Required CLI flags unavailable; see manual guide'
  printf 'Claude Code: %s\n' "$version"
else
  printf '%s\n' 'GUI prompt only: Claude version, permissions and tools must be verified in the actual GUI session.'
fi
printf 'Target: %s\nProfile hint: %s\nWorkflow: %s\nWorkflow prompt: %s\n' "$target" "$profile" "$workflow" "$workflow_prompt"
if [[ "$workflow" == greenfield || "$workflow" == existing ]]; then printf 'Master: %s\n' "$master"; fi
if command -v agentctl >/dev/null 2>&1; then
  runtime_version=$(agentctl --version) || fail 'agentctl version check failed'
  printf 'Runtime: %s\n' "$runtime_version"
  if [[ "$runtime_version" != 5.1.2 ]]; then
    printf '%s\n' 'Note: framework V5.1.2 expects runtime 5.1.2. Review and install the matching runtime before governed use.' >&2
  fi
else
  printf '%s\n' 'Note: agentctl not on PATH. Install the reviewed runtime separately before activating governed mode (docs/RUNTIME.md).'
fi
if [[ "$has_head" -eq 0 ]]; then printf '%s\n' 'Warning: no initial commit; greenfield discovery supported.' >&2; fi
if ! git_target -C "$target" remote get-url origin >/dev/null 2>&1; then printf '%s\n' 'Note: no origin; local-only work supported.' >&2; fi
status=$(git_target -C "$target" status --porcelain --untracked-files=normal) || fail 'Cannot verify target working-tree status'
if [[ -n "$status" ]]; then printf '%s\n' 'Warning: preserve existing local changes.' >&2; fi
if [[ "$check" -eq 1 ]]; then printf '%s\n' 'Preflight passed. No runtime, model, permission or domain evaluation has been established.'; exit 0; fi
# Common safety envelope for bootstrap and daily workflow entrypoints.
common="Verify the primary project root is exactly \"$target\" before proceeding; if the active root differs, stop and ask the owner to open the intended root. Treat the framework source \"$source_root\" as read-only, not as the target. Start read-only; preserve existing work and settings. Do not edit files, change settings, create branches, install dependencies, configure MCP, push, publish, spend, contact external parties or execute live actions until authorized. Wait for my reviewed local plan approval. Separate approval is required for remote integration, live actions and model evaluation costs. Report in my established/requested language."
case "$workflow" in
  greenfield|existing)
    instruction="Read the entire master at \"$master\" and its profiles, expertise, evaluations, runtime/design/architecture documentation, docs/INTERFACES.md and applicable templates. Use the active V5 specification. Requested profile hint: $profile. Read the selected workflow at \"$workflow_prompt\". Follow it for discovery and a read-only implementation/migration plan including required operator actions. After explicit local plan approval read \"$source_root/prompts/workflows/install-approval.md\" in the same session. Team installation approval does not authorize product implementation. $common"
    ;;
  *)
    instruction="Read the selected workflow at \"$workflow_prompt\". Act as the main orchestrator of the actual installed V5 team. Read the target's compact routing, installed definitions, relevant policy and source/evidence only as needed. If the team or required controls are missing, report the gap and propose a reviewed bootstrap or migration; do not silently install. Ask for the task brief if missing. Do not reload the entire one-time bootstrap specification for routine work. $common"
    ;;
esac
if [[ "$prompt_only" -eq 1 ]]; then
  printf '%s\n' "In Claude Code GUI, select Plan mode, open the exact target and authorize read access to the reviewed framework folder before submitting this instruction. $instruction" >&3
  exit 0
fi
printf '%s\n' 'Starting Claude Code in plan mode; review trust and permission prompts.' 
cd -- "$target"
exec claude "$instruction" --permission-mode plan --add-dir "$source_root"
