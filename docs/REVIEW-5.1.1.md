# V5.1.1 regression review

Baseline: V5.1.0, Git commit `797047c510fab809b3d9492d6d41495c9b8e0490`. All 61 tracked source file hashes were matched to the reviewed checkout. The baseline's 53 offline tests passed. The review covered the controller, contracts, CLI and provider adapter, bootstrap and source checks, policy examples, role/skill catalog, architecture/data/design governance, evaluation rules and documentation.

## Findings and fixes

| Area | Failure/edge case and correction |
| --- | --- |
| Coordination | A completed predecessor's state alone did not establish current authorization. Revalidate direct and transitive dependency/handoff source evidence, decisions, approval and independent review before dependent mutation. Preserve unrelated downstream changes; the full final candidate still requires review. |
| Recovery | Failed/blocked tasks could free conflicting resources while an effect was uncertain or a tool still running. Hold the scope and binding until signed, current reconciliation; check again before mutations. Permit unrelated work and a retry from a pre-execution block without a fictitious recovery receipt. |
| Hooks | Observe callbacks could interfere with real bindings/call accounting. Separate correlation by mode, session, role and agent; only governed start claims a reservation. The wrong worker cannot close the call. A subagent claiming the orchestrator type cannot dispatch another worker. |
| File searches | A checked base path did not validate the path-bearing Glob/Grep filter. Reject escaping absolute, parent and alternative patterns, retain ordinary searches, and emit root and nested native secret denies. Native search behavior and full isolation remain deployment checks. |
| Qualification | Extra executable definitions could be declared as another component's supporting paths. Match actual entrypoints one-to-one. Require distinct case evidence across the manifest, not just within one component. |
| Budget and records | Decimal numeric values could satisfy JSON Schema integer checks after floating-point rounding; enforce exact integer values. A capped task could complete with unknown or excessive recorded cost. Require resolved in-cap accounting at completion, revalidate reconciliation evidence, and support signed replacement of an invalid cost receipt. |
| Evaluation adapter | The fixture was inventoried before its synthetic marker was checked. Validate the marker and root first, format budget exactly, and expose recorded cost status. Mock-CLI tests exercise real argument construction, evidence and fixture integrity, not model competence. |
| Installer and operations | The launcher checked only selected files and could honor the wrong ambient Git repository. Validate the complete source dependency inventory and actual target. Clean up failed new-state creation without touching existing state; close fleet-audit connections. |

## Verification

- Baseline offline suite: 53 passed.
- Initial regression comparison: 26 new parameterized cases, 24 failed on the baseline and all 26 passed on the first corrected build. The two positive controls also passed on the baseline. Further regression checks cover revoked reconciliation evidence, failed initialization and inventory completeness.
- Final local suite: 82 tests, plus separate bootstrap smoke tests, generated schema comparison and installed CLI checks. See `scripts/check.sh` to reproduce. No live model call, external Figma write, production database or real user data was used.
- Added hosted CI for Python 3.10/3.13 on Linux and 3.12 on macOS, with reviewed commit-pinned official checkout and setup-python actions, read-only repository permissions and no model credentials. Hosted results are separate from local verification; inspect the actual run.

## Boundaries and migration

These changes retain the 17 role and 17 skill templates and 10 composable profiles. No model downgrade or blanket restriction on research is introduced. Actual runtime qualification, semantic architecture/database/design conformance, Figma and Figwright, real tool permission precedence, recursive search behavior, protected state/keys, OS sandbox/VM isolation, model spend and measured application performance remain target-specific tests. Hashes/signatures cannot establish semantic truth, aesthetic quality or the absence of all vulnerabilities. The local Git snapshot binds the reviewed candidate under the repository's actual Git semantics; separately inventory ignored/external inputs and build environment where they affect verification. The controller does not automatically mediate arbitrary shell, MCP or external services. Use a dedicated approved security scanner for independent assessment where available.

Stop old workers, resolve pending effects/calls, back up trusted state and review the new runtime/policy/manifest before upgrading. New hook correlation does not automatically consume old pending call hashes; resolve them using the previous version or trusted recovery workflow. Existing role/skill customizations and approved domain decisions must not be overwritten. Requalify the new manifest and rerun affected and critical live tests. See [installation and migration](INSTALL.md) and [runtime](RUNTIME.md).
