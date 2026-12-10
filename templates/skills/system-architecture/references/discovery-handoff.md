# Discovery, System Design and ADR handoff

Use this checklist selectively; a one-paragraph fit assessment is sufficient for a small feature with no architectural delta. Do not request private data or invent answers. Ask through the parent in a single concise batch when necessary; reuse approved project context. If missing answers affect an irreversible or high-risk choice, block that choice, not unrelated discovery.

## Questions that change design

- Product/business: intended customer, job and critical flows, scope/non-goals, roadmap, monetization, partner/provider constraints, compliance and regions. Which decisions are delegated? What is the minimum launch outcome?
- Workload: current and forecast active users, request and event rates (peak vs typical), burst/seasonality, read/write ratio, data growth, payload and query patterns. What measurements support these? Use explicit scenario ranges if unknown, never fake capacity.
- Quality attributes: latency percentiles and workload, availability and degraded behavior, correctness/consistency, security/privacy/tenancy, retention, recovery point/time objectives, accessibility and offline needs. Distinguish approved targets from hypotheses; no arbitrary SLA.
- Delivery/operations: supported languages/runtimes and team skill, budget, infrastructure/hosting, deployment/incident ownership, vendor exit, existing integrations/contracts, launch timeline and migration constraints.

## Decision package (adapt existing canonical docs)

- Title/ID, date, scope, owner, project revision, PRD/requirement IDs, current ADRs, sources with versions/dates; evidence vs assumptions, open questions and material approval owners.
- Current vs target architecture: context (users and external systems), containers/runtime units and stores, critical sequence/data flows, service/module/data ownership, public interfaces/events and versions, auth/trust boundaries, idempotency/timeout/retry/unknown-outcome behavior, operational/deployment topology. Show arrows and direction; avoid diagram/code divergence. C4 is a useful notation, not a compulsory four-diagram process.
- Alternatives: baseline/no change, smallest viable option and other credible designs. Compare constraints, costs/resources, latency/scale, integrity, maintenance, complexity, compatibility, security, availability, failure/recovery, operational burden and reversibility. Explicitly document why rejected options are not needed now and what evidence would justify revisiting.
- Capacity: units and input ranges; for example concurrent work approximately arrival rate times residence time under steady-state assumptions. Validate with representative load/measurements; include headroom, burst, queue backpressure, connection and memory budgets. Do not derive guaranteed p99 latency or availability from simplistic arithmetic. Mark hypotheses.
- ADR: status proposed/accepted/superseded, context, options, chosen decision, consequences, tradeoffs, owner/approval, related versions, acceptance tests and revisit triggers. Keep accepted history; supersede rather than edit silently.
- Delivery: staged work slices, dependencies, owner, compatibility/rollout, feature flags if relevant, data migration and backup/recovery coordinated with DBA, monitoring and rollback/stop criteria. Define architecture fitness checks (e.g. dependency boundaries, contracts, performance/reliability/security tests) only where meaningful.

## Runtime handoff

Parent creates the implementation task with exact base, relevant scopes and sources. Declare `architecture` effect for material architecture decisions or registered architecture paths; declare `database` too if affected. Reserve each required decision ID in `technical_decision_refs` on the task before registration. Use a task-specific signed approved `decision` in each applicable domain, fresh artifact evidence bound to versioned task sources and exact-task approval. Link to the actual ADR/design and prior discovery task via handoff/dependency. A signed task approval is not a blank permission for another feature; on material change create a reviewed replacement task/decision or revoke superseded evidence. Independent result approval checks the exact candidate and conformance. For unchanged architectural fit, cite the existing current approved design in the task and omit the architectural effect unless the scope touches a registered root. Technical path/effect gates do not infer semantic architecture from arbitrary code: use real review and sandbox.

## Authoritative starting points (verify current applicability at execution)

- C4 model: https://c4model.com/introduction and https://c4model.com/ (context, container, dynamic and deployment representations).
- ADR process and ownership: https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html (method is portable; no AWS stack requirement).
- Official platform/language/database/framework docs, release notes, standards and advisories for the actual installed versions; include real dated evidence, not a generic citation list. The latest released version is not automatically best for the project.

Delivery mode: preserve actual domain authority, approved scope, source evidence, conformance and independent review in every mode. Signed task/decision/receipt and strict controller instructions apply where governed; lightweight ordinary local work uses actual reviewed contracts without fabricating signed records. See the installed delivery reference. No downgrade from mandatory controls or release/qualification gates.
