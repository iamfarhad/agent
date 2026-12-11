#!/usr/bin/env bash
# Open a reviewed plan-mode bootstrap; never install, approve or integrate silently.
set -euo pipefail
usage() {
  printf '%s\n' 'Usage: bash scripts/bootstrap.sh [--check | --prompt-only] [--profile PROFILE] [--workflow WORKFLOW] [--branch BRANCH] /path/to/project' \
    'Profiles: auto (default), core, full, fintech, growth, enterprise, ecommerce, saas, mobile, library.' \
    'Workflows: auto (default), greenfield, existing, feature, redesign, bugfix, review, evaluate.' \
    'Profiles and --branch apply to bootstrap workflows only. --check reports the selection without launching Claude.' \
    'Bootstrap uses the local default branch (origin/HEAD, unambiguous main/master, or a sole branch). --branch current or a named branch explicitly overrides this; no checkout or branch creation.' \
    '--prompt-only prints the launch instruction for a GUI session; no Claude CLI is required or started.'
}
fail() { printf 'Error: %s\n' "$*" >&2; exit 1; }
check=0
prompt_only=0
profile=auto
workflow=auto
branch_policy=default
while [[ $# -gt 0 ]]; do
  case "$1" in
    --help|-h) usage; exit 0 ;;
    --check) check=1; shift ;;
    --prompt-only) prompt_only=1; shift ;;
    --profile) [[ $# -ge 2 ]] || fail 'Missing profile value'; profile=$2; shift 2 ;;
    --workflow) [[ $# -ge 2 ]] || fail 'Missing workflow value'; workflow=$2; shift 2 ;;
    --branch) [[ $# -ge 2 && -n "$2" ]] || fail 'Missing branch value'; branch_policy=$2; shift 2 ;;
    --) shift; break ;;
    -*) fail "Unknown option: $1" ;;
    *) break ;;
  esac
done
[[ "$check" -eq 0 || "$prompt_only" -eq 0 ]] || fail 'Use either --check or --prompt-only, not both'
case "$workflow" in
  auto|greenfield|existing) ;;
  feature|redesign|bugfix|review|evaluate) [[ "$profile" == auto && "$branch_policy" == default ]] || fail 'Profiles and --branch apply to bootstrap workflows only' ;;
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
if [[ "$prompt_only" -eq 0 && "$check" -eq 0 ]]; then
  command -v claude >/dev/null 2>&1 || fail 'Install Claude Code and reopen the terminal; use --prompt-only for a GUI session'
elif [[ "$prompt_only" -eq 1 ]]; then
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
# One version source: the runtime package metadata.
framework_version=$(sed -n 's/^version = "\([0-9][0-9A-Za-z.]*\)"$/\1/p' "$source_root/runtime/pyproject.toml" | head -n 1)
[[ -n "$framework_version" ]] || fail 'Cannot read the framework version from runtime/pyproject.toml'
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
# Installation and migration stay on the reviewed default branch. Daily tasks
# retain the project's normal feature-branch/worktree policy. Never switch branches.
installation_branch=""
current_ref=$(git_target -C "$target" symbolic-ref --quiet HEAD || true)
current_branch=""
if [[ "$current_ref" == refs/heads/* ]]; then current_branch=${current_ref#refs/heads/}; fi
if [[ "$workflow" == greenfield || "$workflow" == existing ]]; then
  [[ -n "$current_branch" ]] || fail 'Installation needs an attached local branch; select the reviewed default branch first.'
  for marker in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD rebase-merge rebase-apply BISECT_START sequencer; do
    marker_path=$(git_target -C "$target" rev-parse --git-path "$marker") || fail 'Cannot inspect Git operation state'
    [[ "$marker_path" == /* ]] || marker_path="$target/$marker_path"
    [[ ! -e "$marker_path" ]] || fail 'Finish or abort the in-progress Git operation before installing.'
  done
  case "$branch_policy" in
    current) installation_branch="$current_branch" ;;
    default)
      remote_default=$(git_target -C "$target" symbolic-ref --quiet refs/remotes/origin/HEAD || true)
      if [[ "$remote_default" == refs/remotes/origin/* ]]; then
        git_target -C "$target" show-ref --verify --quiet "$remote_default" || fail 'Cached origin/HEAD is stale. Verify the default branch and specify --branch NAME.'
        installation_branch=${remote_default#refs/remotes/origin/}
      elif [[ -n "$remote_default" ]]; then
        fail 'Cannot resolve origin/HEAD safely; specify the approved branch with --branch.'
      elif [[ "$has_head" -eq 0 ]] && ! git_target -C "$target" remote get-url origin >/dev/null 2>&1; then
        # New local repository: preserve the owner's initial branch (including custom names).
        installation_branch="$current_branch"
      else
        conventional=""
        count=0
        for candidate in main master; do
          if git_target -C "$target" show-ref --verify --quiet "refs/heads/$candidate" || git_target -C "$target" show-ref --verify --quiet "refs/remotes/origin/$candidate"; then conventional="$candidate"; count=$((count+1)); fi
        done
        if [[ "$count" -eq 1 ]]; then
          installation_branch="$conventional"
        elif [[ "$count" -eq 0 ]] && ! git_target -C "$target" remote get-url origin >/dev/null 2>&1; then
          branches=$(git_target -C "$target" for-each-ref --format='%(refname:short)' refs/heads/) || fail 'Cannot inspect local branches'
          if [[ -n "$branches" && "$branches" != *$'\n'* ]]; then installation_branch="$branches"; fi
        fi
        [[ -n "$installation_branch" ]] || fail 'Default branch is ambiguous. Verify the repository policy and specify --branch NAME (or --branch current).'
      fi
      ;;
    *) installation_branch="$branch_policy" ;;
  esac
  # --branch is a literal local branch, never a revision expression or a command.
  git_target -C "$target" check-ref-format "refs/heads/$installation_branch" >/dev/null 2>&1 || fail 'Invalid installation branch name'
  if [[ "$current_branch" != "$installation_branch" ]]; then
    printf 'Current branch: %s\nRequired installation branch: %s\n' "$current_branch" "$installation_branch" >&2
    if git_target -C "$target" show-ref --verify --quiet "refs/heads/$installation_branch"; then
      printf 'Preserve and review existing changes; select the branch yourself (for example: git switch --no-guess -- %q).\n' "$installation_branch" >&2
    else
      printf 'The approved branch is not available locally. Verify the default branch and deliberately prepare its local checkout first.\n' >&2
    fi
    fail 'Installation stopped without switching, creating branches, stashing or modifying the project. Use --branch current only if your project policy explicitly permits installing here.'
  fi
  printf 'Installation branch: %s (no automatic branch changes)\n' "$installation_branch"
fi
workflow_prompt="$source_root/prompts/workflows/$workflow.md"
[[ -f "$workflow_prompt" && -s "$workflow_prompt" && ! -L "$workflow_prompt" ]] || fail "Missing workflow prompt: $workflow"
if [[ "$prompt_only" -eq 0 && "$check" -eq 0 ]]; then
  version=$(claude --version) || fail 'Claude Code version check failed'
  help=$(claude --help) || fail 'Claude Code help check failed'
  [[ "$help" == *--permission-mode* && "$help" == *--add-dir* ]] || fail 'Required CLI flags unavailable; see manual guide'
  printf 'Claude Code: %s\n' "$version"
elif [[ "$prompt_only" -eq 1 ]]; then
  printf '%s\n' 'GUI prompt only: Claude version, permissions and tools must be verified in the actual GUI session.'
fi
printf 'Framework: %s\nTarget: %s\nProfile hint: %s\nWorkflow: %s\nWorkflow prompt: %s\n' "$framework_version" "$target" "$profile" "$workflow" "$workflow_prompt"
if [[ "$workflow" == greenfield || "$workflow" == existing ]]; then printf 'Master: %s\n' "$master"; fi
# Prefer this release's managed environment, independent of shell activation.
managed_runtime="$HOME/.venvs/agent-team-v5-$framework_version/bin/agentctl"
runtime_cli=""
if [[ -x "$managed_runtime" && -f "$managed_runtime" ]]; then
  runtime_cli="$managed_runtime"
elif command -v agentctl >/dev/null 2>&1; then
  candidate=$(command -v agentctl)
  if [[ -f "$candidate" && -x "$candidate" ]]; then
    runtime_cli="$(cd -- "$(dirname -- "$candidate")" && pwd -P)/$(basename -- "$candidate")"
  fi
fi
runtime_note='No matching runtime verified. Use the reviewed installer before governed use.'
if [[ -n "$runtime_cli" ]]; then
  if ! runtime_version=$("$runtime_cli" --version); then
    if [[ "$check" -eq 1 ]]; then runtime_version=unavailable; else fail 'agentctl version check failed; use a reviewed matching runtime'; fi
  fi
  printf 'Runtime: %s\nRuntime executable: %s\n' "$runtime_version" "$runtime_cli"
  if [[ "$runtime_version" == "$framework_version" ]]; then
    runtime_bin=$(dirname -- "$runtime_cli")
    export PATH="$runtime_bin:$PATH"
    runtime_note="The matching operator-provided runtime executable is at \"$runtime_cli\". Use its sibling agent-delivery executable for the lightweight planner and approved automatic-hook setup; verify its version and absolute path. Verify the absolute interpreter and actual interface access; do not rely on shell activation."
  else
    printf 'Note: framework V%s expects runtime %s. Use install.sh to prepare the matching runtime.\n' "$framework_version" "$framework_version" >&2
  fi
else
  printf '%s\n' 'Note: matching agentctl not found. Use install.sh for automatic runtime setup.' >&2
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
    instruction="Read the entire master at \"$master\" and its profiles, expertise, evaluations, runtime/design/architecture documentation, docs/INTERFACES.md, docs/DELIVERY.md, templates/routing.md and applicable templates. Use the active V5 specification. Requested profile hint: $profile. Read the selected workflow at \"$workflow_prompt\". Follow it for discovery and a read-only implementation/migration plan including required operator actions. The approved installation branch is exactly \"$installation_branch\". Verify the attached branch before planning and again before every installation/migration edit. Stay on that branch throughout; even approval of the installation plan does not authorize creating/switching branches, worktrees, stashing, committing, or pushing. If a separate branch is required by project policy, stop and ask the owner to select it explicitly and relaunch. $runtime_note After explicit local plan approval read \"$source_root/prompts/workflows/install-approval.md\" in the same session. Team installation approval does not authorize product implementation. $common"
    ;;
  *)
    instruction="Read the selected workflow at \"$workflow_prompt\". Act as the main orchestrator of the actual installed V5 team. Read the target's compact routing, installed delivery policy and team-delivery skill; use the installed planner and prepared workflow, not a new script. Read relevant source/evidence only as needed. If the team or required controls are missing, report the gap and propose a reviewed bootstrap or migration; do not silently install. Ask for the task brief if missing. Do not reload the entire one-time bootstrap specification for routine work. $common"
    ;;
esac
if [[ "$prompt_only" -eq 1 ]]; then
  printf '%s\n' "In Claude Code GUI, select Plan mode, open the exact target and authorize read access to the reviewed framework folder before submitting this instruction. $instruction" >&3
  exit 0
fi
printf '%s\n' 'Starting Claude Code in plan mode; review trust and permission prompts.' 
cd -- "$target"
exec claude "$instruction" --permission-mode plan --add-dir "$source_root"
