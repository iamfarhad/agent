# Installation and migration — V5

[Home](../README.md) · [Runtime and operator guide](RUNTIME.md) · [Design tools](DESIGN.md) · [Architecture and DBA](ARCHITECTURE.md) · [Usage](USAGE.md) · [Desktop/Cursor/VS Code](INTERFACES.md) · [Workflows](../prompts/workflows/README.md) · [فارسی](../README.fa.md)

## 1. Prerequisites

Git, Python 3.10+, a reviewed project and an authorized Claude Code account/API. Bash is required for the launcher (macOS/Linux/WSL); native Windows may use manual CLI and Python setup. Use the actual supported target stack, test tools and credentials; the framework is independent of them. Install Claude Code from [official setup](https://code.claude.com/docs/en/setup), verify `claude --version`, `claude --help`, and authenticate. Do not pipe unreviewed install scripts or copy private keys into prompts. Managed enterprise policy has precedence.

## 2. Install the runtime in a trusted environment

```bash
git clone https://github.com/iamfarhad/agent.git "$HOME/agent-framework"
cd "$HOME/agent-framework"
git log -1 --oneline
python3 -m venv "$HOME/.venvs/agent-team-v5"
source "$HOME/.venvs/agent-team-v5/bin/activate"
python -m pip install './runtime[test]'
bash scripts/check.sh
agentctl --version
```

Review or pin source and dependency versions per your supply-chain policy. The project uses jsonschema and cryptography, SQLite with JSON functions from Python, and optional pytest for tests. Use an approved package mirror or reviewed offline wheel bundle for air-gapped installation. The controller is local and does not start a daemon or contact providers for ordinary commands. Use an external protected operator environment; same-account access is not isolation.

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

## 3. Read-only target bootstrap

```bash
PROJECT="$HOME/path/to/your/project"
bash scripts/bootstrap.sh --check "$PROJECT"
bash scripts/bootstrap.sh --profile auto "$PROJECT"
```

An existing Git working tree can have no initial commit or remote. Nested paths resolve to their Git root; verify the displayed target. Keep the framework checkout outside the target. For a new empty directory you may deliberately initialize Git first; no initial commit is required. Use `--profile full` or `--profile saas,growth,fintech` only as a hint. See [profiles](../prompts/profiles.md).

The launcher checks the complete required source-file inventory and resolves the actual target Git root independently of ambient Git repository/index overrides. These are preflight sanity checks, not signature or sandbox verification. The launcher opens Claude in Plan Mode with the reviewed source directory available. It never writes target files, modifies permissions, creates branches, installs dependencies or auto-approves. Review actual workspace trust and permissions. Plan mode is not a security sandbox. Preflight is not cryptographic source integrity or runtime qualification.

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

## 4. Set up operator state and real controls

Follow [Runtime guide](RUNTIME.md) from a trusted terminal. Generate encrypted signing keys for the actual authorized owner, review and design/domain evaluators; do not share private keys/passphrases with agents. Populate the strict policy from actual scopes and tool names, not example placeholders. Initialize external SQLite state. Use real evidence, decisions, design contracts and task/result records. Configure observe hooks first, review trace/negative probes, and enable governed mode only after verifying Claude Code 2.1.332+ compatibility and actual isolation. Bound workers must have their own task; governed injected skill shell commands are moved to the normal approved tool path. Broad isolated shell requires signed session-bound isolation evidence. Keep existing native permissions. Use broad approved shell within independently enforced isolation when justified; exact commands or read-only tools for narrower roles. Avoid repeated confirmations using signed scoped delegations for reversible routine work; sensitive authority remains separate. No automatic provider credential or external MCP setup.

For architecture and database governance register the actual narrow `technical_roots`, approved decision IDs, owner grants and relevant independent verifiers; follow [architecture and DBA](ARCHITECTURE.md). No additional profile flag is required. Existing earlier installs need reviewed migration and a new manifest.

For UI projects register the distinct Brand Book, Design System (including shared asset library), components, Storybook and page roots; follow [Design guide](DESIGN.md) for official Figma MCP, Figwright, professional illustration and actual conformance. Existing foundations may be audited, not needlessly rebuilt.

## 5. Manual CLI / IDE / Desktop / non-Git

Open the real target project in a **local** Claude Code session. Example (PowerShell adjust paths):

```powershell
Set-Location "$HOME\path\to\your\project"
claude --permission-mode plan --add-dir "$HOME\agent-framework"
```

On POSIX use `cd "$PROJECT"; claude --permission-mode plan --add-dir "$HOME/agent-framework"`. Review actual supported flags and trust; use approved file access in IDE/Desktop rather than bypassing restrictions. Supply the entire `prompts/AI-Agent-Team-Framework-v5.md` and referenced profiles, expertise, evaluations, runtime/design docs and relevant templates. Request read-only audit first, then approve local changes as above. Non-Git: explicit local-only plan with reviewed inventory/file fingerprints and rollback; no invented Git commit. Ordinary chat or remote Code session may not have local project/CLI/MCP; verify actual capabilities.

## 6. Verify real installation and qualification

Generated target artifacts include `.claude/agents/`, `.claude/skills/`, small root routing, canonical profile/authority/source/eval docs, reviewed guard integration and safe local config. Exact selected roles and paths depend on discovery. Keep private state, keys, traces, secrets and local configuration out of Git. Reopen Claude Code at target root; inspect actual `/agents` if supported, `/doctor`, `/mcp`, actual name resolution and tool permissions. Run real role, skill and system cases with independent signed evidence. Use the controller's `qualify` and `gate` commands; see [runtime](RUNTIME.md). Source `scripts/check.sh` tests local code and mocked launcher only. It never establishes live expertise, actual sandbox enforcement or Figma conformance. Critical failure or unrun required check blocks readiness. Remote integration needs exact candidate and independent authorization; no force push.

## 7. Upgrade and rollback

Before upgrading, stop live workers, reconcile all outstanding mutating tool calls and uncertain effects using the old reviewed runtime, and securely back up state. Since 5.1.1 hook call correlation binds mode, session, role and worker; old pending call IDs do not automatically match new hook events. V5.1.2 adds workflow/interface guidance and launcher behavior; runtime version metadata matches 5.1.2, while controller behavior and schema are unchanged. Reinstall the matching runtime and update/review the project manifest and local workflow routing. Do not mix hook/runtime versions in an active session. Fetch and review source changes independently from target. Migrate selected definitions/policy/schema with a reviewed plan, protected state backup and versioned manifest. The controller does not silently reopen older or altered state as current: use a reviewed fresh state and re-register/reissue compatible verified records as appropriate. V4 definitions are not silently replaced or deleted. Keep authorized project rules; V5 supersedes conflicting bootstrap runtime/eval/design guidance. Requalify affected capability and critical workflows, validate candidate and actual gates. Rollback by reviewed selective revert/restoration and restore trusted state consistently; do not delete the whole `.claude` or override personal/managed settings. See [Usage](USAGE.md). For missing flags, models, MCP or test environment, check actual installed versions and report BLOCKED rather than bypassing controls.
