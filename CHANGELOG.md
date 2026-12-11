# Changelog

## V5.2.1 — Full repository review: alias-safe path rules, strict timestamps, faster hooks, simple update

Security and correctness

- Close a scope bypass on case-insensitive and normalizing filesystems (default macOS and Windows): `.ENV`, `.GIT/config`, `.CLAUDE/…`, `claude.md` and `UI/…` opened the protected file while every rule compared the other spelling. An existing path is now accepted only under the name its directory lists, for tool calls, task and delegation scopes, design roots, manifests and result artifacts. Deny rules (secret patterns, control paths, protected, UI and foundation roots) compare case- and normalization-insensitively, including for files that do not exist yet. The delivery planner and the native stage workflow apply the same rule to writer scopes and overlap checks.
- Enforce `date-time` in every contract. The check was silently skipped unless an optional package happened to be installed, so `"verified_at": "not a time"` validated. Timestamps are RFC 3339 with an offset and parse identically on Python 3.10 to 3.14 (short fractions, `Z`, no hour 24).
- Enforce globally unique record IDs in the store of a new state, not only in the controller. Export trace times as exact integer nanoseconds.
- The delivery observer hook can no longer surface a traceback or a failing status for any payload.

Speed and dependencies

- Controller hooks start about 60% faster (measured medians 208 → 82 ms observe, 252 → 102 ms governed read; see [runtime](docs/RUNTIME.md#hook-cost)). Contracts are checked by a small standard-library validator that refuses, at import, any schema rule it does not implement; a differential test proves it agrees with `jsonschema` on more than 5,000 generated records. The signature library, Git support and operator-only modules load only where used.
- `jsonschema` and its four transitive packages are no longer installed with the runtime (test extra only). The runtime depends on `cryptography` alone. Contracts remain standard JSON Schema; `agentctl schema` is unchanged.

Install and update

- `install.sh --update` fast-forwards a clean framework checkout, lists the incoming commits and continues with the new installer. `install.sh --repair` moves an incomplete runtime aside and reinstalls. `install.sh --version` prints the release.
- A failed or interrupted runtime setup no longer blocks the next run: the incomplete environment is moved to `<runtime>.failed-…` (never deleted) and the same command works again.
- Find a Python 3.10+ interpreter automatically (`python3`, then `python3.14` … `python3.10`); stock macOS `python3` is 3.9 and previously stopped the installer. `AGENT_TEAM_PYTHON` selects one explicitly. A missing `venv` module gets a direct instruction.
- Build the package from a private copy, so the reviewed checkout is never modified and stale build output cannot enter a new runtime. One version source (`runtime/pyproject.toml`) for the installer, launcher and tests.
- `agent-delivery setup --upgrade` replaces exactly this checkout's own generated observer entries and stage workflow from an earlier runtime; `agent-delivery status` reports `UPGRADE_REQUIRED`, `stale_hook_entries` and the next step. Policy, permissions, controller hooks and hand-edited entries are never replaced.

Templates, documents and checks

- Independent reviewers (`code-reviewer`, `security-reliability-lead`) ship with a read-only tool list instead of an instruction alone. A size budget test keeps the always-loaded route, roles, skills and workflow prompts compact.
- Add a [command reference](docs/CLI.md), [troubleshooting](docs/TROUBLESHOOTING.md) and the [5.2.1 review](docs/REVIEW-5.2.1.md); restructure install and upgrade into steps. CI adds ShellCheck, Python 3.11, 3.12 and 3.14, and an installed-package smoke test.

Upgrade notes: a record signed with a non-RFC 3339 timestamp must be reissued; scopes and inventories must use listed file-name spelling; register a new manifest for 5.2.1. Existing state stays readable.

## V5.2.0 — Practical daily delivery, automatic activity and risk-based orchestration

- Add installable `agent-delivery` CLI with deterministic L0–L4/independent-risk routing, actual dependencies, disjoint writer/resource validation and explicit lightweight/governed policy. No signed per-call ledger for approved ordinary lightweight tasks; keep mandatory signed `agentctl` gates, independent review and separate real qualification. Strict controller schema/behavior unchanged.
- Install a reusable native Claude Code stage Workflow, compact routing and metadata-only activity hooks in approved project setup. No ad hoc orchestration script per request. Read-only phases return to parent for decisions, high-risk/governed builds use parent dispatch, opt-in low-risk native builds need actual replay safety and isolation. Named-Agent fallback when native Workflow is unavailable.
- Add PM/Engineering session fallback, local fit notes rather than blanket ADR rewrites, scoped domain reference ownership, slot/state constraints and exact copy before final design.
- Run focused per-slice tests promptly, join only on actual dependencies, coordinate required integrated suites, resume the responsible worker or fix minor in-scope review findings with affected revalidation. No required auth/payment/security/e2e gate removal or speculative runtime speed claim.
- Record sparse real lifecycle/dispatch/handback/write/shell/failure metadata and observed per-worker progress without prompt/file/secret contents. Missing observations, live usage and readiness remain unknown until verified. Update installation, migration, templates and offline tests. See [daily delivery](docs/DELIVERY.md).

## V5.1.3 — Easy installation and explicit branch selection

- Add a root `install.sh` for first setup and upgrades: defaults to the target working directory, prepares/reuses a version-specific Python environment, needs no activation, and starts a reviewed Claude Code Plan Mode session. `--gui` copies/prints a complete instruction with absolute runtime path; if CLI is absent use GUI instead. `--check` is read-only and does not invoke Claude. Older environments and project data are not overwritten by runtime setup.
- Detect the local repository's default installation branch (cached origin HEAD, unambiguous conventional branch, or sole branch for local-only repositories). Reject stale/ambiguous metadata, detached HEAD, wrong branches and ongoing Git operations before installation. Explicit alternate-branch override respects project policy. Never switch, create, commit, push or move earlier install work automatically; pin root/branch in the plan and recheck during approved installation. Daily task branch policy is unchanged.
- Simplify bilingual quick start, upgrade, Desktop/Cursor, greenfield and manual setup documentation. Retain protected operator steps, qualification, actual interface verification and separate remote/live approval. Controller logic and contract schema unchanged; runtime version metadata is 5.1.3.
- Add offline installer tests and additional branch preflight/negative regression cases to source validation; fake Python install, Claude and clipboard are not live service tests.

## V5.1.2 — Reusable workflows and local interfaces

- Add reusable greenfield, existing project, installation approval, new feature, redesign, bugfix, review and real qualification entry prompts. Detect truly empty unborn worktrees conservatively and allow explicit workflow selection. Daily modes load only the relevant workflow, not the full bootstrap.
- Add `--prompt-only` for Desktop and official Cursor/VS Code Claude Code panels without requiring the standalone CLI; it emits a scoped launch instruction, not a permission grant or automatic install. Document the actual target, worktree, engine, MCP, operator runtime and independent acceptance checks.
- Install workflow documents and compact routing with the project-specific team during reviewed local setup; include them in the manifest. Runtime logic and contract schema unchanged; package/framework version advanced to keep manifest compatibility explicit.
- Expand launcher regression checks and workflow/document inventory validation. Actual GUI and model integration still need live verification.

## V5.1.1 — Full repository regression review

- Recheck completed prerequisite and blocking handoff attestations, fresh sources, technical decisions, authority and current review before dependent mutation. Keep the final exact-candidate gate; unrelated downstream changes do not by themselves invalidate historical prerequisite attestations.
- Hold conflicting resource/write scopes and worker bindings across uncertain or in-flight effects until independently reconciled; recheck conflicts on mutation, prevent impossible pre-execution recovery, and preserve read-only and disjoint work.
- Separate observe and governed call identities by session, role and worker; observation cannot consume an execution reservation or close a governed call. Prevent nested dispatch under an orchestrator identity and reject recursive search patterns that escape their checked base. Add explicit root/nested native secret denies; actual native search/sandbox behavior still needs verification.
- Require real exact integers, enforce final recorded bounded-budget checks and revalidate reconciliation evidence; allow signed revocation/replacement of erroneous cost receipts. Flag unknown/exceeded recorded CLI cost without discarding evidence. Check synthetic fixture marker before inventory and clean up failed new state initialization.
- Reject undeclared executable definitions disguised as references and repeated evaluation evidence across different components. Keep strong model selection, architecture/DBA ownership and design conformance unchanged.
- Check the complete bootstrap dependency inventory, ignore ambient Git overrides, cover missing files in launcher tests, close fleet-audit database connections and add pinned offline Linux/macOS CI. Update upgrade and operator guidance. See [review report](docs/REVIEW-5.1.1.md).

## V5.1.0 — System Design and DBA specialization

- Add Senior Software Architect and DBA Lead plus system-architecture and database-engineering skills and focused references. Separate System Design and database decisions from code-level engineering; require architecture assessment for new projects/features/redesign and on-demand data ownership.
- Add backward-readable technical root configuration, architecture/database effects, task-bound signed decision references with versioned evidence, independent domain result approvals, and applicable release system checks. Reuse existing contracts instead of a separate orchestration layer.
- Extend role routing, knowledge freshness, evaluations, bilingual installation and migration docs. Existing installed projects need reviewed policy/manifest migration and actual specialist qualification. Source tests are not live Claude or DB verification.

## V5.0.1 — Pre-release review hardening

- Bind candidates to index and working-tree state; reject ambiguous Git flags, invalid paths, symlinks/hardlinks, non-finite JSON, stale base revisions and missing manifest references.
- Verify immutable state and policy, atomic offline imports, scoped independent approvals and one-shot worker bindings. Track in-flight mutations and signed reconciliation; prevent unsafe external retries and overlapping exclusive resources.
- Require real supported governed hook behavior (Claude Code 2.1.332+), mediate injected skill shell commands, add native path denies and require session-bound isolation evidence for broad shell access. Preserve legitimate tools and model strength.
- Permit focused foundation changes with complete independent conformance inventory; strengthen release/qualification evidence and distinguish unattested CLI evidence from actual independent qualification.
- Expand source regression and full release-gate tests; live Claude/Figma and real deployment isolation remain target-specific acceptance checks.

## V5 — Executable control plane and specialist foundations

- Add installable Python controller, strict JSON Schema, SQLite blackboard and state transitions, dependency/cycle/resource checks, scoped delegation and Ed25519 signed immutable receipts, evidence TTL/version/integrity, revocation and offline packs.
- Add actual-evidence qualification and skill ablation, versioned manifests, candidate/release gates, provider adapter boundary and restricted real Claude CLI evaluation runner. Add metadata-only tracing/OTLP JSON export, recorded budget accounting/reconciliation, capability recommendation, feedback and fleet drift audit.
- Preserve strong approved reasoning and rich authorized tool access; separate observe from governed hooks, require verified native permissions and independent isolation for hostile workloads. No claim of a universal sandbox or automatic approval.
- Add Software Engineer Lead with current methods, simplicity, readability, SOLID where applicable, testability and measured CPU/RAM/I/O performance. Optimize code/context without compromising quality.
- Add Design Lead Figma and Figwright workflow, Brand Book -> Design System and asset library -> Components -> Storybook -> Pages, mandatory current foundation receipts, shared-change invalidation, and professional brand illustration skill.
- Update active domain, discovery, profile, expertise and evaluation references; preserve valid target decisions during migration. Add bilingual installation, runtime and design guides and offline local tests. Real target evaluations and actual tool integration remain required.

## V4 — Project-agnostic blueprint

Adaptive project discovery, composable profiles, current-source expertise, controlled design and independent acceptance, project-scoped agent/skill generation, safe interactive launcher and bilingual documentation.
