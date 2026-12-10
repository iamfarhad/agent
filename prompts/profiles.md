# Adaptive team profiles — V5

Profiles are composable hints, not fixed teams, tool grants or reasons to duplicate roles. Discover actual product purpose, lifecycle, user surfaces, technical stack and pinned versions, commercial/data/privacy risks, policies/authority, design assets, distribution channels, tests, release and operating environment. Verify facts with canonical sources; label gaps, assumptions and proposed conventions. Use `agentctl recommend` with actual discovered capability facts to classify gaps. The deterministic recommendation is advisory; owner approves selection. No role for organizational aesthetics.

| Profile | Minimum relevant capabilities |
| --- | --- |
| auto | Infer the smallest complete team from verified discovery and real goals. |
| core | Product/requirements ownership, Software Engineer Lead, independent Code Reviewer; discovery, QA, security, release and freshness. Add Design Lead and UI implementation owner for any UI. |
| full | Core + Business Development, Design/UI when applicable, Marketing Manager and Content/SEO/Social specialists when actual product/channels warrant. |
| fintech | Core + commercial analysis, financial/accounting invariants, provider/settlement/reconciliation, identity, security and appropriate independent assurance. |
| growth | Marketing Manager + relevant Content, SEO, Social; PM, Business and Design/Engineering for impacted decisions. |
| enterprise | Core + appropriate Platform/DevOps, QA, Security/Reliability, architecture and data governance ownership where warranted. |
| ecommerce | Core + catalog/pricing/order/checkout/inventory/fulfillment and commercial, conversion and growth expertise as applicable. |
| saas | Core + packaging/billing when present, tenancy, activation/retention, onboarding and lifecycle/growth. |
| mobile | Core + mobile lead, design authority, platform lifecycle, device/accessibility/offline/permission/security and app release. |
| library | Requirements/maintainer + Software Engineer Lead + independent reviewer, API compatibility, packaging, versioning, docs, examples, license, supply chain and developer experience. No mandatory UI/growth roles if irrelevant. |

Combine profiles and deduplicate. A small project may use the engineering lead for full-stack implementation if scope and skills are sufficient; it cannot approve independent UI design or its own review. Split backend, frontend and mobile by real ownership and risk, not merely language. Add QA/security/platform/data/AI/DevEx or another domain specialist only when independent assurance, recurring accountable work or distinct authority is needed. A reusable occasional procedure belongs in a skill, deterministic logic in a tested script, external system access in a tool. For each capability record observed need, frequency/risk, current owner, alternatives, evaluation gap and coordination cost. An unsupported skill/role becomes BLOCKED or needs an owner-approved plan, not an imaginary expert.

## Conditional domain rules

Financial: verify approved currency/precision/rounding, pricing, liabilities, provider/settlement/identity and data rules. Use exact fixed precision or integer minor units as required, never unsafe binary floats for exact monetary arithmetic. If a ledger exists respect double-entry/immutability/atomicity invariants. Require appropriate idempotency/replay, negative authorization, concurrency, callback, refunds/reversal, outbox/reconciliation tests. Unknown provider outcome is neither success nor failure: reconcile, never blindly retry. No fabricated fee/FX/KYC/compliance promise or production action. No card/security secrets in code/logs contrary to applicable rules. Business model needs reproducible economics, downside and actual qualified authority.

Commerce: verify pricing/promotion, stock/reservation, orders, checkout, tax/shipping/returns; test double redemption, overselling, stale quotes, interrupted checkout and privacy. No misleading stock, fees or returns. SaaS/enterprise: verify tenant isolation, RBAC/ABAC/SSO, sessions, data isolation, subscription contracts if applicable, compatible migration, operational reliability and approved SLOs; no invented contractual SLA. Mobile: verify supported OS/device, lifecycle, storage, deep links, permissions, offline, push and store rules; use actual representative tests. Library: verify public API, compatibility/semver, packaging, install, consumer tests and licenses. Data/AI: verify provenance, rights, privacy, schemas/lineage, model/version/cost, leakage, drift, evaluation, injection and safe fallback.

Any user-facing project: mandatory Design Lead, brand/asset/system/component/Storybook foundation order and conformance. All growth/content/SEO/social work respects approved product claims, visual/behavior/copy authority and privacy; no autonomous external publish/spend/contact. Apply additional actual domain requirements discovered from primary sources and approved policies, rather than importing another project's rules.
