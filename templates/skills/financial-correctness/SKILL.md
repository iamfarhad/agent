---
name: financial-correctness
description: Use for monetary, billing, ledger, settlement, payment/provider, refund and financial-risk implementation/review where applicable. Not for inventing money rules, live financial actions or blind retry.
---

# Financial and provider correctness

Discover approved currency, precision, rounding, accounting, balance, fee and provider contracts; verify current policy, regional terms, identity/eligibility and data rules with actual authority. Use exact integer minor units or fixed precision as required; never unsafe float for exact money. Preserve transaction/ledger invariants, atomicity, authorization/tenant isolation, immutability and idempotency/replay where applicable. Do not introduce a ledger gratuitously. Distinguish pending/unknown provider result from success/failure; reconcile before retry, no blind duplicate action. Test duplicate callback, races, simultaneous consumption, timeout after dispatch, outbox/reconciliation, rounding, negative authorization, refunds/reversal and failure recovery with synthetic safe fixtures and actual appropriate database semantics. Never log sensitive payment/security data. Compare economic and operational implications with Business/PM; route UX and claims through Design/Content. No live charges, external writes, compliance promise or policy change without qualified approval. Return exact invariants, checks, evidence and unresolved risks.
