# Adaptive team profiles

Use with [master specification](AI-Agent-Team-Framework-v4.md). Profiles describe capability overlays, not predetermined folders, technology choices or permission grants. Discover first; combine only relevant overlays and explain additions/omissions. Assign every necessary capability an accountable role and separate independent review from implementation. A profile hint never overrides actual policy. A headless repository need not have a designer, but no user-facing UI may be modified without a design authority.

| Profile | Intended scope and minimum capability coverage |
| --- | --- |
| auto | Default: infer from verified project, user goals, lifecycle, surfaces and risk. Propose a minimal complete composition. |
| core | Product/requirements owner, relevant engineering lead(s), independent reviewer; shared discovery, knowledge freshness, QA/security/release. Design + UI implementer for user-facing UI. |
| full | Core + Business Development, Design/UI where applicable, Marketing Manager and Content/SEO/Social specialists when actual product/channels warrant. QA, security and platform specialists only if justified. |
| fintech | Core + Business Development and verified financial correctness, money/ledger/accounting where applicable, compliance and security/reliability. Dedicated security/QA specialist when risk or independent assurance warrants. Design + content authority for financial UX. |
| growth | Marketing Manager + relevant Content, SEO and Social specialists; PM, Business and Design/Engineering for impacted product/commercial/UX decisions. |
| enterprise | Core + appropriate Platform/DevOps, QA, Security/Reliability, architecture and data governance ownership where warranted. Respect managed permissions, audit and operational requirements. |
| ecommerce | Core + commercial/pricing/catalog/order/checkout/inventory/fulfillment expertise as applicable; design, marketing, conversion, SEO and payments safety. |
| saas | Core + business/packaging, billing when present, activation/retention, multi-tenant access/data safety, onboarding, lifecycle and growth. |
| mobile | Core + mobile lead, design authority, platform/device lifecycle, accessibility, permissions/offline/security, app-store release rules; backend where relevant. |
| library | Requirements/maintainer + relevant engineering lead + independent reviewer, API compatibility, packaging, versioning, documentation, examples, license, supply chain and developer experience. No mandatory growth or UI team if irrelevant. |

Combine as needed (e.g. SaaS + Growth + FinTech). Core capabilities remain covered; "full" does not impose irrelevant public channels or duplicate roles. Product Manager may be requirements/maintainer lead for library/internal tools. Use one full-stack implementation role for a small project only if actual skill coverage and path authority suffice; it has no independent design or review authority. Split frontend/backend/mobile by real ownership, not language labels. Add specialized data/AI, platform, QA/security or developer-experience roles if measured scope/assurance warrants; no role inflation. Prefer reusable on-demand skills for occasional expertise.

## Profile discovery checklist

- Product/workload: public/internal, app/library/service, user groups, lifecycle, monetization, data sensitivity, real UI and distribution channels.
- Current stack and versions: manifests, lockfiles, runtime/compiler/framework and infrastructure, build/test/release actual tools.
- Sources/decision rights: policies, ADR, requirements, brand/design baseline, approved claims, owner/maintainer and existing review practices.
- Operational requirements: scale, security/privacy, reliability, accessibility, language/localization, compliance obligations and approval boundaries.
- Capability gaps: available tools, authorized web/MCP and real test environments, actual model/risk budget, independent assurance.
- Output: verified project profile, selected and omitted roles, each capability and accountable owner, source revisions, missing evidence and blocked work. In greenfield mark proposals until approved. Revalidate profile after material product/stack change.

## Conditional domain rules (verify and specialize)

FinTech: discover currency/precision, rounding, accounting model, balance invariants, settlement/provider contracts, pricing/fees, identity/eligibility and compliance, retry/reconciliation and data-handling rules. Represent money with verified fixed precision or integer minor units as required; never use unsafe binary floating point for exact monetary arithmetic. If a ledger exists, enforce its double-entry/immutability and atomicity rules; do not add one gratuitously. Financial mutations need idempotency/replay protection appropriate to the approved contract; uncertain provider outcomes remain distinct and reconciled, never blindly retried or misrepresented. Validate simultaneous consumption, duplicate callbacks, timeouts after dispatch, outbox/reconciliation, authorization, refunds/reversals and rounding. Never store/log sensitive card/security data or provider keys contrary to applicable requirements; use approved secret references, synthetic fixtures and safe services. No invented exchange rate, currency, fee, KYC/compliance promise or production action. Business model needs auditable economics, downside, risk and approval; legal/compliance questions go to actual qualified authority, not a model pretending to be one.

E-commerce: verify catalog/pricing/promotion, inventory reservation, cart/checkout, order lifecycle, payment/refund, shipping/returns and tax behavior. Test double redemption, overselling, stale quotes, interrupted checkout and privacy. Growth changes must preserve honest pricing, stock and refund claims; no dark patterns.

SaaS/Enterprise: verify tenant isolation, RBAC/ABAC, SSO/session lifecycle, secrets, subscription/billing if present, backward-compatible migrations, operational observability and SLOs if approved; validate failure, scale, noisy neighbor and rollback risks. Never invent contractual SLAs.

Mobile: discover target OS versions, frameworks, accessibility, permission policies, deep links, offline/foreground/background behavior, push, safe storage and store requirements. Test representative real devices/simulators as available. Native UI design is still controlled. Publication requires independent authorization.

Library: verify public API, semver/compatibility policy, language/compiler versions, packaging, reproducibility, examples and licenses. Test consumers and install/upgrade paths. Avoid breaking changes or publishing packages without approval.

Data/AI: verify dataset provenance, privacy and allowed use, schema/lineage, evaluation/quality metrics, drift, model/version/cost, prompt injection, training/retrieval boundaries, hallucination and safe fallbacks. Avoid leaking sensitive inputs to external providers; verify actual metrics and model support.

Growth across all profiles: research legitimate sources, identify measurement gaps, do not fabricate rankings, trend data, conversion or market size. All external publishing, ad spend, contact or public changes require actual authorization. No unapproved visual/copy/product behavior change.
