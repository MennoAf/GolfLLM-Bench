"""Released-course execution with fixed 18-hole scoring and budget stop semantics."""
from __future__ import annotations

from pathlib import Path
from .contracts import CourseManifest, TerminalStatus, CanonicalVerdict
from .cost import CostLedger, CourseBudget
from .reporting import report_for_run


class CourseRunner:
    def __init__(self, runner, ledger: CostLedger, budget_usd: float | None = None,
                 *, course: CourseManifest | None = None, pool_version: str = "pool-1"):
        self.runner = runner
        self.budget = CourseBudget(budget_usd, ledger)
        self.course = course
        self.pool_version = pool_version
        self.results = []

    def run(self, instances):
        instances = list(instances)
        active = {item.hole_id for item in self.course.holes if item.active} if self.course else None
        selected = [instance for instance in instances if active is None or instance.private_metadata.get("hole_id", instance.seed) in active]
        if self.budget.preflight_failed:
            self.results = [{"scenario_id": instance.scenario_id, "status": TerminalStatus.NOT_STARTED.value,
                             "terminal_status": TerminalStatus.NOT_STARTED.value,
                             "verdict": CanonicalVerdict.NON_CANONICAL.value,
                             "termination_reason": TerminalStatus.ACCOUNTING_UNAVAILABLE.value,
                             "infrastructure_exclusions": ["accounting_unavailable"]} for instance in selected]
            return self.report()
        for index, instance in enumerate(selected):
            if not self.budget.can_start():
                self.budget.exhausted = True
                self.results.append({"scenario_id": instance.scenario_id, "status": TerminalStatus.NOT_STARTED.value,
                                     "terminal_status": TerminalStatus.NOT_STARTED.value,
                                     "verdict": CanonicalVerdict.NON_CANONICAL.value,
                                     "termination_reason": TerminalStatus.BUDGET_EXHAUSTED.value})
                continue
            result = self.runner.run(instance)
            self.results.append(result)
            self.budget.finish_hole(result.verdict == CanonicalVerdict.PASS.value or result.status == TerminalStatus.PASS.value)
        return self.report()

    def report(self):
        reports = [report_for_run(result) if hasattr(result, "status") else result for result in self.results]
        completed = sum(item.get("verdict") == CanonicalVerdict.PASS.value for item in reports)
        return {"report_version": "golf-course-report-2", "course_version": self.course.course_version if self.course else "course-1",
                "pool_version": self.pool_version, "holes_total": 18, "holes_completed": completed,
                "holes_attempted": len(self.results), "active_holes": len(self.results), "results": reports,
                "budget": self.budget.report(), "mode": getattr(self.runner.adapter, "isolation_profile", "clean-room")}
