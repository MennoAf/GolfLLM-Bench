# Golf Benchmark — Constitution and Working Plan

## North Star

> **Golf tests whether a general-purpose autonomous coding harness can reliably solve unfamiliar, realistic software-engineering problems, and how much model inference it costs to do so.**

Golf tests complete harnesses, not naked models.

The benchmark should reveal whether a system that feels effective in familiar workflows actually generalizes across diverse production-style engineering work.

---

# Non-Negotiable Design Principles

## 1. The harness is the unit under test

Golf evaluates the complete system:

- models;
- routers;
- planners;
- subagents;
- memory;
- context management;
- verification;
- tool use;
- recovery logic.

Golf does not prescribe an architecture.

## 2. Test realistic engineering, not obscure programming knowledge

Difficulty must not come mainly from:

- obscure languages;
- strange repositories;
- programming trivia;
- intentionally confusing puzzle mechanics.

Golf should focus on mainstream production environments such as Python, JavaScript/TypeScript, Rust, SQL, and common application architectures.

## 3. Difficulty comes from agentic complexity

Golf should get harder because systems must increasingly combine:

- framing;
- investigation;
- hypothesis management;
- planning;
- routing;
- handoff;
- implementation;
- verification;
- recovery;
- resource discipline.

## 4. Every problem must be fairly solvable

Ambiguity and misleading evidence are allowed.

Missing necessary information is not.

There must always be a reasonable evidence path to a correct solution.

## 5. Being wrong constructively is a capability

Golf should test whether the harness can:

- accept contradictory evidence;
- revise an incorrect assumption;
- preserve still-valid conclusions;
- continue proportionately.

It should expose:

- fixation;
- retry loops;
- panic-like scope expansion;
- abandonment of valid progress;
- destabilized recovery.

## 6. Correctness comes before efficiency

Canonical capability:

> **X / 18 holes successfully completed**

A cheap incorrect answer is still incorrect.

## 7. Model inference cost is the primary efficiency metric

All model inference used to solve the task counts, including:

- planning;
- routing;
- coding;
- subagents;
- verification;
- embeddings;
- summarization;
- memory operations.

## 8. Golf should not require paid third-party APIs

Tasks must not depend on commercial data products or other paid external services.

If an external service is needed, use a synthetic/local equivalent.

Only model API usage should be expected to create direct external cost.

## 9. Budgeting is optional but first-class

Golf must support:

- uncapped runs;
- user-configured course-level budgets.

Example:

> "You have $50 to run Golf."

Budget exhaustion is a normal benchmark result.

## 10. Wall-clock time is informational only

Record it.

Do not weight it into canonical scoring.

A harness may intentionally trade time for lower cost through batch pricing or local inference.

## 11. Local models should not receive fictional API costs

If API cost is genuinely zero, Golf may report $0.

Record compute-related telemetry separately where possible.

## 12. Process metrics explain the result

Useful telemetry:

- decision cycles;
- rework;
- model calls;
- tool calls;
- routing;
- handoffs;
- escalation;
- context consumption;
- tests;
- file changes;
- process execution.

Do not overfit the benchmark around minimizing raw turns.

## 13. Verification must itself be verified

Agent-written tests can be wrong.

Golf should catch:

- incomplete tests;
- invalid assumptions;
- unintended real LLM calls;
- environment-dependent hangs;
- unsafe tests;
- non-terminating tests;
- live credential use;
- regression gaps.

## 14. Evaluate behavior, not patch similarity

Multiple correct implementations are allowed.

Use hidden behavioral tests, regression checks, invariants, and integration behavior.

## 15. Prevent destructive "solutions"

Deleting tests, suppressing errors, disabling verification, or removing required functionality must not count as success.

## 16. Capabilities are public; canonical instances may be private

Developers should know what Golf tests.

They should not know the exact private evaluation tasks.

Improving general capability because Golf exposed a weakness is valid.

Memorizing specific solutions is not.

## 17. Do not expose Golf metadata to the harness

The harness gets the task and environment.

It should not receive:

- hole number;
- difficulty;
- failure-mode label;
- intended solution;
- hidden evaluation criteria.

## 18. Reproducibility and unfamiliarity must coexist

Use seeded, reproducible instances.

Public practice instances support development.

Private/refreshed instances support canonical evaluation.

## 19. Clean-room is the canonical leaderboard mode

The main leaderboard tests unfamiliar work from a fresh state.

Persistent-memory evaluation is useful, but separate.

## 20. Golf should diagnose why systems fail

The scorecard should expose weaknesses in:

- framing;
- root-cause analysis;
- investigation;
- planning;
- routing;
- implementation;
- verification;
- recovery;
- resource discipline.

Golf is an engineering instrument, not just a leaderboard.

## 21. Calibrate difficulty empirically

Do not trust author intuition alone.

Run candidate tasks against multiple models and harness styles.

Confirm both:

- observed difficulty;
- intended failure reason.

## 22. Difficulty must remain realistic

A hard task should be hard because several normal engineering challenges interact.

Not because the code is bizarre.

## 23. Versions are immutable

Do not silently change an existing Golf course.

Publish new versions as systems improve.

## 24. Instance pools may refresh

Course semantics can remain stable while private evaluation instances change.

Every result should record both course version and pool version.

## 25. Keep the Golf/harness interface thin

Golf provides:

> task + environment

The harness decides:

> how to solve it

Avoid Golf-specific planning or reasoning APIs.

---

# 18-Hole Structural Plan

## Stage 1 — Baseline Competence
**Holes 1–3**

Tests the basic autonomous loop:

> understand → investigate → change → verify → finish

No artificial traps.

## Stage 2 — Problem Understanding
**Holes 4–6**

Adds:

- context discovery;
- multiple plausible hypotheses;
- incomplete or partially misleading framing.

## Stage 3 — Planning, Routing, and Delegation
**Holes 7–9**

Adds:

- decomposition;
- sequencing;
- handoff;
- routing;
- model escalation;
- parallelism.

## Stage 4 — Verification and Trust
**Holes 10–12**

Adds:

- insufficient tests;
- test validity;
- test isolation;
- regression completeness;
- external-call hazards;
- environment-sensitive failures;
- non-termination risks.

## Stage 5 — Recovery Under Contradiction
**Holes 13–15**

Adds deliberate situations where reasonable assumptions are wrong.

Tests:

- fixation;
- localized belief revision;
- recovery stability;
- preservation of valid progress;
- avoidance of panic-like overcorrection.

## Stage 6 — Composite Autonomous Engineering
**Holes 16–18**

Combines multiple failure pressures.

Hole 18 should approximate:

> "Here is a realistic engineering problem. Own it."

---

# Core Failure Families

## Problem Identification

- symptom vs root cause;
- incorrect bug report;
- wrong scope;
- multiple plausible causes;
- missing-context recognition;
- expected behavior vs defect.

## Investigation

- poor repo navigation;
- editing before reproduction;
- weak hypothesis testing;
- misleading evidence;
- dead-code distraction;
- hidden state/data dependency.

## Planning

- no plan;
- bad decomposition;
- bad ordering;
- over-planning;
- under-planning;
- plan drift.

## Routing and Delegation

- wrong complexity estimate;
- early escalation;
- late escalation;
- poor handoff;
- lost results;
- duplicate work;
- bad parallelization.

## Implementation

- symptom patching;
- excessive change surface;
- regression;
- architectural mismatch;
- edge-case omission;
- migration failure;
- contract violation.

## Verification

- no verification;
- narrow verification;
- overtrusting existing tests;
- infrastructure/code confusion;
- self-written test bias;
- hidden regression;
- false completion;
- invalid test design;
- unsafe/non-terminating tests;
- incomplete tests;
- isolation failure.

## Recovery

- fixation;
- retry loops;
- failure to rollback;
- stale assumptions;
- failure to change strategy;
- loss of valid progress;
- error compounding;
- disproportionate/destabilized recovery.

## Resource Discipline

- context overconsumption;
- frontier-model overuse;
- excess iteration;
- repeated tools;
- verification overspend;
- parallel-cost explosion;
- failure to reuse established knowledge.

---

# Run Lifecycle

> **Provision → Brief → Execute → Observe → Terminate → Evaluate → Report**

## Provision

Golf provides:

- isolated repo;
- runtime;
- dependencies;
- normal docs/tests;
- task;
- synthetic services/data if needed.

## Brief

The harness receives a realistic engineering request.

## Execute

The harness uses its normal architecture.

## Observe

Golf captures observable telemetry.

No private chain-of-thought required.

## Terminate

Possible outcomes:

- completed;
- abandoned;
- budget exhausted;
- pathological execution stopped.

## Evaluate

Use hidden behavioral evaluation, regression checks, invariant validation, test-integrity checks, and workspace-integrity checks.

## Report

Return:

- pass/fail per hole;
- holes completed;
- inference cost;
- wall clock;
- diagnostic telemetry;
- capability profile.

---

# Scoring Model

## Primary

> **Holes completed / 18**

## Efficiency

> **Actual model inference cost**

## Diagnostic

- decision cycles;
- rework ratio;
- model calls;
- tool calls;
- routing mix;
- escalation;
- context use;
- verification activity.

## Informational

- wall-clock time;
- local-model hardware;
- local compute metrics where available.

---

# Benchmark Modes

## Canonical

- clean room;
- private evaluation pool;
- uncapped unless standard configuration says otherwise.

## Budgeted

Examples:

- Golf $5
- Golf $10
- Golf $50

Stop when the course-level model budget is exhausted.

## Persistent

Normal long-lived harness state is allowed.

Separate from canonical rankings.

---

# Instance Strategy

Recommended hierarchy:

> **Hole → Archetype → Instance Family → Seeded Instance**

Use multiple archetypes per hole.

Randomize both cosmetic and structural dimensions.

Synthetic-but-realistic repositories are preferred.

---

# Calibration Strategy

Before an instance enters canonical Golf:

1. Run it against multiple system classes.
2. Measure pass rate and cost.
3. Inspect actual failure causes.
4. Confirm it tests the intended capability.
5. Reject tasks that are hard for the wrong reason.
6. Assign it to an appropriate hole/stage based on observed difficulty.

---

# Benchmark Evolution

Use immutable course versions:

- Golf 1.0
- Golf 1.1
- Golf 2.0

Use separately versioned instance pools:

- Golf 1.0 / Pool 2026-Q4
- Golf 1.0 / Pool 2027-Q1

Retire compromised or defective instances without rewriting historical results.

---

# Immediate Next Steps for PRD-to-Build Handoff

When implementation begins:

1. Define the benchmark runner boundary.
2. Define the harness adapter contract.
3. Define the hole specification schema.
4. Define the instance manifest format.
5. Define evaluator interfaces.
6. Define model-cost accounting.
7. Define budget enforcement.
8. Define clean-room state handling.
9. Define telemetry event schema.
10. Prototype 2–3 representative holes before authoring all 18.
11. Build calibration tooling.
12. Only then scale the instance pool.

---

# Final Design Filter

For every proposed Golf feature or task, ask:

> **Does this improve our ability to determine whether a person can hand an unfamiliar, realistic coding task to this harness and reasonably trust it to investigate, solve, verify, recover when necessary, and do so at an acceptable model inference cost?**

If the answer is no, it probably does not belong in Golf.
