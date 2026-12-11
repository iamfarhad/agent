# Troubleshooting

[Home](../README.md) · [Install](INSTALL.md) · [Commands](CLI.md) · [Daily delivery](DELIVERY.md) · [Runtime](RUNTIME.md)

Find the message you see, then follow the fix. Every command stops before a destructive step, so each fix below is safe to repeat. A fix never includes bypassing a gate, deleting `.claude`, or disabling a hook to make a task pass.

## Install and update

| Message or symptom | Cause | Fix |
| --- | --- | --- |
| `Python 3.10+ is required` | No interpreter on `PATH` is 3.10 or newer. Stock macOS `python3` is 3.9. | Install Python (python.org, Homebrew, your package manager) and rerun, or set `AGENT_TEAM_PYTHON=/path/to/python3.x`. |
| `… cannot create virtual environments` | The `venv` or `ensurepip` module is missing (common on Debian and Ubuntu). | `sudo apt install python3-venv`, then rerun. |
| `Runtime setup did not finish. The incomplete environment was moved to: …` | Package download or build failed, or the run was interrupted. | Fix the cause shown above the message (network, proxy, package index) and run the same command again. The moved folder can be deleted when you no longer need it. |
| `Existing runtime is incomplete or incompatible` | The runtime folder of this release exists but does not verify. Another installer may still be writing it. | When no installer is running, stop the sessions that use it and rerun with `--repair`. |
| `The framework checkout has local changes` | `--update` only fast-forwards a clean checkout. | Review `git -C ~/agent-framework status`; commit elsewhere or revert your edits, then retry. |
| `Fast-forward update failed` | Offline, no upstream branch, or local commits diverged from upstream. | Update the checkout yourself, then run `install.sh` without `--update`. |
| `This framework folder is not a Git checkout` | The framework was downloaded as an archive. | Download the new release into place, then run `install.sh` without `--update`. |
| `Use an existing Git working tree` | The target is not inside a Git repository. | `git init -b main` in the intended project directory, then rerun. |
| `Select your project, not the framework checkout` | The command ran inside the framework folder. | `cd` to your project, or pass its path as the last argument. |
| `Installation stopped without switching, creating branches…` | The attached branch is not the default installation branch. | Review your changes and switch yourself, or pass `--branch current` if project policy allows installing here. |
| `Default branch is ambiguous` · `Cached origin/HEAD is stale` | Git metadata does not identify one default branch. | Confirm the default with the repository owner and pass `--branch NAME`. |
| `Finish or abort the in-progress Git operation` | A merge, rebase, cherry-pick, revert or bisect is open. | Finish or abort it, then rerun. |
| `Claude CLI lacks required flags` | The standalone CLI is too old. | Update Claude Code, or use `--gui`. |
| `Missing or invalid framework file` | The checkout is incomplete. | `git -C ~/agent-framework status`; restore the checkout. |

## Daily delivery (`agent-delivery`)

| Message or symptom | Cause | Fix |
| --- | --- | --- |
| `status` shows `UPGRADE_REQUIRED` | Hook entries of an earlier runtime remain. | Review, then rerun `setup` from the new runtime with `--upgrade` and the installed policy's flags. |
| `status` shows `custom_hook_entries` above 0 | An observer entry names another project path (a moved or renamed checkout) or wraps the command. `--upgrade` does not touch it. | Remove or correct that entry in `.claude/settings.local.json` by hand, then rerun `setup`. |
| `Earlier or custom delivery hook present` | An observer entry from another runtime, another checkout, or edited by hand. | For this checkout's own generated entries: `setup --upgrade`. Change any other entry by hand. |
| `Existing native workflow differs` | `.claude/workflows/team-delivery.js` is from another release or was edited. | Review the difference, then `setup --upgrade`. Keep a customized copy under another file name. |
| `Existing delivery policy differs` | The flags do not match `.claude/agent-team-delivery.json`. | Rerun with the same `--mode`, `--governed-impact` and `--native-local-build`, or plan a reviewed policy migration. |
| `Existing governed hooks detected; do not downgrade` | Strict controller hooks are installed and `lightweight` was requested. | Select `--mode governed`; lowering the mode is an owner migration, not a flag. |
| A hook error naming a missing `…/bin/python` in every session | A runtime was removed while the project's hooks still name it. | Rerun `setup --upgrade` from the installed runtime. |
| `status` shows `INCOMPLETE` | A hook event or the workflow file is missing, or `disableAllHooks` is set. | Read `missing_hook_events` and `local_hooks_disabled`; rerun `setup`, or re-enable hooks deliberately. |
| `Agent delivery observation unavailable` on standard error | The observer could not record an event. It never blocks the tool. | Run `status`; check that the checkout root and `$HOME/.local/state/agent-team/` are owner-private and writable. |
| `summary` shows `NO_EVENTS_OBSERVED` | Hooks were added after the session started, are disabled, or the interface does not run them. | Reopen the session; verify with `/hooks`. Missing observations mean unknown, not success. |
| `Protected scope path` · `Sensitive scope path` | A writer path names control files or secrets, in any letter case. | Plan a narrower project path; control and secret files are never writer scope. |
| `Use the exact Git checkout root` | `--project` is a subdirectory or not a checkout. | Pass the directory that contains `.git`. |

## Strict controller (`agentctl`)

| Message | Cause | Fix |
| --- | --- | --- |
| `Specify --state outside the project` | No state directory was given. | Pass `--state DIR` or set `AGENT_FRAMEWORK_STATE`. |
| `Missing or invalid state store; restore from backup, do not recreate` | The state directory is incomplete. | Restore the backup. Do not run `init` over it. |
| `State schema or policy changed; controlled migration required` | `policy.json` differs from the policy the state was created with. | Restore the reviewed policy, or initialize a reviewed fresh state and reissue records. |
| `Framework/policy version changed` | The manifest was made for another release or policy. | Register a new manifest for this release and requalify what changed. |
| `Case or normalization alias of an existing path denied` | The path names an existing file with different letter case or Unicode form than the directory lists. | Use the listed spelling (`ls` shows it) in the tool call, write scope or inventory. |
| `Symlink or non-canonical path denied` | The path passes through a symbolic link. | Use the real path. A link is never a way into another scope. |
| `Sensitive path denied` · `Protected control path` | The path matches a secret pattern or a control file, in any letter case. | Intended. Change the secret patterns or protected roots only through a reviewed policy. |
| `Contract violation at /…: format date-time` | A timestamp is not RFC 3339 with an offset. | Write `2026-12-11T10:00:00Z` or `…+03:30`, then sign again. |
| `Contract violation at /…: <rule>` | The record does not match its contract at that location (`type`, `pattern`, `required`, `additionalProperties`, `enum`, `range`, `length`, `uniqueItems`). | Compare the field with `agentctl schema`; `agentctl validate KIND FILE` checks a file before signing. |
| `Cannot verify canonical path spelling` | A directory on the path cannot be listed (no read permission), so the listed name cannot be checked. | Give the operator account read permission on that directory, or keep it out of the scope. |
| `Governed hooks require verified Claude Code >=2.1.332` | The installed Claude Code cannot fail closed. | Update Claude Code, or stay in observe mode. |
| `Mutation/execution requires a bound approved task` | A worker tried to write or run a command without a task binding. | `bind` the session and role to an approved task in `EXECUTING`. |
| `Pending mutating tool; wait for its result or mark uncertain` | A tool call started and no result was recorded. | Wait for it, or transition to `FAILED`/`BLOCKED` with `--uncertain` and reconcile. |
| `Evidence stale, future, conflicted or unverified` | The evidence passed its lifetime or was never verified. | Verify the source again and register new evidence. Import does not renew it. |
| `Trusted signature required` · `Signer lacks authority` | The record needs a signature from a key with that grant. | Sign with the authorized key in an operator terminal. |
| `Use WSL or reviewed native hook configuration on Windows` | Hook generation targets POSIX shells. | Run the generator under WSL. |

## Still stuck

1. Run `bash install.sh --check` from the project: it prints the framework version, target, branch, workflow and runtime it would use, and changes nothing.
2. Run `agent-delivery status --project "$PWD"` with the absolute runtime path.
3. Run the source checks in a separate environment: `python -m pip install './runtime[test]' && bash scripts/check.sh`.

Report the exact command, its exit status and the message. Do not paste keys, passphrases, tokens or the contents of trusted state.
