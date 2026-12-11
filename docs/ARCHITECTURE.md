# System Design and database engineering (V5.1)

[Home](../README.md) · [Runtime](RUNTIME.md) · [Install](INSTALL.md) · [Templates](../templates/README.md)

## Ownership and routing

Use [daily delivery](DELIVERY.md) size/impact routing. L1 with verified existing architecture needs only a short parent fit note, not a separate Architect call or ADR rewrite. A real L2+ feature or uncertain/material fit routes Architect. The task-bound signed protocol below is mandatory for governed effects. Owner-approved lightweight work still requires actual approved domain contracts and independent candidate conformance; it does not fabricate signed decisions.

The Senior Software Architect owns business-driven System Design; the DBA Lead owns data design; Software Engineer Lead owns code-level design, engineering quality and implementation. They collaborate through the parent, not recursive workers. Product owns requirements and approved outcomes; Design owns visual/UX; Business/Security/Platform and actual owner control their own material decisions. Architecture isn't permission to alter those domains.

| Work | Required routing |
| --- | --- |
| New project | Product and owner discovery -> Architect (System Design, ADRs) -> DBA if persistent data -> Engineering feasibility and approved slices -> independent review |
| New feature or redesign | Architect performs fit/impact assessment; reuse current architecture if it covers the feature, or prepare scoped ADR. DBA only for data impact. Engineering implements approved contracts. |
| New table/index, schema/critical query/transaction change | DBA designs, verifies engine version, query/load evidence and migration/recovery; Architect if system topology/ownership/consistency changes; Engineering implements/integrates. |
| Routine bug inside existing approved boundaries | Engineering and review; no automatic Architect/DBA invocation absent architectural/data impact. |
| Performance | Engineering profiles application; Architect assesses system bottlenecks or topology changes; DBA diagnoses data/query/locking/resource issues when relevant. |

Use the most capable appropriate approved model and rich authorized tools. Restrict side effects, not technical investigation or reasoning. Do not make a new service, cache, database, index or abstraction merely to make the architecture look sophisticated. Compare simple baseline against credible alternatives and justify performance and costs with data.

## Discovery and deliverables

Architect reads actual PRD, existing ADRs, stack/versions and system/workload. Ask the owner only consequential unanswered questions (business and roadmap, load/traffic range, latency/availability/consistency, data/security, team/budget and deployment constraints). Record facts vs hypotheses and unresolved decisions. For existing fit use concise evidence-linked note; for substantive work hand over current/target context/container diagrams, critical sequence/data flows, selected options and ADRs, interfaces/state ownership, NFR/capacity/failure/security/operations, test and staged rollout/rollback criteria. See [System Design reference](../templates/skills/system-architecture/references/discovery-handoff.md).

DBA uses actual engine/version, approved requirements/architecture and data access patterns. Provide ERD/logical and physical model, constraints/index/query/transaction contracts, migration compatibility, resource/locking impact, bounded backfill/recovery and actual plan/load/test evidence. Do not run EXPLAIN ANALYZE against unapproved live data; it may execute statements. Rehearse on isolated engine and representative fixtures. An author may be DBA or Engineering, but exact-candidate domain review must be independent of that author. See [DBA reference](../templates/skills/database-engineering/references/data-design-migration.md).

## Executable technical gates

Update the reviewed policy with `technical_roots` (optional only to read existing legacy policies). Register actual narrow authoritative project-relative roots, for example:

```json
{
  "architecture": ["docs/architecture", "docs/adr"],
  "database": ["database/migrations", "database/schema.sql"]
}
```

This is the value of the `technical_roots` field, not a full policy. Adapt to actual project paths; do not register the entire source tree just to enforce architecture. Empty domain roots mean no automatic path inference for that domain. Register actual owner/signing grants `decision:architecture`, `approval:architecture`, `decision:database`, `approval:database` and independent verifier(s); never hand private keys to workers. The example policy has deliberately invalid public-key placeholders. Root-level `.` is prohibited for technical roots. The same task may need multiple domains, including the separate UI/financial/security/product checks.

1. Parent prepares implementation task with narrow `write_roots`, current `base`, sources (each ID and applicable version), and material `effects` such as `architecture` and/or `database`. The controller also infers domains from overlap with registered paths, including a broad parent scope covering one. Reserve one decision ID per affected domain in `technical_decision_refs`, e.g. `{"architecture":"adr-feature-42-decision","database":"schema-feature-42-decision"}`. This map is part of the immutable task. No decision refs for unaffected domains. Put task first, then its decisions (each must reference the actual task ID).
2. Domain owner produces reviewed ADR/data design as artifact evidence. Register trusted signed evidence; its ID and applicable version must be in task sources. Put a signed `decision` with exact reserved ID, task ID, domain, `status=APPROVED`, choices and rationale, evidence IDs, and any resolved conflicts. Require one current approved decision per affected domain; multiple contradictory approvals, unbound/missing IDs, stale/revoked evidence or wrong version block the gate. Supersede via reviewed revocation/replacement task when the material decision changes. Obtain signed `approval` on the exact task digest for `task` and each applicable technical domain. Routine delegation cannot bypass technical gates.
3. The trusted controller checks these before approval/execution and governed mutations. Engineering uses current approved contract only. Bind actual worker per runtime guide. Read/research remains available in discovery; no approvals needed merely to inspect permitted files or sources. A fit note without domain effect or path overlap can remain normal evidence for a routine scoped task. Use a separate planning task or proposal outside controlled roots before approval; don't bypass registered-path checks to edit a canonical ADR or schema.
4. On completion submit exact candidate result with real checks and independent `approval:review` plus `approval:architecture` and/or `approval:database` on the result, as applicable. Domain conformance verifier cannot have the same registered role as the task author. For a DBA-written migration use a second qualified verifier/authorized operator, not the author. Changing candidate or bound decision invalidates old evidence; refresh approval and tests through reviewed replacement. Existing UI conformance and all other approvals still apply.
5. Agent-team release also needs signed actual `system_check` category `architecture` when the standard architect role or architecture roots are present, and `database` when DBA or database roots are present. For custom equivalent roles register applicable roots and include corresponding checks in the project policy/CI. Every installed role and skill needs actual Senior/Principal cases, and skills need matched ablation. A signed receipt verifies provenance/integrity against trusted keys, not domain truth.

The controller gates declared effects and registered file scope. It cannot infer all architectural/SQL semantics, detect an unregistered schema path by itself, or mediate all indirect shell/MCP/DB effects. Use actual negative probes, protected controller/keys, native permissions and independent isolation for hostile workloads. Explicitly classify changes and use independent reviewer and actual DB/design verification. No live database proxy or automatic DBA access is installed. Observe mode records, not enforces. No production query, migration, spend or publication authorized by this workflow.

## Upgrade from V5.0.1

Review/pin new source; reinstall the matching runtime (`install.sh` prepares it), run source checks and bootstrap a controlled migration. Existing project definitions, canonical ADRs and data contracts stay intact. Old policies and unaffected task shapes remain readable, but new technical effects require exact decision refs. New policies must register real roots and grants; policy digest/version changes require trusted state migration (backup, new reviewed state/reissued verified evidence as applicable), new manifest and relevant qualification. Do not edit SQLite, loosen controls or silently reuse old qualification. No new profile argument is required; auto/core/full/fintech/enterprise/mobile and others choose relevant capabilities from actual discovery. New agents are templates until real tests pass in target.

For V5.1.1, completed prerequisites and blocking handoffs must still have valid review, source and technical authority when consumed. Revoking a DBA or Architect decision blocks dependent mutation even if the historical task was completed. A stopped task with unresolved effects keeps conflicting resource/write scopes reserved. See the [regression review](REVIEW-5.1.1.md).
