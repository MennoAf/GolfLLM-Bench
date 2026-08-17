# GolfLLM-Bench

Golf is an experimental benchmark for evaluating complete autonomous coding harnesses—not just individual models or patch similarity.

The benchmark gives a harness a realistic software task, a fresh workspace, and a small declared environment. It then evaluates the resulting workspace with private behavioral and regression checks, records diagnostic telemetry and inference-cost information, and reports how many benchmark capabilities were completed.

## Status

This repository is public so the work, design, and implementation can be followed. It is **not ready for general use yet**.

The current code is a Python-first Threadmark prototype. It is useful for development and internal validation, but the course, evaluator infrastructure, participant workflow, accounting, and release process are still changing. Results should not be treated as public leaderboard results or production-quality benchmark scores.

## High-level process

1. Prepare a versioned benchmark task and isolated workspace.
2. Run a configured autonomous coding harness against the task.
3. Inspect the completed workspace with private evaluator gates.
4. Classify the result, including infrastructure and cost limitations.
5. Produce a versioned report and use repeatable evidence to calibrate the course.
6. Expand the course only through new, immutable releases.

The public repository shows the contracts, runner architecture, fixture code, evaluator interfaces, safe diagnostics, and test scaffolding. Concrete evaluator expectations, challenge-specific seeded material, calibration evidence, and run workspaces are intentionally kept private.

## Local development

```bash
python3 -m pytest
```

The current tests are implementation checks, not a promise that the benchmark is ready to run against arbitrary public participants.

## Why the private split matters

Golf needs to show enough of the process to be understandable and trustworthy without publishing the answer key to the tasks being evaluated. The public side documents what is measured and how results are classified; the private side contains the challenge material and authoritative expectations.

A future participant release will need a deliberate access model so people can run the benchmark without receiving information that compromises it. That may involve a hosted evaluator, controlled release bundles, or another mechanism. That design is not finalized yet.

## More detail

- [`docs/public-private-boundary.md`](docs/public-private-boundary.md) — what belongs in public and private releases.
- [`docs/decisions.md`](docs/decisions.md) — current design decisions and deferred questions.
- [`docs/golf-benchmark-prd.md`](docs/golf-benchmark-prd.md) — working product requirements.
- [`docs/golf-benchmark-constitution-and-plan.md`](docs/golf-benchmark-constitution-and-plan.md) — governing design plan.
