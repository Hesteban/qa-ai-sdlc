"""Minimal deterministic pytest JUnit XML to test-manifest conversion.

Reads one JUnit report and produces contract-valid draft manifests; no parsing
of non-JUnit runner formats and no execution itself.
"""

from pathlib import Path
from xml.etree import ElementTree

from .contracts import (
    ExecutionStatus,
    ImplementationStatus,
    ManifestTest,
    ReviewStatus,
    TestManifest,
    TestResult,
)


def _outcome(case: ElementTree.Element) -> tuple[TestResult, str | None, str | None]:
    for tag, result, classification in (
        ("error", TestResult.ERROR, "execution_error"),
        ("failure", TestResult.FAILED, "test_failure"),
        ("skipped", TestResult.SKIPPED, None),
    ):
        detail = case.find(tag)
        if detail is not None:
            explanation = detail.get("message") or f"Runner reported {tag}."
            return result, classification, explanation
    return TestResult.PASSED, None, None


def manifest_from_junit(
    junit_path: str | Path,
    *,
    execution_id: str,
    test_plan_ref: str,
    test_file: str,
    scenario_id: str,
    ac_ids: list[str],
    implementation_ref: str,
) -> TestManifest:
    """Read one pytest-file JUnit report into a draft manifest with pending acceptance.

    Preserves pass/fail/error/skip outcomes and writes no files; malformed XML or invalid
    mappings raise the underlying parse or validation error.
    """
    root = ElementTree.parse(junit_path).getroot()
    results_path = f"results/{execution_id}/junit.xml"
    tests = []
    for case in root.findall(".//testcase"):
        result, classification, explanation = _outcome(case)
        tests.append(
            ManifestTest(
                scenario_id=scenario_id,
                ac_ids=ac_ids,
                test_file=test_file,
                test_node=f"{test_file}::{case.attrib['name']}",
                implementation_status=ImplementationStatus.IMPLEMENTED,
                implementation_ref=implementation_ref,
                result=result,
                failure_classification=classification,
                explanation=explanation,
                evidence_paths=[results_path],
            )
        )
    return TestManifest(
        kind="test-manifest",
        schema_version="1.0",
        artifact_id=f"test-manifest-{execution_id}",
        review_status=ReviewStatus.DRAFT,
        source_refs=[test_plan_ref],
        execution_id=execution_id,
        test_plan_ref=test_plan_ref,
        execution_status=ExecutionStatus.COMPLETED,
        runner_results_path=results_path,
        tests=tests,
    )
