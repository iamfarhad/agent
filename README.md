# AI Agent Team Framework — V5.1.2

A project-agnostic framework for building a senior/principal-caliber Claude Code team, now with an executable **local control plane**. It discovers the target stack, business, policies, tools and skill gaps before generating project-specific specialists. Strong reasoning and rich authorized tools remain available: minimize duplicate context, needless calls and avoidable code, not model intelligence.

[فارسی](README.fa.md) · [Install](docs/INSTALL.md) · [Runtime](docs/RUNTIME.md) · [Design/Figma](docs/DESIGN.md) · [System Design/DBA](docs/ARCHITECTURE.md) · [Usage](docs/USAGE.md) · [Desktop/Cursor/VS Code](docs/INTERFACES.md) · [Workflows](prompts/workflows/README.md) · [V5 specification](prompts/AI-Agent-Team-Framework-v5.md) · [5.1.1 review](docs/REVIEW-5.1.1.md)

> The repository ships tested controller code, typed contracts, templates and a bootstrap launcher. It does not ship a prequalified live team, universal sandbox, or a zero-configuration autonomous executor. Actual Claude Code, MCP, permission, specialist and cost evaluations must run in each target before readiness is declared. Observe mode records, not enforces. Governed hooks require Claude Code 2.1.332+ with verified runtime support and trusted external state. Strong isolation is required for adversarial workloads.

## Quick start (macOS, Linux, WSL)

Install [Claude Code](https://code.claude.com/docs/en/setup), Git and Python 3.10+ using trusted sources. Authenticate through authorized account/API; live model calls have costs. Clone outside your target.

```bash
git clone https://github.com/iamfarhad/agent.git "$HOME/agent-framework"
cd "$HOME/agent-framework"
python3 -m venv "$HOME/.venvs/agent-team-v5"
source "$HOME/.venvs/agent-team-v5/bin/activate"
python -m pip install './runtime[test]'
bash scripts/check.sh
agentctl --version

PROJECT="$HOME/path/to/your/project"  # adjust
bash scripts/bootstrap.sh --check "$PROJECT"
bash scripts/bootstrap.sh --profile auto "$PROJECT"
```

The launcher starts an interactive read-only planning session. Approve a reviewed local plan first. Create keys/policy and trusted state as an operator per [runtime guide](docs/RUNTIME.md). Verify real agent and skill evaluations; start with observe hooks, then enable governed controls only after compatibility and negative probes. Remote integration, external publication/spend and production changes require separate authorization. The controller never pushes or approves on its own. [Manual/Windows setup](docs/INSTALL.md) is available.

## Start a new product or run a daily workflow

```bash
# New project (use an empty directory or intentionally start a new product).
mkdir -p "$HOME/Projects/my-product"
git -C "$HOME/Projects/my-product" init
bash scripts/bootstrap.sh --workflow greenfield --profile auto "$HOME/Projects/my-product"

# Already installed team; no profile or full bootstrap needed.
bash scripts/bootstrap.sh --workflow feature "$PROJECT"
bash scripts/bootstrap.sh --workflow evaluate "$PROJECT"

# Start planning in Claude Desktop or the official Cursor/VS Code extension.
bash scripts/bootstrap.sh --prompt-only --profile auto "$PROJECT"
```

Auto detects a genuinely empty unborn Git worktree conservatively; explicitly use `greenfield` for an intentional new product with existing files. The [workflow catalog](prompts/workflows/README.md) covers greenfield, existing-project installation, approval, features, redesigns, bug fixes, independent review and actual evaluation. Install the team once per target checkout and use its project-local routing across local Claude Code interfaces. See [GUI setup and verification](docs/INTERFACES.md), including worktree and runtime limitations. No GUI integration or live evaluation is claimed by the launcher tests.

## What V5 adds

| Layer | Implemented foundation |
| --- | --- |
| Contracts and authority | JSON Schema, immutable IDs, Ed25519 receipts, scoped delegations, independent review, revocation |
| Knowledge | Dated/versioned artifact evidence, enforced TTL, integrity checks, offline signed packs |
| Coordination | SQLite blackboard, task transitions, dependency/cycle/overlap checks, conflict decisions, checkpoint/retry and reconciliation |
| Qualification | Weighted 100-point rubric, minimum cases, held-out/negative/coordination coverage, signed actual evidence, skill ablation and exact-candidate gate |
| Security and operations | Observe/governed hook generator, explicit tool/path/task rules, metadata-only hash-chained tracing, OTLP-compatible JSON export, budget accounting |
| Versioning | Manifest fingerprints, drift check, fleet audit, provider adapter protocol and first restricted Claude CLI eval adapter |
| Architecture and data | Senior Software Architect owns business-driven System Design/ADRs; DBA owns ERD/schema/query/migration; task-bound decisions, domain approvals and independent conformance. |
| Engineering | Current applicable methods, readable/testable minimal code, SOLID where relevant, real CPU/RAM/I/O/latency measurement, no code golf or quality compromise |
| Design | Brand Book → Design System and asset library → Components → Storybook → Pages; versioned approvals, Figma and Figwright mastery, actual render/read-back, professional illustration and visual assets |

Role and skill discovery stays adaptive. Profiles: `auto`, `core`, `full`, `fintech`, `growth`, `enterprise`, `ecommerce`, `saas`, `mobile`, `library` (composable explicit hints). [Profiles](prompts/profiles.md) are not permission grants. Every UI project has Design Lead authority; Engineering implements only the approved design. Actual source freshness at execution covers 2027 and beyond, not imaginary future model knowledge.

## Repository structure

- `runtime/`: installable Python package, `agentctl` CLI, controller, contracts, provider adapter.
- `templates/`: [adaptive role and skill catalog](templates/README.md) to adapt after discovery (not global installs).
- `prompts/`: V5 bootstrap, reusable workflow prompts and companion profiles, expertise and evaluations. Prior releases are historical.
- `examples/`: policy template and generated JSON Schema. Example public keys are deliberately invalid placeholders until replaced by trusted operator keys.
- `tests/`, `scripts/`: local deterministic regression tests, complete bootstrap dependency inventory and launcher. No actual model call in offline source tests.
- `.github/workflows/ci.yml`: offline regression checks on Linux and macOS (hosted run results are separate from local evidence).
- `docs/`: install, runtime operations, design and usage.

Use a trusted checkout. Read [runtime limitations](docs/RUNTIME.md#security-and-power), not just the feature table. A signed receipt proves provenance/integrity against trusted keys, not semantic truth; domain quality and real permissions require independent actual verification. No code/token saving, principal score, Figma capability or security isolation is claimed for a project before measured evidence.
