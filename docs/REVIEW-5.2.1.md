# V5.2.1 repository review

[Home](../README.md) · [Changelog](../CHANGELOG.md) · [Install and upgrade](INSTALL.md#7-upgrade-and-rollback) · [Runtime](RUNTIME.md) · [Troubleshooting](TROUBLESHOOTING.md)

Baseline: V5.2.0, Git commit `36f31005b1fe971b442e927c54047b2abaa3fd39`. The baseline's 133 offline tests, launcher tests, installer tests and schema comparison passed before any change. The review read the controller, contracts, CLI, provider adapter, delivery planner and observer, native stage workflow, installer, launcher, their tests, CI, the role and skill catalog and the documents. Each finding below was reproduced on the baseline before it was fixed, and has a regression test.

## Findings and fixes

| Area | Failure or gap on the baseline, and the correction |
| --- | --- |
| Path scope (security) | On a case-insensitive filesystem a governed worker could read `.ENV` and `KEY.PEM` past the secret patterns, read `.GIT/config`, write `.CLAUDE/agents/…` and `claude.md` past the protected paths, and write `UI/…` without a design contract, because every rule compared spellings while the filesystem opened the same file. Two tasks with write roots `src` and `SRC` were also treated as disjoint. An existing path is now accepted only under its listed name, and deny rules compare folded spellings on every platform. |
| Planner and stage workflow | The same alias passed writer-scope validation in `agent-delivery plan` and in `team-delivery.js` (`.CLAUDE/x`, `app/.ENV`, `keys/a.PEM`), and scopes differing only by case did not overlap. Both now fold names. |
| Contracts | `"format": "date-time"` was not enforced: the check depends on an optional package that was never a dependency, so any string validated and the error appeared later, or never, depending on the gate. Parsing also differed by Python version (fractions and `Z` on 3.10, hour 24 from 3.14). One strict RFC 3339 parser now serves validation and every gate. |
| Record store | Global record-ID uniqueness was checked by the controller with a full table scan and not enforced by the store. New states carry a unique index. |
| Trace export | OTLP timestamps were computed through floating-point seconds, which cannot represent nanoseconds since the epoch exactly. Integer arithmetic is used. |
| Observer hook | A pathological payload (deep nesting) raised past the handler and surfaced a traceback as a hook error in the session. The observer now always exits `0` without output. |
| Hook speed | Each controller hook spent about 120 ms importing a general JSON Schema library, the signature library and operator-only modules before doing any work. A small audited validator and deferred imports cut the measured median from 208 ms to 82 ms (observe) and from 252 ms to 102 ms (governed read). |
| Installer: Python | Stock macOS provides `python3` 3.9, so the installer stopped with "Python 3.10+ is required" although a newer `python3.x` was installed. It now searches versioned names and accepts `AGENT_TEAM_PYTHON`. |
| Installer: recovery | A failed or interrupted download left an incomplete runtime folder, and every later run stopped until the folder was renamed by hand. The incomplete folder is now moved aside automatically, and `--repair` handles a folder left by another run. |
| Installer: checkout | The package was built inside the reviewed checkout, leaving `build/` and `*.egg-info` there; stale build output could enter a later runtime. It is built from a private copy. |
| Update | Updating needed a manual pull, and the project's hook entries then named the earlier interpreter; `agent-delivery setup` refused them with no supported way forward except editing settings by hand, while a code comment described a replacement that was not implemented. `install.sh --update`, `setup --upgrade` and the `UPGRADE_REQUIRED` status give one reviewed path. |
| Version drift | The release number was written separately in the installer, the launcher (three places), two modules, the package metadata and the test fixtures. The scripts now read the package metadata, and a test holds the modules and documents to it. |
| Roles | "Remain read-only" for the independent reviewers was an instruction only; without a tool list a role inherits every tool. Both reviewers now declare read-only tools. |
| Documents | No command reference and no troubleshooting guide existed; install and upgrade were single long paragraphs. Both guides were added and the two sections restructured into steps and tables. |

## Verified, no change needed

- Hook event names, handler fields (`timeout`, `async`, `onFailure: block`), matcher syntax, the `PreToolUse` deny output, `//absolute` permission rules, sandbox setting keys and `disableAllHooks` match the current Claude Code documentation.
- The native workflow API used by `team-delivery.js` (`args`, `agent` with `agentType`, `label` and `schema`, `parallel`, `phase`) matches the current authoring reference, including `parallel` returning `null` for a failed call.
- The restricted evaluation flags the adapter requires are advertised by the installed CLI (2.1.341).
- The state machine, approval, delegation, recovery, budget, manifest, qualification and release gates behaved as documented under the edge cases probed.

## Verification

- Final local suite: 176 tests, the launcher tests, the installer tests (now including failed setup, retry, `--repair`, interpreter discovery and `--update` against a local fixture remote), ShellCheck, schema comparison and a run with the test-only reference validator blocked. Reproduce with `scripts/check.sh`.
- The contract validator is compared with an independent JSON Schema implementation on more than 5,000 generated valid and invalid records across every contract, and refuses at import any schema rule it does not implement.
- One real, unmocked installation into an empty home directory with Python 3.9 first on `PATH`: the installer selected a newer interpreter, built from a private copy, verified all four entry points and left the checkout unmodified; a second run reused the runtime. A deliberately mismatched build was moved aside and the retry succeeded.
- Hook timings come from 40 interleaved runs per case of the baseline and the corrected runtime against the same state on one laptop. They describe that machine.
- An independent read-only review of the complete change set tried to bypass the path rules, to make the contract validator disagree with the reference, and to make `setup --upgrade` replace a foreign entry. It found no bypass and reported six minor defects (weaker folding in the stage workflow than in the planner, list instead of set lookup for directory listings, an unreachable installer error message, a status hint that promised an upgrade setup would refuse, contract locations not shown by the CLI, one imprecise option description). All six are fixed and tested.
- No live model call, external design write, production database or real user data was used. Hosted CI results are separate from local verification; inspect the actual run.

## Boundaries and migration

The 17 role and 17 skill templates, 10 profiles, the contract schema document and the controller's gates are unchanged in meaning. Not established by this review: live model behavior of any role, real permission precedence in each interface, native search behavior, operating-system isolation, Windows hooks, and the saving of tokens or time in a real project. Measure those in the target.

Upgrade with `install.sh --update`, then let the approved migration rerun `agent-delivery setup … --upgrade`. Reissue any record whose timestamp is not RFC 3339 with an offset, use listed file-name spelling in scopes and inventories, and register a new manifest for 5.2.1. State created by 5.2.0 stays readable.
