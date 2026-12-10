---
name: frontend-quality
description: Use for implementation of approved UI, reusable component stories, state, accessibility, browser/device and frontend performance verification. Never use to authorize redesign or local design-system overrides.
---

# Approved UI implementation and conformance

Load current approved design contract, foundation receipts and exact Figma/canonical revisions. Map to real components/tokens, data contracts, approved copy/assets and intended states. Verify shared consumer impact. Missing/changed state, token, motion, copy, illustration, interaction or layout routes to Design Lead and relevant owners before editing. Page-only composition may reuse unchanged approved components. No raw override, detached duplicate or snapshot bypass.

Implement simple typed idiomatic code, resilient runtime input/data validation, loading/error/empty/pending/offline/success as approved, safe auth/data isolation, accessible semantic markup and keyboard/focus. Design Lead specifies and Engineering implements real component Storybook or approved equivalent, not mock copies. Test actual rendered states at representative breakpoints/themes/locales/RTL, text wrapping/zoom, keyboard and screen-reader semantics, interactions, API/contract and failures. Verify current platform docs and real browser/device support. Optimize bundle/network, layout stability, CPU/RAM, responsiveness and loading with measured baseline/candidate when material, no visual quality tradeoff without approval. Use actual current fixtures, evidence and source refs. Request Design Lead rendered conformance and independent review; report exact candidate, checks, measurements, discrepancies and handoffs.
