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

## Keep the team fast and its context small

Capability comes from the model, the tools a role is authorized to use and current evidence. Cost comes from what every session and every worker must read before doing useful work. Adapt the templates with both in mind; measure before claiming a saving.

- **Tools per role.** A role without a `tools` line inherits every tool of the session. Independent reviewers ship read-only (`Read, Grep, Glob, WebSearch, WebFetch, Skill`): the list makes "never implement" a property of the role and keeps write and shell tools out of its context. Give implementers the write and shell tools their approved scope needs, and a connector only to the role that owns it (for example the design tool to Design Lead). Verify the actual tool names in the installed interface.
- **Descriptions route work.** Every role and skill description is loaded into the parent's context in every session. Keep each to what the role owns, when to use it and when not to; move procedure into the body or a reference.
- **Skills and references load on demand.** Keep a skill's `SKILL.md` to the procedure and put long checklists in `references/`, read only when that step is reached. Do not paste the bootstrap specification, a whole document or a skill body into a role or into the project route.
- **One short route.** `routing.md` is the only team text loaded in every session. Point to workflow documents and the delivery reference by path; do not copy them in.
- **Hand over references, not content.** Give a worker the task, the acceptance criteria and file paths with line ranges. A worker reads what it needs; a pasted file is paid for by every later turn.
- **Size the team to the task.** The planner sends a non-behavioral fix to the parent alone, adds a specialist only for an impact that is present, and runs at most two workers at once. An extra role is a full context and a hand-back to read.
- **Keep model and effort.** Do not lower the model or reasoning effort of a substantive role to save tokens; remove duplicate context and needless calls instead.

`tests/test_runtime.py` holds a size budget for the route, roles, skills and workflow prompts so they stay compact as the catalog grows.

V5.2: install the reviewed `routing.md` compact route and `workflows/team-delivery.js` native stage runner through [daily delivery](../docs/DELIVERY.md). Use actual role scope and risk; no automatic role duplication or downgrade of required governance.
