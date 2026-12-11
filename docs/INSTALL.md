# Installation and migration — V5

[Home](../README.md) · [Runtime and operator guide](RUNTIME.md) · [Design tools](DESIGN.md) · [Architecture and DBA](ARCHITECTURE.md) · [Usage](USAGE.md) · [Commands](CLI.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Desktop/Cursor/VS Code](INTERFACES.md) · [Workflows](../prompts/workflows/README.md) · [فارسی](../README.fa.md)

## 1. Prerequisites

Git, Python 3.10+, a reviewed project and an authorized Claude Code account/API. Bash is required for the launcher (macOS/Linux/WSL); native Windows may use manual CLI and Python setup. Use the actual supported target stack, test tools and credentials; the framework is independent of them. Install Claude Code from [official setup](https://code.claude.com/docs/en/setup), verify `claude --version`, `claude --help`, and authenticate. Do not pipe unreviewed install scripts or copy private keys into prompts. Managed enterprise policy has precedence.

## 2. Recommended: one installer for setup and upgrades

Clone and review the framework outside the target once. From the actual project root (or supply the target path as the final argument):

```bash
git clone https://github.com/iamfarhad/agent.git "$HOME/agent-framework"
cd /path/to/your/project
bash "$HOME/agent-framework/install.sh"
```

To update later, run the same command with `--update` from the same project:

```bash
bash "$HOME/agent-framework/install.sh" --update
```

| Command | What it does |
| --- | --- |
| `install.sh` | Preflight, prepare or reuse the runtime of this release, open a Claude Code Plan Mode session. |
| `install.sh --update` | Fast-forward the framework checkout from its upstream, list the incoming commits, then continue with the new installer. Only a clean checkout is updated; no merge, rebase, stash or discard. |
| `install.sh --repair` | Move an incomplete runtime of this release aside (never delete it) and install it again. |
| `install.sh --gui` | Prepare the runtime and copy the plan instruction (macOS `pbcopy`), otherwise print it. No standalone CLI needed. |
| `install.sh --prompt-only` | Prepare the runtime and print the plan instruction. |
| `install.sh --check` | Read-only preflight of the target, branch, profile and workflow. Creates nothing and does not start Claude. |
| `install.sh --version` | Print the framework version. |

Options combine: `--update --gui`, `--repair --prompt-only`, `--profile full,fintech`, `--workflow greenfield`, `--branch current`. `--profile auto` and `--workflow auto` are the defaults. For a new product first initialize the intended Git directory with `git init -b main`; the installer never initializes or switches Git itself.

**What the installer does, in order.**

1. Read-only preflight of the project, profile, workflow and installation branch. An invalid target stops here, before anything is written.
2. Find a Python 3.10+ interpreter: `python3`, then `python3.14` … `python3.10` on `PATH`. Stock macOS ships `python3` as 3.9, so a newer Homebrew or python.org interpreter is used automatically. Set `AGENT_TEAM_PYTHON=/path/to/python` to choose one; an unsuitable explicit choice is an error, not a silent fallback.
3. Prepare the runtime at `$HOME/.venvs/agent-team-v5-<version>` (for this release `$HOME/.venvs/agent-team-v5-5.2.1`), or reuse it when its executables report the same version. The package is built from a private temporary copy, so the reviewed checkout is not modified. No shell activation, global Python change, sudo or test dependency is needed.
4. Start Claude Code in Plan Mode with the reviewed source available, or produce the GUI prompt when the CLI is absent.

**What it never does.** It never deletes a runtime, switches or creates a branch, commits, pushes, overwrites project team files, approves a plan, or updates the framework unless you pass `--update`. Each release has its own runtime folder; earlier ones stay until you remove them. After a new runtime is installed next to an earlier one, the installer names the earlier folders: remove them only after the approved migration has rerun `agent-delivery setup ... --upgrade`, `agent-delivery status` reports no stale entries, and no session uses them.

**If runtime setup fails** (network, package index, interrupted run), the incomplete environment is moved to `<runtime>.failed-<UTC time>-<pid>` and the same command can simply be run again. An unusable runtime left by another run, or one that another installer may still be writing, stops the installer; when no installer is running, `--repair` moves it aside and reinstalls. See [troubleshooting](TROUBLESHOOTING.md).

The first run downloads the build backend and one runtime dependency (`cryptography`) from the configured Python package source; review or pin them, or use an approved mirror or offline wheel bundle, according to your supply-chain policy. The installer handles local runtime preparation, not signing authority, real project permissions, actual MCP setup or independent qualification. The owner reviews the plan before any project edits and performs necessary protected operator steps. Do not equate the installer exit code or successful GUI copy with project installation completion.

### Advanced/manual runtime setup and source tests

For developer/offline source validation, use a separate reviewed environment with test extras:

```bash
cd "$HOME/agent-framework"
python3 -m venv "$HOME/.venvs/agent-team-v5-tests"
source "$HOME/.venvs/agent-team-v5-tests/bin/activate"
python -m pip install './runtime[test]'
bash scripts/check.sh
agentctl --version
```

The runtime uses `cryptography` (Ed25519 signatures) and the Python standard library, including SQLite with JSON functions. The contracts stay standard JSON Schema; the runtime checks them with its own small validator, and the test extra installs `pytest` and `jsonschema` to prove that validator agrees with an independent implementation. The controller is local and does not start a daemon or contact providers for ordinary commands. Use an external protected operator environment; same-account access is not isolation.

Native PowerShell example (adjust paths):

```powershell
git clone https://github.com/iamfarhad/agent.git "$HOME\agent-framework"
Set-Location "$HOME\agent-framework"
py -3 -m venv "$HOME\agent-team-v5-venv"
& "$HOME\agent-team-v5-venv\Scripts\python.exe" -m pip install './runtime[test]'
& "$HOME\agent-team-v5-venv\Scripts\python.exe" -m pytest -q
& "$HOME\agent-team-v5-venv\Scripts\agentctl.exe" --version
```

For shell-form hook generation use WSL or a separately reviewed native configuration; Windows hook behavior is not established by these tests.

## 3. Read-only target bootstrap (advanced/manual launcher)

```bash
PROJECT="$HOME/path/to/your/project"
bash scripts/bootstrap.sh --check "$PROJECT"
bash scripts/bootstrap.sh --profile auto "$PROJECT"
```

An existing Git working tree can have no initial commit or remote. Nested paths resolve to their Git root; verify the displayed target. Keep the framework checkout outside the target. For a new empty directory you may deliberately initialize Git first; no initial commit is required. Use `--profile full` or `--profile saas,growth,fintech` only as a hint. See [profiles](../prompts/profiles.md).

**Installation branch policy.** Bootstrap/migration defaults to the real attached default branch, not an automatically generated feature branch. The local cached `origin/HEAD` is preferred; if absent, use an unambiguous `main`/`master` (local or origin tracking), or a sole branch for a repository without origin. A new local unborn repository retains its initial branch. Stale/ambiguous defaults, detached HEAD, mismatched branches and in-progress Git operations stop bootstrap. The launcher never fetches to discover the default or changes the target's Git state. Verify stale/ambiguous remote metadata with the repository owner and pass `--branch NAME` if needed. If you are on a feature branch, first review `git status` and your pending/committed changes; switch manually only when safe. Do not automatically cherry-pick, merge, delete, stash or discard a previous install branch. For protected/default-branch policies requiring separate reviewed branches, explicitly select the permitted branch and pass `--branch current` (or its literal name). The approved exact root and branch are recorded in the launch instruction and must be rechecked before every installation/migration edit. No Git integration is authorized by local install approval. These later model checks are instructions, not a native security boundary. Daily workflows do not require the default branch and retain the project's normal Git policy.

The launcher checks the complete required source-file inventory and resolves the actual target Git root independently of ambient Git repository/index overrides. These are preflight sanity checks, not signature or sandbox verification. The launcher opens Claude in Plan Mode with the reviewed source directory available. `--check` does not require or run the standalone Claude CLI. It prefers the matching versioned managed runtime when present and reports its absolute executable path; a manual runtime may instead be supplied on PATH. It never writes target files, modifies permissions, creates branches, installs dependencies or auto-approves. Review actual workspace trust and permissions. Plan mode is not a security sandbox. Preflight is not cryptographic source integrity or runtime qualification.

The audit must include real project identity and current source revisions; architecture/DBA applicability, authoritative ADR/schema/migration roots and domain approval owners; selected role/skill/capability gaps; effective permissions, models and tools; canonical design system/asset library; versioned sources/knowledge TTL; operator state and signing authority; migration, test and integration plan; actual gates and cost/quality strategy. Preserve unrelated work. Existing approved decisions are not overwritten.

After reviewing the plan, approve only the intended local bootstrap:

```text
Implement the approved local V5 plan. Adapt selected agent and skill templates,
install project-scoped definitions, and integrate the actual reviewed runtime,
typed contracts, knowledge gates, qualification and design governance. Keep
strong model reasoning and rich authorized tools. Preserve existing policies
and work. Use independently verified evidence; do not generate or use operator
private keys, forge receipts, or claim readiness from mock tests. Stop before
remote integration, publication, production, external contact or spending;
obtain separate authorization for live model evaluations and external actions.
```

The versioned [install-approval workflow](../prompts/workflows/install-approval.md) replaces manual copying of the approval instructions when the owner explicitly approves the actual plan. The default launcher selects `greenfield` only for an empty unborn worktree and `existing` otherwise. Explicitly override with `--workflow greenfield` for an intentional new product with existing notes or scaffolding; preserve existing content. The [greenfield prompt](../prompts/workflows/greenfield.md) leads into business/product discovery after local team installation, not unapproved implementation.

To start the same installation in Desktop or the official Cursor/VS Code extension without a standalone Claude CLI, use `bash scripts/bootstrap.sh --prompt-only --profile auto "$PROJECT"` and follow the [GUI instructions](INTERFACES.md). The launcher generates the instruction, not the GUI installation. Install the actual project-local workflow documents and compact routing during the approved migration/installation. Include them in the supporting-file manifest.

## 4. Configure daily delivery and required operator controls

After the reviewed local plan is approved, follow [daily delivery](DELIVERY.md) to install the planner, native stage workflow and automatic metadata hooks. Lightweight ordinary local work needs no per-call signed ledger or live qualification unless policy requires it. Preserve all stricter policy and verify real hook/workflow behavior in each actual interface. For governed work and qualification, follow the operator setup below; missing required controls block mutations.

Follow [Runtime guide](RUNTIME.md) from a trusted terminal. Generate encrypted signing keys for the actual authorized owner, review and design/domain evaluators; do not share private keys/passphrases with agents. Populate the strict policy from actual scopes and tool names, not example placeholders. Initialize external SQLite state. Use real evidence, decisions, design contracts and task/result records. Configure observe hooks first, review trace/negative probes, and enable governed mode only after verifying Claude Code 2.1.332+ compatibility and actual isolation. Bound workers must have their own task; governed injected skill shell commands are moved to the normal approved tool path. Broad isolated shell requires signed session-bound isolation evidence. Keep existing native permissions. Use broad approved shell within independently enforced isolation when justified; exact commands or read-only tools for narrower roles. Avoid repeated confirmations using signed scoped delegations for reversible routine work; sensitive authority remains separate. No automatic provider credential or external MCP setup.

For architecture and database governance register the actual narrow `technical_roots`, approved decision IDs, owner grants and relevant independent verifiers; follow [architecture and DBA](ARCHITECTURE.md). No additional profile flag is required. Existing earlier installs need reviewed migration and a new manifest.

For UI projects register the distinct Brand Book, Design System (including shared asset library), components, Storybook and page roots; follow [Design guide](DESIGN.md) for official Figma MCP, Figwright, professional illustration and actual conformance. Existing foundations may be audited, not needlessly rebuilt.

## 5. Manual CLI / IDE / Desktop / non-Git

Open the real target project in a **local** Claude Code session. Example (PowerShell adjust paths):

```powershell
Set-Location "$HOME\path\to\your\project"
claude --permission-mode plan --add-dir "$HOME\agent-framework"
```

On POSIX use `cd "$PROJECT"; claude --permission-mode plan --add-dir "$HOME/agent-framework"`. Review actual supported flags and trust; use approved file access in IDE/Desktop rather than bypassing restrictions. Select and verify the owner-approved installation branch before proceeding; manual launch has no deterministic branch preflight. Supply the entire `prompts/AI-Agent-Team-Framework-v5.md` and referenced profiles, expertise, evaluations, runtime/design docs and relevant templates. Request read-only audit first, then approve local changes as above. Non-Git: explicit local-only plan with reviewed inventory/file fingerprints and rollback; no invented Git commit. Ordinary chat or remote Code session may not have local project/CLI/MCP; verify actual capabilities.

## 6. Verify real installation and qualification

Generated target artifacts include `.claude/agents/`, `.claude/skills/`, small root routing, canonical profile/authority/source/eval docs, reviewed guard integration and safe local config. Exact selected roles and paths depend on discovery. Keep private state, keys, traces, secrets and local configuration out of Git. Reopen Claude Code at target root; inspect actual `/agents` if supported, `/doctor`, `/mcp`, actual name resolution and tool permissions. Run real role, skill and system cases with independent signed evidence. Use the controller's `qualify` and `gate` commands; see [runtime](RUNTIME.md). Source `scripts/check.sh` tests local code and mocked launcher only. It never establishes live expertise, actual sandbox enforcement or Figma conformance. Critical failure or unrun required check blocks readiness. Remote integration needs exact candidate and independent authorization; no force push.

## 7. Upgrade and rollback

**Short path.** Stop live workers and reconcile outstanding operations with the runtime they started on, back up trusted state, then from the target on its approved installation branch:

```bash
bash "$HOME/agent-framework/install.sh" --update      # add --gui for Desktop/Cursor
```

`--update` fast-forwards the framework checkout and shows the incoming commits; read `CHANGELOG.md` before approving the migration plan. To review the source before it runs, update by hand instead: `git -C "$HOME/agent-framework" pull --ff-only`, review, then `bash "$HOME/agent-framework/install.sh"`. The installer prepares a separate runtime for the new release and plans the project migration; it never overwrites an earlier runtime.

**What the approved migration changes in the project.**

1. Delivery artifacts. The observer hooks in `.claude/settings.local.json` name the interpreter of the runtime that generated them, and `.claude/workflows/team-delivery.js` belongs to a release. `agent-delivery status` reports `UPGRADE_REQUIRED` while an earlier runtime's entries remain. Review the difference, then rerun setup from the new runtime with `--upgrade`:

   ```bash
   DELIVERY="$HOME/.venvs/agent-team-v5-5.2.1/bin/agent-delivery"
   "$DELIVERY" setup --project "$PWD" --mode lightweight --upgrade \
     --workflow-source "$HOME/agent-framework/templates/workflows/team-delivery.js"
   "$DELIVERY" status --project "$PWD"     # CONFIGURED_NOT_VERIFIED, stale_hook_entries: 0
   ```

   `--upgrade` replaces exactly this checkout's own generated observer entries and the installed stage workflow, and reports what it replaced. It never changes the delivery policy, permissions, strict controller hooks, hooks of another checkout or a hand-edited entry; those stop setup and need a deliberate edit. Use the same `--mode`, `--governed-impact` and `--native-local-build` values as the installed policy.
2. Strict controller, where used. The manifest binds the framework version: register a new manifest, regenerate `agentctl hooks` from the new runtime so the hook command names the new interpreter, and requalify affected capability. The controller does not silently reopen older or altered state as current: use a reviewed fresh state and re-register or reissue compatible verified records as appropriate.
3. Definitions and routing. Migrate selected agent, skill, routing and workflow documents with a reviewed plan; existing approved decisions and authorized project rules stay.

**Release notes that affect an upgrade.**

- 5.2.1: contract timestamps must be RFC 3339 with an offset (`2026-12-11T10:00:00Z`); a record signed with another spelling must be reissued. A path that differs from the listed name of an existing file only by case or Unicode normalization is denied; write scopes and inventories must use the listed spelling. `jsonschema` is no longer a runtime dependency. New states enforce unique record IDs in the store.
- 5.2.0: adds the delivery planner, the native staged workflow and the sparse activity hooks; migrate old mandatory ledger and routing instructions to the reviewed delivery mode, not by weakening required controls. See [daily delivery](DELIVERY.md).
- 5.1.1: hook call correlation binds mode, session, role and worker; pending call IDs from an earlier runtime do not match new hook events.

**Rules that always hold.** Do not mix hook or runtime versions in an active session. Fetch and review source changes independently from the target. If an earlier bootstrap created a feature branch, inspect and preserve its changes; either deliberately migrate selected reviewed commits under project policy or rerun on the default branch. The installer will not transfer or remove them. V4 definitions are not silently replaced or deleted. Keep authorized project rules; V5 supersedes conflicting bootstrap runtime, evaluation and design guidance. Requalify affected capability and critical workflows, validate the candidate and the actual gates.

**Rollback.** Earlier runtimes are still installed: restore the previous hook entries and workflow from the project's Git history or backup, restore trusted state consistently, and revert selected definitions by reviewed selective revert. Do not delete the whole `.claude` or override personal or managed settings. See [Usage](USAGE.md) and [troubleshooting](TROUBLESHOOTING.md). For missing flags, models, MCP or test environment, check the actual installed versions and report BLOCKED rather than bypassing controls.
