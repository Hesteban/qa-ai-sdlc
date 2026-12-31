"""Deterministic validation and rendering for harness-authored test-plan drafts.

The agent harness performs semantic test design. This module handles stable identity,
draft review state, traceability validation, canonical JSON, and generated Markdown.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .contracts import (
    ACCatalog,
    ReviewStatus,
    ScenarioDisposition,
    TestPlan,
    canonical_json,
    validate_test_plan,
)

SCHEMA_VERSION = "1.0"


def _stable_scenario_id(scenario: dict[str, Any]) -> str:
    content = {
        key: value
        for key, value in scenario.items()
        if key not in {"scenario_id", "review_status", "reviewed_by", "reviewed_at"}
    }
    identity = json.dumps(content, ensure_ascii=False, sort_keys=True)
    return "S-" + hashlib.sha256(identity.encode("utf-8")).hexdigest()[:12].upper()


def plan_from_draft(catalog: ACCatalog, draft_json: str) -> TestPlan:
    """Convert untrusted harness draft JSON into a validated canonical draft plan."""
    if catalog.review_status is not ReviewStatus.APPROVED:
        raise ValueError("test design requires an approved AC catalog revision")

    data = json.loads(draft_json)
    if not isinstance(data, dict):
        raise ValueError("harness draft must be a JSON object")
    scenarios = data.get("scenarios")
    coverage = data.get("coverage_matrix")
    if not isinstance(scenarios, list) or not isinstance(coverage, list):
        raise ValueError("harness draft scenarios and coverage_matrix must be lists")

    data.update(
        kind="test-plan",
        schema_version=SCHEMA_VERSION,
        review_status=ReviewStatus.DRAFT,
        source_refs=[catalog.artifact_id],
        ac_catalog_ref=catalog.artifact_id,
        supersedes=None,
    )
    data.pop("artifact_id", None)
    data.pop("reviewed_by", None)
    data.pop("reviewed_at", None)

    scenario_id_map: dict[str, str] = {}
    for scenario in scenarios:
        if not isinstance(scenario, dict):
            raise ValueError("each scenario must be a JSON object")
        draft_id = scenario.get("scenario_id")
        if not isinstance(draft_id, str) or not draft_id.strip():
            raise ValueError("each draft scenario requires a non-empty scenario_id")
        if draft_id in scenario_id_map:
            raise ValueError("draft scenario IDs must be unique")
        scenario_id_map[draft_id] = _stable_scenario_id(scenario)
        scenario["scenario_id"] = scenario_id_map[draft_id]
        scenario["review_status"] = ReviewStatus.DRAFT
        scenario.pop("reviewed_by", None)
        scenario.pop("reviewed_at", None)

    for entry in coverage:
        if not isinstance(entry, dict) or not isinstance(entry.get("scenario_ids", []), list):
            raise ValueError("each coverage entry must be an object with scenario IDs")
        if not isinstance(entry.get("ac_id"), str):
            raise ValueError("each coverage entry requires a string ac_id")
        linked_ids = []
        for draft_id in entry.get("scenario_ids", []):
            if not isinstance(draft_id, str) or draft_id not in scenario_id_map:
                raise ValueError(f"coverage references an unknown draft scenario: {draft_id}")
            linked_ids.append(scenario_id_map[draft_id])
        entry["scenario_ids"] = linked_ids

    draft_questions = data.get("open_questions", [])
    if not isinstance(draft_questions, list) or any(
        not isinstance(question, str) for question in draft_questions
    ):
        raise ValueError("harness draft open_questions must be a list of strings")
    upstream_questions = [
        *catalog.open_questions,
        *(question for ac in catalog.acceptance_criteria for question in ac.open_questions),
    ]
    data["open_questions"] = list(dict.fromkeys([*upstream_questions, *draft_questions]))

    scenarios.sort(key=lambda scenario: scenario["scenario_id"])
    coverage.sort(key=lambda entry: entry.get("ac_id", ""))
    identity = json.dumps(data, ensure_ascii=False, sort_keys=True)
    data["artifact_id"] = "test-plan-" + hashlib.sha256(
        identity.encode("utf-8")
    ).hexdigest()[:16]

    plan = TestPlan.model_validate(data)
    validate_test_plan(plan, catalog)
    return plan


def _inline(value: object) -> str:
    return str(value).replace("\r", " ").replace("\n", " ").replace("`", "\\`")


def _section(lines: list[str], title: str, items: list[str]) -> None:
    lines.extend([f"## {title}", ""])
    if items:
        lines.extend(f"- {_inline(item)}" for item in items)
    else:
        lines.append("None.")
    lines.append("")


def render_test_plan_markdown(plan: TestPlan) -> str:
    """Render the canonical plan as Markdown without adding independent content."""
    lines = [
        "# Test plan",
        "",
        f"- Artifact ID: `{_inline(plan.artifact_id)}`",
        f"- Review status: `{plan.review_status.value}`",
        f"- Schema version: `{_inline(plan.schema_version)}`",
        f"- AC catalog revision: `{_inline(plan.ac_catalog_ref)}`",
        "- Canonical source of truth: `test-plan/test-plan.json`",
        f"- Target available: `{str(plan.target_available).lower()}`",
        f"- Execution setup available: `{str(plan.execution_setup_available).lower()}`",
        "",
        "## Scope",
        "",
        plan.scope,
        "",
    ]
    _section(lines, "Risks", plan.risks)
    _section(lines, "Assumptions", plan.assumptions)
    _section(lines, "Open questions", plan.open_questions)
    _section(lines, "Environments", plan.environments)
    _section(lines, "Test data", plan.test_data)
    _section(lines, "Implementation blockers", plan.implementation_blockers)
    _section(lines, "Execution blockers", plan.execution_blockers)

    lines.extend(["## Scenarios", ""])
    if not plan.scenarios:
        lines.extend(["No scenarios were drafted.", ""])
    for scenario in plan.scenarios:
        lines.extend(
            [
                f"### {_inline(scenario.scenario_id)}",
                "",
                f"- Review status: `{scenario.review_status.value}`",
                f"- Linked ACs: {', '.join(f'`{_inline(ac_id)}`' for ac_id in scenario.ac_ids)}",
                f"- Disposition: `{scenario.disposition.value}`",
                f"- Risk rationale: {_inline(scenario.risk_rationale)}",
                f"- Level: `{scenario.level.value}`",
                f"- Level rationale: {_inline(scenario.level_rationale)}",
                f"- Automation target: {_inline(scenario.automation_target)}",
            ]
        )
        if scenario.disposition_rationale is not None:
            lines.append(f"- Disposition rationale: {_inline(scenario.disposition_rationale)}")
        lines.append("")
        for title, items, keyword in (
            ("Preconditions", scenario.preconditions, "Given"),
            ("Actions", scenario.actions, "When"),
            ("Expected results", scenario.expected_results, "Then"),
        ):
            lines.extend([f"#### {title}", ""])
            if items:
                lines.extend(
                    f"- **{keyword if index == 0 else 'And'}** {_inline(item)}"
                    for index, item in enumerate(items)
                )
            else:
                lines.append("None.")
            lines.append("")
        lines.extend(["#### Data needs", ""])
        lines.extend(f"- {_inline(item)}" for item in scenario.data_needs)
        lines.append("")

    lines.extend(["## Coverage matrix", ""])
    if not plan.coverage_matrix:
        lines.extend(["No coverage entries were drafted.", ""])
    for entry in plan.coverage_matrix:
        lines.extend([f"### {_inline(entry.ac_id)}", ""])
        if entry.scenario_ids:
            lines.append(
                f"- Scenarios: {', '.join(f'`{_inline(item)}`' for item in entry.scenario_ids)}"
            )
        else:
            lines.append(f"- Exclusion rationale: {_inline(entry.exclusion_rationale)}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_testing_guidance(plan: TestPlan) -> str:
    """Generate the single testing-guidance view from the canonical plan."""
    lines = [
        "# Testing guidance",
        "",
        f"- Test-plan revision: `{_inline(plan.artifact_id)}`",
        f"- Review status: `{plan.review_status.value}`",
        "- Canonical source of truth: `test-plan/test-plan.json`",
        "- This file is generated guidance, not an independent approval or design artifact.",
        "",
        "## Readiness",
        "",
        f"- Target available: `{str(plan.target_available).lower()}`",
        f"- Execution setup available: `{str(plan.execution_setup_available).lower()}`",
    ]
    if plan.target_available:
        lines.append(
            "- After Human Gate 2 and Phase 4 authorization, implement only approved `in_scope` scenarios."
        )
    else:
        lines.extend(
            [
                "- Planning only: no implementation target is available.",
                "- Do not create `implementation/`, test manifests, or `results/` in this run.",
            ]
        )
    lines.append("")
    _section(lines, "Implementation blockers", plan.implementation_blockers)
    _section(lines, "Execution blockers", plan.execution_blockers)
    _section(lines, "Open questions", plan.open_questions)

    lines.extend(["## Scenario automation proposals", ""])
    eligible = [
        scenario
        for scenario in plan.scenarios
        if scenario.disposition is ScenarioDisposition.IN_SCOPE
    ]
    if not eligible:
        lines.extend(["No implementation-eligible scenarios.", ""])
    for scenario in eligible:
        lines.extend(
            [
                f"### {_inline(scenario.scenario_id)}",
                "",
                f"- Level: `{scenario.level.value}`",
                f"- Automation target: {_inline(scenario.automation_target)}",
                f"- Data needs: {', '.join(_inline(item) for item in scenario.data_needs)}",
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def write_test_plan_artifacts(
    plan: TestPlan, bundle_root: str | Path
) -> tuple[Path, Path, Path]:
    """Write canonical plan JSON and its two generated Markdown views."""
    root = Path(bundle_root) / "test-plan"
    root.mkdir(parents=True, exist_ok=True)
    json_path = root / "test-plan.json"
    markdown_path = root / "test-plan.md"
    guidance_path = root / "testing-guidance.md"
    json_path.write_bytes(canonical_json(plan).encode("utf-8"))
    markdown_path.write_bytes(render_test_plan_markdown(plan).encode("utf-8"))
    guidance_path.write_bytes(render_testing_guidance(plan).encode("utf-8"))
    return json_path, markdown_path, guidance_path
