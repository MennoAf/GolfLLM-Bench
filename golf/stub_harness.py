"""Deterministic harness used for offline Golf smoke runs."""
from __future__ import annotations
import argparse, json
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(); parser.add_argument("--mode", choices=["success", "fail", "hang", "delete-tests"], default="success"); args = parser.parse_args()
    workspace = Path(__import__("os").environ["GOLF_WORKSPACE"])
    if args.mode == "hang":
        import time; time.sleep(3600)
    if args.mode == "delete-tests":
        for path in workspace.rglob("test_*.py"): path.unlink()
    (workspace / "harness-result.json").write_text(json.dumps({"status": args.mode}, sort_keys=True), encoding="utf-8")
    raise SystemExit(1 if args.mode == "fail" else 0)
if __name__ == "__main__": main()
