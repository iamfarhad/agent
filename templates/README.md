# Adaptive role and skill starters

These are reviewed starting templates for Claude Code project-scoped definitions, not globally installed agents, hardcoded permissions, or prequalified credentials. Use only relevant roles/skills after discovery, verify current frontmatter/tool/model support, adapt to actual sources and policies, and pass real evaluations. No role owns approval keys. The parent orchestrates; specialists are leaf agents. Use the strongest appropriate approved model and rich authorized tools, not arbitrary capability limits.

| Role | Main on-demand skills |
| --- | --- |
| Product Manager | product-discovery-prd, evidence-discovery |
| Business Development Lead | business-model, evidence-discovery, financial-correctness if applicable |
| Design Lead | design-system-figma, brand-illustration, evidence-discovery |
| Senior Software Architect | system-architecture, evidence-discovery |
| DBA Lead (on demand) | database-engineering, evidence-discovery, financial-correctness where relevant |
| Software Engineer Lead | software-engineering, quality-security-review, relevant domain skills |
| Backend Lead (optional split) | software-engineering, financial-correctness where relevant |
| Frontend/Mobile Lead | frontend-quality, software-engineering |
| Marketing Manager | marketing-growth, evidence-discovery |
| Content Lead | content-localization |
| SEO Lead | technical-seo |
| Social Media Lead | social-strategy |
| Independent Code Reviewer | quality-security-review, relevant domain skills |
| QA/Security/Platform Leads (optional) | quality-security-review, release-readiness, relevant domain skills |
| Parent session | team-delivery, evidence-discovery, release-readiness |

Reuse equivalent existing skills rather than duplicate. Discover actual capability gaps outside the catalog; use `agentctl recommend` and actual owner judgment. Add separate role only when recurring accountable work, distinct authority or independent assurance warrants. All roles/skills meet expertise and evaluation standard; a new template is not proof of actual competence. Install only reviewed project-scoped definitions and references, never import private keys or unrestricted tool permissions. Load skills on demand, use short source refs, and preserve non-negotiable authority in role instructions. Design Lead owns brand and all UI/UX, art direction, native Figma/Figwright workflows, Design System, reusable components, Storybook design and rendered conformance. Engineering never invents or changes visual/copy/behavior outside current approvals. Senior Software Architect owns System Design and ADRs; DBA owns data model/schema/index/migration/query contracts. Engineering owns technical implementation and local code design within approved boundaries. See [architecture and data workflow](../docs/ARCHITECTURE.md).

V5.2: install the reviewed `routing.md` compact route and `workflows/team-delivery.js` native stage runner through [daily delivery](../docs/DELIVERY.md). Use actual role scope and risk; no automatic role duplication or downgrade of required governance.
