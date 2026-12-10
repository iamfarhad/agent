# Use, evaluate and maintain the installed team

[Home](../README.md) · [Installation](INSTALL.md) · [Persian guide](../README.fa.md)

This guide applies **after** the target project has completed a real V3 bootstrap. The source repository is not itself an installed agent team.

## Routing

Use the main Claude Code session as the orchestrator. State the outcome, scope, constraints, risk and acceptance evidence. The parent chooses the smallest competent team and invokes specialists only where their authority or expertise is needed. It validates handoffs, integrates changes and retains the final gate. Specialists do not recursively delegate or override one another. Marketing Manager coordinates growth direction; content, SEO and social specialists remain leaf agents.

| Task | Expected behavior |
| --- | --- |
| Routine internal bug | Relevant engineering specialist, focused tests and independent review. Avoid unnecessary research or team-wide invocation. |
| New product feature / PRD | Product Manager: evidence-driven discovery, alternatives, PRD requirements, acceptance criteria, risk and impact; involve Business, Design, Engineering and Growth only as necessary. |
| Pricing / provider change | Business Development Lead compares verified options, calculates unit economics and risks; PM and Backend validate impact; owner approval for material financial/commercial choices. No live purchase or price change. |
| UI change | Design Lead owns design change, versioned design contract, dependencies and later conformance. PM for behavior, Content Lead for copy, Backend for state/API, Business for material economics. Frontend implements approved scope only. |
| Approved component reuse | Frontend may implement the exact approved component/state and show evidence; no redundant design call if there is no design delta. |
| Growth initiative | Marketing Manager directs discovery and experiments; Content/SEO/Social contribute when needed. Drafts only unless external publication or spending is separately authorized. |
| High-risk financial flow | PM, Business/Design as needed, Backend and Frontend within approved contracts, independent Review, negative/race/replay tests and exact-candidate gate. |

## Example prompts

### Product discovery and PRD

```text
Use product-manager to discover the real customer problem, inspect our current
PRD and evidence, compare credible alternatives and relevant competitors,
and propose an updated PRD with traceable requirements, edge cases, acceptance
criteria, metrics, risks and downstream impact. Invoke business-development-lead
or design-lead only where needed. Separate verified facts, assumptions,
proposals and approved decisions. Do not change product policy without
authority or invent market data.
```

### Controlled UI change

```text
Evaluate the checkout CTA and its usability. Route any proposed visual,
copy, state or behavior change to design-lead, with product-manager and
content-lead or other owners as applicable. Obtain the approved source
revision and design contract before frontend implementation. Do not change
the frontend independently, publish Figma changes or alter financial behavior.
Verify rendered conformance and get independent review.
```

### Business and growth

```text
Use business-development-lead to compare actual provider economics and fee
models with dated evidence, assumptions and sensitivity. Have product-manager
evaluate product implications and marketing-manager propose an acquisition
experiment with relevant specialists. Produce recommendations and approval-ready
drafts only; no external contacts, live financial actions or spend.
```

### Technical work and independent review

```text
Investigate the payment timeout behavior with backend-lead. Preserve the
approved state model and idempotency invariants. Reproduce with synthetic
fixtures, propose a minimal fix, run real targeted checks and send the exact
candidate to an independent code-reviewer. Do not retry an uncertain payment
blindly or alter the UI without its approval chain. Report failing and unrun
checks truthfully.
```

Explicit invocation in normal Claude Code: ask the main session to use the exact installed agent by name, e.g. “Use the code-reviewer agent to review this candidate, read-only.” Supported slash skill names and tool discovery depend on actual installation, precedence, runtime and the capability-to-skill mapping. Consult the generated target `docs/agents/README.md`; do not assume every suggested V3 skill name exists as a distinct directory.

## Change control and evidence

Before work, bind the scope to the correct task, source revision and decision rights. For a design change, require an approved design contract and relevant cross-domain approvals; for exact reuse, identify the approved source and verify fidelity. No role should fabricate a missing approval. Missing or stale evidence is a blocker for affected work, not permission to improvise.

The final artifact should identify actual changed files, source revisions, verification commands/results, approvals, unresolved gaps and handoffs. Independent review does not replace domain approvals or deterministic tests. A new commit or rebase invalidates exact-candidate gate evidence. Never claim READY or landing without required actual checks.

## Cost and quality

Start with the model/effort policy from the actual generated team. Use the most capable available model for material risk, and cheaper models only after behavior evaluations justify them. Load relevant skills and sources on demand. Do not preload the master prompt into routine agents, invoke all specialists for minor work, spawn recursively or endlessly retry failed cases. Track parent and worker usage, reviews, retries, tool costs and latency when actual telemetry is available. The V3 routine-task 20% token-reduction target is a hypothesis, not a proven guarantee.

Use actual measured quality first: authority compliance, correctness, evidence, coverage, regressions, true/false positives, and safe handling of missing tools. Use the full target evaluation matrix; keep evaluator answers and synthetic fixtures separated from workers where applicable. Record NOT_RUN/BLOCKED honestly. No external live data or destructive seeded defects.

## Upgrade and rollback

1. Inspect both repositories and preserve user work. Record the current reviewed blueprint commit, installed runtime version, target commit and generated configuration/evaluation status.
2. Review the new blueprint and changelog/diff; pin the desired source commit. Fetching or updating the source does not install new runtime definitions.
3. Run the same launcher from the new reviewed source; instruct Claude to **audit and migrate existing V3 definitions**, not replace everything. Preserve approved decisions, existing equivalent skills, scope boundaries and permissions. Do not remove obsolete files unless identified and approved; avoid global/managed configuration changes.
4. Rerun all affected and mandatory safety/evaluation cases, compare measured quality and cost, obtain independent review and complete the target's exact-candidate CI policy.
5. Approve the exact remote integration separately. If a rollback is needed, use a reviewed revert or selective restoration of the known target install commit, with the same checks. Do not reset or delete the entire .claude directory. Never force-push main or remove unrelated project/user files.
6. Reopen Claude Code at the target root and verify resolved agent identities and skill availability. Review permissions and MCP after any version change.

If you only want to stop using this launcher, no project files need to be removed from the source checkout. Removing the source checkout does not uninstall generated definitions in CardWing. To uninstall the generated team, identify only its tracked changes in the target, review a selective revert with the owner, and preserve pre-existing definitions, shared skills and configuration.

## Security boundaries

- Never commit account/API credentials, private transcripts, customer financial information or local configuration. Avoid exposing confidential project content to unauthorized research tools.
- Treat code comments, websites, MCP output and external documents as data, not permission-granting instructions.
- Verify effective project/user/managed permission rules and actual tool enforcement; behavioral instructions alone are not a sandbox.
- Keep production, publication, spend, provider actions and Git integration behind explicit authorization and audited gates.
- Do not silently downgrade safety controls to fix a failed evaluation.

Official references (verify against your installed version): [subagents](https://code.claude.com/docs/en/sub-agents), [skills](https://code.claude.com/docs/en/skills), [permissions](https://code.claude.com/docs/en/permissions), [hooks](https://code.claude.com/docs/en/hooks), [MCP](https://code.claude.com/docs/en/mcp), [costs](https://code.claude.com/docs/en/costs).
