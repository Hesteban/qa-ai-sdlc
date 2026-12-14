import json

from qa_ai_sdlc.contracts import TestManifest as Manifest
from qa_ai_sdlc.contracts import TestResult as Result
from qa_ai_sdlc.contracts import canonical_json
from qa_ai_sdlc.junit import manifest_from_junit


def test_junit_nodes_outcomes_skips_failures_and_errors_form_a_valid_manifest(tmp_path):
    junit = tmp_path / "junit.xml"
    junit.write_text(
        """<testsuite>
  <testcase classname="tests.e2e.test_example" name="test_pass" time="0.1" />
  <testcase classname="tests.e2e.test_example" name="test_skip"><skipped message="unsafe setup" /></testcase>
  <testcase classname="tests.e2e.test_example" name="test_failure"><failure message="expected value" /></testcase>
  <testcase classname="tests.e2e.test_example" name="test_error"><error message="runner crashed" /></testcase>
</testsuite>
""",
        encoding="utf-8",
    )

    manifest = manifest_from_junit(
        junit,
        execution_id="execution-1",
        test_plan_ref="plan-1",
        test_file="tests/e2e/test_example.py",
        scenario_id="S-1",
        ac_ids=["AC-1"],
        implementation_ref="a" * 40,
    )

    assert [test.result for test in manifest.tests] == [
        Result.PASSED,
        Result.SKIPPED,
        Result.FAILED,
        Result.ERROR,
    ]
    assert manifest.tests[0].test_node == "tests/e2e/test_example.py::test_pass"
    assert manifest.tests[1].explanation == "unsafe setup"
    assert manifest.tests[2].failure_classification == "test_failure"
    assert manifest.tests[3].failure_classification == "execution_error"
    assert manifest.review_status == "draft"
    assert all(test.acceptance_status == "pending" for test in manifest.tests)

    output = tmp_path / "test-manifest.json"
    output.write_text(canonical_json(manifest), encoding="utf-8")
    loaded = Manifest.model_validate(json.loads(output.read_text(encoding="utf-8")))
    assert loaded == manifest
