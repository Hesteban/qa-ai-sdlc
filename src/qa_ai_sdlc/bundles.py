"""Deterministic filesystem inventory and derived human status for QA bundles.

Owns run-index ordering, bundle completeness checks, and generated run-status
navigation. Artifact contract invariants remain in ``contracts``.
"""

import json
from collections.abc import Sequence
from pathlib import Path

from .contracts import (
    ACCatalog,
    ReviewStatus,
    RunIndex,
    TestPlan,
    canonical_json,
    validate_test_plan,
)


def _indexed_paths(index: RunIndex) -> set[str]:
    return {
        index.human_index_path,
        *(source.snapshot_path for source in index.source_inputs if source.snapshot_path),
        *(artifact.path for artifact in index.artifacts),
        *(
            path
            for execution in index.executions
            for path in [
                execution.manifest_path,
                execution.runner_results_path,
                *execution.diagnostic_paths,
            ]
            if path is not None
        ),
    }


def validate_bundle(bundle_root: str | Path, index: RunIndex) -> list[str]:
    """Inspect bundle completeness without modifying files.

    Reports sorted bundle-relative errors for missing or unlisted files and forbidden
    planning-only directories.
    """
    root = Path(bundle_root)
    indexed = _indexed_paths(index)
    present = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file()
    }
    present.discard("run-index.json")

    errors = [f"missing: {path}" for path in sorted(indexed - present)]
    errors.extend(f"unlisted: {path}" for path in sorted(present - indexed))
    if index.planning_only:
        errors.extend(
            f"planning-only directory must be absent: {name}"
            for name in ("implementation", "results")
            if (root / name).exists()
        )
    return sorted(errors)


def index_bundle(bundle_root: str | Path, index: RunIndex) -> RunIndex:
    """Validate, deterministically order, and write ``run-index.json`` without touching any other bundle file.

    Raises ``ValueError`` on validation failure without writing or changing any files.
    """
    root = Path(bundle_root)
    normalized = index.model_copy(
        update={
            "source_inputs": sorted(index.source_inputs, key=lambda source: source.source_id),
            "artifacts": sorted(index.artifacts, key=lambda artifact: artifact.path),
            "executions": [
                execution.model_copy(
                    update={"diagnostic_paths": sorted(execution.diagnostic_paths)}
                )
                for execution in sorted(index.executions, key=lambda item: item.execution_id)
            ],
        }
    )
    errors = validate_bundle(root, normalized)
    if errors:
        raise ValueError("invalid bundle:\n" + "\n".join(errors))
    (root / "run-index.json").write_text(canonical_json(normalized), encoding="utf-8")
    return normalized


def _current_json(root: Path, index: RunIndex, kind: str, path: str) -> dict | None:
    if not any(artifact.kind == kind and artifact.path == path for artifact in index.artifacts):
        return None
    return json.loads((root / path).read_text(encoding="utf-8"))


def _workflow_status(
    catalog: ACCatalog | None,
    plan: TestPlan | None,
    implementation_blockers: Sequence[str],
) -> tuple[str, str]:
    if catalog is None:
        return "AC extraction", "Draft and validate an AC catalog from the selected sources."
    if catalog.review_status is ReviewStatus.DRAFT:
        return "Human Gate 1 — AC approval", "QA lead reviews the exact draft catalog and ACs."
    if catalog.review_status is ReviewStatus.REJECTED:
        return "AC rework", "Revise the rejected catalog through a new draft revision."
    if catalog.review_status is ReviewStatus.SUPERSEDED:
        return "AC successor required", "Select and validate a successor catalog before continuing."
    if plan is None:
        return "Test design", "Derive a draft test plan from the approved catalog."
    if plan.review_status is ReviewStatus.DRAFT:
        return "Human Gate 2 — test-plan approval", "QA lead reviews the exact draft plan and scenarios."
    if plan.review_status is ReviewStatus.REJECTED:
        return "Test-plan rework", "Revise the rejected plan through a new draft revision."
    if plan.review_status is ReviewStatus.SUPERSEDED:
        return "Test-plan successor required", "Approve a successor plan before implementation."
    if not plan.target_available:
        return "Planning-only stop", "Preserve the plan and guidance; later implementation requires a target and separate authorization."
    if implementation_blockers:
        return "Implementation blocked", "Resolve the recorded implementation blockers before continuing."
    return "Implementation readiness", "Only separately authorized Phase 4 work may implement approved in_scope scenarios."


def _inline(value: object) -> str:
    return str(value).replace("\r", " ").replace("\n", " ").replace("`", "\\`")


def _artifact_section(
    lines: list[str],
    title: str,
    artifact: ACCatalog | TestPlan | None,
    json_path: str,
    markdown_path: str,
    markdown_indexed: bool,
) -> None:
    lines.extend([f"## {title}", ""])
    if artifact is None:
        lines.extend(["Not created.", ""])
        return
    lines.extend(
        [
            f"- Artifact ID: `{_inline(artifact.artifact_id)}`",
            f"- Review status: `{artifact.review_status.value}`",
            f"- Canonical JSON: [{json_path}]({json_path})",
        ]
    )
    if markdown_indexed:
        lines.append(f"- Human review: [{markdown_path}]({markdown_path})")
    if artifact.reviewed_by is not None:
        lines.append(f"- Reviewed by: `{_inline(artifact.reviewed_by)}`")
    if artifact.reviewed_at is not None:
        lines.append(f"- Reviewed at: `{artifact.reviewed_at.isoformat()}`")
    lines.append("")


def _list_section(lines: list[str], title: str, items: Sequence[str]) -> None:
    lines.extend([f"## {title}", ""])
    if items:
        lines.extend(f"- {_inline(item)}" for item in items)
    else:
        lines.append("None.")
    lines.append("")


def render_run_index_markdown(bundle_root: str | Path, index: RunIndex) -> str:
    """Derive a human run-status view from current pre-implementation artifacts."""
    if index.executions or any(artifact.kind == "test-code" for artifact in index.artifacts):
        raise ValueError("derived run status currently supports source, AC, and test-plan stages only")
    root = Path(bundle_root)
    catalog_data = _current_json(root, index, "ac-catalog", "ac/ac-catalog.json")
    plan_data = _current_json(root, index, "test-plan", "test-plan/test-plan.json")
    catalog = ACCatalog.model_validate(catalog_data) if catalog_data is not None else None
    plan = TestPlan.model_validate(plan_data) if plan_data is not None else None
    if plan is not None:
        if catalog is None:
            raise ValueError("run status requires the plan's AC catalog")
        validate_test_plan(plan, catalog)

    implementation_blockers = list(
        dict.fromkeys(
            str(item)
            for item in [
                *index.implementation_blockers,
                *(plan.implementation_blockers if plan is not None else []),
            ]
        )
    )
    execution_blockers = list(
        dict.fromkeys(
            str(item)
            for item in [
                *index.execution_blockers,
                *(plan.execution_blockers if plan is not None else []),
            ]
        )
    )
    current_gate, next_action = _workflow_status(catalog, plan, implementation_blockers)
    if plan is not None:
        questions = plan.open_questions
    elif catalog is not None:
        questions = list(
            dict.fromkeys(
                [
                    *catalog.open_questions,
                    *(question for ac in catalog.acceptance_criteria for question in ac.open_questions),
                ]
            )
        )
    else:
        questions = []

    lines = [
        f"# QA run: {_inline(index.run_id)}",
        "",
        f"- Current gate: **{_inline(current_gate)}**",
        f"- Next action: {_inline(next_action)}",
        f"- Planning only: `{str(index.planning_only).lower()}`",
        "- This status is generated from canonical artifacts and is not an independent source of approval truth.",
        "",
    ]
    _artifact_section(
        lines,
        "AC catalog",
        catalog,
        "ac/ac-catalog.json",
        "ac/ac-catalog.md",
        any(artifact.path == "ac/ac-catalog.md" for artifact in index.artifacts),
    )
    _artifact_section(
        lines,
        "Test plan",
        plan,
        "test-plan/test-plan.json",
        "test-plan/test-plan.md",
        any(artifact.path == "test-plan/test-plan.md" for artifact in index.artifacts),
    )
    if plan is not None and any(
        artifact.path == "test-plan/testing-guidance.md" for artifact in index.artifacts
    ):
        lines.extend(
            [
                "- Testing guidance: [test-plan/testing-guidance.md](test-plan/testing-guidance.md)",
                "",
            ]
        )

    lines.extend(["## Sources", ""])
    if not index.source_inputs:
        lines.append("None.")
    for source in sorted(index.source_inputs, key=lambda item: item.source_id):
        if source.snapshot_path:
            lines.append(f"- `{_inline(source.source_id)}`: [{source.snapshot_path}]({source.snapshot_path})")
        else:
            lines.append(f"- `{_inline(source.source_id)}`: {_inline(source.source_locator)}")
    lines.append("")
    _list_section(lines, "Open questions", questions)
    _list_section(lines, "Implementation blockers", implementation_blockers)
    _list_section(lines, "Execution blockers", execution_blockers)
    return "\n".join(lines).rstrip() + "\n"


def refresh_run_index(bundle_root: str | Path, index: RunIndex) -> RunIndex:
    """Regenerate derived human status and canonical JSON after a run transition."""
    root = Path(bundle_root)
    missing_human_index = f"missing: {index.human_index_path}"
    errors = [
        error
        for error in validate_bundle(root, index)
        if error != missing_human_index
    ]
    if errors:
        raise ValueError("invalid bundle:\n" + "\n".join(errors))
    markdown = render_run_index_markdown(root, index)
    human_index = root / index.human_index_path
    human_index.parent.mkdir(parents=True, exist_ok=True)
    human_index.write_text(markdown, encoding="utf-8")
    return index_bundle(root, index)
