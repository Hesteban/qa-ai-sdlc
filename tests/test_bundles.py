import json

import pytest
from pydantic import ValidationError

from qa_ai_sdlc.bundles import index_bundle, validate_bundle
from qa_ai_sdlc.contracts import (
    ExecutionRecord,
    IndexedArtifact,
    RunIndex,
    SourceInput,
    TargetReference,
)


def make_index(*, planning_only=True):
    values = {
        "kind": "run-index",
        "schema_version": "1.0",
        "artifact_id": "index-1",
        "review_status": "draft",
        "source_refs": ["source-1"],
        "run_id": "run-1",
        "source_inputs": [
            SourceInput(
                source_id="source-1",
                source_locator="https://example.invalid/source/1",
                snapshot_path="sources/source-1.md",
            )
        ],
        "planning_only": planning_only,
        "artifacts": [
            IndexedArtifact(
                artifact_id="guidance-1",
                kind="testing-guidance",
                path="test-plan/testing-guidance.md",
            ),
            IndexedArtifact(
                artifact_id="catalog-1",
                kind="ac-catalog",
                path="ac/ac-catalog.json",
            ),
            IndexedArtifact(
                artifact_id="plan-1",
                kind="test-plan",
                path="test-plan/test-plan.json",
            ),
        ],
    }
    if planning_only:
        values.update(
            implementation_blockers=["No implementation target is configured."],
            execution_blockers=["No execution target is configured."],
        )
    else:
        values["target"] = TargetReference(
            repository="Hesteban/example", revision="a" * 40
        )
    return RunIndex(**values)


def add_base_files(root):
    for path in (
        "sources/source-1.md",
        "ac/ac-catalog.json",
        "test-plan/test-plan.json",
        "test-plan/testing-guidance.md",
        "run-index.md",
    ):
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            "{}\n" if target.suffix == ".json" else f"{path}\n", encoding="utf-8"
        )


def add_execution(root, execution_id):
    record = ExecutionRecord(
        execution_id=execution_id,
        manifest_path=f"results/{execution_id}/test-manifest.json",
        runner_results_path=f"results/{execution_id}/junit.xml",
    )
    for path in (record.manifest_path, record.runner_results_path):
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f"{execution_id}: {path}\n", encoding="utf-8")
    return record


def test_missing_and_unlisted_files_are_reported_with_relative_paths(tmp_path):
    add_base_files(tmp_path)
    (tmp_path / "test-plan/testing-guidance.md").unlink()
    (tmp_path / "ac/orphan.json").write_text("{}\n", encoding="utf-8")

    assert validate_bundle(tmp_path, make_index()) == [
        "missing: test-plan/testing-guidance.md",
        "unlisted: ac/orphan.json",
    ]


def test_index_order_and_serialization_are_deterministic(tmp_path):
    add_base_files(tmp_path)

    normalized = index_bundle(tmp_path, make_index())
    first = (tmp_path / "run-index.json").read_bytes()
    index_bundle(tmp_path, make_index())

    assert (tmp_path / "run-index.json").read_bytes() == first
    assert [artifact.path for artifact in normalized.artifacts] == [
        "ac/ac-catalog.json",
        "test-plan/test-plan.json",
        "test-plan/testing-guidance.md",
    ]
    payload = json.loads(first)
    assert payload["artifacts"][0]["path"] == "ac/ac-catalog.json"
    assert str(tmp_path) not in first.decode()


def test_rerun_preserves_prior_execution_files_and_indexes_all_attempts(tmp_path):
    add_base_files(tmp_path)
    first_execution = add_execution(tmp_path, "execution-1")
    first_index = index_bundle(
        tmp_path,
        make_index(planning_only=False).model_copy(
            update={"executions": [first_execution]}
        ),
    )
    preserved = {
        path: (tmp_path / path).read_bytes()
        for path in (
            first_execution.manifest_path,
            first_execution.runner_results_path,
        )
    }

    second_execution = add_execution(tmp_path, "execution-2")
    normalized = index_bundle(
        tmp_path,
        first_index.model_copy(
            update={"executions": [second_execution, first_execution]}
        ),
    )

    assert [item.execution_id for item in normalized.executions] == [
        "execution-1",
        "execution-2",
    ]
    assert all((tmp_path / path).read_bytes() == content for path, content in preserved.items())
    assert len(json.loads((tmp_path / "run-index.json").read_text())["executions"]) == 2


def test_planning_only_requires_blockers_and_no_execution_layout_or_claim(tmp_path):
    add_base_files(tmp_path)
    (tmp_path / "implementation").mkdir()
    (tmp_path / "results").mkdir()
    index = make_index()

    assert validate_bundle(tmp_path, index) == [
        "planning-only directory must be absent: implementation",
        "planning-only directory must be absent: results",
    ]
    with pytest.raises(ValueError, match="planning-only directory"):
        index_bundle(tmp_path, index)
    assert not (tmp_path / "run-index.json").exists()

    values = index.model_dump(mode="python")
    values["implementation_blockers"] = []
    with pytest.raises(ValidationError, match="implementation and execution blockers"):
        RunIndex(**values)

    values = index.model_dump(mode="python")
    values["executions"] = [
        ExecutionRecord(
            execution_id="execution-1",
            manifest_path="results/execution-1/test-manifest.json",
        ).model_dump(mode="python")
    ]
    with pytest.raises(ValidationError, match="cannot contain executions"):
        RunIndex(**values)

    values = index.model_dump(mode="python")
    values["execution_status"] = "completed"
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        RunIndex(**values)
