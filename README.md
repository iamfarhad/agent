# AI Agent Team Framework — V4

A project-agnostic, technology-agnostic blueprint for building a lean, senior-level Claude Code team for software, product, business, design and growth. Discover the real project first; generate only the agents and skills needed. Every role and skill must meet a measurable senior expertise standard, including verified current knowledge at execution time, not invented future training data.

**[راهنمای فارسی](README.fa.md)** · **[Master specification](prompts/AI-Agent-Team-Framework-v4.md)** · **[Profiles](prompts/profiles.md)** · **[Expertise and freshness](prompts/expertise.md)** · **[Installation](docs/INSTALL.md)** · **[Usage](docs/USAGE.md)**

> This is a one-time bootstrap/upgrade specification and safe launcher, not a pre-generated plugin or a collection of generic agents. Claude creates and evaluates project-scoped agents and skills inside the actual target project. The installed team is ready only when real evaluations pass. No guaranteed model knowledge cutoff, cost savings or product production readiness is claimed.

## Quick start (macOS, Linux, WSL)

Install [Claude Code](https://code.claude.com/docs/en/setup) using Anthropic's supported setup and authenticate through your authorized account/API. Git and Bash are required for the launcher.

```bash
git clone https://github.com/iamfarhad/agent.git "$HOME/agent-framework"
PROJECT="$HOME/path/to/your/project"  # Change this to your real project.

bash "$HOME/agent-framework/scripts/bootstrap.sh" --check "$PROJECT"
bash "$HOME/agent-framework/scripts/bootstrap.sh" "$PROJECT"
```

Choose a profile explicitly if useful:

```bash
bash "$HOME/agent-framework/scripts/bootstrap.sh" --profile saas,growth,fintech "$PROJECT"
```

Review the read-only discovery and proposed plan; authorize local generation and real safe evaluations only after reviewing scope and permissions. Remote integration, publication, production and spend require separate authorization. After generation reopen Claude Code at the target root and verify actual agents and skills. See [installation](docs/INSTALL.md), including Windows, non-Git/manual and IDE/Desktop paths.

## Profiles

| Profile | Purpose |
| --- | --- |
| auto (default) | Adaptive project discovery |
| core | Requirements, engineering, independent review; controlled design if UI |
| full | Comprehensive relevant product, business, design, growth and engineering |
| fintech | Financial correctness, commercial risk, reconciliation and security |
| growth | Marketing, content, SEO, social, experiments |
| enterprise | Architecture, platform, QA, security and operations as needed |
| ecommerce | Catalog, commerce, checkout, inventory, fulfillment, conversion |
| saas | Subscription/tenant/product growth, activation and retention |
| mobile | Native/cross-platform design, lifecycle, accessibility, delivery |
| library | Maintainer, public API, packaging, documentation, compatibility |

Profiles are composable hints, not permission grants or fixed teams. Every applicable risk has an accountable owner. The [profile catalog](prompts/profiles.md) explains conditional capabilities and safety requirements.

## Architecture

```mermaid
flowchart TD
    Owner[Owner / authorized decision makers] --> Parent[Main Claude Code orchestrator]
    Parent --> Discovery[Project and capability discovery]
    Discovery --> Team[Selected project-scoped specialists]
    Team --> Product[Product and business]
    Team --> Design[Design and UX]
    Team --> Growth[Marketing, content, SEO, social]
    Team --> Eng[Engineering and optional QA / platform / security]
    Team --> Review[Independent reviewer]
    Team --> Skills[On-demand skills and current evidence]
    Review --> Gate[Exact candidate quality and approval gate]
    Parent --> Gate
```

Functional leadership is not recursive execution. Every role has domain authority and senior-level discovery, decision and verification. Frontend/mobile/full-stack implement approved UI only; even a one-button redesign requires Design Lead and relevant domain approvals. Independent reviewer is read-only. User-facing design rules apply to all profiles with a UI.

Knowledge freshness: check actual versions, authoritative sources and applicability at execution time; 2027 and later are supported through controlled revalidation, not a fabricated future cutoff. Evaluate each agent and skill on real cases, adverse conditions and current-version accuracy. Review upgrades; do not automatically install unverified skills, change models, or relax controls.

## Repository layout

```text
README.md
README.fa.md
CHANGELOG.md
prompts/
  AI-Agent-Team-Framework-v4.md
  profiles.md
  expertise.md
  evaluations.md
docs/
  INSTALL.md
  USAGE.md
scripts/
  bootstrap.sh
  test-bootstrap.sh
```

Run the offline launcher smoke tests: `bash scripts/test-bootstrap.sh`. These use a mocked Claude CLI, not a live model or proof of specialist quality. The real runtime, MCP, permission enforcement, current knowledge and evaluations are verified in the target. See [evaluation requirements](prompts/evaluations.md).

Official references: [Claude Code setup](https://code.claude.com/docs/en/setup), [subagents](https://code.claude.com/docs/en/sub-agents), [skills](https://code.claude.com/docs/en/skills), [CLI](https://code.claude.com/docs/en/cli-reference), [permissions](https://code.claude.com/docs/en/permissions).
