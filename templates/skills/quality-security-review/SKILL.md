---
name: quality-security-review
description: Use for independent review, risk-based testing, threat/failure analysis, performance regression and security/reliability verification. Not for weakening tests, live exploitation or self-approval.
---

# Independent quality and security review

Identify exact candidate, scope, requirements, design/authority and actual risk. Independently derive invariants and expected outcomes; read relevant diff/code/contract, not just author summary. Trace auth/tenant/data boundaries, input/secret handling, dependency/advisories, compatibility/migrations, concurrency/replay/partial failure, resource/CPU/RAM/I/O/latency and rollback. Use safe representative positive/negative/boundary/property/contract/integration tests where justified. Check existing tests actually fail on defect and preserve coverage; no automatic snapshot update or weaker assertions. Inspect code readability, needless abstraction/duplicate code and testability; fewer LOC alone is not quality. For UI require approved source/foundation/actual conformance and asset evidence.

Keep reviewer read-only, route requested tests through parent when needed. Distinguish actual material finding from preference; give location, reproduction/evidence, impact, severity and acceptance to correct. Check exact candidate and actual gate evidence, not fabricated PASS or stale approvals. New candidate needs affected review. Return findings, observed commands/artifacts, limits and verdict. No waiver of critical security/financial/authority failure, no live unauthorized probe.
