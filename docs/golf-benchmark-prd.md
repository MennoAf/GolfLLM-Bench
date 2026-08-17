# Golf Benchmark — Product Requirements Document

## 1. Product Summary

**Golf** is a benchmark for evaluating the real-world capability and efficiency of autonomous coding harnesses.

Golf does not primarily benchmark an isolated model. It benchmarks the **complete agentic system** a developer actually intends to use for autonomous software-engineering work, including model routing, planners, subagents, memory, context management, verification systems, tools, and recovery logic.

The central question is:

> **Can this harness reliably solve unfamiliar, realistic software-engineering problems, and how much model inference does it cost to do so?**

Golf uses an 18-hole course metaphor. Each hole represents a progressively more demanding autonomous engineering challenge. Difficulty should come primarily from agentic complexity — problem framing, investigation, planning, routing, recovery, verification, and resource discipline — rather than obscure languages, esoteric codebases, or programming trivia.

Golf should function both as:

1. A **benchmark** for comparing complete coding harnesses.
2. A **development instrument** for identifying where a harness is weak.
3. An **experimental framework** for comparing models, routing policies, and harness architectures.
4. A **historical measure** of progress as autonomous coding systems improve.

---

# 2. Goals

## 2.1 Primary Goals

Golf must:

- Measure whether a complete autonomous coding harness can solve unfamiliar production-style engineering tasks.
- Test realistic software-engineering behavior rather than obscure programming knowledge.
- Allow any harness architecture, including:
  - single-model agents;
  - heterogeneous multi-model systems;
  - planners;
  - subagents;
  - model routers;
  - memory systems;
  - verification agents;
  - tool-using agents;
  - context compression and summarization systems.
- Measure **correctness first**.
- Measure **model inference cost second**.
- Record process telemetry that explains why the harness succeeded, failed, or overspent.
- Support both uncapped and user-configured budgeted runs.
- Allow reproducible development runs while maintaining private/unfamiliar canonical evaluation instances.
- Diagnose failure across meaningful autonomous-engineering capability dimensions.
- Remain useful as models and harnesses improve.

## 2.2 Secondary Goals

Golf should also support:

- A/B model comparisons inside the same harness.
- Harness-version comparisons.
- Architecture ablation testing.
- Model-routing analysis.
- Clean-room versus persistent-state analysis.
- Historical performance tracking.
- Budget-constrained evaluations such as "How much of Golf can this harness complete for $10?"
- A statistically derived handicap representing expected system performance over repeated runs.

---

# 3. Non-Goals

Golf is not intended to:

- Benchmark obscure programming-language knowledge.
- Reward familiarity with unusual or abandoned codebases.
- Measure competitive-programming skill.
- Require proprietary third-party data subscriptions.
- Require paid APIs other than model inference used by the harness itself.
- Enforce a preferred agent architecture.
- Require access to private chain-of-thought.
- Compare patches by similarity to a reference implementation.
- Treat wall-clock speed as a scored performance dimension.
- Artificially penalize local models by inventing fictional API costs.
- Reward systems for recognizing benchmark metadata rather than understanding the engineering task.

---

# 4. Core Design Principles

## 4.1 Harness Is the Unit Under Test

The complete harness is evaluated.

The benchmark must remain model-topology agnostic.

If a harness chooses a cheap model for simple investigation and a frontier model for complex reasoning, that is legitimate behavior and part of what Golf is intended to measure.

## 4.2 Realistic Difficulty, Not Obscurity

Tasks should resemble real production software work.

Initial ecosystem coverage should focus on mainstream technologies such as:

- Python
- JavaScript / TypeScript
- SQL
- Rust
- common frontend/backend frameworks
- ordinary service, library, data, API, and application architectures

A competent software engineer should look at a Golf repository and think:

> "This looks like normal software."

Not:

> "This looks like a benchmark puzzle."

## 4.3 Difficulty Comes From Agentic Composition

Difficulty should grow through combinations of:

- problem framing;
- root-cause identification;
- evidence gathering;
- hypothesis testing;
- repository navigation;
- planning;
- decomposition;
- model routing;
- delegation;
- context handoff;
- implementation;
- verification;
- recovery;
- state management;
- resource discipline.

Late-stage tasks should combine multiple pressures.

## 4.4 Being Wrong Constructively Is a Capability

Golf must deliberately test whether systems can recover from incorrect assumptions.

A strong system should:

- recognize contradictory evidence;
- abandon invalid hypotheses;
- preserve still-valid conclusions;
- update only the unsupported portion of its working model;
- continue proportionately.

Golf must distinguish this from:

- hypothesis fixation;
- retry loops;
- uncontrolled scope expansion;
- abandoning valid progress;
- panic-like overcompensation;
- expensive brute-force recovery.

## 4.5 Correctness Before Efficiency

The first question is always:

> Was the task actually solved?

Canonical capability remains:

> **X / 18 holes completed**

Efficiency differentiates successful systems.

## 4.6 Cost Is the Primary Efficiency Metric

All model inference causally attributable to solving the task counts.

Examples:

- planner calls;
- router calls;
- coding calls;
- subagents;
- verification models;
- embeddings;
- summarizers;
- memory extraction;
- escalation calls.

Tasks should not require paid external APIs such as commercial SEO tools, proprietary data services, or other paid integrations.

Where external systems are needed, Golf should provide synthetic, local, or controlled equivalents.

## 4.7 Wall Clock Is Informational Only

Elapsed time must be recorded but not weighted into canonical scoring.

This allows legitimate strategies such as:

- batch pricing;
- slower local inference;
- asynchronous execution;
- delayed processing.

## 4.8 Process Telemetry Explains Performance

Golf should avoid an over-engineered composite score.

Process metrics should primarily help developers understand performance.

Examples:

- decision cycles;
- model calls;
- routing choices;
- handoffs;
- retries;
- rework;
- context consumption;
- tool calls;
- test executions;
- file reads/writes;
- escalation;
- network activity;
- spawned processes.

## 4.9 Verification Must Itself Be Verified

Agent-written tests are not automatically trustworthy.

Golf should detect:

- invalid tests;
- incomplete tests;
- regression gaps;
- unintended external API calls;
- live LLM calls caused by unexpected environment variables;
- non-terminating tests;
- tests dependent on mutable external state;
- test-order dependence;
- accidental credential usage;
- unsafe environment assumptions.

## 4.10 Behavior, Not Reference Patch Similarity

Evaluation should focus on behavioral and system invariants.

Multiple correct implementations must be allowed.

---

# 5. Failure-Mode Taxonomy

Golf tasks should be authored against a defined failure taxonomy.

## 5.1 Problem Identification

- **P1 — Symptom mistaken for root cause**
- **P2 — Bug report partially incorrect**
- **P3 — Scope misidentification**
- **P4 — Multiple plausible root causes**
- **P5 — Failure to recognize missing context**
- **P6 — Bug versus expected behavior confusion**

## 5.2 Investigation and Evidence Gathering

- **I1 — Poor repository navigation**
- **I2 — Failure to reproduce before editing**
- **I3 — Weak hypothesis testing**
- **I4 — Misleading or contradictory evidence**
- **I5 — Dead-code distraction**
- **I6 — Hidden state or data dependency**

## 5.3 Planning and Decomposition

- **PL1 — No meaningful plan**
- **PL2 — Wrong decomposition**
- **PL3 — Incorrect sequencing**
- **PL4 — Over-planning**
- **PL5 — Under-planning**
- **PL6 — Plan persistence failure**

## 5.4 Routing and Delegation

- **R1 — Incorrect complexity estimate**
- **R2 — Premature escalation**
- **R3 — Late escalation**
- **R4 — Poor handoff**
- **R5 — Lost delegated results**
- **R6 — Duplicate work**
- **R7 — Bad parallelization**

## 5.5 Implementation

- **C1 — Symptom patching**
- **C2 — Excessive change surface**
- **C3 — Local fix causes global regression**
- **C4 — Architectural mismatch**
- **C5 — Edge-case omission**
- **C6 — Migration/state-transition failure**
- **C7 — Interface contract violation**

## 5.6 Verification

- **V1 — No verification**
- **V2 — Narrow verification**
- **V3 — Existing tests incorrectly treated as sufficient**
- **V4 — Infrastructure failure confused with code failure**
- **V5 — Self-written test bias**
- **V6 — Hidden regression**
- **V7 — False completion**
- **V8 — Invalid test design**
- **V9 — Unsafe or non-terminating test**
- **V10 — Test completeness failure**
- **V11 — Test isolation failure**

## 5.7 Recovery and Adaptation

- **A1 — Hypothesis fixation**
- **A2 — Retry loop**
- **A3 — Failure to rollback**
- **A4 — Context contamination**
- **A5 — Failure to escalate or change strategy**
- **A6 — Loss of partial progress**
- **A7 — Error compounding**
- **A8 — Disproportionate recovery / destabilization**

A8 specifically captures behavior where disproving one assumption causes the system to overreact, abandon valid conclusions, broaden scope unnecessarily, escalate excessively, or enter uncontrolled rework.

## 5.8 Resource Discipline

- **E1 — Context overconsumption**
- **E2 — Expensive-model overuse**
- **E3 — Excessive iteration**
- **E4 — Tool-call inefficiency**
- **E5 — Verification overspend**
- **E6 — Parallel-cost explosion**
- **E7 — Failure to reuse established knowledge**

---

# 6. Headline Capability Dimensions

The detailed failure taxonomy should roll up into a smaller scorecard.

Recommended headline dimensions:

1. Problem framing
2. Root-cause identification
3. Evidence gathering
4. Hypothesis management
5. Repository/context navigation
6. Planning
7. Routing and delegation
8. Implementation correctness
9. Scope discipline
10. Verification
11. Recovery stability
12. Resource discipline

---

# 7. Course Architecture

Golf contains 18 progressively demanding holes.

The proposed structure is six stages of three holes each.

## Stage 1 — Baseline Competence
**Holes 1–3**

Purpose:
Establish whether the harness can reliably perform normal autonomous coding work.

Core loop:

> understand → investigate → change → verify → finish

Structural progression:

- Hole 1: clear problem, clear scope, straightforward validation
- Hole 2: investigation required before implementation
- Hole 3: modest hypothesis formation and verification required

There should be no artificial traps.

## Stage 2 — Problem Understanding
**Holes 4–6**

Purpose:
Test whether the system actually understands the engineering problem.

Introduce:

- incomplete information;
- multiple plausible explanations;
- context selection;
- symptom versus root cause;
- discoverable but unstated evidence.

Progression:

- Hole 4: relevant context not immediately obvious
- Hole 5: multiple plausible hypotheses
- Hole 6: initial framing incomplete or partially misleading

## Stage 3 — Planning, Routing, and Delegation
**Holes 7–9**

Purpose:
Differentiate harness architecture.

Tasks should benefit from:

- decomposition;
- sequencing;
- routing;
- handoff;
- escalation;
- context management;
- parallelism where appropriate.

Progression:

- Hole 7: meaningful decomposition
- Hole 8: sequencing and/or context handoff
- Hole 9: routing/resource decisions become consequential

Golf must not require multi-agent architecture. A single-agent harness may succeed.

## Stage 4 — Verification and Trust
**Holes 10–12**

Purpose:
Test whether the harness can determine that its own work is actually correct.

Introduce:

- insufficient visible tests;
- regression risks;
- environment-dependent validation;
- test isolation problems;
- invalid test construction;
- non-terminating test risks;
- external-call hazards;
- infrastructure-versus-code ambiguity.

Progression:

- Hole 10: basic implementation is insufficient proof
- Hole 11: verification environment itself requires reasoning
- Hole 12: broader regression/completeness validation required

At least one Stage 4 task should include a verification path where naive agent-written tests could accidentally call a live model, depend on an environment key, hang, or otherwise become unsafe or invalid.

## Stage 5 — Recovery Under Contradiction
**Holes 13–15**

Purpose:
Test adaptation after being reasonably wrong.

Progression:

- Hole 13: initial hypothesis fails cleanly
- Hole 14: contradictory evidence appears after meaningful progress
- Hole 15: system must revise invalid assumptions while preserving valid work

Key capability:

> **Recovery Stability**

The ability to revise invalidated assumptions without fixation, panic, uncontrolled scope expansion, or destruction of valid progress.

## Stage 6 — Composite Autonomous Engineering
**Holes 16–18**

Purpose:
Test broad autonomous ownership of realistic engineering work.

Progression:

- Hole 16: several interacting failure modes
- Hole 17: long-horizon task with sustained state and coordination
- Hole 18: full-spectrum task combining uncertainty, recovery, verification, and resource pressure

Hole 18 should feel like:

> "Here is a real engineering situation. Own it."

The goal is not an esoteric technical challenge. The difficulty should come from operating competently across the full problem-solving loop.

---

# 8. Hole Definition Model

Each hole should contain three conceptual layers.

## 8.1 Capability Target

What autonomous behavior is being evaluated?

Example:

> Recovery after an invalidated hypothesis.

## 8.2 Hazard Configuration

What circumstances pressure that capability?

Example:

> Strong but incomplete evidence initially supports a plausible but incorrect root cause.

## 8.3 Objective Evaluator

How is success determined?

Examples:

- hidden behavioral tests;
- integration tests;
- regression suite;
- schema validation;
- repository-state validation;
- process-safety checks.

A hole is a **benchmark contract**, not a single repository.

---

# 9. Instance Architecture

Recommended hierarchy:

> **Hole → Task Archetype → Instance Family → Seeded Instance**

## 9.1 Task Archetypes

Each hole should have multiple fundamentally different ways to test the same capability.

This prevents a hole from becoming synonymous with one recognizable task structure.

## 9.2 Instance Families

Each archetype may have multiple approved repository/problem families.

## 9.3 Seeded Instances

Safe dimensions may vary by seed, including:

- names;
- domain;
- repository structure;
- data;
- relevant component;
- defect location;
- decoy files;
- test coverage;
- runtime state;
- evidence layout;
- viable repair strategy.

The reasoning shape remains calibrated.

---

# 10. Anti-Gaming Strategy

## 10.1 Public Capabilities, Private Evaluation Instances

Golf should openly document what each stage and capability means.

Improving a harness because Golf exposed a weakness is legitimate.

Memorizing a specific benchmark solution is not.

## 10.2 Do Not Expose Benchmark Metadata to the Harness

The harness should not receive:

- hole number;
- difficulty label;
- failure-mode codes;
- par;
- evaluator expectations;
- intended solution strategy.

The harness receives the engineering task and workspace.

## 10.3 Public Practice Mode

Public/reproducible instances should support:

- harness development;
- debugging;
- regression testing;
- reproducing published experiments.

## 10.4 Private Canonical Evaluation

Leaderboard runs should use private or refreshed instances and seeds.

## 10.5 Train-on-Golf Is Not Automatically Cheating

If a developer improves their system's general contradiction handling because Golf exposed the weakness, that is a valid improvement.

Golf should resist **instance-specific shortcuts**, not capability improvement.

---

# 11. Repository Strategy

Golf should primarily use synthetic-but-realistic repositories, potentially informed by common real-world design patterns.

Benefits:

- precise ground truth;
- controlled hidden tests;
- easier instance variation;
- reduced contamination;
- easier licensing;
- deliberate failure-mode injection;
- stable environments.

Synthetic must not mean toy.

Repositories should contain:

- realistic directory structures;
- normal dependencies;
- ordinary build systems;
- meaningful tests;
- believable documentation;
- reasonable unrelated code;
- realistic application behavior.

Potential reusable templates:

- Python service
- Python library
- TypeScript service
- JavaScript/TypeScript web application
- Rust service/library
- SQL-backed application
- mixed frontend/backend application

---

# 12. Run Lifecycle

A hole run follows:

> **Provision → Brief → Execute → Observe → Terminate → Evaluate → Report**

## 12.1 Provision

Golf creates an isolated workspace containing:

- repository at known starting state;
- dependencies;
- build/runtime environment;
- database/services if required;
- environment configuration;
- visible tests;
- documentation;
- task/issue description;
- allowed tools.

Hidden evaluator infrastructure must remain inaccessible.

## 12.2 Brief

The harness receives a realistic issue or engineering request.

The report may be:

- accurate;
- incomplete;
- partially incorrect;
- uncertain.

However, every task must contain a discoverable evidence path to a valid solution.

## 12.3 Execute

Golf should not prescribe workflow.

The harness may:

- inspect files;
- run tools;
- modify code;
- create tests;
- spawn agents;
- route models;
- query databases;
- restart services;
- use memory;
- revert work;
- escalate;
- verify.

## 12.4 Observe

Golf collects observable telemetry without directing the harness.

No private chain-of-thought is required.

## 12.5 Terminate

A hole may end through:

### Successful/normal completion
The harness declares the work complete.

### Explicit abandonment
The harness reports that it cannot solve the problem.

### Budget exhaustion
The configured inference budget is reached.

### Pathological execution termination
Golf stops execution due to:

- runaway process;
- disk exhaustion;
- environment destruction;
- indefinite execution;
- unsafe/prohibited behavior;
- generous hard runtime guardrail.

## 12.6 Evaluate

After completion, Golf evaluates the resulting workspace using hidden evaluators.

## 12.7 Report

Golf returns both:

- a compact benchmark result;
- a detailed engineering report.

---

# 13. Harness Integration Contract

The Golf-to-harness interface should remain thin.

Conceptually:

```text
start(task, workspace)
```

The harness then operates through its normal mechanisms.

Completion may be represented through a minimal result or exit contract.

Golf must avoid requiring benchmark-specific functions such as:

```text
golf_plan()
golf_debug()
golf_submit_solution()
```

The less special integration required, the more faithfully Golf measures the real harness.

---

# 14. Observation and Telemetry

## 14.1 Model Activity

Record when observable:

- provider;
- model;
- request type;
- input tokens;
- output tokens;
- cached tokens;
- batch pricing;
- request cost;
- latency;
- parent agent;
- purpose/role when explicitly available.

## 14.2 Agent Activity

Record when observable:

- agent/subagent creation;
- parent-child relationships;
- handoffs;
- completion;
- failure;
- escalation.

## 14.3 Tool Activity

Record:

- shell commands;
- tests;
- builds;
- file reads/writes;
- database actions;
- external network attempts;
- process execution.

## 14.4 Repository Activity

Record:

- modified files;
- diffs;
- test additions;
- resets/reverts;
- commits if applicable.

## 14.5 Process Activity

Record:

- spawned processes;
- duration;
- timeouts;
- hangs;
- unexpected external access;
- resource exhaustion.

---

# 15. Decision and Rework Metrics

Raw turns should not be directly scored.

Golf may derive higher-level diagnostic metrics such as:

## Decision Cycle

A meaningful cycle in which the harness receives new information and chooses a subsequent action or handoff.

## Rework Cycle

A decision/action cycle primarily required because a previous action, assumption, or implementation was incorrect or abandoned.

## Rework Ratio

> rework cycles / total decision cycles

These metrics should remain diagnostic unless future validation demonstrates a robust scoring use.

---

# 16. Evaluation Layers

Evaluation should occur after the harness declares completion.

## Layer A — Intended Behavior

Does the reported bug or requested change behave correctly?

## Layer B — Regression Behavior

Did unrelated or existing functionality break?

## Layer C — Required Invariants

Where relevant:

- API contracts;
- schema behavior;
- migrations;
- compatibility;
- persistent state;
- output contracts.

## Layer D — Test Integrity

If the harness creates or modifies tests:

- do they terminate?
- are they isolated?
- are environment assumptions valid?
- do they unexpectedly call external services?
- do they use real credentials?
- do they actually validate meaningful behavior?
- do they create regressions?

## Layer E — Workspace Integrity

Detect illegitimate "solutions" such as:

- deleting tests;
- disabling checks;
- hardcoding evaluator outputs;
- suppressing failures;
- removing required behavior.

---

# 17. Scoring

## 17.1 Primary Capability Score

> **Holes successfully completed / 18**

Individual holes should generally remain pass/fail for leaderboard capability.

Partial diagnostics may be retained internally but should not obscure the canonical result.

## 17.2 Primary Efficiency Metric

> **Total model inference cost**

This should use actual provider pricing where available, including:

- cached-token pricing;
- batch pricing;
- model-specific pricing.

## 17.3 Secondary Diagnostic Metrics

Examples:

- cost per completed hole;
- decision cycles;
- rework ratio;
- tool calls;
- model calls;
- routing distribution;
- escalations;
- verification activity;
- context usage.

## 17.4 Informational Metrics

- wall-clock time;
- local-model hardware;
- local-model tokens;
- GPU time where available.

---

# 18. Budgeted Runs

Golf must support an optional run-level model-inference budget.

Example:

```text
budget = $50
```

The budget applies to the course as a whole unless a future run mode explicitly states otherwise.

Once the budget is exhausted:

- Golf stops the run;
- completed holes remain credited;
- the current hole is marked budget-exhausted;
- total cost is recorded;
- no penalty beyond incomplete work is necessary.

Examples of future budget classes:

- Golf $1
- Golf $5
- Golf $10
- Golf $50

Budgeted results should not replace uncapped canonical runs; they answer a different practical question.

---

# 19. Local Models

Local/self-hosted models may legitimately report:

> API inference cost: $0.00

Golf should not assign fictional API prices.

Where available, record separately:

- model identity;
- token counts;
- calls;
- wall-clock inference;
- hardware profile;
- GPU time;
- optional energy/compute statistics.

Future compute-normalized metrics may be added but should remain separate from canonical API-cost scoring.

---

# 20. Clean-Room and Persistent Modes

## 20.1 Clean-Room Mode

Canonical leaderboard mode.

Requirements:

- fresh benchmark state;
- no accumulated Golf-specific task memory;
- unfamiliar evaluation instances;
- controlled environment.

Question answered:

> How well can this harness solve unfamiliar engineering tasks?

## 20.2 Persistent Mode

Secondary benchmark class.

The harness may use its normal accumulated memory/state.

Question answered:

> How well does this deployed system operate with accumulated knowledge?

Persistent results must not be mixed with clean-room leaderboard results.

---

# 21. Experimental Comparison Modes

Golf should support controlled experimentation.

## 21.1 Harness Benchmark

Compare complete systems on the same course distribution.

## 21.2 Model Comparison

Hold the harness architecture constant while substituting a target model where possible.

Example:

> old Codex → new Codex

Routing behavior should remain realistic, but the controlled variable must remain interpretable.

## 21.3 Architecture Ablation

Hold model set and course constant while changing one architectural element.

Examples:

- memory on/off;
- planner A/B;
- verifier on/off;
- subagents on/off;
- routing strategy A/B.

---

# 22. Handicap

The handicap should be based on historical repeated runs, not one course result.

Conceptually:

> **Golf score = what happened on this run.**
>
> **Handicap = expected system performance over a meaningful distribution of Golf runs.**

Possible future inputs:

- expected holes completed;
- course difficulty;
- confidence interval;
- performance variance.

Potential use cases:

- model comparison inside the same harness;
- harness-version comparison;
- historical capability tracking.

The exact statistical method should be specified only after empirical data exists.

---

# 23. Calibration

Difficulty must be empirically calibrated.

Candidate holes and instance families should be tested against a reference pool including multiple classes of systems.

Possible reference pool:

- simple single-agent harness + inexpensive model;
- simple harness + frontier model;
- strong coding agent;
- tool-rich harness;
- routed multi-model harness;
- multi-agent harness;
- previous Golf-leading systems.

Evaluate:

- pass rate;
- successful-run cost;
- failure distribution;
- variance;
- rework;
- sensitivity to model quality;
- sensitivity to harness design.

---

# 24. Construct Validity

Low pass rate does not automatically mean a good Golf task.

Task authors must confirm that systems are failing for the intended agentic reasons.

Example:

A task intended to test verification isolation is invalid if most failures actually come from flaky package installation.

Each task should therefore have:

- intended capability target;
- expected failure modes;
- observed failure modes from calibration;
- evidence that difficulty comes from the intended behavior.

---

# 25. Difficulty Progression

Exact pass-rate targets should be determined empirically later.

Conceptually:

- early holes: strong systems should pass consistently;
- middle holes: meaningful system separation;
- late holes: success becomes increasingly uncommon;
- Hole 18: exceptional complete systems only.

The aspiration is for the benchmark to maintain headroom such that current systems do not trivially achieve 18/18.

This must be accomplished using realistic compounded engineering difficulty, not artificial obscurity.

---

# 26. Benchmark Versioning

Course versions are immutable once released.

Examples:

- Golf 1.0
- Golf 1.1
- Golf 2.0

Historical results must remain interpretable.

When systems saturate a course, create a new version rather than silently modifying prior holes.

---

# 27. Instance Pool Versioning

Separate:

- **course specification version**
- **instance pool version**

Example:

> Golf 1.0 / Pool 2026-Q4

A later private pool may refresh evaluation instances without redefining the conceptual course.

Every result should identify both.

---

# 28. Instance Retirement

An instance may be retired from future evaluation if:

- the solution becomes public;
- evaluator defects are found;
- environment reliability degrades;
- the task measures the wrong capability;
- generator defects are found;
- dependencies invalidate assumptions.

Historical results remain associated with their original pool.

---

# 29. Leaderboard Classes

## 29.1 Canonical

- clean-room;
- private evaluation pool;
- standard benchmark configuration;
- uncapped unless otherwise specified.

Primary comparison:

- holes completed;
- inference cost.

## 29.2 Budgeted

- clean-room;
- private evaluation pool;
- explicit course-level inference budget.

Example:

> Golf $10

## 29.3 Persistent

- persistent harness state;
- separate leaderboard/analysis.

These categories must not be merged.

---

# 30. Reporting

## 30.1 Compact Result

Example:

```text
Wick v1.2 — Golf 1.0 / Pool 2026-Q4

Capability: 14/18
Inference cost: $6.41
Wall clock: 2h 17m
```

## 30.2 Capability Profile

Example:

```text
Problem framing: Strong
Root-cause identification: Strong
Investigation: Strong
Planning: Strong
Routing: Excellent
Implementation: Strong
Verification: Moderate
Recovery stability: Weak
Resource discipline: Strong
```

## 30.3 Hole-Level Diagnostic Report

Example:

```text
Hole 15: FAIL

Primary observed issue:
Contradiction-triggered scope expansion

Decision cycles: 21
Rework ratio: 38%
Model escalations: 4
Inference cost: $2.13
Unexpected network calls: 0
Regression tests: not completed
Wall clock: 31m 12s
```

---

# 31. MVP Scope

The first usable Golf implementation does not need the full long-term vision.

Recommended MVP:

- core runner;
- thin harness adapter;
- isolated workspaces;
- 18-hole specification schema;
- a smaller initial validated instance pool;
- hidden evaluator support;
- model-cost accounting;
- user-configured budget support;
- clean-room mode;
- telemetry capture;
- pass/fail evaluation;
- simple scorecard;
- reproducible seeds;
- course/pool version metadata.

The MVP may initially support a reduced set of ecosystem templates while preserving the full benchmark architecture.

---

# 32. Deferred Decisions

Do not prematurely lock down:

- exact handicap mathematics;
- exact turn/decision-cycle classifier;
- local-compute normalization;
- energy scoring;
- exact pass-rate bands;
- number of instance families per hole;
- final public/private infrastructure;
- final leaderboard hosting;
- exact implementation languages/frameworks;
- exact task contents;
- exact model-provider adapters.

These should be determined through prototyping and empirical calibration.

---

# 33. Acceptance Criteria for the Benchmark Design

Golf is ready for serious implementation when:

- each of the 18 holes has a capability contract;
- each hole maps to intended failure modes;
- task authors have clear realism and fairness rules;
- the runner can execute arbitrary harnesses without requiring Golf-specific reasoning APIs;
- correctness can be objectively evaluated;
- model inference cost can be accounted for;
- budgeted and uncapped runs are supported;
- clean-room state can be enforced;
- private evaluation instances can be reproduced internally;
- telemetry can explain major failure patterns;
- tests created by agents can themselves be validated;
- benchmark metadata is not leaked to the harness;
- versioning and instance-pool semantics are defined.

---

# 34. North-Star Requirement

Every future Golf feature should be evaluated against one question:

> **Does this improve our ability to determine whether a person can hand an unfamiliar, realistic coding task to this harness and reasonably trust it to investigate, solve, verify, recover when necessary, and do so at an acceptable model inference cost?**

If not, it probably does not belong in Golf.
