import json
from typing import Any

import pytest
from pydantic import ValidationError

from qa_ai_sdlc.ac_extract import write_ac_artifacts
from qa_ai_sdlc.bundles import (
    index_bundle,
    refresh_run_index,
    render_run_index_markdown,
    validate_bundle,
)
from qa_ai_sdlc.contracts import (
    ACCatalog,
    AcceptanceCriterion,
    EvidenceQuote,
    IndexedArtifact,
    Origin,
    ReviewStatus,
    RunIndex,
    SourceInput,
    TargetReference,
    TestPlan as Plan,
    canonical_json,
    validate_test_plan,
)
from qa_ai_sdlc.test_design import (
    plan_from_draft,
    render_test_plan_markdown,
    render_testing_guidance,
    write_test_plan_artifacts,
)

FIXTURE_REVIEW: dict[str, Any] = {
    "reviewed_by": "synthetic-test-fixture",
    "reviewed_at": "2026-03-01T00:00:00Z",
}
IMPLEMENTATION_BLOCKER = "No implementation target was supplied for this synthetic plan."
EXECUTION_BLOCKER = "No execution setup was supplied for this synthetic plan."


def make_catalog(*, catalog_status=ReviewStatus.APPROVED, ac_status=ReviewStatus.APPROVED, two_acs=False):
    review: dict[str, Any] = {} if catalog_status is ReviewStatus.DRAFT else FIXTURE_REVIEW
    ac_review: dict[str, Any] = {} if ac_status is ReviewStatus.DRAFT else FIXTURE_REVIEW
    criteria = [
        AcceptanceCriterion(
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
                    quote="saved value remains unchanged after reload",
                )
            ],
            open_questions=["What should happen when the save fails?"],
            **ac_review,
        )
    ]
    if two_acs:
        criteria.append(
            AcceptanceCriterion(
                ac_id="AC-2",
                original_text="A derived total uses saved values.",
                normalized_statement="The system shall derive the total from saved values.",
                origin=Origin.EXPLICIT,
                review_status=ac_status,
                evidence=[
                    EvidenceQuote(
                        source_id="source-1",
                        snapshot_path="sources/source-1.md",
                        locator="line 2",
                        quote="derived total uses saved values",
                    )
                ],
                **ac_review,
            )
        )
    return ACCatalog(
        kind="ac-catalog",
        schema_version="1.0",
        artifact_id="catalog-approved-1",
        review_status=catalog_status,
        source_refs=["source-1"],
        acceptance_criteria=criteria,
        open_questions=["Which environments are supported?"],
        **review,
    )


def draft_payload():
    return {
        "kind": "untrusted-kind",
        "schema_version": "untrusted-version",
        "artifact_id": "draft-supplied-plan-id",
        "review_status": "approved",
        "reviewed_by": "untrusted-draft",
        "reviewed_at": "2026-01-01T00:00:00Z",
        "source_refs": ["untrusted-catalog"],
        "ac_catalog_ref": "untrusted-catalog",
        "scope": "Verify saved values through the synthetic public interface.",
        "risks": ["A stale value could be displayed after reload."],
        "assumptions": ["All values and interfaces are synthetic."],
        "open_questions": ["What should happen during concurrent edits?"],
        "environments": [],
        "test_data": ["synthetic-value-Café-£"],
        "target_available": False,
        "execution_setup_available": False,
        "implementation_blockers": [IMPLEMENTATION_BLOCKER],
        "execution_blockers": [EXECUTION_BLOCKER],
        "scenarios": [
            {
                "scenario_id": "draft-scenario",
                "ac_ids": ["AC-1"],
                "review_status": "approved",
                "reviewed_by": "untrusted-draft",
                "reviewed_at": "2026-01-01T00:00:00Z",
                "risk_rationale": "A stale value would violate the approved persistence requirement.",
                "level": "component",
                "level_rationale": "The public component interface is sufficient; integration and E2E would duplicate the observation.",
                "preconditions": ["A synthetic value is available."],
                "actions": ["Save the value and reload it through the public interface."],
                "expected_results": ["The reload response shows the saved value Café."],
                "data_needs": ["synthetic-value-Café-£"],
                "automation_target": "synthetic public component interface",
                "disposition": "in_scope",
            }
        ],
        "coverage_matrix": [{"ac_id": "AC-1", "scenario_ids": ["draft-scenario"]}],
    }


def make_draft(catalog=None, payload=None):
    return plan_from_draft(catalog or make_catalog(), json.dumps(payload or draft_payload()))


def approve_catalog(catalog):
    data = catalog.model_dump(mode="python")
    data.update(review_status=ReviewStatus.APPROVED, **FIXTURE_REVIEW)
    data["acceptance_criteria"] = [
        {**ac, "review_status": ReviewStatus.APPROVED, **FIXTURE_REVIEW}
        for ac in data["acceptance_criteria"]
    ]
    return ACCatalog.model_validate(data)


def approve_plan(plan):
    data = plan.model_dump(mode="python")
    data.update(review_status=ReviewStatus.APPROVED, **FIXTURE_REVIEW)
    data["scenarios"] = [
        {**scenario, "review_status": ReviewStatus.APPROVED, **FIXTURE_REVIEW}
        for scenario in data["scenarios"]
    ]
    return Plan.model_validate(data)


def test_exact_approved_catalog_and_draft_only_generation():
    catalog = make_catalog()

    first = make_draft(catalog)
    second = make_draft(catalog)

    assert first == second
    assert first.artifact_id.startswith("test-plan-")
    assert first.artifact_id != "draft-supplied-plan-id"
    assert first.ac_catalog_ref == catalog.artifact_id
    assert first.source_refs == [catalog.artifact_id]
    assert first.review_status is ReviewStatus.DRAFT
    assert first.reviewed_by is None and first.reviewed_at is None
    scenario = first.scenarios[0]
    assert scenario.scenario_id.startswith("S-")
    assert scenario.scenario_id != "draft-scenario"
    assert scenario.review_status is ReviewStatus.DRAFT
    assert scenario.reviewed_by is None and scenario.reviewed_at is None
    assert first.coverage_matrix[0].scenario_ids == [scenario.scenario_id]
    assert first.open_questions == [
        "Which environments are supported?",
        "What should happen when the save fails?",
        "What should happen during concurrent edits?",
    ]
    validate_test_plan(first, catalog)

    wrong_reference = first.model_copy(update={"ac_catalog_ref": "another-catalog"})
    with pytest.raises(ValueError, match="exact approved AC catalog"):
        validate_test_plan(wrong_reference, catalog)


def test_draft_catalog_and_unapproved_scenario_acs_are_rejected():
    draft_catalog = make_catalog(
        catalog_status=ReviewStatus.DRAFT, ac_status=ReviewStatus.DRAFT
    )
    with pytest.raises(ValueError, match="approved AC catalog"):
        make_draft(draft_catalog)

    rejected_ac_catalog = make_catalog(ac_status=ReviewStatus.REJECTED)
    with pytest.raises(ValueError, match="linked AC is not approved"):
        make_draft(rejected_ac_catalog)


def test_complete_and_inconsistent_coverage_matrices():
    plan = make_draft()
    validate_test_plan(plan, make_catalog())

    payload = draft_payload()
    payload["coverage_matrix"] = []
    with pytest.raises(ValueError, match="every approved AC"):
        make_draft(payload=payload)

    payload = draft_payload()
    payload["coverage_matrix"][0]["ac_id"] = 1
    with pytest.raises(ValueError, match="string ac_id"):
        make_draft(payload=payload)

    additional = plan.scenarios[0].model_copy(update={"scenario_id": "S-additional"})
    inconsistent = plan.model_copy(update={"scenarios": [*plan.scenarios, additional]})
    with pytest.raises(ValueError, match="missing from coverage"):
        validate_test_plan(inconsistent, make_catalog())

    missing_scenario = plan.model_copy(
        update={"coverage_matrix": [plan.coverage_matrix[0].model_copy(update={"scenario_ids": ["S-unknown"]})]}
    )
    with pytest.raises(ValueError, match="non-in-scope scenario"):
        validate_test_plan(missing_scenario, make_catalog())


@pytest.mark.parametrize("disposition", ["excluded", "deferred"])
def test_excluded_and_deferred_scenarios_require_rationale(disposition):
    payload = draft_payload()
    payload["scenarios"][0]["disposition"] = disposition
    payload["coverage_matrix"] = [
        {"ac_id": "AC-1", "scenario_ids": [], "exclusion_rationale": "Not currently testable."}
    ]

    with pytest.raises(ValidationError, match="require rationale"):
        make_draft(payload=payload)


def test_deferred_scenario_and_coverage_exclusion_remain_explicit():
    payload = draft_payload()
    payload["scenarios"][0].update(
        disposition="deferred",
        disposition_rationale="Defer until the save-failure question is resolved.",
    )
    payload["coverage_matrix"] = [
        {
            "ac_id": "AC-1",
            "scenario_ids": [],
            "exclusion_rationale": "Excluded from in-scope coverage while behavior is unresolved.",
        }
    ]

    plan = make_draft(payload=payload)

    assert plan.scenarios[0].disposition.value == "deferred"
    assert plan.coverage_matrix[0].exclusion_rationale is not None
    validate_test_plan(plan, make_catalog())


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("expected_results", []),
        ("expected_results", ["   "]),
        ("data_needs", []),
    ],
)
def test_observable_results_and_explicit_data_needs_are_required(field, value):
    payload = draft_payload()
    payload["scenarios"][0][field] = value

    with pytest.raises(ValidationError):
        make_draft(payload=payload)


@pytest.mark.parametrize("level", ["component", "integration", "e2e"])
def test_level_selection_retains_risk_and_level_rationale(level):
    payload = draft_payload()
    payload["scenarios"][0]["level"] = level
    payload["scenarios"][0]["level_rationale"] = (
        f"The {level} level is the lowest effective supplied choice for this synthetic risk."
    )

    plan = make_draft(payload=payload)

    assert plan.scenarios[0].level.value == level
    assert level in plan.scenarios[0].level_rationale
    assert plan.scenarios[0].risk_rationale


@pytest.mark.parametrize("field", ["risk_rationale", "level_rationale"])
def test_risk_and_level_rationale_are_required(field):
    payload = draft_payload()
    del payload["scenarios"][0][field]

    with pytest.raises(ValidationError, match=field):
        make_draft(payload=payload)


def test_coverage_exclusion_cannot_conflict_with_in_scope_scenario():
    catalog = make_catalog(two_acs=True)
    payload = draft_payload()
    payload["coverage_matrix"].append(
        {
            "ac_id": "AC-2",
            "scenario_ids": [],
            "exclusion_rationale": "The derived total is covered indirectly and needs no duplicate scenario.",
        }
    )
    plan = make_draft(catalog, payload)
    validate_test_plan(plan, catalog)

    extra = plan.scenarios[0].model_copy(
        update={"scenario_id": "S-extra", "ac_ids": ["AC-2"]}
    )
    inconsistent = plan.model_copy(update={"scenarios": [*plan.scenarios, extra]})
    with pytest.raises(ValueError, match="excluded coverage cannot have an in-scope scenario"):
        validate_test_plan(inconsistent, catalog)


def write_index(root, plan, *, target_available):
    (root / "run-index.md").write_text("# Synthetic run index\n", encoding="utf-8")
    index = RunIndex(
        kind="run-index",
        schema_version="1.0",
        artifact_id="index-1",
        review_status=ReviewStatus.DRAFT,
        source_refs=[],
        run_id="synthetic-test-design",
        source_inputs=[],
        target=TargetReference(repository="example/synthetic", revision="a" * 40)
        if target_available
        else None,
        execution_setups=["synthetic-verified-local"] if target_available else [],
        planning_only=not target_available,
        implementation_blockers=plan.implementation_blockers,
        execution_blockers=plan.execution_blockers,
        artifacts=[
            IndexedArtifact(
                artifact_id=plan.artifact_id,
                kind="test-plan",
                path="test-plan/test-plan.json",
            ),
            IndexedArtifact(
                artifact_id=plan.artifact_id + "-markdown",
                kind="test-plan-rendering",
                path="test-plan/test-plan.md",
            ),
            IndexedArtifact(
                artifact_id=plan.artifact_id + "-guidance",
                kind="testing-guidance",
                path="test-plan/testing-guidance.md",
            ),
        ],
    )
    index_bundle(root, index)
    return index


@pytest.mark.parametrize("target_available", [False, True])
def test_target_available_and_planning_only_layouts(tmp_path, target_available):
    payload = draft_payload()
    if target_available:
        payload.update(
            target_available=True,
            execution_setup_available=True,
            implementation_blockers=[],
            execution_blockers=[],
            environments=["synthetic-verified-local"],
        )
    plan = make_draft(payload=payload)

    paths = write_test_plan_artifacts(plan, tmp_path)
    index = write_index(tmp_path, plan, target_available=target_available)

    assert [path.relative_to(tmp_path).as_posix() for path in paths] == [
        "test-plan/test-plan.json",
        "test-plan/test-plan.md",
        "test-plan/testing-guidance.md",
    ]
    assert validate_bundle(tmp_path, index) == []
    assert not (tmp_path / "implementation").exists()
    assert not (tmp_path / "results").exists()
    assert not list(tmp_path.rglob("test-manifest.json"))
    assert not list(tmp_path.rglob("test_*.py"))
    assert index.executions == []
    guidance = paths[2].read_text(encoding="utf-8")
    assert plan.artifact_id in guidance
    if target_available:
        assert "After Human Gate 2 and Phase 4 authorization" in guidance
    else:
        assert "Planning only" in guidance
        assert IMPLEMENTATION_BLOCKER in guidance
        assert EXECUTION_BLOCKER in guidance
        assert "Do not create `implementation/`, test manifests, or `results/`" in guidance


@pytest.mark.parametrize("field", ["implementation_blockers", "execution_blockers"])
def test_planning_only_blockers_are_required(field):
    payload = draft_payload()
    payload[field] = []

    with pytest.raises(ValidationError, match="blocker"):
        make_draft(payload=payload)


def test_canonical_json_and_markdown_are_generated_from_the_same_plan(tmp_path):
    plan = make_draft()
    canonical_before = canonical_json(plan)

    json_path, markdown_path, guidance_path = write_test_plan_artifacts(plan, tmp_path)

    assert json_path.read_bytes() == canonical_before.encode("utf-8")
    assert "Café" in canonical_before and "£" in canonical_before
    loaded = Plan.model_validate(json.loads(json_path.read_text(encoding="utf-8")))
    assert loaded == plan
    assert loaded.review_status is ReviewStatus.DRAFT
    assert markdown_path.read_text(encoding="utf-8") == render_test_plan_markdown(loaded)
    assert guidance_path.read_text(encoding="utf-8") == render_testing_guidance(loaded)
    markdown = markdown_path.read_text(encoding="utf-8")
    assert "Canonical source of truth: `test-plan/test-plan.json`" in markdown
    assert "The reload response shows the saved value Café." in markdown
    assert "## Coverage matrix" in markdown
    assert "untrusted-draft" not in markdown
    assert canonical_json(plan) == canonical_before


def test_markdown_renders_gherkin_friendly_steps_without_changing_json():
    payload = draft_payload()
    scenario = payload["scenarios"][0]
    scenario["preconditions"].append("The synthetic interface is ready.")
    scenario["actions"].append("Inspect the reloaded response.")
    scenario["expected_results"].append("No different value is exposed.")
    plan = make_draft(payload=payload)
    canonical_before = canonical_json(plan)

    markdown = render_test_plan_markdown(plan)

    assert "- **Given** A synthetic value is available." in markdown
    assert "- **And** The synthetic interface is ready." in markdown
    assert "- **When** Save the value and reload it through the public interface." in markdown
    assert "- **And** Inspect the reloaded response." in markdown
    assert "- **Then** The reload response shows the saved value Café." in markdown
    assert "- **And** No different value is exposed." in markdown
    assert "- **Then** The system shall" not in markdown
    assert plan.scenarios[0].preconditions == payload["scenarios"][0]["preconditions"]
    assert plan.scenarios[0].actions == payload["scenarios"][0]["actions"]
    assert plan.scenarios[0].expected_results == payload["scenarios"][0]["expected_results"]
    assert canonical_json(plan) == canonical_before


def test_human_approval_allows_open_questions_but_needs_approved_scenarios():
    catalog = make_catalog()
    plan = make_draft(catalog)
    data = plan.model_dump(mode="python")
    data.update(review_status=ReviewStatus.APPROVED, **FIXTURE_REVIEW)

    with pytest.raises(ValidationError, match="requires approved scenarios"):
        Plan.model_validate(data)

    approved = approve_plan(plan)
    validate_test_plan(approved, catalog)

    assert approved.review_status is ReviewStatus.APPROVED
    assert approved.open_questions
    assert all(
        scenario.review_status is ReviewStatus.APPROVED
        for scenario in approved.scenarios
    )


def make_status_index(catalog, plan=None, *, target_available=False, implementation_blockers=None):
    artifacts = [
        IndexedArtifact(
            artifact_id=catalog.artifact_id,
            kind="ac-catalog",
            path="ac/ac-catalog.json",
        ),
        IndexedArtifact(
            artifact_id=catalog.artifact_id + "-markdown",
            kind="ac-catalog-rendering",
            path="ac/ac-catalog.md",
        ),
    ]
    if plan is not None:
        artifacts.extend(
            [
                IndexedArtifact(
                    artifact_id=plan.artifact_id,
                    kind="test-plan",
                    path="test-plan/test-plan.json",
                ),
                IndexedArtifact(
                    artifact_id=plan.artifact_id + "-markdown",
                    kind="test-plan-rendering",
                    path="test-plan/test-plan.md",
                ),
                IndexedArtifact(
                    artifact_id=plan.artifact_id + "-guidance",
                    kind="testing-guidance",
                    path="test-plan/testing-guidance.md",
                ),
            ]
        )
    return RunIndex(
        kind="run-index",
        schema_version="1.0",
        artifact_id="status-index-1",
        review_status=ReviewStatus.DRAFT,
        source_refs=["source-1"],
        run_id="synthetic-status-run",
        source_inputs=[
            SourceInput(
                source_id="source-1",
                source_locator="https://example.invalid/sources/source-1",
                snapshot_path="sources/source-1.md",
            )
        ],
        target=TargetReference(repository="example/synthetic", revision="a" * 40)
        if target_available
        else None,
        execution_setups=["synthetic-verified-local"] if target_available else [],
        planning_only=not target_available,
        implementation_blockers=implementation_blockers
        if implementation_blockers is not None
        else (plan.implementation_blockers if plan is not None else [IMPLEMENTATION_BLOCKER]),
        execution_blockers=plan.execution_blockers if plan is not None else [EXECUTION_BLOCKER],
        artifacts=artifacts,
    )


def write_status_inputs(root, catalog, plan=None):
    source_path = root / "sources/source-1.md"
    source_path.parent.mkdir(parents=True, exist_ok=True)
    source_path.write_text(
        "A saved value remains unchanged after reload.\nA derived total uses saved values.\n",
        encoding="utf-8",
    )
    write_ac_artifacts(catalog, root)
    if plan is not None:
        write_test_plan_artifacts(plan, root)


def test_refresh_run_index_supports_disk_only_gate_transitions(tmp_path):
    catalog = make_catalog(
        catalog_status=ReviewStatus.DRAFT, ac_status=ReviewStatus.DRAFT
    )
    write_status_inputs(tmp_path, catalog)
    index = make_status_index(catalog)

    normalized = refresh_run_index(tmp_path, index)
    human_index = tmp_path / "run-index.md"
    json_index = tmp_path / "run-index.json"
    first_markdown = human_index.read_bytes()
    first_json = json_index.read_bytes()

    assert "Current gate: **Human Gate 1 — AC approval**" in first_markdown.decode()
    assert catalog.artifact_id in first_markdown.decode()
    assert "What should happen when the save fails?" in first_markdown.decode()
    assert not (tmp_path / "test-plan/testing-guidance.md").exists()
    assert validate_bundle(tmp_path, normalized) == []

    resumed = RunIndex.model_validate(json.loads(first_json))
    refresh_run_index(tmp_path, resumed)
    assert human_index.read_bytes() == first_markdown
    assert json_index.read_bytes() == first_json
    assert "current_gate" not in json.loads(first_json)

    approved_catalog = approve_catalog(catalog)
    write_ac_artifacts(approved_catalog, tmp_path)
    refresh_run_index(tmp_path, resumed)
    assert "Current gate: **Test design**" in human_index.read_text(encoding="utf-8")

    plan = make_draft(approved_catalog)
    write_test_plan_artifacts(plan, tmp_path)
    plan_index = make_status_index(approved_catalog, plan)
    normalized_plan_index = refresh_run_index(tmp_path, plan_index)
    markdown = human_index.read_text(encoding="utf-8")
    assert "Current gate: **Human Gate 2 — test-plan approval**" in markdown
    assert plan.artifact_id in markdown
    assert "[test-plan/testing-guidance.md](test-plan/testing-guidance.md)" in markdown
    assert validate_bundle(tmp_path, normalized_plan_index) == []

    approved_plan = approve_plan(plan)
    write_test_plan_artifacts(approved_plan, tmp_path)
    refresh_run_index(tmp_path, normalized_plan_index)
    markdown = human_index.read_text(encoding="utf-8")
    assert "Current gate: **Planning-only stop**" in markdown
    assert "Reviewed by: `synthetic-test-fixture`" in markdown
    assert IMPLEMENTATION_BLOCKER in markdown
    assert EXECUTION_BLOCKER in markdown


def test_run_status_covers_rework_target_readiness_and_external_blockers(tmp_path):
    catalog = make_catalog()
    payload = draft_payload()
    payload.update(
        target_available=True,
        execution_setup_available=True,
        implementation_blockers=[],
        execution_blockers=[],
        environments=["synthetic-verified-local"],
    )
    plan = make_draft(catalog, payload)
    write_status_inputs(tmp_path, catalog, plan)
    index = make_status_index(catalog, plan, target_available=True)
    normalized = refresh_run_index(tmp_path, index)
    human_index = tmp_path / "run-index.md"

    rejected_data = plan.model_dump(mode="python")
    rejected_data.update(review_status=ReviewStatus.REJECTED, **FIXTURE_REVIEW)
    rejected = Plan.model_validate(rejected_data)
    write_test_plan_artifacts(rejected, tmp_path)
    refresh_run_index(tmp_path, normalized)
    assert "Current gate: **Test-plan rework**" in human_index.read_text(encoding="utf-8")

    approved = approve_plan(plan)
    write_test_plan_artifacts(approved, tmp_path)
    refresh_run_index(tmp_path, normalized)
    assert "Current gate: **Implementation readiness**" in human_index.read_text(encoding="utf-8")

    blocked_index = make_status_index(
        catalog,
        approved,
        target_available=True,
        implementation_blockers=["Phase 4 authorization has not been recorded."],
    )
    refresh_run_index(tmp_path, blocked_index)
    markdown = human_index.read_text(encoding="utf-8")
    assert "Current gate: **Implementation blocked**" in markdown
    assert "Phase 4 authorization has not been recorded." in markdown


def test_run_status_marks_rejected_catalog_for_rework(tmp_path):
    catalog = make_catalog(
        catalog_status=ReviewStatus.DRAFT, ac_status=ReviewStatus.DRAFT
    )
    data = catalog.model_dump(mode="python")
    data.update(review_status=ReviewStatus.REJECTED, **FIXTURE_REVIEW)
    rejected = ACCatalog.model_validate(data)
    write_status_inputs(tmp_path, rejected)

    refresh_run_index(tmp_path, make_status_index(rejected))

    markdown = (tmp_path / "run-index.md").read_text(encoding="utf-8")
    assert "Current gate: **AC rework**" in markdown
    assert "Revise the rejected catalog through a new draft revision." in markdown


def test_run_status_rejects_implementation_inventory_instead_of_guessing(tmp_path):
    catalog = make_catalog()
    plan = make_draft(catalog)
    index = make_status_index(catalog, plan)
    code_index = index.model_copy(
        update={
            "artifacts": [
                *index.artifacts,
                IndexedArtifact(
                    artifact_id="future-test-code",
                    kind="test-code",
                    path="implementation/tests/test_future.py",
                ),
            ]
        }
    )

    with pytest.raises(ValueError, match="source, AC, and test-plan stages only"):
        render_run_index_markdown(tmp_path, code_index)
