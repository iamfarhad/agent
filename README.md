# AI Agent Team Framework — V5.2.1

A project-agnostic framework for building a senior/principal-caliber Claude Code team, now with an executable **local control plane**. It discovers the target stack, business, policies, tools and skill gaps before generating project-specific specialists. Strong reasoning and rich authorized tools remain available: minimize duplicate context, needless calls and avoidable code, not model intelligence.

[فارسی](README.fa.md) · [Install](docs/INSTALL.md) · [Daily delivery](docs/DELIVERY.md) · [Runtime](docs/RUNTIME.md) · [Design/Figma](docs/DESIGN.md) · [System Design/DBA](docs/ARCHITECTURE.md) · [Usage](docs/USAGE.md) · [Commands](docs/CLI.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Desktop/Cursor/VS Code](docs/INTERFACES.md) · [Workflows](prompts/workflows/README.md) · [V5 specification](prompts/AI-Agent-Team-Framework-v5.md) · [5.2.1 review](docs/REVIEW-5.2.1.md)

> The repository ships tested controller code, typed contracts, templates and a bootstrap launcher. It does not ship a prequalified live team, universal sandbox, or a zero-configuration autonomous executor. Actual Claude Code, MCP, permission, specialist and cost evaluations must run in each target before readiness is declared. Observe mode records, not enforces. Governed hooks require Claude Code 2.1.332+ with verified runtime support and trusted external state. Strong isolation is required for adversarial workloads.

## Practical orchestration (5.2)

One reusable native stage workflow, deterministic local planner, automatic metadata-only hooks and risk/size routing replace ad hoc per-feature scripts and mandatory per-call ledgers for explicitly approved lightweight work. Strict `agentctl` governance remains required wherever actual policy requires it; evaluation is separate. Follow real dependencies, run focused slice tests and integrated required gates, and independently review exact candidates. Use the [delivery guide](docs/DELIVERY.md) for mode selection, installation and the step-up example. No claimed live token/time savings.

## Quick start (macOS, Linux, WSL)

Install Git and Python 3.10+ once. For terminal use install and authenticate [Claude Code](https://code.claude.com/docs/en/setup); the GUI route also works without the standalone CLI. Clone and review the framework outside your project, then run the installer **from your project**:

```bash
git clone https://github.com/iamfarhad/agent.git "$HOME/agent-framework"
cd /path/to/your/project
bash "$HOME/agent-framework/install.sh"
```

The installer checks the project and installation branch, detects the profile/workflow, finds a Python 3.10+ interpreter by itself (stock macOS `python3` is 3.9; a newer `python3.x` is used automatically), prepares or reuses the release-specific Python environment (no activation), and opens a Claude Code Plan Mode session. If the download or build is interrupted, the incomplete environment is moved aside and the same command can be run again. Review and approve the local installation plan. If the standalone CLI is absent, it produces the GUI prompt instead. It never switches/creates branches, commits, pushes, overwrites existing team files itself, or self-approves. Project settings, protected operator keys/state, actual MCP and qualification still require the appropriate reviews; see [Install](docs/INSTALL.md).

**Desktop / Cursor / VS Code:** from the same project run `bash ~/agent-framework/install.sh --gui`. On macOS the ready-to-paste plan instruction is copied; otherwise it is printed. Open the same local project and branch in Claude Code (not the editor's unrelated agent), select Plan mode, authorize framework read access, paste and review. Use `--prompt-only` to print instead of copying. No separate CLI or venv activation required. [GUI guide](docs/INTERFACES.md).

**Git policy:** install on the verified default branch, normally `main`, not an automatically created feature branch. The installer uses cached `origin/HEAD` first, then an unambiguous conventional branch or sole local branch in a local-only repository. Ambiguous/mismatched/detached branches stop before setup. Review your changes, select the intended branch yourself, and retry. A repository that requires a separate branch can explicitly use `--branch current` or `--branch NAME`; daily feature workflows remain unaffected. No automatic Git mutation.

## Upgrade or start a new project

For upgrades, first stop active sessions, reconcile old runtime operations and securely back up trusted state. Then run the **same installer from the target** with `--update`. It fast-forwards the framework checkout, lists the incoming commits, prepares the new version without overwriting earlier versioned environments, then plans project migration:

```bash
# from the target repository on its approved installation branch
bash "$HOME/agent-framework/install.sh" --update
```

To review the source before it runs, use `git -C "$HOME/agent-framework" pull --ff-only`, review, then run the installer without `--update`. The approved migration reruns `agent-delivery setup … --upgrade`, which replaces only this project's own generated hook entries and stage workflow; `agent-delivery status` reports `UPGRADE_REQUIRED` until then. Add `--gui` for Desktop/Cursor, and `--repair` if a runtime folder is left incomplete. Each step and every message is explained in [Install](docs/INSTALL.md#7-upgrade-and-rollback) and [Troubleshooting](docs/TROUBLESHOOTING.md). A new empty project can be initialized with `mkdir -p ~/Projects/my-product; cd ~/Projects/my-product; git init -b main`, then run the same installer. An empty unborn Git repository is recognized as greenfield; use `--workflow greenfield` if starting a product with existing notes/scaffolding. Add `--profile full,fintech,enterprise,mobile` for explicit hints if needed; default `auto` is recommended.

After the team is actually installed, request a task in natural language or use `bash ~/agent-framework/scripts/bootstrap.sh --workflow feature "$PWD"` (also `redesign`, `bugfix`, `review`, `evaluate`). The [workflow catalog](prompts/workflows/README.md) explains the entrypoints. Use `install.sh --check` to inspect the proposed target/branch without installing or starting Claude. Source tests and manual/Windows setup remain in [Install](docs/INSTALL.md); local tests do not establish GUI, MCP or live team qualification.

## What V5 adds

| Layer | Implemented foundation |
| --- | --- |
| Contracts and authority | JSON Schema with strict RFC 3339 timestamps, immutable IDs, Ed25519 receipts, scoped delegations, independent review, revocation |
| Knowledge | Dated/versioned artifact evidence, enforced TTL, integrity checks, offline signed packs |
| Coordination | SQLite blackboard, task transitions, dependency/cycle/overlap checks, conflict decisions, checkpoint/retry and reconciliation |
| Qualification | Weighted 100-point rubric, minimum cases, held-out/negative/coordination coverage, signed actual evidence, skill ablation and exact-candidate gate |
| Security and operations | Observe/governed hook generator, explicit tool/path/task rules that hold on case-insensitive filesystems, metadata-only hash-chained tracing, OTLP-compatible JSON export, budget accounting |
| Versioning | Manifest fingerprints, drift check, fleet audit, provider adapter protocol and first restricted Claude CLI eval adapter |
| Architecture and data | Senior Software Architect owns business-driven System Design/ADRs; DBA owns ERD/schema/query/migration; task-bound decisions, domain approvals and independent conformance. |
| Engineering | Current applicable methods, readable/testable minimal code, SOLID where relevant, real CPU/RAM/I/O/latency measurement, no code golf or quality compromise |
| Design | Brand Book → Design System and asset library → Components → Storybook → Pages; versioned approvals, Figma and Figwright mastery, actual render/read-back, professional illustration and visual assets |

Role and skill discovery stays adaptive. Profiles: `auto`, `core`, `full`, `fintech`, `growth`, `enterprise`, `ecommerce`, `saas`, `mobile`, `library` (composable explicit hints). [Profiles](prompts/profiles.md) are not permission grants. Every UI project has Design Lead authority; Engineering implements only the approved design. Actual source freshness at execution covers 2027 and beyond, not imaginary future model knowledge.

## Repository structure

- `install.sh`: simple release-specific runtime setup and project planning entrypoint.
- `runtime/`: installable Python package, `agentctl` CLI, controller, contracts, provider adapter.
- `templates/`: [adaptive role and skill catalog](templates/README.md) to adapt after discovery (not global installs).
- `prompts/`: V5 bootstrap, reusable workflow prompts and companion profiles, expertise and evaluations. Prior releases are historical.
- `examples/`: policy template and generated JSON Schema. Example public keys are deliberately invalid placeholders until replaced by trusted operator keys.
- `tests/`, `scripts/`: local deterministic regression tests, complete bootstrap dependency inventory and launcher. No actual model call in offline source tests.
- `.github/workflows/ci.yml`: offline regression checks on Linux and macOS (hosted run results are separate from local evidence).
- `docs/`: install, daily delivery, [command reference](docs/CLI.md), [troubleshooting](docs/TROUBLESHOOTING.md), runtime operations, design and usage.

Use a trusted checkout. Read [runtime limitations](docs/RUNTIME.md#security-and-power), not just the feature table. A signed receipt proves provenance/integrity against trusted keys, not semantic truth; domain quality and real permissions require independent actual verification. No code/token saving, principal score, Figma capability or security isolation is claimed for a project before measured evidence.
