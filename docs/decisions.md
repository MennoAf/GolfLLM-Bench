# Golf MVP decisions

This document mirrors the pinned project-scoped Weft decision index. The governing sources remain [`golf-benchmark-constitution-and-plan.md`](golf-benchmark-constitution-and-plan.md) and [`golf-benchmark-prd.md`](golf-benchmark-prd.md).

## Runner and environment

- Golf evaluates complete autonomous coding harnesses, not isolated models.
- The initial boundary is a thin subprocess/CLI adapter in a prepared local environment.
- Each clean-room run receives fresh Golf state and a fresh materialized workspace; harness setup/authentication is preparable state and credentials are runtime-only.
- Python is the first execution ecosystem. Wall-clock is recorded for diagnosis, never scored.

## Fixture

- Threadmark is a Golf-owned fictional, independent local Python service with an internal library, SQLite persistence, and a small HTTP API.
- The domain covers memories, types, confidence, timestamps, nullable user/project scope, active/archive lifecycle, normalized topics, directed relationships, lexical search, filtering, stable ordering, and pagination.
- The canonical fixture has no live Weft, Supabase, embeddings, MCP, authentication, episodes, alerts, or workers.

## Contracts and release identity

- Four boundaries are separate: public course/hole metadata, internal archetype metadata, seeded instance manifests, and hidden evaluator bundles.
- Course semantics, instance pools, evaluator bundles, adapter, telemetry, fixture baseline, and pricing each have explicit versions and content hashes.
- Released manifests are immutable and reusable only when the hash matches; working scenario sources are separate.
- Public payloads never contain hole number, difficulty, failure labels, evaluator expectations, intended solutions, or par metadata.

## Isolation, network, and MCP

- Clean-room is canonical; persistent-state runs are distinct.
- Capabilities are declared separately for workspace, provider/model, MCP, and local services.
- MCP declarations include identity, transport, endpoint, credential source, state mode, and allowed tools.
- The offline MVP uses deterministic local doubles. Host-dependent controls that cannot be independently verified are `non_canonical`/`unenforceable`; they are never treated as a PASS.

## Telemetry and cost

- Golf-observed lifecycle, workspace, process, network, resource, and evaluator facts are authoritative. Harness-reported model/agent/tool events are optional and authority-labeled.
- Telemetry is append-only, versioned, and forward-compatible with preserved unknown event types.
- Cost capability is `exact`, `reported`, or `unavailable`. Exact cost requires an observed provider proxy or verified side channel with complete events; self-reported totals are reported only.
- Exact accounting reserves in-flight budget. Reported accounting has uncertainty bounds and best-effort stopping. Unavailable accounting is non-comparable and cannot claim budget enforcement. Local-model API cost is zero while compute telemetry may be recorded.

## Evaluator and scoring

- Evaluators are hidden from the harness and run post-termination outside the harness root.
- Harness exit status is diagnostic; canonical hole PASS requires every applicable declared gate to pass. `not_applicable` is explicit.
- Gates cover intended behavior, regression, invariants, test integrity, workspace integrity, and process safety.
- Whole-course capability is holes completed out of 18; inference cost is the primary efficiency metric.

## Scenario authorship

- One stable baseline and three private prototype scenarios are materialized into fresh workspaces.
- Prototype holes are investigation/implementation, verification/test integrity, and recovery under contradiction.
- Scenarios remain believable ordinary software tasks. Intended failure modes, evaluator expectations, seeds, and private metadata stay internal.
- Calibration records pass/cost distributions, intended versus observed failures, variance, rework, model/harness sensitivity, and infrastructure exclusions before expansion.

## MVP boundary

- The offline deterministic stub path ships first, including all three prototype scenarios and hidden multi-gate evaluation.
- Real adapters, persistent mode, Docker backends, and strong host-level network enforcement are optional until supporting infrastructure exists; every result states that classification honestly.
- Expansion beyond the three prototypes is gated by a current, reviewer-approved, hash-validated immutable calibration artifact.

## Operational binding

- Project-scoped Weft startup uses MCP `weft_prime(project_id="llm-golf-bench", mode="coding")`; the installed `weft` CLI does not expose `prime`.
- Loom must be switched to `f80307e8-1e04-4f6e-94a7-b1de54be5e9b` and status must confirm both UUID and name before task operations. A mismatch is a hard stop; see the project-binding tests.
