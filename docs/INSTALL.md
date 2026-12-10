# Installation and migration — V5

[Home](../README.md) · [Runtime and operator guide](RUNTIME.md) · [Design tools](DESIGN.md) · [Architecture and DBA](ARCHITECTURE.md) · [Usage](USAGE.md) · [Desktop/Cursor/VS Code](INTERFACES.md) · [Workflows](../prompts/workflows/README.md) · [فارسی](../README.fa.md)

## 1. Prerequisites

Git, Python 3.10+, a reviewed project and an authorized Claude Code account/API. Bash is required for the launcher (macOS/Linux/WSL); native Windows may use manual CLI and Python setup. Use the actual supported target stack, test tools and credentials; the framework is independent of them. Install Claude Code from [official setup](https://code.claude.com/docs/en/setup), verify `claude --version`, `claude --help`, and authenticate. Do not pipe unreviewed install scripts or copy private keys into prompts. Managed enterprise policy has precedence.

## 2. Recommended: one installer for setup and upgrades

Clone and review the framework outside the target once. From the actual project root (or supply the target path as the final argument):

```bash
git clone https://github.com/iamfarhad/agent.git "$HOME/agent-framework"
cd /path/to/your/project
bash "$HOME/agent-framework/install.sh"
```

The installer first runs read-only project, profile, workflow and branch preflight. It prepares the matching Python environment at `$HOME/.venvs/agent-team-v5-5.2.0` or reuses it if its executable and version are verified. No shell activation, global Python changes, sudo, automatic updates, or install of test dependencies is needed. The first run downloads build/runtime dependencies from the configured Python package source; review/pin dependencies or use an approved mirror/offline wheel bundle according to your supply-chain policy. Earlier environments are not overwritten or removed. If a partial/corrupt environment exists, the installer stops and tells the operator where to inspect/rename it after stopping dependent sessions. It never deletes a project or runtime to retry. The normal install then starts Claude in Plan Mode; approve the reviewed local plan. If the CLI is absent, it produces a GUI prompt. `--gui` selects GUI explicitly (copies via `pbcopy` when available), `--prompt-only` prints the prompt, and `--check` validates the target without creating an environment or invoking Claude. `--profile auto` and `--workflow auto` are defaults. For new products first initialize the intended Git directory with `git init -b main`; the installer never initializes or switches Git itself.

The installer handles local runtime preparation, not signing authority, real project permissions, actual MCP setup or independent qualification. The owner reviews the plan before any project edits and performs necessary protected operator steps. Do not equate the installer exit code or successful GUI copy with project installation completion.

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

The project uses jsonschema and cryptography, SQLite with JSON functions from Python, and optional pytest for tests. The controller is local and does not start a daemon or contact providers for ordinary commands. Use an external protected operator environment; same-account access is not isolation.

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

Before upgrading, stop live workers, reconcile all outstanding mutating tool calls and uncertain effects using the old reviewed runtime, and securely back up state. Since 5.1.1 hook call correlation binds mode, session, role and worker; old pending call IDs do not automatically match new hook events. V5.2.0 retains the 5.1.3 easy installer/default-branch policy and adds an executable delivery planner, reusable native staged Workflow, sparse automatic activity hooks and explicit lightweight/governed policy. Strict controller behavior and schema are unchanged; runtime version metadata matches 5.2.0. Migrate old mandatory ledger/routing instructions to the reviewed delivery mode, not by weakening required project or managed controls. See [daily delivery](DELIVERY.md). After reviewing the source, run `git -C "$HOME/agent-framework" pull --ff-only` and then `bash "$HOME/agent-framework/install.sh"` from the target on its approved installation branch (or add `--gui`). The installer prepares a separate versioned runtime; it does not overwrite previous environments. Update/review the project manifest, actual hook interpreter path and local workflow routing. If an earlier bootstrap created a feature branch, inspect and preserve its changes; either deliberately migrate selected reviewed commits under project policy or rerun on the default branch. The installer will not transfer or remove them. Do not mix hook/runtime versions in an active session. Fetch and review source changes independently from target. Migrate selected definitions/policy/schema with a reviewed plan, protected state backup and versioned manifest. The controller does not silently reopen older or altered state as current: use a reviewed fresh state and re-register/reissue compatible verified records as appropriate. V4 definitions are not silently replaced or deleted. Keep authorized project rules; V5 supersedes conflicting bootstrap runtime/eval/design guidance. Requalify affected capability and critical workflows, validate candidate and actual gates. Rollback by reviewed selective revert/restoration and restore trusted state consistently; do not delete the whole `.claude` or override personal/managed settings. See [Usage](USAGE.md). For missing flags, models, MCP or test environment, check actual installed versions and report BLOCKED rather than bypassing controls.
