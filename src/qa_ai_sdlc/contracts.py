"""Product-independent artifact contracts and deterministic validation invariants.

This module owns the canonical artifact models and traceability rules; it contains
no target-specific behavior and no filesystem access.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from enum import StrEnum
from pathlib import PurePosixPath
from typing import Annotated, ClassVar, Literal

from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

NonEmptyStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


def _relative_bundle_path(value: str) -> str:
    path = PurePosixPath(value)
    if not value or value.startswith(("/", "\\")) or "\\" in value:
        raise ValueError("bundle path must be a non-empty relative POSIX path")
    if path.is_absolute() or ".." in path.parts or "." in path.parts:
        raise ValueError("bundle path must not contain absolute or traversal segments")
    return value


BundlePath = Annotated[str, AfterValidator(_relative_bundle_path)]


class ContractModel(BaseModel):
    """Base model rejecting unknown fields so artifacts cannot smuggle extra state."""

    model_config = ConfigDict(extra="forbid")


class ReviewStatus(StrEnum):
    """Human-controlled review states; never set automatically by tooling."""
    DRAFT = "draft"
    APPROVED = "approved"
    REJECTED = "rejected"
    SUPERSEDED = "superseded"


class ReviewedModel(ContractModel):
    """Mixin requiring explicit reviewer identity and timestamp after human review."""
    reviewed_by: NonEmptyStr | None = None
    reviewed_at: AwareDatetime | None = None

    def _require_review_metadata(self, reviewed: bool) -> None:
        if reviewed and (self.reviewed_by is None or self.reviewed_at is None):
            raise ValueError("reviewed_by and reviewed_at are required after human review")


class Artifact(ReviewedModel):
    """Canonical revision header with identity, provenance, and human review state.

    Rejects mismatched concrete kinds, missing post-review metadata, and self-supersession.
    """
    expected_kind: ClassVar[str | None] = None

    kind: NonEmptyStr
    schema_version: NonEmptyStr
    artifact_id: NonEmptyStr
    review_status: ReviewStatus
    source_refs: list[NonEmptyStr] = Field(default_factory=list)
    supersedes: NonEmptyStr | None = None

    @model_validator(mode="after")
    def _validate_review(self):
        self._require_review_metadata(
            self.review_status
            in {ReviewStatus.APPROVED, ReviewStatus.REJECTED, ReviewStatus.SUPERSEDED}
        )
        if self.expected_kind is not None and self.kind != self.expected_kind:
            raise ValueError(f"kind must be {self.expected_kind}")
        if self.supersedes == self.artifact_id:
            raise ValueError("an artifact cannot supersede itself")
        return self


class Origin(StrEnum):
    """Whether an AC came directly from sources or was visibly inferred."""
    EXPLICIT = "explicit"
    INFERRED = "inferred"


class EvidenceQuote(ContractModel):
    """Exact evidence quotation tied to a retained sanitized snapshot."""
    source_id: NonEmptyStr
    snapshot_path: BundlePath
    locator: NonEmptyStr
    quote: Annotated[str, StringConstraints(min_length=1)]


class AcceptanceCriterion(ReviewedModel):
    """One AC with origin, evidence, and unresolved questions kept visible.

    Requires rationale for inferred ACs and evidence before approval. Open questions
    remain independent flags and do not determine approval.
    """
    ac_id: NonEmptyStr
    original_text: Annotated[str, StringConstraints(min_length=1)]
    normalized_statement: Annotated[str, StringConstraints(min_length=1)]
    origin: Origin
    review_status: ReviewStatus
    evidence: list[EvidenceQuote] = Field(default_factory=list)
    inference_rationale: NonEmptyStr | None = None
    open_questions: list[NonEmptyStr] = Field(default_factory=list)

    @model_validator(mode="after")
    def _validate_ac(self):
        self._require_review_metadata(
            self.review_status
            in {ReviewStatus.APPROVED, ReviewStatus.REJECTED, ReviewStatus.SUPERSEDED}
        )
        if self.origin is Origin.INFERRED and self.inference_rationale is None:
            raise ValueError("inferred ACs require inference_rationale")
        if self.review_status is ReviewStatus.APPROVED and not self.evidence:
            raise ValueError("approved ACs require evidence")
        return self


class ACCatalog(Artifact):
    """Catalog of ACs with unique IDs; approved catalogs reject draft or superseded entries."""
    expected_kind: ClassVar[str | None] = "ac-catalog"
    acceptance_criteria: list[AcceptanceCriterion]
    open_questions: list[NonEmptyStr] = Field(default_factory=list)

    @model_validator(mode="after")
    def _validate_catalog(self):
        ac_ids = [ac.ac_id for ac in self.acceptance_criteria]
        if len(ac_ids) != len(set(ac_ids)):
            raise ValueError("AC IDs must be unique")
        if self.review_status is ReviewStatus.APPROVED and any(
            ac.review_status in {ReviewStatus.DRAFT, ReviewStatus.SUPERSEDED}
            for ac in self.acceptance_criteria
        ):
            raise ValueError("an approved catalog cannot contain draft or superseded ACs")
        return self


class TestLevel(StrEnum):
    """Allowed functional test levels; the lowest effective level is preferred."""
    COMPONENT = "component"
    INTEGRATION = "integration"
    E2E = "e2e"


class ScenarioDisposition(StrEnum):
    """Whether a scenario is implementation-eligible or explicitly excluded/deferred."""
    IN_SCOPE = "in_scope"
    EXCLUDED = "excluded"
    DEFERRED = "deferred"


class Scenario(ReviewedModel):
    """One test scenario with AC links, risk/level rationale, and observable results.

    Rejects duplicate AC links and excluded or deferred scenarios without rationale.
    Scenario review metadata is owned by the test-plan gate, not a separate gate.
    """
    scenario_id: NonEmptyStr
    ac_ids: list[NonEmptyStr] = Field(min_length=1)
    review_status: ReviewStatus
    risk_rationale: NonEmptyStr
    level: TestLevel
    level_rationale: NonEmptyStr
    preconditions: list[NonEmptyStr] = Field(default_factory=list)
    actions: list[NonEmptyStr] = Field(min_length=1)
    expected_results: list[NonEmptyStr] = Field(min_length=1)
    data_needs: list[NonEmptyStr] = Field(min_length=1)
    automation_target: NonEmptyStr
    disposition: ScenarioDisposition
    disposition_rationale: NonEmptyStr | None = None

    @model_validator(mode="after")
    def _validate_scenario(self):
        self._require_review_metadata(
            self.review_status
            in {ReviewStatus.APPROVED, ReviewStatus.REJECTED, ReviewStatus.SUPERSEDED}
        )
        if len(self.ac_ids) != len(set(self.ac_ids)):
            raise ValueError("scenario AC IDs must be unique")
        if (
            self.disposition is not ScenarioDisposition.IN_SCOPE
            and self.disposition_rationale is None
        ):
            raise ValueError("excluded and deferred scenarios require rationale")
        return self


class CoverageEntry(ContractModel):
    """Coverage of one approved AC by scenarios or an exclusion.

    Requires exactly one of scenario links or exclusion rationale, with unique scenario IDs.
    """
    ac_id: NonEmptyStr
    scenario_ids: list[NonEmptyStr] = Field(default_factory=list)
    exclusion_rationale: NonEmptyStr | None = None

    @model_validator(mode="after")
    def _validate_coverage(self):
        if bool(self.scenario_ids) == bool(self.exclusion_rationale):
            raise ValueError("coverage requires either scenarios or exclusion rationale")
        if len(self.scenario_ids) != len(set(self.scenario_ids)):
            raise ValueError("coverage scenario IDs must be unique")
        return self


class TestPlan(Artifact):
    """Risk-based test plan supporting target-available and planning-only runs.

    Requires unique scenario and coverage IDs plus blockers for unavailable targets or setups.
    """
    expected_kind: ClassVar[str | None] = "test-plan"
    ac_catalog_ref: NonEmptyStr
    scope: NonEmptyStr
    risks: list[NonEmptyStr] = Field(default_factory=list)
    assumptions: list[NonEmptyStr] = Field(default_factory=list)
    open_questions: list[NonEmptyStr] = Field(default_factory=list)
    environments: list[NonEmptyStr] = Field(default_factory=list)
    test_data: list[NonEmptyStr] = Field(default_factory=list)
    target_available: bool
    execution_setup_available: bool
    implementation_blockers: list[NonEmptyStr] = Field(default_factory=list)
    execution_blockers: list[NonEmptyStr] = Field(default_factory=list)
    scenarios: list[Scenario]
    coverage_matrix: list[CoverageEntry]
    testing_guidance_path: Literal["test-plan/testing-guidance.md"] = (
        "test-plan/testing-guidance.md"
    )

    @model_validator(mode="after")
    def _validate_plan(self):
        scenario_ids = [scenario.scenario_id for scenario in self.scenarios]
        if len(scenario_ids) != len(set(scenario_ids)):
            raise ValueError("scenario IDs must be unique")
        coverage_ids = [entry.ac_id for entry in self.coverage_matrix]
        if len(coverage_ids) != len(set(coverage_ids)):
            raise ValueError("coverage AC IDs must be unique")
        if not self.target_available:
            if self.execution_setup_available:
                raise ValueError("execution setup cannot be available without a target")
            if not self.implementation_blockers:
                raise ValueError("a missing target requires an implementation blocker")
        if not self.execution_setup_available and not self.execution_blockers:
            raise ValueError("an unavailable execution setup requires a blocker")
        if self.review_status is ReviewStatus.APPROVED and any(
            scenario.review_status is not ReviewStatus.APPROVED
            for scenario in self.scenarios
        ):
            raise ValueError("an approved test plan requires approved scenarios")
        return self


class ImplementationStatus(StrEnum):
    """Whether test code was generated or remains blocked."""
    IMPLEMENTED = "implemented"
    BLOCKED = "blocked"


class TestResult(StrEnum):
    """Runner outcomes, with skips and non-runs kept visible."""
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    ERROR = "error"
    NOT_RUN = "not_run"


class AcceptanceStatus(StrEnum):
    """Per-test human acceptance state; default is pending."""
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


class ManifestTest(ReviewedModel):
    """One runner test mapped to its scenario, code revision, result, and evidence.

    Requires explanations for skips and non-runs, classified failures and errors, and
    execution evidence before acceptance.
    """
    scenario_id: NonEmptyStr
    ac_ids: list[NonEmptyStr] = Field(min_length=1)
    test_file: BundlePath
    test_node: NonEmptyStr
    implementation_status: ImplementationStatus
    implementation_ref: NonEmptyStr
    result: TestResult
    failure_classification: NonEmptyStr | None = None
    explanation: NonEmptyStr | None = None
    evidence_paths: list[BundlePath] = Field(default_factory=list)
    acceptance_status: AcceptanceStatus = AcceptanceStatus.PENDING

    @model_validator(mode="after")
    def _validate_test(self):
        self._require_review_metadata(
            self.acceptance_status
            in {AcceptanceStatus.ACCEPTED, AcceptanceStatus.REJECTED}
        )
        if len(self.ac_ids) != len(set(self.ac_ids)):
            raise ValueError("manifest test AC IDs must be unique")
        if self.result in {TestResult.FAILED, TestResult.ERROR} and (
            self.failure_classification is None or self.explanation is None
        ):
            raise ValueError("failed and error results require classification and explanation")
        if self.result in {TestResult.SKIPPED, TestResult.NOT_RUN} and self.explanation is None:
            raise ValueError("skipped and not_run results require explanation")
        if self.implementation_status is ImplementationStatus.BLOCKED and self.result is not TestResult.NOT_RUN:
            raise ValueError("blocked implementations must be not_run")
        if self.acceptance_status is AcceptanceStatus.ACCEPTED:
            if self.implementation_status is not ImplementationStatus.IMPLEMENTED:
                raise ValueError("accepted tests must be implemented")
            if self.result not in {TestResult.PASSED, TestResult.FAILED}:
                raise ValueError("accepted tests must have executed to a passed or failed result")
            if not self.evidence_paths:
                raise ValueError("accepted tests require execution evidence")
        return self


class ExecutionStatus(StrEnum):
    """Outcome of one execution attempt, including failed collection/execution."""
    COMPLETED = "completed"
    COLLECTION_FAILED = "collection_failed"
    EXECUTION_FAILED = "execution_failed"


class TestManifest(Artifact):
    """Immutable per-execution manifest linking tests to results and evidence.

    Requires unique test identities and outcome-appropriate evidence; collection failures
    leave every test not_run, and approved manifests reject pending acceptance.
    """
    expected_kind: ClassVar[str | None] = "test-manifest"
    execution_id: NonEmptyStr
    test_plan_ref: NonEmptyStr
    execution_status: ExecutionStatus
    runner_results_path: BundlePath | None = None
    diagnostic_paths: list[BundlePath] = Field(default_factory=list)
    tests: list[ManifestTest]

    @model_validator(mode="after")
    def _validate_manifest(self):
        identities = [(test.test_file, test.test_node) for test in self.tests]
        if len(identities) != len(set(identities)):
            raise ValueError("manifest test identities must be unique")
        if self.execution_status is ExecutionStatus.COLLECTION_FAILED and any(
            test.result is not TestResult.NOT_RUN for test in self.tests
        ):
            raise ValueError("collection failure leaves all tests not_run")
        if any(test.result is not TestResult.NOT_RUN for test in self.tests) and not self.runner_results_path:
            raise ValueError("executed tests require runner_results_path")
        if self.review_status is ReviewStatus.APPROVED and any(
            test.acceptance_status is AcceptanceStatus.PENDING for test in self.tests
        ):
            raise ValueError("an approved manifest cannot contain pending test acceptance")
        return self


class Redaction(ContractModel):
    """Non-secret redaction metadata; values themselves are never retained."""
    location: NonEmptyStr
    redaction_type: NonEmptyStr


class SourceInput(ContractModel):
    """A source identity with its sanitized snapshot and redaction metadata."""
    source_id: NonEmptyStr
    source_locator: NonEmptyStr
    snapshot_path: BundlePath | None = None
    redactions: list[Redaction] = Field(default_factory=list)


class IndexedArtifact(ContractModel):
    """Bundle inventory entry identifying one generated artifact revision."""
    artifact_id: NonEmptyStr
    kind: NonEmptyStr
    path: BundlePath


class TargetReference(ContractModel):
    """Non-secret identity and revision of the implementation target repository."""
    repository: NonEmptyStr
    revision: NonEmptyStr


class ExecutionRecord(ContractModel):
    """Index record for one preserved execution directory and its evidence paths.

    Rejects manifests or evidence outside ``results/<execution-id>/``.
    """
    execution_id: NonEmptyStr
    manifest_path: BundlePath
    runner_results_path: BundlePath | None = None
    diagnostic_paths: list[BundlePath] = Field(default_factory=list)

    @model_validator(mode="after")
    def _validate_execution_paths(self):
        prefix = f"results/{self.execution_id}/"
        if self.manifest_path != f"{prefix}test-manifest.json":
            raise ValueError("manifest_path must be in its execution directory")
        paths = [self.runner_results_path, *self.diagnostic_paths]
        if any(path is not None and not path.startswith(prefix) for path in paths):
            raise ValueError("execution evidence must be in its execution directory")
        return self


class RunIndex(Artifact):
    """Bundle inventory and navigation index; never a second source of approval truth.

    Rejects duplicate inventory IDs and paths, missing identity for target-available runs,
    and planning-only runs without blockers or with execution/implementation content.
    """
    expected_kind: ClassVar[str | None] = "run-index"
    run_id: NonEmptyStr
    source_inputs: list[SourceInput]
    target: TargetReference | None = None
    execution_setups: list[NonEmptyStr] = Field(default_factory=list)
    planning_only: bool
    implementation_blockers: list[NonEmptyStr] = Field(default_factory=list)
    execution_blockers: list[NonEmptyStr] = Field(default_factory=list)
    artifacts: list[IndexedArtifact]
    executions: list[ExecutionRecord] = Field(default_factory=list)
    human_index_path: BundlePath = "run-index.md"

    @model_validator(mode="after")
    def _validate_index(self):
        source_ids = [source.source_id for source in self.source_inputs]
        artifact_ids = [artifact.artifact_id for artifact in self.artifacts]
        artifact_paths = [artifact.path for artifact in self.artifacts]
        execution_ids = [execution.execution_id for execution in self.executions]
        for label, values in {
            "source": source_ids,
            "artifact": artifact_ids,
            "artifact path": artifact_paths,
            "execution": execution_ids,
        }.items():
            if len(values) != len(set(values)):
                raise ValueError(f"{label} IDs/paths must be unique")
        if any(source_id not in self.source_refs for source_id in source_ids):
            raise ValueError("source_refs must include every source input")
        if "run-index.json" in artifact_paths:
            raise ValueError("run index must not list itself as an artifact")
        if self.planning_only:
            if self.target is not None:
                raise ValueError("no-target planning-only run cannot have a target")
            if not self.implementation_blockers or not self.execution_blockers:
                raise ValueError("planning-only run requires implementation and execution blockers")
            if self.executions or self.execution_setups:
                raise ValueError("planning-only run cannot contain executions or used setups")
            has_test_plan = any(artifact.kind == "test-plan" for artifact in self.artifacts)
            if has_test_plan and "test-plan/testing-guidance.md" not in artifact_paths:
                raise ValueError("a planned run requires indexed testing guidance")
            if any(
                path.startswith(("implementation/", "results/"))
                for path in artifact_paths
            ):
                raise ValueError("planning-only run cannot contain implementation or results")
        elif self.target is None:
            raise ValueError("a target-available run requires target identity and revision")
        return self


_ALLOWED_TRANSITIONS = {
    ReviewStatus.DRAFT: {ReviewStatus.APPROVED, ReviewStatus.REJECTED},
    ReviewStatus.REJECTED: {ReviewStatus.DRAFT},
    ReviewStatus.APPROVED: {ReviewStatus.SUPERSEDED},
    ReviewStatus.SUPERSEDED: set(),
}


def validate_review_transition(previous: ReviewStatus, new: ReviewStatus) -> None:
    """Reject transitions outside the human-controlled review state machine."""
    if new not in _ALLOWED_TRANSITIONS[previous]:
        raise ValueError(f"invalid review transition: {previous} -> {new}")


def validate_supersession(previous: Artifact, successor: Artifact) -> None:
    """Require a superseded predecessor and a new same-kind draft successor linked by ``supersedes``; violations raise ``ValueError``."""
    if previous.review_status is not ReviewStatus.SUPERSEDED:
        raise ValueError("predecessor must be superseded")
    if successor.review_status is not ReviewStatus.DRAFT:
        raise ValueError("successor must start as draft")
    if successor.artifact_id == previous.artifact_id:
        raise ValueError("successor requires a new artifact ID")
    if successor.supersedes != previous.artifact_id:
        raise ValueError("successor must reference the predecessor")
    if successor.kind != previous.kind:
        raise ValueError("successor kind must match predecessor")


def validate_ac_catalog(catalog: ACCatalog, snapshot_texts: Mapping[str, str]) -> None:
    """Verify quotations against retained sanitized snapshots without filesystem access.

    Raises ``ValueError`` for undeclared sources, missing snapshots, or inexact quotations.
    """
    for ac in catalog.acceptance_criteria:
        for evidence in ac.evidence:
            if evidence.source_id not in catalog.source_refs:
                raise ValueError(f"{ac.ac_id}: evidence source is not in source_refs")
            snapshot = snapshot_texts.get(evidence.source_id)
            if snapshot is None:
                raise ValueError(f"{ac.ac_id}: missing snapshot for {evidence.source_id}")
            if evidence.quote not in snapshot:
                raise ValueError(f"{ac.ac_id}: quotation does not match sanitized snapshot")


def validate_test_plan(plan: TestPlan, catalog: ACCatalog) -> None:
    """Require an exact approved catalog reference, approved scenario ACs, and complete consistent coverage; violations raise ``ValueError``."""
    if catalog.review_status is not ReviewStatus.APPROVED:
        raise ValueError("test design requires an approved AC catalog revision")
    if plan.ac_catalog_ref != catalog.artifact_id or catalog.artifact_id not in plan.source_refs:
        raise ValueError("test plan must reference the exact approved AC catalog revision")

    criteria = {ac.ac_id: ac for ac in catalog.acceptance_criteria}
    scenarios = {scenario.scenario_id: scenario for scenario in plan.scenarios}
    coverage = {entry.ac_id: entry for entry in plan.coverage_matrix}
    approved_ids = {
        ac_id for ac_id, ac in criteria.items() if ac.review_status is ReviewStatus.APPROVED
    }

    for scenario in plan.scenarios:
        for ac_id in scenario.ac_ids:
            if ac_id not in approved_ids:
                raise ValueError(f"{scenario.scenario_id}: linked AC is not approved")

    if set(coverage) != approved_ids:
        raise ValueError("coverage must account for every approved AC and no others")

    for ac_id, entry in coverage.items():
        for scenario_id in entry.scenario_ids:
            scenario = scenarios.get(scenario_id)
            if scenario is None or scenario.disposition is not ScenarioDisposition.IN_SCOPE:
                raise ValueError(f"{ac_id}: coverage references a non-in-scope scenario")
            if ac_id not in scenario.ac_ids:
                raise ValueError(f"{ac_id}: coverage and scenario links disagree")
        if entry.exclusion_rationale and any(
            scenario.disposition is ScenarioDisposition.IN_SCOPE and ac_id in scenario.ac_ids
            for scenario in plan.scenarios
        ):
            raise ValueError(f"{ac_id}: excluded coverage cannot have an in-scope scenario")

    for scenario in plan.scenarios:
        if scenario.disposition is ScenarioDisposition.IN_SCOPE:
            for ac_id in scenario.ac_ids:
                if scenario.scenario_id not in coverage[ac_id].scenario_ids:
                    raise ValueError(f"{ac_id}: scenario is missing from coverage links")


def validate_test_manifest(manifest: TestManifest, plan: TestPlan, catalog: ACCatalog) -> None:
    """Validate scenario-to-code traceability against an approved executable plan chain.

    Raises ``ValueError`` for ineligible scenarios or AC links outside their scenario.
    """
    validate_test_plan(plan, catalog)
    if plan.review_status is not ReviewStatus.APPROVED:
        raise ValueError("implementation requires an approved test-plan revision")
    if not plan.target_available:
        raise ValueError("implementation requires an available target")
    if not plan.execution_setup_available:
        raise ValueError("execution requires a verified execution setup")
    if manifest.test_plan_ref != plan.artifact_id or plan.artifact_id not in manifest.source_refs:
        raise ValueError("manifest must reference the exact approved test-plan revision")

    scenarios = {scenario.scenario_id: scenario for scenario in plan.scenarios}
    for test in manifest.tests:
        scenario = scenarios.get(test.scenario_id)
        if scenario is None or scenario.disposition is not ScenarioDisposition.IN_SCOPE:
            raise ValueError(f"{test.test_node}: scenario is not implementation-eligible")
        if not set(test.ac_ids).issubset(scenario.ac_ids):
            raise ValueError(f"{test.test_node}: AC links exceed the scenario links")


def canonical_json(model: BaseModel) -> str:
    """Serialize canonical JSON with sorted keys, two-space indentation, direct Unicode, omitted nulls, and one trailing newline."""
    return json.dumps(
        model.model_dump(mode="json", exclude_none=True),
        ensure_ascii=False,
        sort_keys=True,
        indent=2,
    ) + "\n"
