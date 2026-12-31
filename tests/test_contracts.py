import json
from typing import Any

import pytest
from pydantic import ValidationError

from qa_ai_sdlc.contracts import (
    ACCatalog,
    AcceptanceCriterion,
    AcceptanceStatus,
    ExecutionRecord,
    ExecutionStatus,
    EvidenceQuote,
    ImplementationStatus,
    IndexedArtifact,
    ManifestTest,
    Origin,
    Redaction,
    ReviewStatus,
    RunIndex,
    ScenarioDisposition,
    SourceInput,
    TestManifest as Manifest,
    TestResult as Result,
    canonical_json,
    validate_ac_catalog,
    validate_review_transition,
    validate_supersession,
    validate_test_manifest,
    validate_test_plan,
)

REVIEW: dict[str, Any] = {
    "reviewed_by": "qa-lead",
    "reviewed_at": "2026-12-10T12:00:00Z",
}
SNAPSHOT = "A saved value remains unchanged after reload."


def rebuild(model, **changes):
    data = model.model_dump(mode="python")
    data.update(changes)
    return type(model)(**data)


def make_catalog(ac_status=ReviewStatus.APPROVED):
    ac = AcceptanceCriterion(
        ac_id="AC-1",
        original_text="A saved value remains unchanged after reload.",
        normalized_statement="When a value is saved, the system shall preserve it after reload.",
        origin=Origin.EXPLICIT,
        review_status=ac_status,
        evidence=[
            EvidenceQuote(
                source_id="source-1",
                snapshot_path="sources/source-1.md",
                locator="line 1",
                quote="saved value remains unchanged",
            )
        ],
        **REVIEW,
    )
    return ACCatalog(
        kind="ac-catalog",
        schema_version="1.0",
        artifact_id="catalog-1",
        review_status=ReviewStatus.APPROVED,
        source_refs=["source-1"],
        acceptance_criteria=[ac],
        **REVIEW,
    )


def make_plan():
    return {
        "kind": "test-plan",
        "schema_version": "1.0",
        "artifact_id": "plan-1",
        "review_status": ReviewStatus.APPROVED,
        "source_refs": ["catalog-1"],
        "ac_catalog_ref": "catalog-1",
        "scope": "Verify saved values and derived results.",
        "risks": ["Derived result uses stale data."],
        "assumptions": [],
        "environments": ["verified-local"],
        "test_data": ["synthetic-input"],
        "target_available": False,
        "execution_setup_available": False,
        "implementation_blockers": ["No implementation target is configured."],
        "execution_blockers": ["No execution target is configured."],
        "scenarios": [
            {
                "scenario_id": "S-1",
                "ac_ids": ["AC-1"],
                "review_status": ReviewStatus.APPROVED,
                "risk_rationale": "A stale value would violate the approved persistence requirement.",
                "level": "component",
                "level_rationale": "The public component interface observes persistence without integration or E2E duplication.",
                "preconditions": ["A value exists."],
                "actions": ["Save and reload the value."],
                "expected_results": ["The saved value is unchanged."],
                "data_needs": ["synthetic-input"],
                "automation_target": "public interface",
                "disposition": "in_scope",
                **REVIEW,
            }
        ],
        "coverage_matrix": [{"ac_id": "AC-1", "scenario_ids": ["S-1"]}],
        **REVIEW,
    }


def make_executable_plan():
    from qa_ai_sdlc.contracts import TestPlan

    return TestPlan(
        **{
            **make_plan(),
            "target_available": True,
            "execution_setup_available": True,
            "implementation_blockers": [],
            "execution_blockers": [],
        }
    )


def make_manifest(plan_id="plan-1", scenario_id="S-1"):
    return Manifest(
        kind="test-manifest",
        schema_version="1.0",
        artifact_id="manifest-1",
        review_status=ReviewStatus.APPROVED,
        source_refs=[plan_id],
        execution_id="execution-1",
        test_plan_ref=plan_id,
        execution_status=ExecutionStatus.COMPLETED,
        runner_results_path="results/execution-1/junit.xml",
        tests=[
            ManifestTest(
                scenario_id=scenario_id,
                ac_ids=["AC-1"],
                test_file="implementation/tests/test_saved_value.py",
                test_node="test_saved_value",
                implementation_status=ImplementationStatus.IMPLEMENTED,
                implementation_ref="revision-1",
                result=Result.PASSED,
                evidence_paths=["results/execution-1/junit.xml"],
                acceptance_status=AcceptanceStatus.ACCEPTED,
                **REVIEW,
            )
        ],
        **REVIEW,
    )


def make_planning_index():
    return RunIndex(
        kind="run-index",
        schema_version="1.0",
        artifact_id="index-1",
        review_status=ReviewStatus.DRAFT,
        source_refs=["source-1"],
        run_id="run-1",
        source_inputs=[
            SourceInput(
                source_id="source-1",
                source_locator="https://example.invalid/source/1",
                snapshot_path="sources/source-1.md",
                redactions=[Redaction(location="line 2", redaction_type="credential")],
            )
        ],
        planning_only=True,
        implementation_blockers=["No implementation target is configured."],
        execution_blockers=["No execution target is configured."],
        artifacts=[
            IndexedArtifact(
                artifact_id="catalog-1", kind="ac-catalog", path="ac/ac-catalog.json"
            ),
            IndexedArtifact(
                artifact_id="plan-1", kind="test-plan", path="test-plan/test-plan.json"
            ),
            IndexedArtifact(
                artifact_id="guidance-1",
                kind="testing-guidance",
                path="test-plan/testing-guidance.md",
            ),
        ],
    )


def test_valid_traceability_chain_and_planning_index():
    catalog = make_catalog()
    plan = make_executable_plan()
    manifest = make_manifest()

    validate_ac_catalog(catalog, {"source-1": SNAPSHOT})
    validate_test_plan(plan, catalog)
    validate_test_manifest(manifest, plan, catalog)
    make_planning_index()


def test_canonical_json_is_sorted_indented_unicode_and_newline_terminated():
    ac = rebuild(make_catalog().acceptance_criteria[0], original_text="Café £")
    catalog = rebuild(
        make_catalog(), acceptance_criteria=[ac.model_dump(mode="python")]
    )
    rendered = canonical_json(catalog)

    assert rendered.endswith("\n") and not rendered.endswith("\n\n")
    assert rendered.startswith('{\n  "acceptance_criteria"')
    assert "Café £" in rendered
    assert list(json.loads(rendered)) == sorted(json.loads(rendered))
    assert json.loads(rendered)["acceptance_criteria"][0]["original_text"] == "Café £"


def test_review_metadata_and_transitions_are_explicit():
    with pytest.raises(ValidationError, match="reviewed_by"):
        rebuild(make_catalog(), reviewed_by=None, reviewed_at=None)

    validate_review_transition(ReviewStatus.DRAFT, ReviewStatus.APPROVED)
    validate_review_transition(ReviewStatus.REJECTED, ReviewStatus.DRAFT)
    validate_review_transition(ReviewStatus.APPROVED, ReviewStatus.SUPERSEDED)
    with pytest.raises(ValueError, match="invalid review transition"):
        validate_review_transition(ReviewStatus.APPROVED, ReviewStatus.DRAFT)
    with pytest.raises(ValueError, match="invalid review transition"):
        validate_review_transition(ReviewStatus.SUPERSEDED, ReviewStatus.APPROVED)


def test_material_edit_uses_a_new_draft_successor():
    previous = rebuild(make_catalog(), review_status=ReviewStatus.SUPERSEDED)
    successor = rebuild(
        previous,
        artifact_id="catalog-2",
        review_status=ReviewStatus.DRAFT,
        supersedes="catalog-1",
        reviewed_by=None,
        reviewed_at=None,
    )

    validate_supersession(previous, successor)
    with pytest.raises(ValueError, match="supersede itself"):
        validate_supersession(previous, rebuild(successor, artifact_id="catalog-1", supersedes="catalog-1"))


def test_inferred_and_approved_ac_invariants():
    with pytest.raises(ValidationError, match="inference_rationale"):
        rebuild(make_catalog().acceptance_criteria[0], origin=Origin.INFERRED)
    with pytest.raises(ValidationError, match="require evidence"):
        rebuild(make_catalog().acceptance_criteria[0], evidence=[])
    approved = rebuild(
        make_catalog().acceptance_criteria[0], open_questions=["Unresolved?"]
    )
    assert approved.review_status is ReviewStatus.APPROVED
    assert approved.open_questions == ["Unresolved?"]
    catalog = rebuild(make_catalog(), open_questions=["Catalog-level question?"])
    assert catalog.review_status is ReviewStatus.APPROVED
    assert catalog.open_questions == ["Catalog-level question?"]


def test_exact_quotation_must_match_sanitized_snapshot():
    catalog = make_catalog()
    with pytest.raises(ValueError, match="quotation does not match"):
        validate_ac_catalog(catalog, {"source-1": "Different text."})
    with pytest.raises(ValueError, match="missing snapshot"):
        validate_ac_catalog(catalog, {})


def test_test_plan_requires_approved_acs_and_complete_coverage():
    from qa_ai_sdlc.contracts import TestPlan

    with pytest.raises(ValueError, match="linked AC is not approved"):
        validate_test_plan(TestPlan(**make_plan()), make_catalog(ReviewStatus.REJECTED))

    data = make_plan()
    data["coverage_matrix"] = []
    with pytest.raises(ValueError, match="every approved AC"):
        validate_test_plan(TestPlan(**data), make_catalog())


def test_no_target_plan_requires_blockers_and_fixed_guidance_location():
    from qa_ai_sdlc.contracts import TestPlan

    data = make_plan()
    data["implementation_blockers"] = []
    with pytest.raises(ValidationError, match="implementation blocker"):
        TestPlan(**data)

    data = make_plan()
    data["testing_guidance_path"] = "implementation/testing-guidance.md"
    with pytest.raises(ValidationError):
        TestPlan(**data)


def test_manifest_requires_target_setup_and_real_execution_for_acceptance():
    from qa_ai_sdlc.contracts import TestPlan

    with pytest.raises(ValueError, match="available target"):
        validate_test_manifest(make_manifest(), TestPlan(**make_plan()), make_catalog())

    manifest = make_manifest()
    test = manifest.tests[0]
    with pytest.raises(ValidationError, match="passed or failed"):
        rebuild(test, result=Result.NOT_RUN, explanation="Collection failed.")
    with pytest.raises(ValidationError, match="execution evidence"):
        rebuild(test, evidence_paths=[])


def test_excluded_scenario_is_not_implementation_eligible():
    from qa_ai_sdlc.contracts import TestPlan

    data = make_plan()
    data["target_available"] = True
    data["execution_setup_available"] = True
    data["implementation_blockers"] = []
    data["execution_blockers"] = []
    data["scenarios"].append(
        {
            **data["scenarios"][0],
            "scenario_id": "S-2",
            "disposition": ScenarioDisposition.EXCLUDED,
            "disposition_rationale": "Covered by S-1.",
        }
    )
    plan = TestPlan(**data)
    validate_test_plan(plan, make_catalog())
    with pytest.raises(ValueError, match="not implementation-eligible"):
        validate_test_manifest(make_manifest(scenario_id="S-2"), plan, make_catalog())


def test_collection_failure_preserves_not_run_visibility():
    manifest = rebuild(
        make_manifest(),
        review_status=ReviewStatus.DRAFT,
        reviewed_by=None,
        reviewed_at=None,
        execution_status=ExecutionStatus.COLLECTION_FAILED,
        runner_results_path=None,
        tests=[
            rebuild(
                make_manifest().tests[0],
                result=Result.NOT_RUN,
                explanation="Collection failed before execution.",
                evidence_paths=[],
                acceptance_status=AcceptanceStatus.PENDING,
                reviewed_by=None,
                reviewed_at=None,
            ).model_dump(mode="python")
        ],
    )
    assert manifest.tests[0].result is Result.NOT_RUN


def test_planning_only_index_enforces_blockers_guidance_and_no_execution():
    index = make_planning_index()
    with pytest.raises(ValidationError, match="testing guidance"):
        rebuild(index, artifacts=index.artifacts[:2])
    with pytest.raises(ValidationError, match="cannot contain executions"):
        rebuild(
            index,
            executions=[
                ExecutionRecord(
                    execution_id="execution-1",
                    manifest_path="results/execution-1/test-manifest.json",
                ).model_dump(mode="python")
            ],
        )
    with pytest.raises(ValidationError, match="implementation or results"):
        rebuild(
            index,
            artifacts=[
                *index.artifacts,
                IndexedArtifact(
                    artifact_id="test-1",
                    kind="test-code",
                    path="implementation/tests/test_example.py",
                ).model_dump(mode="python"),
            ],
        )


def test_paths_and_index_metadata_cannot_smuggle_unsafe_or_duplicate_state():
    with pytest.raises(ValidationError):
        IndexedArtifact(artifact_id="a", kind="k", path="../outside")
    with pytest.raises(ValidationError):
        IndexedArtifact(artifact_id="a", kind="k", path="/absolute")
    with pytest.raises(ValidationError):
        IndexedArtifact.model_validate(
            {"artifact_id": "a", "kind": "k", "path": "ac/a.json", "review_status": "approved"}
        )
    with pytest.raises(ValidationError):
        Redaction.model_validate(
            {"location": "line 1", "redaction_type": "token", "value": "do-not-retain"}
        )


def test_execution_records_are_scoped_to_their_execution_id():
    with pytest.raises(ValidationError, match="execution directory"):
        ExecutionRecord(
            execution_id="execution-2",
            manifest_path="results/execution-1/test-manifest.json",
        )
