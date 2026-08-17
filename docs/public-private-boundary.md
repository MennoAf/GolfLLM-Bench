# Public/private benchmark boundary

Golf is intentionally split into a public measurement contract and a private challenge implementation. The public repository should make the measurement understandable and reproducible without making hidden success criteria discoverable to a harness under test.

## Public repository

The public side may contain:

- Course schema, capability declarations, lifecycle/status taxonomy, scoring rules, and report schemas.
- Public hole briefs and stage descriptions.
- Reusable Threadmark fixture source, ordinary visible tests, and deterministic materialization interfaces.
- Evaluator framework interfaces, gate names, safe diagnostic codes, integrity-check logic, and adversarial evaluator tests.
- Adapter, telemetry, cost-channel, budget, and release-validation contracts.
- Synthetic fixtures and tests that demonstrate evaluator behavior without revealing prototype expectations.
- Documentation describing what each capability measures, what evidence is required, and which controls are deferred or non-canonical.

## Private release bundle

The private side must contain:

- Concrete evaluator bundles and private expectations.
- Scenario IDs, seeds, hazard/defect configuration, intended failure labels, and hidden evidence paths.
- Seeded instance manifests when they disclose challenge-specific state.
- Calibration reports, run workspaces, raw diagnostics, and approved calibration artifacts.
- Private pool/evaluator manifests and any provider credentials, tokens, or operational paths.
- Scripts that directly bind private scenario inputs to evaluator execution.

Private files are ignored by `.gitignore` and must not be force-added to the public repository. Hashes and opaque release references may be published when they support auditability without revealing the referenced content.

## What the public user can verify

A public checkout can verify:

1. The fixed 18-hole denominator and active/inactive hole semantics.
2. The lifecycle and terminal-status/verdict matrix.
3. Public payload privacy rules and sanitized adapter behavior.
4. Report schema, redaction, opaque path tokens, and report-hash verification.
5. Cost capability classifications and budget preflight semantics.
6. Evaluator gate schemas and integrity protections using synthetic known-good/known-bad fixtures.
7. That a release claims calibration evidence only through a separately supplied, hash-validated approval artifact.

A public checkout cannot reconstruct hidden expectations or rerun the private calibration suite without the private release bundle. That is intentional: transparency is provided through contracts, schemas, evidence requirements, and safe diagnostics—not by publishing the answer key.

## Publication rule

Before every public push, inspect `git diff --cached --name-status` and scan staged content for private keys, evaluator expectations, scenario seeds, absolute paths, credentials, and raw run artifacts. A public release must fail closed if the private bundle is absent rather than silently substituting visible metadata as an evaluator.
