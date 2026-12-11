# Command reference

[Home](../README.md) · [Install](INSTALL.md) · [Daily delivery](DELIVERY.md) · [Runtime](RUNTIME.md) · [Troubleshooting](TROUBLESHOOTING.md)

Three entry points ship with the framework. `install.sh` and `scripts/bootstrap.sh` run from the framework checkout. `agent-delivery` and `agentctl` are installed into the runtime of each release at `$HOME/.venvs/agent-team-v5-<version>/bin/`; call them by absolute path, no activation needed. No command approves a plan, signs a record for you, or contacts a provider, except `agentctl eval-run --live`.

## `install.sh` — install, update, repair

```text
bash install.sh [--update] [--repair] [--gui | --prompt-only | --check]
                [--profile PROFILE] [--workflow auto|greenfield|existing]
                [--branch NAME|current] [PROJECT]
```

| Option | Effect |
| --- | --- |
| *(none)* | Preflight, prepare or reuse the runtime, start Claude Code in Plan Mode. Falls back to `--gui` when the CLI is absent. |
| `--update` | Fast-forward the framework checkout first, list the incoming commits, continue with the new installer. |
| `--repair` | Move an incomplete runtime of this release aside and install it again. Never deletes. |
| `--gui` | Copy the plan instruction to the clipboard on macOS, otherwise print it. |
| `--prompt-only` | Print the plan instruction on standard output; diagnostics go to standard error. |
| `--check` | Read-only preflight of the target. Creates no runtime and does not start Claude. With `--update` the framework checkout is still fast-forwarded first. |
| `--profile` | A hint, alone or comma-separated: `auto`, `core`, `full`, `fintech`, `growth`, `enterprise`, `ecommerce`, `saas`, `mobile`, `library`. |
| `--workflow` | `auto` (default), `greenfield` or `existing`. |
| `--branch` | The approved installation branch by name, or `current`. Never switches or creates a branch. |
| `--version` | Print the framework version. |

`PROJECT` defaults to the current directory. `AGENT_TEAM_PYTHON` selects the Python 3.10+ interpreter. Exit status: `0` success, `1` stopped with a message on standard error.

## `scripts/bootstrap.sh` — launcher and daily workflows

```text
bash scripts/bootstrap.sh [--check | --prompt-only] [--profile PROFILE]
                          [--workflow WORKFLOW] [--branch BRANCH] PROJECT
```

`--workflow` also accepts the daily entry points `feature`, `redesign`, `bugfix`, `review` and `evaluate`; these load one short workflow, not the bootstrap specification, and take no profile or branch. The launcher prepares no runtime: use `install.sh` for that. Exit status: `0` success, `1` stopped, `2` usage error.

## `agent-delivery` — planner, setup and activity

Every command takes `--project ROOT` (the exact Git checkout root) and prints JSON. Exit status: `0` success, `2` refused with `Delivery error: …`. `hook` always exits `0`.

| Command | Purpose |
| --- | --- |
| `setup --mode lightweight\|governed --workflow-source FILE [--governed-impact IMPACT]… [--native-local-build] [--upgrade]` | Write the delivery policy, install the stage workflow and merge the observer hooks into `.claude/settings.local.json`. Idempotent. `--upgrade` replaces this checkout's own entries and workflow from an earlier runtime. |
| `status` | Report `CONFIGURED_NOT_VERIFIED`, `INCOMPLETE` or `UPGRADE_REQUIRED`, missing hook events, `stale_hook_entries` (replaceable with `--upgrade`), `custom_hook_entries` (change by hand), the next step, whether hooks are disabled, and the activity summary. |
| `plan` | Read a classification from standard input and print the staged plan. Advisory: `authorization` is always `NONE`. See [planner input](DELIVERY.md#planner-input-and-output). |
| `summary [--session ID]` | Report observed worker, task and tool events. Sparse observations, not enforcement. |
| `hooks` | Print the hook fragment `setup` would merge, without writing. |
| `hook` | The observer itself; Claude Code runs it and passes the event on standard input. |

## `agentctl` — strict controller

Commands that read or change trusted state need `--state DIR` or `AGENT_FRAMEWORK_STATE`; the directory must be outside the project. Exit status: `0` success, `2` refused with `BLOCKED: …`. A gate or contract refusal names the rule and, for a contract, the location (`Contract violation at /verified_at: format date-time`), never the value that broke it; any other failure prints only its error type.

**No state needed**

| Command | Purpose |
| --- | --- |
| `schema` | Print every contract as one JSON Schema document. |
| `validate KIND FILE` | Check a JSON file against a contract (`envelope` for a signed record). |
| `digest FILE` · `file-digest FILE` | Canonical JSON digest of a record · SHA-256 of a file's bytes. |
| `head ROOT` · `snapshot ROOT [--file PATH]… [--clean]` | Current base (`git:<commit>`, `unborn`, `local`) · exact candidate fingerprint. |
| `recommend FILE` | Classify a capability gap as role, skill, tool or script. |
| `keygen PRIVATE_KEY` | Create an encrypted Ed25519 key; prints the public key. Operator terminal only. |
| `sign KIND FILE SIGNER PRIVATE_KEY OUTPUT --project-id ID` | Sign a record into an envelope. Operator terminal only. |
| `fleet-audit FILE` | Check the manifests of several projects; exit `2` unless all are current. |
| `eval-run CASE FIXTURE DEFINITIONS OUTPUT --live` | One restricted real model call on a synthetic fixture. Spends budget; never retried automatically. |

**State**

| Command | Purpose |
| --- | --- |
| `init POLICY` | Create the trusted state from a reviewed policy. Fails if the directory exists. |
| `put KIND FILE [--signed] [--artifact FILE]` | Store an immutable record; `--artifact` supplies the bytes of evidence. |
| `show KIND ID` · `list KIND` | Read one record · all unrevoked records of a kind. |
| `fresh ID [--applicable-version V]` | Check that evidence is verified, in date, unmodified and for this version. |
| `status TASK` · `budget TASK` | Task state with pending mutating calls · recorded cost against the cap. |
| `transition TASK EVENT EXPECTED TARGET [--result ID] [--uncertain]` | Move a task through its state machine; `EVENT` makes the call idempotent. |
| `bind SESSION ROLE TASK [--agent ID]` · `unbind SESSION ROLE [--agent ID]` | Reserve or release a worker's task binding. |
| `charge ID TASK MICROUSD\|unknown` | Record measured or unknown cost. |
| `manifest-check MANIFEST` · `qualify MANIFEST [--level senior\|principal]` | Drift check · qualification from signed evaluations. |
| `gate RELEASE [--integration]` | The release gate; `--integration` also requires a clean exact commit and integration approval. |
| `hooks [--mode observe\|governed] [--sandbox] [--domain HOST]… [--deny-read PATH]…` | Print reviewed hook, permission and sandbox settings. |
| `hook --mode observe\|governed` | The hook itself; Claude Code runs it per tool call. |
| `trace [--format jsonl\|otlp]` | Export the hash-chained metadata trace. |
| `pack-export DESTINATION ID…` · `pack-import DIRECTORY` | Move signed evidence between trusted states offline. |

Timestamps in every record are RFC 3339 with an offset, for example `2026-12-11T10:00:00Z` or `2026-12-11T13:30:00.250+03:30`. Paths are project-relative and spelled exactly as the directory lists them.
