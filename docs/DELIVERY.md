# Practical daily delivery — V5.2

The 5.1.3 field feedback showed that useful role definitions and routing worked, while manual `agentctl` task/handoff/blackboard bookkeeping and all-team qualification were bypassed. V5.2 keeps the strict controller and adds an explicitly selected lighter daily path. Do not conflate ordinary local candidate checks, actual runtime governance and specialist qualification.

## Choose the actual mode once during installation

- **Lightweight**: owner-approved local work, actual scope/authority/native permissions, current domain contracts and independent review. `agent-delivery` records sparse Claude activity automatically, and plans roles/stages. No manual signed task/blackboard/handoff record per ordinary call. This is observation, NOT enforcement or a qualified release. Do not claim a strict gate passed from these records.
- **Governed**: mandatory where existing managed/project policy requires it, including per-impact requirements. Keep `agentctl`, trusted external state, actual session/task bindings, signed approvals, evidence and independent exact-candidate gates. Configure and verify native permissions/isolation. Observation can coexist but never replaces signed evidence. Missing required controls block the affected mutation, not safe read-only discovery. Do not downgrade an existing policy to make an install or task succeed. Detecting generated local governed hooks is a migration safeguard, not complete discovery of all policy/permission sources.
- **Qualification**: a separate explicit workflow and approved live model budget. Use existing `qualify`/`gate` requirements and independent evidence. NOT_READY qualification is not a blanket ban on explicitly approved lightweight local development; it also never waives a mandatory project/release/qualification gate. Report the two statuses separately.

## Automatic setup (part of reviewed installation, not an extra routine step)

`install.sh` prepares the versioned runtime with `agent-delivery` and `agentctl`. After actual local plan approval, the installer orchestrator runs the matching absolute executable. For example (adjust actual paths and chosen policy):

```bash
DELIVERY="$HOME/.venvs/agent-team-v5-5.2.1/bin/agent-delivery"
"$DELIVERY" setup --project "$PWD" --mode lightweight \
  --workflow-source "$HOME/agent-framework/templates/workflows/team-delivery.js"
"$DELIVERY" status --project "$PWD"
```

The setup command writes `.claude/agent-team-delivery.json`, installs the reviewed `.claude/workflows/team-delivery.js`, and merges only its observational hooks into `.claude/settings.local.json`. Preserve all existing native permissions, settings and controller hooks. A different existing policy requires reviewed migration, not overwrite. After a framework update, `status` reports `UPGRADE_REQUIRED` while hook entries of an earlier runtime remain; review the change and rerun the same `setup` command from the new runtime with `--upgrade`. That flag replaces exactly this checkout's own generated observer entries and the installed stage workflow and reports what it replaced; it never changes the policy, permissions, controller hooks, entries of another checkout or a hand-edited entry. See [upgrade](INSTALL.md#7-upgrade-and-rollback) and the [command reference](CLI.md). Review the existing local settings first, include `.claude/settings.local.json` in local Git exclusion (never commit absolute personal paths or secrets), and check exact project/branch before changes. Reopen/reload Claude when needed. If policy requires governed mode or impact-specific gates, select `--mode governed` or `--governed-impact security` (repeat per required impact) explicitly with the authorized owner; this does not configure the strict controller by itself. Use `--native-local-build` only with owner-approved low-risk replay-safe local writes, verified isolation and actual engine compatibility. It is OFF by default. Never use a setup flag to change approval requirements. `CONFIGURED_NOT_VERIFIED` is not proof of actual hooks running.

Install/adapt [compact routing](../templates/routing.md) in the existing project route and reference this document, the selected workflows and actual absolute CLI paths. Preserve project policy and scope map. Include shared policy/workflow/routing and reference files in the manifest supporting inventory. Local hook paths and observation database are not portable manifest authority. Existing installation upgrade needs reviewed mode selection, preservation of prior decisions/settings, new manifest and affected requalification if required. No branch switch/commit/push under installation approval.

Verify the actual local Terminal/Desktop/official IDE extension and Claude Code version. Use supported `/workflow-authoring` and `/reload-skills` to check the native API and name resolution (authoring reference available at 2.1.248+); check actual `args`, named `agentType`, `parallel`, `phase`, structured output and tool/role permission behavior in a synthetic read-only run. If unavailable, use named Agent calls with exactly the same planner output. No automatic workflow opt-in on unsupported interfaces. Consult [native Workflow](https://code.claude.com/docs/en/workflows) and [hooks](https://code.claude.com/docs/en/hooks). The source tests use an offline JavaScript mock, not real Claude. Do not change model/effort to save tokens; native agents must use the intended real model and role definition.

## Size and risk are separate

| Level | Trigger | Default work |
| --- | --- | --- |
| L0 `trivial` | No behavioral/domain impact; typo or mechanical fix | Parent edit + focused check; required project gates still apply |
| L1 `local` | Known existing module/contract, local behavior or policy | Fit note, one writer or two genuinely independent slices, risk specialists and reviewer |
| L2 `feature` | Real new capability/cross-module contract | Product decisions as needed, Architect fit, Engineering Lead and affected owners |
| L3 `architecture` | Material architecture/boundary/stack/data redesign | Specific changed ADRs/contracts, impacted owners, test/migration/rollback, independent review |
| L4 `greenfield` | New product | Product discovery, architecture, applicable data/design and incremental approved milestones |

Independently mark security, finance, privacy, availability, database, external/integration risks. A two-line payment policy change is not low risk because of line count. Sensitive requirements, provider/regulatory constraints, data invariants and fail-closed paths must be resolved. If actual discovery expands a local change into a new cross-module contract, reclassify and replan affected stages, not the entire project. Architect is not called for a proven L1 fit; the parent cites existing contract. Architect edits only affected decisions; no blanket ADR rewrite. The PM and Engineering Lead can be reused as active peer sessions where available, or invoked as installed named subagents when there is no peer. Never invent a session or stall waiting for one. If a necessary role is missing, block that dependent step. A parent can handle settled local requirements and code coordination without additional meeting agents.

## Planner input and output

From the installed project, use the actual absolute executable. Example: the local step-up policy has known architecture, actual security and finance impacts, and the backend writer. Mark `product_questions`, `database`, `ui`, `copy`, etc. when genuinely applicable. These are illustrative paths; discover actual paths and shared resources. `available_roles` must be the actual installed registry (only relevant built-in roles are needed in the example). `brief_ref` identifies the task and base revision; a plan ID binds declared inputs, not authority.

```bash
"$DELIVERY" plan --project "$PWD" <<'JSON'
{
  "level": "local",
  "impacts": ["backend", "security", "finance"],
  "available_roles": ["software-engineer-lead", "backend-lead", "security-reliability-lead", "code-reviewer"],
  "architecture_fit": "existing",
  "brief_ref": "step-up-policy@reviewed-base",
  "writers": [{"role": "backend-lead", "paths": ["app/Auth", "tests/Feature/Auth"], "resources": ["test-db:auth"]}]
}
JSON
```

Inputs: required `level`, `impacts`, `available_roles`, `architecture_fit` (`existing`, `changed`, `unknown`), `brief_ref`, `writers`. Optional strict booleans `product_questions`, `layout_brief` (requires UI), `unknown_impact`, `separate_qa`, `replay_safe`, and `intent` (`change`, `review`, `evaluate`). Review/evaluate have no writer slices; evaluation is separately approved. Supported impacts: `product`, `architecture`, `database`, `ui`, `copy`, `backend`, `frontend`, `mobile`, `business`, `platform`, `security`, `finance`, `privacy`, `availability`, `external`, `integration`. External/integration changes require separate authorization and local scope; the planner does not authorize them. Paths must be normalized narrow relative paths, no traversal/globs/sensitive paths/symlink ancestry. Control and secret names are refused in any letter case (`.CLAUDE/…`, `.ENV`), and two writer scopes that differ only by case overlap. Distinct writers cannot overlap paths or shared resource IDs. Same-role work can be done by one writer or serialized; don't split for its own sake. The actual owner registry and managed permissions remain authoritative. The planner is advisory, not semantic effect discovery, a filesystem sandbox or a signature.

Expected L1 security flow: Security decision -> authorized scoped writer -> parent validation -> independent Code Reviewer + Security review. Add PM only for unresolved product questions; add Design/Content only for changed user states/text; add DBA for affected persistent data contracts/critical transactions; add Architect if fit is uncertain or changed. If onboarding, OAuth reauthentication or step-up factors change significantly, reconsider the L1 classification. No promised fixed agent count.

Output `stages` has IDs, actual `depends_on`, executor, named tasks and scopes. `blocked`, `missing_roles` and `required_mode` must be checked before mutations. `direct_parent_build` marks an L0 direct correction. Follow `validation` and `scheduling`; no extra agent solely to execute deterministic checks. `authorization: NONE` and `qualification: NOT_ESTABLISHED` are intentional. Never treat a completed advisory stage or a hash as approval. Use the actual authorized domain decisions and scope; for governed work use strict signed gates.

## Use the prepared native Workflow

The parent handles approval boundaries and real permissions. Load only one relevant entry workflow. For an independent multi-role phase, pass the actual JSON plan, selected stage, reviewed compact context, completed predecessor results and actual permission verification to the saved `team-delivery` Workflow. Use normal Agent dispatch for an active peer, one simple worker, unavailable Workflow, or guarded build. Example argument shape (illustrative, not a fabricated approval):

```json
{
  "plan": "replace with the actual parsed planner object",
  "stage": "decision",
  "context": "brief, existing contract reference, and unresolved questions",
  "completed": [],
  "native_permissions_verified": true
}
```

`plan` is an object, not a JSON-encoded string; `completed` entries contain the real `plan_id`, `stage`, `status: COMPLETE` after the parent verifies the actual result. A parent-run stage (e.g. integrated checks) is recorded complete in working context only after real execution. The script validates prerequisites, named roles, scoped writes, explicit permissions/reconciliation and structured results; it runs at most two workers at once per stage. Parent also limits *total* concurrent workers across stages to two; the script is not a cross-run semaphore. `review` additionally needs `candidate` (actual exact diff/commit fingerprint). `build` only supports `native-local` on low-risk opt-in plans; it requires `approved_scope`, `reconciled`, `native_permissions_verified`, and for two writers `disjoint_resources_verified`. Do not assert booleans without actual owner permission/isolation checks. No native build of high-risk/governed effects. For normal parent build, the parent enforces actual write paths, resources, approvals and isolation; parallel only if independent. Use normal approved Agent calls for required domain edits (e.g. a content reference document), not a read-only proposal stage. A read-only native phase cannot write to Figma or create design authority; approved actual edits and conformance happen separately before consumer implementation. A missing result, question, finding or error returns `NEEDS_PARENT`; reconcile before any retry. Native runtimes may replay agent calls and retry structured output; do not use them for uncertain or external effects. Native Workflow approval is not financial, domain or release authorization.

## Remove needless waiting and repeated checks

Use the dependency graph, not a global barrier between every task. Data-contract review and copy/design work can proceed independently after relevant product/security/architecture decisions; content waits for slot/locale/state constraints, final design waits for actual approved strings. Do not force DB review to finish just to start copy. A design-brief call is needed only if slots/states are genuinely unclear. Back-end and front-end may build in parallel only after shared API/behavior contracts and their own prerequisites are settled; avoid overlapping checkout writes, shared generators, migration locks, test DBs, ports or fixture state. If native isolation is required, ask before creating worktrees and integrate deliberately. A completed slice runs its own focused tests immediately; other workers need not wait for it unless sharing mutable resources. Join for integrated tests and exact-candidate review. Use bounded background dispatch where supported; no busy polling or speculative splitting.

- During the build, run targeted regressions/negative tests for changed behavior. Avoid repeating full Pint/PHPStan/Deptrac/Rector/lint/typecheck/build/e2e suites after every tiny edit. Run the actual required full checks on the integrated candidate once, and rerun invalidated checks after fixes. Reuse prior evidence only if candidate/relevant inputs, commands, dependencies, configuration and environment still match. If project requires full suite on every candidate, obey it. Serialize checks sharing DB or test fixtures; independent read-only checks can run concurrently if resource capacity permits. Use a real isolated test PostgreSQL where applicable, not a weaker substitute to save time.
- Do not skip required auth/payment negative cases, e2e, security checks or project gates. An unaffected site suite may be omitted only if project policy permits and evidence supports that scope; record why. Splitting commits must not conceal affected behavior or bypass integration gates.
- For a minor finding within the existing approved scope, parent can fix it directly and rerun affected tests plus independent exact-candidate review. For a substantive finding, resume the responsible worker with focused evidence, not a fresh full workflow. A new domain/risk/scope requires owner reapproval. No blind retries of uncertain effects. Escalate persistent test failures instead of endless attempts.

## Observe real activity without a manual ledger

`agent-delivery setup` adds metadata-only hooks for `SessionStart`, `SessionEnd`, `SubagentStart`, `SubagentStop`, `TaskCreated`, `TaskCompleted`, dispatch `PreToolUse`, selected `PostToolUse` (Agent/Workflow/handback, writes, shell, Skill/task actions), `PostToolUseFailure` and `PermissionDenied`. Successful file reads/searches are not logged to reduce overhead. Actual event availability depends on the engine, task tools and settings. Post/failure events are async best-effort; shutdown can lose observations. Task hook events are observations of the lifecycle action, not a trusted approval or proof of task correctness. `SubagentStop` without a verified result is not success. Do not use these hooks to generate signatures, budget/qualification credit or pass strict gates. Observe mode records, not enforces. No prompt, transcript, file content, shell command, tool output, error string, task text or raw provider key is persisted. Identifiers are project-scoped hashes; role/tool names are allow-listed. External private SQLite state is under `$HOME/.local/state/agent-team/activity/<checkout-hash>/`; not a cross-user security boundary. Protect/retain/delete via operator policy after sessions stop. The observer never uploads telemetry. A failure is non-blocking, and setup/observations must be verified; missing observations are UNKNOWN, not success.

```bash
"$DELIVERY" summary --project "$PWD"
# Optional: select the real Claude session ID, not a guessed ID.
"$DELIVERY" summary --project "$PWD" --session "$SESSION_ID"
```

The summary reports actual observed starts/stops, task/handback events, tool returns/failures/denials, last observation and observed worker span (when both endpoints exist). Counts are sparse, not total tool calls; timing spans are observation time, not CPU/model time. Concurrent durations overlap; never add them as elapsed wall time. Missing stop does not prove a worker is still running; check the real engine progress view. Tokens/cost are `null` unless separately measured from actual authorized provider/session accounting; do not infer them from tool calls. For comparable before/after trials record same task/base, model/effort, environment, approval policy, roles used, wall time, actual provider usage, regressions and quality. Do not claim improvement before measurement. No live model call is made by the planner, setup or summary. For serious releases use independent strict qualification and release gates required by actual policy.
