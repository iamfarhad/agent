# Reusable Claude Code workflows

These are entry prompts for the main orchestrator. V5.2 also installs a reusable native stage script and the `agent-delivery` planner; use [daily delivery](../../docs/DELIVERY.md) instead of authoring a script per request. Ordinary lightweight work uses automatic observations, not mandatory signed per-call records. Required governed controls and independent qualification are unchanged. Load only the workflow needed; keep the installed project's compact routing and authoritative records in context. The framework checkout is read-only.

| Workflow | Purpose |
| --- | --- |
| [greenfield](greenfield.md) | Start a new product from an idea and owner discovery. |
| [existing](existing.md) | Audit an existing project and plan a compatible installation or migration. |
| [install-approval](install-approval.md) | Continue the same bootstrap session after reviewing its local installation plan. |
| [feature](feature.md) | Discover and deliver a new feature with architecture and applicable data/design decisions. |
| [redesign](redesign.md) | Rework an existing feature with impact analysis and safe migration. |
| [bugfix](bugfix.md) | Reproduce and fix a bug with the smallest safe change. |
| [review](review.md) | Independent repository/candidate review, regressions and authorized remediation. |
| [evaluate](evaluate.md) | Qualify the actual installed team and release gates. |

## Launch

From the framework checkout, with a real target Git worktree (paths are examples):

```bash
bash install.sh /path/to/project
bash install.sh --workflow greenfield --profile full,fintech /path/to/new-project
bash scripts/bootstrap.sh --workflow feature /path/to/installed-project
```

`auto` selects greenfield only for an unborn Git worktree with no entries other than `.git`; every other project defaults to `existing`. An intentional docs-only, pre-scaffolded, or previously committed blank project can explicitly request `greenfield`; all existing content must still be preserved. Explicit `existing` overrides auto. `--check` reports the selected workflow without opening a session. `--prompt-only` prints just the launch instruction, with diagnostics on stderr, for an actual GUI Plan Mode session and does not require the standalone Claude CLI. Do not combine those two flags. See the [interface guide](../../docs/INTERFACES.md) in the framework checkout. The launcher never initializes Git itself. `install.sh` prepares the matching versioned runtime and starts the same reviewed plan (`--gui` copies/prints the instruction). Bootstrap installs on the verified default branch unless the owner explicitly selects a different approved branch via `--branch`; it never creates or switches branches. Daily workflows follow the project branch policy and are unaffected.

Bootstrap modes load the one-time master and the selected startup workflow; daily modes (`feature`, `redesign`, `bugfix`, `review`, `evaluate`) load only the selected entry prompt plus the installed project's own routing and relevant references. Daily modes require an existing team and do not silently install or migrate it. Profile hints belong to bootstrap modes only. All launches start in Plan Mode, not an execution or security grant. Review effective permissions, then approve an exact local scope. Approve live model-evaluation costs, external writes, publication and integration separately. In the bootstrap session, ask Claude to read `prompts/workflows/install-approval.md` from the framework checkout after you have reviewed its plan; this does not authorize product implementation. For a greenfield project, the same orchestrator then proposes product discovery and the first milestone. Approve the relevant milestones before mutation.

Already in an installed project's Claude session? The approved installation stores reviewed workflow documents in the project (default `docs/agent-team/workflows/`) with compact routing in `CLAUDE.md`; ask `Use the feature workflow for the feature I describe next.` If the installed project does not have those files, use a reviewed migration or make the framework source available through the supported read-access mechanism. Keep reviewed framework references available for evaluation. Do not paste the whole framework on every request.
