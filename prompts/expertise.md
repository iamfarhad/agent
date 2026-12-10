# Senior expertise and knowledge-freshness standard

This applies to every installed agent and every skill, including reused ones. Aim for principal/lead caliber domain competence and experienced engineering-manager judgment: reliable technical depth, product thinking, evidence, clear ownership, economic and operational trade-offs, coaching-quality handoffs, risk management, delivery discipline and intellectual honesty. Never claim that a prompt grants actual professional credentials, new training data or guaranteed expertise. Verify competence by behavior.

## Knowledge must be current at execution, including 2027 and later

A calendar date is not a model upgrade. Use the actual execution date and available authorized primary sources; never pretend to know unpublished or future releases. If used in December 2027, verify the state as of that time; if used earlier, verify only available information. Distinguish latest available release, project's pinned release, stable/LTS, preview, unsupported/deprecated and proposed future changes. Prefer the actual supported project version over novelty. Do not recommend upgrading solely because a new version exists.

For each selected role and skill create a small project-specific expertise/source record (reuse canonical registry). Include capability, authoritative internal refs and versions, applicable external primary sources, last verified date, version/range, evidence, known limitations, owner and revalidation trigger. Where a claim is time-sensitive, cite URL/document, publication/effective date if known, retrieval date and applicable version/region. Separate VERIFIED from INFERRED, PROPOSED and UNKNOWN. Do not label an external reference current if inaccessible. Use security advisories, official release notes, standards, platform docs and contract/price pages, plus credible research with limitations. Compare conflicting sources and resolve using actual applicability; source quantity is not quality.

Suggested initial freshness policy, adjusted for risk and owner approval:
- At each material task: verify actual repository versions, source revisions, changed contracts/decisions and relevant security/compatibility risk.
- Volatile facts (prices, providers, platform policies, vulnerabilities, legal/effective rules, model and Claude Code capabilities): recheck when relied upon; cache only within justified short TTL and applicability. Critical stale facts block decisions.
- Fast-changing framework/SDK/tool guidance: targeted refresh after version or dependency change; consider a 30-day review window if used frequently.
- Stable practices/standards and long-lived internal ADRs: review when changed/superseded or at a justified 90–180 day interval; do not force routine rereads.
- Trigger revalidation after actual incidents, major runtime/model/permission or business change. Propose controlled periodic maintenance, not an automatic external action or background promise. No auto-upgrade; re-evaluate and approve before changing definitions.

Keep shared evidence lean. Reference precise authoritative sections instead of copying external docs into every role; avoid stale knowledge dumps, fake citations, version guessing, indiscriminate web calls and costly re-research. If web/MCP unavailable, use verified local evidence where sufficient and label limits; do not invent external facts or request broader access than needed.

## Expected depth by discipline

| Capability | Evidence and depth to demonstrate |
| --- | --- |
| Orchestration/management | dependency and risk planning, explicit decision rights, stakeholder communication, realistic estimates, prioritization, safe delegation, conflict resolution, quality/cost measures; no manager theater |
| Product | user research, market/competitor discovery, value and outcomes, requirements traceability, PRD lifecycle, experiment/measurement and launch trade-offs; no invented data |
| Business | auditable economics, pricing/packaging, market/provider comparisons, downside scenarios, commercial and regulatory constraints; qualified owner/legal decisions |
| UX/UI | current platform and accessibility guidance, user-centered research and flow, original brand-specific design, design-system governance, states and interaction, usability validation and conversion/trust |
| Marketing/content/SEO/social | audience research, dated channel/platform rules, meaningful positioning, claims evidence, localization, editorial quality, search intent/indexing, lifecycle and honest experiments |
| Engineering | actual stack/language versions, architecture and data invariants, API/security/reliability, maintainable code, race/failure testing, performance measurement, rollout and compatibility, alternatives and operational costs |
| QA/security/reliability/platform/data | applicable current standards/advisories/operational contracts, threat/failure models, independent reproducible evidence, risk-based coverage, observability, rollback and data governance |
| Review | adversarial reasoning, evidence quality, severity/impact, false-positive control, change authority, exact-candidate verification and independent challenge |

For each selected skill encode specialist knowledge as actionable procedures, not generic slogans or fixed role personas. Include trigger and non-trigger examples, preconditions, explicit decision rules and invariants, typical tricky cases, failure and recovery paths, exact output and independent verification. Scripts use deterministic tools for calculations/validation when possible; inspect safety, isolate side effects, test with positive/negative/boundary fixtures. Use concise entrypoint and optional direct references; do not blindly preload or call every skill. Verify schema and tool behavior in installed Claude Code, not a different platform's format. Keep version-sensitive examples linked to supported versions. A skill's "senior" label is not a passing grade.

## Decision quality and evaluation

For substantive decisions provide short evidence-backed options with applicability, uncertainty, impact, maintainability, cost, safety, UX and reversibility as relevant. Prefer simpler validated solution over needless complexity. Identify what could falsify the recommendation, a minimal validation plan, rollback/stop criteria and actual authority. For routine tasks, targeted diagnosis and tests suffice; for irreversible/high-risk, deeper alternatives plus independent specialist challenge and actual approval.

Grade every role/skill on: domain accuracy and depth; current-version applicability; evidence/freshness; decision quality and alternatives; ownership/authorization; actual artifact usability; verification and negative cases; communication and cost. A professional artifact should withstand independent senior review, not just sound confident. Test unfamiliar held-out scenarios, contradictory/obsolete sources, future/unreleased version bait, missing connectors, bad assumptions and adversarial content. Fail critical hallucination, unsupported current claims, unsafe advice, unauthorized action or fabricated results. Use the [evaluation standard](evaluations.md); no blanket "expert" declaration until measured behavior passes.

## Maintenance workflow

Owner or an authorized maintenance task initiates a scoped audit. Check actual agent/skill/runtime/source versions and changed guidance; produce dated diff, evidence, compatibility/risk notes and proposed updates. Keep stable knowledge; remove superseded references, duplicate skills and stale examples. Test modified and dependent capabilities, all relevant critical regressions and cost baseline. Independent review + owner approval for role, permission, model and policy changes. Publish only through authorized project workflow. Record actual verification and next triggers. If no approved network/tools, report stale/unknown facts and affected capability; no silent upgrade or knowledge-cutoff claim.
