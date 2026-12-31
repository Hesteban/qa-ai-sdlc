import json
from pathlib import Path, PurePosixPath
from typing import Any

from qa_ai_sdlc.bundles import index_bundle, validate_bundle
from qa_ai_sdlc.contracts import (
    ACCatalog,
    AcceptanceCriterion,
    AcceptanceStatus,
    CoverageEntry,
    EvidenceQuote,
    ExecutionRecord,
    IndexedArtifact,
    Origin,
    ReviewStatus,
    RunIndex,
    Scenario,
    ScenarioDisposition,
    SourceInput,
    TargetReference,
    TestLevel as Level,
    TestManifest as Manifest,
    TestPlan as Plan,
    TestResult as Result,
    canonical_json,
    validate_ac_catalog,
    validate_test_manifest,
    validate_test_plan,
)
from qa_ai_sdlc.junit import manifest_from_junit

SNAPSHOT = "A saved value remains unchanged after reload.\n"
TEST_FILE = "implementation/tests/test_saved_value.py"
IMPLEMENTATION_BLOCKER = "No implementation target is configured for this synthetic fixture."
EXECUTION_BLOCKER = "No execution setup is configured for this synthetic fixture."
# Synthetic model fixture metadata only; this is not a real human approval.
FIXTURE_REVIEW: dict[str, Any] = {
    "reviewed_by": "synthetic-test-fixture",
    "reviewed_at": "2026-03-01T00:00:00Z",
}


def _write(root: Path, relative_path: str, content: str) -> Path:
    path = root / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _make_catalog() -> ACCatalog:
    ac = AcceptanceCriterion(
        ac_id="AC-1",
        original_text=SNAPSHOT.strip(),
        normalized_statement=(
            "When a value is saved, the system shall preserve it after reload."
        ),
        origin=Origin.EXPLICIT,
        review_status=ReviewStatus.APPROVED,
        evidence=[
            EvidenceQuote(
                source_id="source-1",
                snapshot_path="sources/source-1.md",
                locator="line 1",
                quote="saved value remains unchanged after reload",
            )
        ],
        **FIXTURE_REVIEW,
    )
    return ACCatalog(
        kind="ac-catalog",
        schema_version="1.0",
        artifact_id="catalog-1",
        review_status=ReviewStatus.APPROVED,
        source_refs=["source-1"],
        acceptance_criteria=[ac],
        **FIXTURE_REVIEW,
    )


def _make_plan(catalog: ACCatalog, *, target_available: bool) -> Plan:
    return Plan(
        kind="test-plan",
        schema_version="1.0",
        artifact_id="plan-1",
        review_status=ReviewStatus.APPROVED,
        source_refs=[catalog.artifact_id],
        ac_catalog_ref=catalog.artifact_id,
        scope="Verify the synthetic saved-value scenario.",
        risks=["A stale value could be displayed after reload."],
        assumptions=["All inputs and evidence are synthetic."],
        environments=["verified-synthetic-local"] if target_available else [],
        test_data=["synthetic-value"],
        target_available=target_available,
        execution_setup_available=target_available,
        implementation_blockers=[] if target_available else [IMPLEMENTATION_BLOCKER],
        execution_blockers=[] if target_available else [EXECUTION_BLOCKER],
        scenarios=[
            Scenario(
                scenario_id="S-1",
                ac_ids=["AC-1"],
                review_status=ReviewStatus.APPROVED,
                risk_rationale="A stale value would violate the approved persistence requirement.",
                level=Level.COMPONENT,
                level_rationale="The public component interface provides the lowest effective observation point.",
                preconditions=["A synthetic value exists."],
                actions=["Save and reload the synthetic value."],
                expected_results=["The saved value is unchanged."],
                data_needs=["synthetic-value"],
                automation_target="synthetic public interface",
                disposition=ScenarioDisposition.IN_SCOPE,
                **FIXTURE_REVIEW,
            )
        ],
        coverage_matrix=[CoverageEntry(ac_id="AC-1", scenario_ids=["S-1"])],
        **FIXTURE_REVIEW,
    )


def _write_common_bundle(root: Path, catalog: ACCatalog, plan: Plan) -> None:
    _write(root, "sources/source-1.md", SNAPSHOT)
    _write(root, "ac/ac-catalog.json", canonical_json(catalog))
    _write(root, "test-plan/test-plan.json", canonical_json(plan))
    _write(
        root,
        "ac/ac-catalog.md",
        f"# Synthetic AC catalog\n\nArtifact: `{catalog.artifact_id}`.\n",
    )
    _write(
        root,
        "test-plan/test-plan.md",
        f"# Synthetic test plan\n\nArtifact: `{plan.artifact_id}`.\n",
    )
    _write(
        root,
        plan.testing_guidance_path,
        f"# Testing guidance\n\nSynthetic guidance for `{plan.artifact_id}`.\n",
    )
    _write(root, "run-index.md", "# Synthetic run index\n")


def _common_artifacts() -> list[IndexedArtifact]:
    return [
        IndexedArtifact(
            artifact_id="catalog-1", kind="ac-catalog", path="ac/ac-catalog.json"
        ),
        IndexedArtifact(
            artifact_id="catalog-1-md",
            kind="ac-catalog-rendering",
            path="ac/ac-catalog.md",
        ),
        IndexedArtifact(
            artifact_id="plan-1", kind="test-plan", path="test-plan/test-plan.json"
        ),
        IndexedArtifact(
            artifact_id="plan-1-md",
            kind="test-plan-rendering",
            path="test-plan/test-plan.md",
        ),
        IndexedArtifact(
            artifact_id="guidance-1",
            kind="testing-guidance",
            path="test-plan/testing-guidance.md",
        ),
    ]


def _make_index(*, planning_only: bool, extra_artifacts=(), executions=()) -> RunIndex:
    return RunIndex(
        kind="run-index",
        schema_version="1.0",
        artifact_id="index-1",
        review_status=ReviewStatus.DRAFT,
        source_refs=["source-1"],
        run_id="synthetic-run-1",
        source_inputs=[
            SourceInput(
                source_id="source-1",
                source_locator="https://example.invalid/sources/source-1",
                snapshot_path="sources/source-1.md",
            )
        ],
        target=None
        if planning_only
        else TargetReference(
            repository="example/synthetic-target", revision="a" * 40
        ),
        execution_setups=[] if planning_only else ["verified-synthetic-local"],
        planning_only=planning_only,
        implementation_blockers=[IMPLEMENTATION_BLOCKER] if planning_only else [],
        execution_blockers=[EXECUTION_BLOCKER] if planning_only else [],
        artifacts=[*_common_artifacts(), *extra_artifacts],
        executions=list(executions),
    )


def test_planning_only_bundle_round_trip(tmp_path):
    catalog = _make_catalog()
    plan = _make_plan(catalog, target_available=False)
    _write_common_bundle(tmp_path, catalog, plan)
    index = _make_index(planning_only=True)

    normalized = index_bundle(tmp_path, index)
    index_path = tmp_path / "run-index.json"
    first_bytes = index_path.read_bytes()

    loaded_index = RunIndex.model_validate(_load(index_path))
    loaded_catalog = ACCatalog.model_validate(
        _load(tmp_path / "ac/ac-catalog.json")
    )
    loaded_plan = Plan.model_validate(_load(tmp_path / "test-plan/test-plan.json"))
    snapshot_text = (tmp_path / "sources/source-1.md").read_text(encoding="utf-8")
    validate_ac_catalog(loaded_catalog, {"source-1": snapshot_text})
    validate_test_plan(loaded_plan, loaded_catalog)

    assert snapshot_text == SNAPSHOT
    assert loaded_index == normalized
    assert validate_bundle(tmp_path, loaded_index) == []
    assert not (tmp_path / "implementation").exists()
    assert not (tmp_path / "results").exists()
    assert not list(tmp_path.rglob("test-manifest.json"))
    assert loaded_index.executions == []

    indexed_paths = [
        loaded_index.human_index_path,
        *(
            source.snapshot_path
            for source in loaded_index.source_inputs
            if source.snapshot_path
        ),
        *(artifact.path for artifact in loaded_index.artifacts),
    ]
    assert all(not PurePosixPath(path).is_absolute() for path in indexed_paths)
    for relative_path in (
        "run-index.json",
        "ac/ac-catalog.json",
        "test-plan/test-plan.json",
    ):
        assert str(tmp_path) not in (tmp_path / relative_path).read_text(encoding="utf-8")

    index_bundle(tmp_path, loaded_index)
    assert index_path.read_bytes() == first_bytes


def test_target_available_evidence_bundle_round_trip(tmp_path):
    catalog = _make_catalog()
    plan = _make_plan(catalog, target_available=True)
    _write_common_bundle(tmp_path, catalog, plan)
    _write(
        tmp_path,
        TEST_FILE,
        "def test_saved_value():\n    assert True\n\n\n"
        "def test_reload_value():\n    assert True\n",
    )
    junit_path = _write(
        tmp_path,
        "results/execution-1/junit.xml",
        """<testsuite tests="2">
  <testcase classname="implementation.tests.test_saved_value" name="test_saved_value" time="0.01" />
  <testcase classname="implementation.tests.test_saved_value" name="test_reload_value" time="0.01">
    <skipped message="Synthetic skip for round-trip coverage." />
  </testcase>
</testsuite>
""",
    )
    manifest = manifest_from_junit(
        junit_path,
        execution_id="execution-1",
        test_plan_ref=plan.artifact_id,
        test_file=TEST_FILE,
        scenario_id="S-1",
        ac_ids=["AC-1"],
        implementation_ref="b" * 40,
    )
    validate_test_manifest(manifest, plan, catalog)
    manifest_path = _write(
        tmp_path,
        "results/execution-1/test-manifest.json",
        canonical_json(manifest),
    )
    execution = ExecutionRecord(
        execution_id="execution-1",
        manifest_path="results/execution-1/test-manifest.json",
        runner_results_path="results/execution-1/junit.xml",
    )
    index = _make_index(
        planning_only=False,
        extra_artifacts=[
            IndexedArtifact(
                artifact_id="test-code-1", kind="test-code", path=TEST_FILE
            )
        ],
        executions=[execution],
    )
    evidence_before = {
        path: path.read_bytes() for path in (manifest_path, junit_path)
    }

    index_bundle(tmp_path, index)
    index_path = tmp_path / "run-index.json"
    first_bytes = index_path.read_bytes()

    loaded_index = RunIndex.model_validate(_load(index_path))
    loaded_manifest = Manifest.model_validate(_load(manifest_path))
    loaded_catalog = ACCatalog.model_validate(
        _load(tmp_path / "ac/ac-catalog.json")
    )
    loaded_plan = Plan.model_validate(_load(tmp_path / "test-plan/test-plan.json"))
    snapshot_text = (tmp_path / "sources/source-1.md").read_text(encoding="utf-8")
    validate_ac_catalog(loaded_catalog, {"source-1": snapshot_text})
    validate_test_plan(loaded_plan, loaded_catalog)
    validate_test_manifest(loaded_manifest, loaded_plan, loaded_catalog)

    assert [test.test_node for test in loaded_manifest.tests] == [
        f"{TEST_FILE}::test_saved_value",
        f"{TEST_FILE}::test_reload_value",
    ]
    assert [test.result for test in loaded_manifest.tests] == [
        Result.PASSED,
        Result.SKIPPED,
    ]
    assert loaded_manifest.review_status is ReviewStatus.DRAFT
    assert all(
        test.acceptance_status is AcceptanceStatus.PENDING
        for test in loaded_manifest.tests
    )
    assert loaded_manifest.runner_results_path is not None
    assert (tmp_path / loaded_manifest.runner_results_path).is_file()
    for test in loaded_manifest.tests:
        assert test.evidence_paths
        for evidence_path in test.evidence_paths:
            assert (tmp_path / evidence_path).is_file()
    assert validate_bundle(tmp_path, loaded_index) == []

    index_bundle(tmp_path, loaded_index)
    assert index_path.read_bytes() == first_bytes
    assert {path: path.read_bytes() for path in evidence_before} == evidence_before
