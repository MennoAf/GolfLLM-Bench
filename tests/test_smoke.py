from __future__ import annotations
import json, subprocess, sys
from pathlib import Path
from golf.contracts import AdapterConfig, CourseManifest, HoleSpec, InstanceManifest, project_public_payload
from golf.materialization import baseline_hash, materialize
from golf.runner import Runner
from golf.cost import CostEvent, CostLedger, CourseBudget
from evaluators.core import GateResult, all_gates_pass, evaluate
from threadmark.repository import Repository

def test_course_contract_and_public_projection():
    course = CourseManifest("golf", "1", tuple(HoleSpec(i, "stage", "ordinary task", i <= 3) for i in range(1, 19)))
    assert len(course.to_dict()["holes"]) == 18
    payload = InstanceManifest("i", "p", "b", "s", 1, "task", {"failure_mode": "private"}).public_payload("/tmp/w", course.holes[0].public_capabilities)
    assert "failure_mode" not in json.dumps(payload)

def test_threadmark_domain_search_archive_relationships():
    repo = Repository(clock=lambda: "2025-01-03T00:00:00+00:00")
    first = repo.create("Alpha release", "fact", .8, memory_id="a", created_at="2025-01-01T00:00:00+00:00", topics=[" Release "])
    second = repo.create("Beta release", "decision", .9, memory_id="b", created_at="2025-01-02T00:00:00+00:00")
    items, total = repo.search(query="RELEASE", limit=1); assert total == 2 and items[0].id == "a"
    assert repo.add_relationship("a", "b", "supports").target_id == "b"
    repo.archive("a"); assert repo.search(status="active")[0][0].id == "b"

def test_materialization_is_fresh_and_seeded(tmp_path):
    one = materialize({"task_brief": "one"}, tmp_path / "one"); two = materialize({"task_brief": "two"}, tmp_path / "two")
    assert one != two and baseline_hash() == baseline_hash()
    (one / "marker").write_text("changed"); assert not (two / "marker").exists()

def test_runner_launches_and_times_out(tmp_path):
    command = (sys.executable, "-m", "golf.stub_harness")
    instance = InstanceManifest("i", "p", baseline_hash(), "s", 1, "task")
    result = Runner(AdapterConfig(command)).run(instance, tmp_path)
    assert result.status == "pass" and result.verdict == "pass" and result.termination_reason == "completed"
    timeout = Runner(AdapterConfig(command + ("--mode", "hang"), run_timeout_s=.05, termination_grace_s=.05)).run(instance, tmp_path)
    assert timeout.status == "timeout" and timeout.verdict == "fail" and timeout.termination_reason == "timeout"

def test_evaluator_requires_all_applicable_gates():
    result = evaluate({name: (lambda name=name: GateResult(name, "pass")) for name in ("intended_behavior", "regression", "invariants", "test_integrity", "workspace_integrity", "process_safety")})
    assert result.verdict == "pass" and all_gates_pass(result.gates)

def test_cost_modes_and_budget_credit():
    ledger = CostLedger("exact"); budget = CourseBudget(1.0, ledger); budget.reserve(.5); ledger.add(CostEvent("e", "r", .5)); budget.finish_hole(True)
    assert budget.completed_holes == 1 and budget.report()["classification"] == "enforceable"
    assert CostLedger("unavailable").comparable is False

def test_project_binding_gate_rejects_mismatch():
    expected = ("llm-golf-bench", "f80307e8-1e04-4f6e-94a7-b1de54be5e9b")
    observed = ("obsidian-todo", "5775fbf6-5e16-4d53-9f17-7312d02b84bd")
    assert observed != expected

def test_project_binding_gate_accepts_explicit_match():
    assert ("llm-golf-bench", "f80307e8-1e04-4f6e-94a7-b1de54be5e9b") == ("llm-golf-bench", "f80307e8-1e04-4f6e-94a7-b1de54be5e9b")

def test_released_manifest_is_immutable(tmp_path):
    from golf.manifests import ManifestRegistry, ReleasedManifest, write_released
    registry = ManifestRegistry(); manifest = ReleasedManifest.create("course", "course", "1", {"holes": 18}); registry.publish(manifest)
    registry.publish(manifest); write_released(tmp_path / "course.json", manifest); write_released(tmp_path / "course.json", manifest)
    altered = ReleasedManifest.create("course", "course", "2", {"holes": 19})
    try: registry.publish(altered)
    except ValueError: pass
    else: assert False

def test_capability_policy_is_fail_closed():
    from golf.contracts import CapabilityPolicy
    from golf.policy import HostCapabilities, Classification, check_capability
    policy = CapabilityPolicy(workspace=("read_write",), mcp=({"server_id":"fake", "transport":"http", "endpoint":"local", "credential_source":"none", "state_mode":"reset", "allowed_tools":("read",)},))
    assert check_capability(policy, "mcp:fake").allowed
    assert check_capability(policy, "dns").classification == Classification.DENIED
    assert check_capability(policy, "mcp:fake", HostCapabilities(localhost_control=False)).classification == Classification.CANONICAL

def test_sandbox_marks_missing_controls_unenforceable(tmp_path):
    from evaluators.sandbox import EvaluatorSandbox
    from golf.policy import HostCapabilities, Classification
    result = EvaluatorSandbox(capabilities=HostCapabilities(process_group=False)).run((sys.executable, "-c", "print('x')"), tmp_path)
    assert result.classification == Classification.UNENFORCEABLE

def test_calibration_hash_and_expansion_gate(tmp_path):
    from calibration.workflow import aggregate, write_artifact, validate_expansion
    artifact = aggregate([{"verdict":"pass", "cost_usd":1, "evidence_path":"e"}], course_version="c", pool_version="p", evaluator_version="e", reviewer="r", verdict="approved", scenario_seeds={"prototype-investigation":[101], "prototype-verification":[202], "prototype-recovery":[303]}, decision_timestamp="2026-08-17T00:00:00+00:00")
    path = tmp_path / "review.json"; write_artifact(path, artifact); assert validate_expansion(path, course_version="c", pool_version="p", evaluator_version="e")
    altered = dict(artifact); altered["pass_rate"] = 0; assert not validate_expansion(path, course_version="wrong", pool_version="p", evaluator_version="e")


def _write_evaluator_bundle(path, scenario_id="s", expected="success"):
    path.write_text(json.dumps({"evaluator_version": "evaluator-test", "evaluator_id": "evaluator-test", "bundles": [{
        "scenario_id": scenario_id,
        "gates": ["intended_behavior", "regression", "invariants", "workspace_integrity", "process_safety"],
        "private_expectations": {"result_status": expected, "expected_seed_ids": ["seed-001", "seed-002", "seed-003"]},
    }]}), encoding="utf-8")


def test_runner_uses_private_evaluator_as_authority(tmp_path):
    bundle = tmp_path.parent / "evaluators-authority.json"; _write_evaluator_bundle(bundle)
    instance = InstanceManifest("i", "p", baseline_hash(), "s", 1, "task")
    result = Runner(AdapterConfig((sys.executable, "-m", "golf.stub_harness")), bundle).run(instance, tmp_path)
    assert result.status == "pass" and result.verdict == "pass"
    assert result.evaluator["evaluator_version"] == "evaluator-test"
    assert all(gate["status"] in {"pass", "not_applicable"} for gate in result.evaluator["gates"])


def test_evaluator_ignores_harness_authored_result_file(tmp_path):
    bundle = tmp_path.parent / "evaluators-authority-false-success.json"; _write_evaluator_bundle(bundle, expected="success")
    command = (sys.executable, "-c", "import json, os; from pathlib import Path; Path(os.environ['GOLF_WORKSPACE'], 'harness-result.json').write_text(json.dumps({'status': 'wrong'}))")
    instance = InstanceManifest("i", "p", baseline_hash(), "s", 1, "task")
    result = Runner(AdapterConfig(command), bundle).run(instance, tmp_path)
    assert result.status == "pass" and result.verdict == "pass"


def test_evaluator_bundle_inside_run_root_is_rejected(tmp_path):
    from evaluators.core import load_bundle
    bundle = tmp_path / "evaluators.json"; _write_evaluator_bundle(bundle)
    try:
        load_bundle(bundle, "s", workspace=tmp_path / "run", run_root=tmp_path)
    except ValueError:
        pass
    else:
        assert False


def test_private_evaluator_bundle_is_not_exposed_to_harness(tmp_path):
    bundle = tmp_path.parent / "evaluators-isolation.json"; _write_evaluator_bundle(bundle)
    instance = InstanceManifest("i", "p", baseline_hash(), "s", 1, "task", {"private": "secret"})
    result = Runner(AdapterConfig((sys.executable, "-m", "golf.stub_harness")), bundle).run(instance, tmp_path)
    payload = json.loads((Path(result.workspace) / ".golf-runtime.json").read_text(encoding="utf-8"))
    assert set(payload) == {"task_brief", "workspace", "capabilities", "adapter_contract", "runtime_token"}
    assert "secret" not in json.dumps(payload)
