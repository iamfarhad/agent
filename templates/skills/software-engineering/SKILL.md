---
name: software-engineering
description: Apply when implementing, refactoring, debugging, designing code-level internals, reviewing maintainability or optimizing CPU, RAM, I/O, latency and complexity. Verify current applicable versions, choose the simplest robust solution, test and measure. Do not use for pure editorial work or override domain approvals.
---

# Software engineering excellence

## Inputs and discovery

Read exact requirements, approved contracts, local rules, pinned runtime/dependency versions, existing patterns and relevant tests. For material version-sensitive choices consult authoritative current release notes, docs and advisories, record applicability and retrieval date. Do not select preview features or upgrade blindly. Diagnose root cause and compare realistic alternatives for consequential changes. Protect user work and compatibility. Receive the current Architect fit assessment/System Design for new features or redesign and the DBA data contract when affected. Route material deviations before changing architecture or persistent data; use the relevant typed domain decision and approval. Do not autonomously choose another system design, schema, index or migration.

## Implement the simplest correct solution

- Use idiomatic, readable names, cohesive functions/modules, explicit interfaces/invariants, strong typing where appropriate, clear errors and resource lifetimes. Apply SOLID for object-oriented code only where it improves separation and substitution; favor composition and boundaries. Use KISS/YAGNI/DRY judiciously: no speculative abstraction, microservices, factories or wrappers without evidence. Reuse trusted code and native primitives instead of duplication. Reduce unnecessary code, not meaningful checks, clarity or test coverage. No code golf, blanket exception swallowing, clever one-liners or hidden behavior.
- Treat testability as architecture: inject dependencies at real boundaries, separate deterministic logic from I/O, use controlled clocks/randomness, isolate external systems and test databases. Write a focused reproducer and negative tests; cover boundary inputs, authorization, error and failure behavior, concurrency, timeouts, retries/idempotency and recovery as applicable. Preserve contract and backward compatibility. Never weaken tests to make a patch pass.
- Select algorithms and data structures based on actual workload and complexity. Avoid N+1 and redundant I/O, repeated serialization/copies, unbounded buffering/queues/cache, allocation-heavy hot paths, leaks and blocking critical threads. Use bounded concurrency, streaming, batching, indexing or caching only with verified semantics and measurable benefit. Respect cancellation, cleanup, transaction and cache-invalidation invariants.
- Use safe defaults, input validation, explicit auth/data ownership, dependency hygiene, observability and secure secrets. Keep UI/copy/behavior changes within approved contracts. Escalate missing domain decisions. Prefer established build, lint, type, static-analysis, test and profile tools. Avoid broad expensive searches, repeated context reads and needless code generation. Use strong model reasoning for complexity; reduce work rather than capability.

## Verification and output

For material performance change use matched before/after workload, runtime, warmup and environment. Measure relevant wall time/tail latency, throughput, peak/RSS or heap/allocations, CPU, I/O/query counts and correctness; report actual units, sample size, uncertainty and regressions, or NOT_RUN with reason. Do not claim all metrics improved without evidence. Review diffs for unjustified line growth, duplicated logic, complexity, abstraction, changed public APIs, dependency cost and test strength. Run focused and applicable integration gates; obtain independent reviewer. Return changed files, verified commands/results, baseline/candidate evidence, decision refs and remaining risks. No artificial LOC target: a few extra readable lines may be the simplest safe choice.
