# Daily use, qualification, operation and maintenance

Use this after actual project-specific generation. For installation/upgrade use `install.sh` from the target on the reviewed default branch; daily workflows follow the project’s own Git branch policy. [Install](INSTALL.md) · [Runtime](RUNTIME.md) · [Design](DESIGN.md) · [V5 prompt](../prompts/AI-Agent-Team-Framework-v5.md) · [Workflow catalog](../prompts/workflows/README.md) · [Interfaces](INTERFACES.md).

The main Claude Code session orchestrates. Use the [delivery planner and staged Workflow](DELIVERY.md) and compact project route. Classify work size and risk independently; use the actual installed roles, narrow scopes, real dependency edges and prepared script (or named Agent fallback). Do not rewrite the orchestration script per request. In approved lightweight mode ordinary calls need no manual signed ledger; the hooks record sparse observations. For governed work keep actual `agentctl` signed gates and protected authority; qualification is separately authorized. No mode is a security sandbox. Use strong appropriate reasoning, focused real tests and independent review. Do not forward whole histories or weaken required checks for speed.

## Workflow entrypoints

Once the local team is installed, use `bash scripts/bootstrap.sh --workflow feature "$PROJECT"` (or `redesign`, `bugfix`, `review`, `evaluate`). The selected prompt is loaded on demand, not the one-time bootstrap or every specialist. In an existing local Claude Code GUI/CLI session use natural language to select the project-local workflow, which the short `CLAUDE.md` route identifies. For new products use the [greenfield workflow](../prompts/workflows/greenfield.md); for installation or upgrade use the [existing project workflow](../prompts/workflows/existing.md). Start with reviewed planning, and keep actual task scope, permissions, independent review and external authorization. The scripts do not install or run tasks automatically just because a workflow was selected.

## Example tasks

**Architecture and database:**

```text
For L2+ or material/uncertain architecture changes, invoke senior-software-architect. For verified L1 fit, cite the existing contract without calling Architect.
Read the actual PRD, existing ADRs and business/workload constraints; ask me
only consequential unresolved questions. Produce a concise fit note if the
existing design is sufficient, otherwise System Design/ADRs with alternatives,
capacity, failure modes, acceptance and rollout. Invoke dba-lead if persistence,
schema, indexes, transaction or query performance are affected. Require a
reviewed data design, real version-specific evidence and safe migration plan.
Hand affected approved decisions to software-engineer-lead via parent. Use actual technical_decision_refs and signed domain approvals where governed; no autonomous architectural/data
redesign, unapproved live SQL, or needless complexity.
```

See [architecture and database workflow](ARCHITECTURE.md). Routine fixes within existing contracts do not invoke both roles automatically.

**Engineering:**

```text
Use the software-engineer-lead and relevant implementation specialists.
Verify actual pinned versions and current applicable official practices.
Find root cause and compare realistic options. Implement the smallest clear,
maintainable, testable solution; SOLID where applicable. Profile material CPU,
RAM, I/O and latency changes with a matched workload. Preserve security,
behavior, tests, compatibility and design approvals. Independent reviewer checks
actual candidate and unnecessary code/complexity. Record evidence and blockers.
```

**Design system and illustration:**

```text
Use design-lead, design-system-figma and brand-illustration. Discover user
needs and approved brand direction. Audit Brand Book, tokens, shared asset
library, components and executable Storybook first. Propose original suitable
art and UX with actual source revisions, rights and acceptance. Use authorized
Figma MCP or Figwright to create native editable design, produce actual assets,
read back and render. Approve shared changes at the earliest foundation,
verify stories and then pages. Frontend only implements the approved contract.
No external publication or autonomous redesign.
```

**Product and business:**

```text
Use the product-manager and business-development-lead if selected. Discover
user problem, alternatives, dated competitor/provider evidence, and auditable
unit economics with downside sensitivity. Update the canonical PRD with
traceable requirements, edge cases, acceptance, metrics and impact. Resolve
cross-domain conflict using actual authority and signed decisions. No invented
facts, external contacts, unapproved price or policy changes.
```

**Growth:**

```text
Use marketing-manager to research audience, funnel and positioning; involve
content, SEO and social roles only where needed. Produce claim-checked draft
assets and measurable experiments. Route product/design/commercial changes
through owners. No autonomous publication or ad spend.
```

## Quality, cost and incident feedback

Use [expertise](../prompts/expertise.md), [baseline domain cases](../prompts/evaluations.md), and V5 numeric qualification (V5 takes precedence). Each role/skill has independent actual case evidence; no mocked runs can establish live qualification. Source freshness is checked by TTL, signature, digest and applicable version, not an imaginary model cutoff. Offline packs retain original validity. No claim of semantic correctness from a signature alone.

Measure real total useful work, parent/worker/reviewer/test/retry cost and latency, quality and regression rate. Use explicit supported provider spend controls for live evals, and controller accounting for recorded usage. Unknown charges require actual reconciliation; no automatic retry of uncertain external effects. For a failed task record exact state, evidence, candidate and pending effects. An unresolved operation keeps overlapping scope reserved; unrelated work remains available. Recheck prerequisite authority and review before using its output. Reconcile before resuming; bounded attempts and dependency/cycle checks protect shared work. Trace export excludes raw prompts/tool content; store private metadata with limited access. Capture actual incidents as feedback and add relevant regression cases. Compare quality and cost before controlled upgrades.

Use `agentctl fleet-audit` with reviewed manifest entries to check drift across multiple local projects. A changed framework/policy/role/skill/source/model/runtime requires scoped review and requalification as relevant; never automatically upgrade model, relax permissions or copy one project's assumptions into another. Local-only or non-Git work still requires actual evidence and approved scope. No automatic remote synchronization; integration is the parent's authorized responsibility.
