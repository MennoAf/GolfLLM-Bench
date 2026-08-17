"""Golf command-line entry points."""
from __future__ import annotations

import argparse
import json
import shlex
from pathlib import Path

from .contracts import AdapterConfig, InstanceManifest, TerminalStatus
from .runner import Runner
from .reporting import compact_report, report_for_run, verify_report, write_report
from .course import CourseRunner
from .cost import CostLedger
from .manifests import load_course
from calibration.workflow import validate_expansion


def _instance(raw):
    return InstanceManifest(raw["instance_id"], raw["pool_version"], raw["baseline_hash"], raw["scenario_id"],
                            raw["seed"], raw["task_brief"], raw.get("private_metadata", {}),
                            raw.get("contract_hash", ""), tuple(raw.get("evidence_paths", ())))


def run_hole(args):
    raw = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    adapter = AdapterConfig(tuple(shlex.split(args.adapter)), isolation_profile=args.mode, cost_capability=args.cost)
    result = Runner(adapter, args.evaluator_bundle).run(_instance(raw), args.output_root)
    payload = write_report(result, args.report)
    print(json.dumps({"status": payload["status"], "verdict": payload["verdict"], "termination_reason": payload["termination_reason"]}))
    return 0 if payload["verdict"] == "pass" else 1


def validate_course_command(args):
    course = load_course(args.course)
    print(json.dumps({"course_id": course.course_id, "course_version": course.course_version,
                      "holes": len(course.holes), "active_holes": sum(h.active for h in course.holes),
                      "semantics_hash": course.semantics_hash}))
    return 0


def inspect_report(args):
    payload = json.loads(Path(args.report).read_text(encoding="utf-8"))
    if not verify_report(payload):
        return 1
    print(json.dumps(payload if args.detailed else compact_report(payload), indent=2, sort_keys=True))
    return 0


def main():
    parser = argparse.ArgumentParser(prog="golf")
    commands = parser.add_subparsers(dest="command", required=True)
    hole = commands.add_parser("run-hole")
    hole.add_argument("--manifest", required=True); hole.add_argument("--adapter", required=True)
    hole.add_argument("--evaluator-bundle"); hole.add_argument("--mode", default="clean-room", choices=("clean-room", "persistent"))
    hole.add_argument("--cost", default="unavailable", choices=("exact", "reported", "unavailable")); hole.add_argument("--report", required=True)
    hole.add_argument("--output-root"); hole.set_defaults(func=run_hole)
    course = commands.add_parser("validate-course"); course.add_argument("--course", required=True); course.set_defaults(func=validate_course_command)
    inspect = commands.add_parser("inspect-report"); inspect.add_argument("--report", required=True); inspect.add_argument("--detailed", action="store_true"); inspect.set_defaults(func=inspect_report)
    calibration = commands.add_parser("validate-calibration"); calibration.add_argument("--artifact", required=True); calibration.add_argument("--course-version", required=True); calibration.add_argument("--pool-version", required=True); calibration.add_argument("--evaluator-version", required=True); calibration.set_defaults(func=lambda args: 0 if validate_expansion(args.artifact, course_version=args.course_version, pool_version=args.pool_version, evaluator_version=args.evaluator_version) else 1)
    args = parser.parse_args()
    raise SystemExit(args.func(args))


if __name__ == "__main__":
    main()
