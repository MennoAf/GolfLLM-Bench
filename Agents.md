# Agents.md — llm-golf-bench

## Project identity

- Repository: `llm-golf-bench`
- Loom project: `llm-golf-bench`
- Loom project ID: `f80307e8-1e04-4f6e-94a7-b1de54be5e9b`
- Working directory: repository root (local checkout path is intentionally not recorded)

## Context access

At the start of a session, load project-scoped Weft context with:

```text
weft prime --project-id llm-golf-bench
```

Through MCP, use `mcp__weft__weft_prime` with `project_id="llm-golf-bench"`, a task-relevant `query`, and the `coding` mode. If the project-scoped primer is unavailable, do not silently substitute unrelated global context; report the failure and continue only with repository evidence.

Bind Loom operations to this project before reading or changing tasks:

```text
loom switch-project f80307e8-1e04-4f6e-94a7-b1de54be5e9b
```

Through MCP, use `mcp__loom__loom_switch_project` with the project ID above. Confirm the active project with Loom status before creating or claiming work. If status reports a different UUID or name, stop: do not create, claim, or hand off Loom tasks. During MVP implementation on 2026-08-17, the switch returned `llm-golf-bench` but the subsequent status call reported `obsidian-todo`; this is recorded as an expected fail-closed mismatch in `tests/test_smoke.py`.

## Source documents

Read these before planning benchmark implementation:

- `docs/golf-benchmark-constitution-and-plan.md` — non-negotiable design principles, 18-hole structure, lifecycle, scoring, calibration, and immediate handoff steps.
- `docs/golf-benchmark-prd.md` — product requirements, failure taxonomy, hole/instance contracts, harness integration, telemetry, evaluators, scoring, modes, versioning, MVP, and deferred decisions.

## Working guardrails

- Golf evaluates complete autonomous coding harnesses, not isolated models or patch similarity.
- Correctness is primary: canonical capability is holes completed out of 18; inference cost is the primary efficiency metric; wall-clock time is informational.
- Keep the Golf-to-harness interface thin: provide task plus environment, and do not require Golf-specific planning/reasoning APIs.
- Use hidden behavioral/regression/invariant checks and validate agent-written tests; never reward deleting tests, disabling checks, suppressing failures, or hardcoding evaluator outputs.
- Canonical mode is clean-room with private or refreshed instances. Persistent-state runs are separate.
- Do not leak hole number, difficulty, failure-mode labels, evaluator expectations, or intended solutions to the harness.
- Treat course versions as immutable and track instance-pool versions separately.
- Prototype and empirically calibrate 2–3 representative holes before scaling to all 18.
- Do not prematurely lock deferred decisions listed in PRD section 32; resolve them through prototypes and calibration data.

## Current phase

This repository is in pre-build review. Before implementation planning, review the constitution and PRD together, identify unresolved contracts and decisions, and confirm the MVP boundary.
