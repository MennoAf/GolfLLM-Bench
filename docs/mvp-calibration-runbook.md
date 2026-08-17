# Threadmark MVP calibration and release runbook

This runbook records the first empirical calibration of the three-hole Threadmark MVP. It does not change the immutable `course-1` semantics.

## 1. Generate prototype reports

From the repository root:

```bash
PYTHONPATH=. python3 artifacts/run_calibration.py
```

The command runs the three deterministic prototype instances against the private evaluator bundle and writes reports under `artifacts/calibration/mvp/`. Reports contain bounded diagnostics, opaque workspace tokens, evaluator gate statuses, and a self-verifying `report_hash`.

## 2. Aggregate and approve calibration

```bash
PYTHONPATH=. python3 artifacts/aggregate_calibration.py
PYTHONPATH=. python3 -m golf.cli validate-calibration \
  --artifact artifacts/calibration/mvp/calibration-artifact.json \
  --course-version course-1 \
  --pool-version prototype-pool-2 \
  --evaluator-version evaluator-2
```

The artifact is write-once and requires all three prototype scenario IDs and seeds, report hashes, evidence references, exclusion taxonomy, reviewer identity, decision timestamp, and `approved` reviewer verdict.

## 3. Build and validate a release artifact

```bash
PYTHONPATH=. python3 artifacts/build_release.py
PYTHONPATH=. python3 artifacts/validate_release.py
```

The calibrated release is separate from `course-1` and contains 18 ordered slots. Only the three empirically calibrated prototypes are active. Holes 4–18 are explicit deferred placeholders without pool or evaluator references. Active references carry content hashes for the pool and evaluator manifests.

## Current evidence

- Three deterministic reports: all `pass`.
- Meaningful runs: 3.
- Infrastructure exclusions: 0.
- Calibration pass rate: 1.0.
- Calibration artifact: `artifacts/calibration/mvp/calibration-artifact.json`.
- Calibrated release: `artifacts/releases/course-2-calibrated.json`.
- Full test suite: 16 passed.

## Deferred controls

Exact provider accounting, persistent mode, strong network/MCP isolation, provider adapters, handicap statistics, leaderboard hosting, and holes 4–18 task semantics remain deferred. They must be added through new immutable releases and new calibration evidence; they are not implied by this local release.
