#!/usr/bin/env bash
# One local install/upgrade entrypoint. Review this checkout first.
# Runtime setup is deterministic; project changes still require Claude plan approval.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
fail() { printf 'Error: %s\n' "$*" >&2; exit 1; }
note() { printf '%s\n' "$@" >&2; }
# One version source: the runtime package metadata.
version=$(sed -n 's/^version = "\([0-9][0-9A-Za-z.]*\)"$/\1/p' "$root/runtime/pyproject.toml" 2>/dev/null | head -n 1) || true
[[ -n "$version" ]] || fail 'Cannot read the runtime version from runtime/pyproject.toml; use a complete framework checkout'
usage() {
  printf '%s\n' 'Usage: bash install.sh [--update] [--repair] [--gui | --prompt-only | --check] [--profile PROFILE] [--workflow auto|greenfield|existing] [--branch NAME|current] [PROJECT]' \
    'Run from the target project (default: current directory), or supply its path. First install and upgrade use the same command.' \
    'Prepares a version-specific Python runtime without activation; starts a Claude Code plan.' \
    '--update fast-forwards this framework checkout from its upstream first, shows what changed, then continues with the new version.' \
    '--repair moves an incomplete runtime of this version aside (never deletes it) and installs it again.' \
    '--gui copies the planning prompt on macOS, otherwise prints it. --prompt-only always prints it.' \
    '--check is read-only for the target. The target must already be a Git worktree. No automatic checkout, commit or push.' \
    '--version prints the framework version. Set AGENT_TEAM_PYTHON to choose the Python 3.10+ interpreter.'
}
mode=auto
update=0
repair=0
args=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --help|-h) usage; exit 0 ;;
    --version) printf '%s\n' "$version"; exit 0 ;;
    --update) update=1; shift ;;
    --repair) repair=1; shift ;;
    --gui|--prompt-only|--check) [[ "$mode" == auto ]] || fail 'Choose one of --gui, --prompt-only, --check'; mode=${1#--}; shift ;;
    --profile|--branch) [[ $# -ge 2 && -n "$2" ]] || fail "Missing value for $1"; args+=("$1" "$2"); shift 2 ;;
    --workflow) [[ $# -ge 2 ]] || fail 'Missing workflow value'; case "$2" in auto|greenfield|existing) ;; *) fail 'Use scripts/bootstrap.sh for daily workflows' ;; esac; args+=("$1" "$2"); shift 2 ;;
    --) shift; break ;;
    -*) fail "Unknown option: $1" ;;
    *) break ;;
  esac
done
[[ $# -le 1 ]] || fail 'Specify at most one project path'
project=${1:-$PWD}
[[ "$mode" != check || "$repair" -eq 0 ]] || fail '--check never changes a runtime; do not combine it with --repair'
# ${args[@]+...} is compatible with empty arrays on macOS Bash 3.2.
preflight() { bash "$root/scripts/bootstrap.sh" --check ${args[@]+"${args[@]}"} -- "$project"; }
if [[ "$update" -eq 1 ]]; then
  # Operator-requested only. Fast-forward a clean checkout; never merge, rebase or discard.
  command -v git >/dev/null 2>&1 || fail 'Install Git first'
  framework_git() (
    for variable in ${!GIT_@}; do unset "$variable"; done
    git -C "$root" "$@"
  )
  top=$(framework_git rev-parse --show-toplevel 2>/dev/null) || fail 'This framework folder is not a Git checkout; download the new release yourself and rerun without --update'
  [[ "$(cd -- "$top" && pwd -P)" == "$root" ]] || fail 'This framework folder is not the root of its Git checkout; update it yourself and rerun without --update'
  [[ -z "$(framework_git status --porcelain --untracked-files=no)" ]] || fail "The framework checkout has local changes: $root. Review or revert them, then retry. Nothing was updated."
  before=$(framework_git rev-parse --verify HEAD) || fail 'The framework checkout has no commit'
  note "Updating the framework checkout: $root"
  framework_git pull --ff-only --quiet >&2 || fail 'Fast-forward update failed (offline, no upstream branch, or diverged history). The checkout is unchanged; update it yourself and rerun without --update.'
  after=$(framework_git rev-parse --verify HEAD)
  if [[ "$before" == "$after" ]]; then
    note "The framework is already up to date ($version)."
  else
    note "Framework updated ${before:0:12} -> ${after:0:12}:"
    framework_git log --oneline --no-decorate -n 20 "$before..$after" >&2 || true
    note 'Read CHANGELOG.md for the release notes before approving the project migration.'
  fi
  # Continue with the updated installer, not the one already loaded in this shell.
  restart=()
  [[ "$mode" == auto ]] || restart+=("--$mode")
  [[ "$repair" -eq 0 ]] || restart+=(--repair)
  exec bash "$root/install.sh" ${restart[@]+"${restart[@]}"} ${args[@]+"${args[@]}"} -- "$project"
fi
if [[ "$mode" == check ]]; then preflight; exit 0; fi
# Before writing even the runtime environment, reject invalid project/branch/profile.
preflight >&2
if [[ "$mode" == auto ]] && ! command -v claude >/dev/null 2>&1; then
  mode=gui
  note 'Claude CLI not found; using the GUI planning prompt instead.'
fi
if [[ "$mode" == auto ]]; then
  cli_help=$(claude --help) || fail 'Claude Code CLI is unavailable; use --gui'
  [[ "$cli_help" == *--permission-mode* && "$cli_help" == *--add-dir* ]] || fail 'Claude CLI lacks required flags; use --gui or a supported CLI'
fi
# A new version gets its own venv; do not overwrite a running/previous runtime.
venv="$HOME/.venvs/agent-team-v5-$version"
verify_runtime() {
  [[ -f "$venv/bin/agentctl" && -x "$venv/bin/agentctl" && -x "$venv/bin/python" && -x "$venv/bin/agent-delivery" ]] || return 1
  local actual
  actual=$(cd -- "$root" && "$venv/bin/python" -I -m agentctl --version) || return 1
  [[ "$actual" == "$version" && $(cd -- "$root" && "$venv/bin/agentctl" --version) == "$version" && $(cd -- "$root" && "$venv/bin/python" -I -m delivery --version) == "$version" && $(cd -- "$root" && "$venv/bin/agent-delivery" --version) == "$version" ]]
}
# The first Python 3.10+ on PATH. macOS ships /usr/bin/python3 as 3.9, so a newer
# python3.x from Homebrew or python.org must be found without changing PATH order.
find_python() {
  local candidate
  if [[ -n "${AGENT_TEAM_PYTHON:-}" ]]; then
    set -- "$AGENT_TEAM_PYTHON"
  else
    set -- python3 python3.14 python3.13 python3.12 python3.11 python3.10
  fi
  for candidate in "$@"; do
    command -v "$candidate" >/dev/null 2>&1 || continue
    if "$candidate" -I -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1; then
      command -v "$candidate"
      return 0
    fi
  done
  return 1
}
# Never delete a runtime: rename it so the evidence stays and a retry can proceed.
set_aside() {
  local destination
  destination="$venv.failed-$(date -u +%Y%m%dT%H%M%SZ)-$$"
  mv -- "$venv" "$destination" || return 1
  printf '%s\n' "$destination"
}
installing=0
build=""
finish() {
  status=$?
  [[ -z "$build" ]] || rm -rf -- "$build"
  if [[ "$installing" -eq 1 && -d "$venv" ]]; then
    if moved=$(set_aside); then
      note "Runtime setup did not finish. The incomplete environment was moved to: $moved" \
        'Fix the cause shown above (network, package index or Python) and rerun the same command. The project and earlier runtimes are unchanged.'
    else
      note "Runtime setup did not finish and the incomplete environment could not be moved: $venv. Rerun with --repair."
    fi
  fi
  exit "$status"
}
trap finish EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
if [[ -e "$venv" || -L "$venv" ]]; then
  if verify_runtime; then
    note "Reusing runtime $version: $venv"
  elif [[ "$repair" -eq 1 && -d "$venv" && ! -L "$venv" ]]; then
    moved=$(set_aside) || fail "Cannot move the unusable runtime aside: $venv"
    note "Moved the unusable runtime aside (not deleted): $moved"
  else
    fail "Existing runtime is incomplete or incompatible: $venv. Another installation may still be running. If none is, stop the sessions that use it and rerun with --repair: that moves the folder aside (never deletes it) and installs again."
  fi
fi
if [[ ! -e "$venv" ]]; then
  python=$(find_python) || fail "Python 3.10+ is required${AGENT_TEAM_PYTHON:+ (AGENT_TEAM_PYTHON=$AGENT_TEAM_PYTHON is missing or older)}. Install it (python.org, Homebrew or your package manager) and retry, or set AGENT_TEAM_PYTHON to its path."
  "$python" -I -c 'import venv, ensurepip' >/dev/null 2>&1 || fail "$python cannot create virtual environments. On Debian/Ubuntu install the python3-venv package, then retry."
  mkdir -p -- "$HOME/.venvs"
  mkdir -- "$venv" || fail 'Runtime directory already exists; another installation may be running'
  installing=1
  # The venv is created in its final location because Python entrypoints are not relocatable.
  # Build from a private copy: the reviewed checkout stays unmodified and no stale
  # build output of an earlier version can enter the package.
  build=$(mktemp -d)
  cp -R -- "$root/runtime/." "$build/"
  rm -rf -- "$build/build" "$build"/*.egg-info
  note "Installing runtime $version with $python: $venv"
  if ! (cd -- "$build" && "$python" -I -m venv "$venv" && "$venv/bin/python" -I -m pip install --disable-pip-version-check --no-input "$build" && verify_runtime) >&2; then
    fail 'Runtime setup failed.'
  fi
  installing=0
  earlier=""
  for other in "$HOME/.venvs"/agent-team-v5-*; do
    [[ -d "$other" && "$other" != "$venv" && "$other" != *.failed-* ]] || continue
    earlier="$earlier $other"
  done
  if [[ -n "$earlier" ]]; then
    note "Earlier runtime(s) remain:$earlier" \
      'Project hooks may still call them. The approved migration reruns "agent-delivery setup ... --upgrade"; once "agent-delivery status" reports no stale entries and no session uses them, you may remove them.'
  fi
fi
[[ -z "$build" ]] || rm -rf -- "$build"
build=""
trap - EXIT INT TERM
export PATH="$venv/bin:$PATH"
if [[ "$mode" == auto ]]; then
  exec bash "$root/scripts/bootstrap.sh" ${args[@]+"${args[@]}"} -- "$project"
fi
# Generate fully before copying; never replace the clipboard on a failed preflight.
prompt=$(bash "$root/scripts/bootstrap.sh" --prompt-only ${args[@]+"${args[@]}"} -- "$project") || fail 'Could not generate the GUI prompt'
if [[ "$mode" == gui ]] && command -v pbcopy >/dev/null 2>&1; then
  printf '%s\n' "$prompt" | pbcopy || fail 'Clipboard copy failed; rerun with --prompt-only'
  note 'Prompt copied. Open the same project/branch in Claude Code Desktop or the official IDE extension, select Plan mode, authorize framework read access, paste and review the plan.'
else
  printf '%s\n' "$prompt"
  note 'Open the same project/branch in Claude Code GUI, select Plan mode, authorize framework read access and submit the prompt.'
fi
