# Golf benchmark

Golf evaluates complete autonomous coding harnesses on realistic software work. The MVP is a Python-first, offline deterministic vertical slice with a fictional Threadmark memory service.

## Run locally

```bash
python -m pytest
python -m threadmark.server --db /tmp/threadmark.sqlite
python -m golf.stub_harness
```

The runner boundary is a configured subprocess. Harnesses receive only a task brief, fresh workspace, and declared capabilities through a sanitized environment; Golf source roots, evaluator bundles, inherited credentials, scenario metadata, and private expectations are excluded. The Threadmark MVP now has canonical terminal statuses, evaluator-authoritative behavioral probes, append-only telemetry, JSONL cost-channel primitives, fixed 18-hole scoring, immutable report hashes, and calibration artifact validation.

Supported commands include `run-hole`, `validate-course`, `inspect-report`, and `validate-calibration`. Exact inference budgets require a verified cost channel; unavailable accounting is explicitly non-comparable and starts no budgeted holes. Persistent mode, strong host network enforcement, provider-specific adapters, handicap math, and leaderboard hosting remain deferred/non-canonical rather than implied by this local runner.

The benchmark uses a deliberate public/private split: public contracts, fixture code, evaluator interfaces, safe diagnostics, and synthetic tests are publishable; concrete evaluator expectations, seeded challenge manifests, calibration evidence, and run workspaces remain in a private release bundle. See [`docs/public-private-boundary.md`](docs/public-private-boundary.md) before publishing changes. Holes 4–18 remain explicit deferred placeholders until additional evidence supports their contracts. See [`docs/decisions.md`](docs/decisions.md), the [constitution](docs/golf-benchmark-constitution-and-plan.md), and the [PRD](docs/golf-benchmark-prd.md).

## Project binding

Before Loom work, use MCP `weft_prime(project_id="llm-golf-bench", mode="coding")`, switch Loom to `f80307e8-1e04-4f6e-94a7-b1de54be5e9b`, and verify status reports both the expected UUID and name. The installed `weft` CLI does not expose `prime`; do not substitute unrelated global context. A mismatch is a hard stop.
