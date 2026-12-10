# CardWing AI Agent Team — V3

A project-scoped blueprint for a professional, evidence-driven AI product, growth and engineering team in Claude Code. The ten specialist roles collaborate through a single orchestrator, with strict design approval, financial correctness, independent review, progressive context loading and risk-based model selection.

**[راهنمای فارسی نصب و استفاده](README.fa.md)** · **[Master prompt](prompts/CardWing-Claude-Code-Agent-Team-v3.md)** · **[Installation guide](docs/INSTALL.md)** · **[Usage and maintenance](docs/USAGE.md)**

> This repository distributes the one-time **bootstrap specification and a safe launcher**, not a pre-generated Claude Code plugin or ten generic agent files. Claude Code creates and evaluates project-specific agents and skills inside the real CardWing repository after inspecting its code, rules and installed runtime. Do not install the master prompt as global memory. The blueprint is published; the resulting team must still pass live project-specific evaluations before it is ready.

## Quick start (macOS, Linux, WSL)

Install [Claude Code](https://code.claude.com/docs/en/setup) using Anthropic's supported installer or package manager, and sign in with an eligible Claude account or configured API access. Make sure Git is available.

```bash
claude --version
git --version

# Clone the blueprint outside your existing CardWing working tree.
git clone https://github.com/iamfarhad/agent.git "$HOME/cardwing-agent-bootstrap"

# Set this to the actual existing CardWing repository on your machine.
CARDWING="$HOME/Documents/cardwing"

# Check local prerequisites, without opening a session.
bash "$HOME/cardwing-agent-bootstrap/scripts/bootstrap.sh" --check "$CARDWING"

# Start an interactive Claude Code planning session.
bash "$HOME/cardwing-agent-bootstrap/scripts/bootstrap.sh" "$CARDWING"
```

1. Review the workspace trust and permission prompts. Claude reads the complete V3 specification and audits your real project in Plan Mode.
2. Review and approve the implementation plan. Require the exact scope, existing-file migration, role and permission matrix, skills, approvals, and evaluation strategy.
3. Approve only the intended local implementation and safe evaluations. Remote actions, live systems, and pushing or updating main need separate authorization.
4. Open a new Claude Code session from the target project root after installation. Run the runtime checks and actual smoke evaluations in the [installation guide](docs/INSTALL.md).

For Windows, IDEs, or a manual setup without the launcher, use the [complete installation guide](docs/INSTALL.md).

## Team architecture

```mermaid
flowchart TD
    Owner[Owner] --> Main[Main Claude Code orchestrator]
    Main --> PM[Product Manager]
    Main --> BD[Business Development Lead]
    Main --> Design[Design Lead]
    Main --> Marketing[Marketing Manager]
    Marketing -. functional authority .-> Content[Content Lead]
    Marketing -. functional authority .-> SEO[SEO Lead]
    Marketing -. functional authority .-> Social[Social Media Lead]
    Main --> Content
    Main --> SEO
    Main --> Social
    Main --> Backend[Backend Lead]
    Main --> Frontend[Frontend Lead]
    Main --> Review[Independent Code Reviewer]
```

The parent is the only execution orchestrator; the marketing manager provides functional direction, not recursive agent spawning. Roles are invoked only when needed. The frontend implements approved design, copy and behavior; it never invents or changes them independently. A design change is routed through the Design Lead, with additional product, content, business or technical approval as applicable. Independent review and exact-candidate verification are required before landing.

| Capability | Owner |
| --- | --- |
| Product discovery, PRD, roadmap, product decisions | Product Manager |
| Competitors, providers, unit economics and commercial analysis | Business Development Lead |
| UI/UX research, design system, Figma and design conformance | Design Lead |
| Growth strategy, positioning, acquisition and retention | Marketing Manager |
| Approved Persian copy, brand voice and claims | Content Lead |
| Search intent, technical SEO and organic growth | SEO Lead |
| Social strategy, editorial calendars and draft content | Social Media Lead |
| Laravel architecture and financial correctness | Backend Lead |
| Next.js implementation, performance and approved UI | Frontend Lead |
| Evidence-based independent review and gate findings | Code Reviewer |

The blueprint specifies **15 skill capabilities**, with existing equivalent skills reused instead of duplicated. See section 4 of the [master prompt](prompts/CardWing-Claude-Code-Agent-Team-v3.md).

## Repository layout

```text
README.md
README.fa.md
prompts/
  CardWing-Claude-Code-Agent-Team-v3.md
docs/
  INSTALL.md
  USAGE.md
scripts/
  bootstrap.sh
  test-bootstrap.sh
```

## Verification status

- The launcher has offline smoke tests with a mocked Claude CLI and temporary Git repositories. Run `bash scripts/test-bootstrap.sh` to repeat them.
- Full Claude Code runtime compatibility, model access, MCP, role/skill behavior, permission enforcement, project CI and cost measurements must be verified by the bootstrap in the target repository. No production-readiness or cost-saving result is claimed here.
- This is a CardWing-specific blueprint. For another project, adapt and review the product rules, stack, authority matrix, policies and repository paths before running it.

## Security and cost

Do not use permission bypass, broad MCP credentials, production data, or unattended live actions. Keep project definitions versioned, but never commit credentials, private transcripts or local settings. Sonnet is the initial default for the specialists; stronger models are reserved for risk and complexity, subject to availability and measured results. Full usage, including retries, tools, review and parent orchestration, matters more than a single agent's token count.

Official documentation: [Claude Code](https://code.claude.com/docs/en/overview), [subagents](https://code.claude.com/docs/en/sub-agents), [skills](https://code.claude.com/docs/en/skills), [permissions](https://code.claude.com/docs/en/permissions), [CLI reference](https://code.claude.com/docs/en/cli-reference).
