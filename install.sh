#!/usr/bin/env bash
# One local install/upgrade entrypoint. Review this checkout first.
# Runtime setup is deterministic; project changes still require Claude plan approval.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
version=5.2.0
usage() {
  printf '%s\n' 'Usage: bash install.sh [--gui | --prompt-only | --check] [--profile PROFILE] [--workflow auto|greenfield|existing] [--branch NAME|current] [PROJECT]' \
    'Run from the target project (default: current directory), or supply its path.' \
    'Prepares a version-specific Python runtime without activation; starts a Claude Code plan.' \
    '--gui copies the planning prompt on macOS, otherwise prints it. --prompt-only always prints it.' \
    '--check is read-only. The target must already be a Git worktree. No automatic checkout, commit or push.'
}
fail() { printf 'Error: %s\n' "$*" >&2; exit 1; }
mode=auto
args=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --help|-h) usage; exit 0 ;;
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
# ${args[@]+...} is compatible with empty arrays on macOS Bash 3.2.
preflight() { bash "$root/scripts/bootstrap.sh" --check ${args[@]+"${args[@]}"} -- "$project"; }
if [[ "$mode" == check ]]; then preflight; exit 0; fi
# Before writing even the runtime environment, reject invalid project/branch/profile.
preflight >&2
if [[ "$mode" == auto ]] && ! command -v claude >/dev/null 2>&1; then
  mode=gui
  printf '%s\n' 'Claude CLI not found; using the GUI planning prompt instead.' >&2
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
if [[ -e "$venv" || -L "$venv" ]]; then
  verify_runtime || fail "Existing runtime is incomplete or incompatible: $venv. Preserve/rename it after stopping dependent sessions and rerun. No automatic deletion."
  printf 'Reusing runtime %s: %s\n' "$version" "$venv" >&2
else
  command -v python3 >/dev/null 2>&1 || fail 'Install Python 3.10+ and retry'
  python3 -I -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' || fail 'Python 3.10+ is required'
  mkdir -p -- "$HOME/.venvs"
  mkdir -- "$venv" || fail 'Runtime directory already exists; another installation may be running'
  # The venv is created in its final location because Python entrypoints are not relocatable.
  # Never remove an existing runtime or trusted state on failure.
  printf 'Installing runtime %s: %s\n' "$version" "$venv" >&2
  if ! (cd -- "$root" && python3 -I -m venv "$venv" && "$venv/bin/python" -I -m pip install "$root/runtime" && verify_runtime) >&2; then
    fail "Runtime setup failed. The new incomplete environment remains at $venv; inspect/rename it and retry. Existing project and older runtime are unchanged."
  fi
fi
export PATH="$venv/bin:$PATH"
if [[ "$mode" == auto ]]; then
  exec bash "$root/scripts/bootstrap.sh" ${args[@]+"${args[@]}"} -- "$project"
fi
# Generate fully before copying; never replace the clipboard on a failed preflight.
prompt=$(bash "$root/scripts/bootstrap.sh" --prompt-only ${args[@]+"${args[@]}"} -- "$project") || fail 'Could not generate the GUI prompt'
if [[ "$mode" == gui ]] && command -v pbcopy >/dev/null 2>&1; then
  printf '%s\n' "$prompt" | pbcopy || fail 'Clipboard copy failed; rerun with --prompt-only'
  printf '%s\n' 'Prompt copied. Open the same project/branch in Claude Code Desktop or the official IDE extension, select Plan mode, authorize framework read access, paste and review the plan.' >&2
else
  printf '%s\n' "$prompt"
  printf '%s\n' 'Open the same project/branch in Claude Code GUI, select Plan mode, authorize framework read access and submit the prompt.' >&2
fi
