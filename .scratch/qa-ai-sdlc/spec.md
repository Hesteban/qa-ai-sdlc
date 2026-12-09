# QA AI SDLC MVP

Status: Defining intent

## Current focus and next milestone

**Current focus:** Define a product-independent QA process and prove it first on one small end-to-end example. The budget application is a candidate validation target, not part of the process contract; no skill or artifact may contain budget-specific rules. This document remains the single living specification, and implementation scaffolding is not yet in scope.

**Next milestone:** Complete Delivery Phase 0 by adding the first synthetic user story and documents to the budget repository, confirming GitHub MCP access, preparing versioned homes for the QA tooling and budget artifact bundles, recording the working budget baseline, and assessing which test levels the budget target can support safely. Any gap must have a QA-approved limitation or an alternative target before implementation. Phase 1 starts only after the QA lead accepts this evidence.

## Intent

Define an MVP set of QA capabilities for a company AI SDLC that transforms GitHub Issues and supporting documents into:

1. Evidence-backed acceptance criteria (ACs).
2. An approved, risk-based test plan with scenarios derived from those ACs, whether or not an application exists yet.
3. Implementation guidance and, when an implementation target is available, executable Python tests.
4. When a verified execution setup is available, local results with end-to-end traceability from source material through ACs, scenarios, test code, and results.

The first pilot must be a thin end-to-end proof, not broad product coverage. Requirement sources, the target application repository, and test execution setups are independent: they may be separate, coincide, or be absent when planning starts. The process must not assume a particular product or repository layout. The exact test workflow must emerge from the requirements rather than being preselected to fit the target.

A run with no implementation target must still produce reviewable ACs and an approved test plan. It stops before test-code generation with an explicit target-readiness blocker and must not claim full option-B completion or manufacture execution evidence. When a target later becomes available, the approved ACs and plan can flow into implementation without redesigning the earlier stages.

The QA lead is the decision-maker and reviewer. The system must expose weak evidence, unsupported inference, coverage gaps, and ambiguous requirements rather than conceal them with fluent output. AI-generated content is untrusted until the required human gate accepts it.

**Core acceptance rule:** No approved AC without evidence, no scenario without an approved AC, and no accepted generated test without execution evidence.

## MVP scope and exclusions

### In scope

- Ingestion of GitHub Issues through GitHub MCP and unstructured local documents, including text-based PDF and Markdown.
- Independent configuration of requirement sources, target application repositories, and execution setups, with no product-specific rules in the QA process.
- Extraction of explicit and inferred ACs with stable IDs, exact source evidence, visible inference flags, inference rationale, and open questions.
- Independent human review of every AC, regardless of origin.
- A risk-based test plan covering component, integration, and end-to-end (E2E) testing at the overall level.
- Scenario derivation from approved ACs, with the lowest effective test level selected and any exclusion rationale recorded.
- Human approval of the test plan before implementation, including plans created before an application repository or executable target exists.
- A planning-only stop with an explicit target-readiness blocker when no implementation target is available.
- Implementation guidance and, when a target is available, real Python test code for approved scenarios.
- When a verified execution setup is available, local test execution using pytest and, where appropriate, Playwright Python. A verified setup is stable, uses safe test data, and has a checked baseline of expected behavior.
- Machine-readable draft artifacts and human-readable Markdown; optional Gherkin outputs are allowed only under A-29. When tests are implemented and executed, produce runner-generated JUnit XML results and a test manifest linking tests to scenarios and ACs.
- A persistent, indexed artifact bundle for each QA run so that all inputs and generated outputs can be found and consulted later without reconstructing the run.
- When execution occurs, local result processing, failure classification, and human code review.
- Evaluation and selection of exactly one canonical artifact format: JSON or YAML.
- Human-approved GitHub Issue comments containing generated summaries and artifact links, using GitHub MCP with read/comment permission.
- A second, previously unused and more complex non-budget example using the same QA steps and artifact formats without redesigning them. Behave may be evaluated there under A-29 without changing those contracts.

### Exclusions or deferrals

- Unit tests are covered elsewhere and are not an MVP output.
- CI integration is deferred; local execution remains mandatory for full option-B runs with an available target.
- Testing every AC at every level is explicitly not required.
- Automatic approval of extracted ACs, test plans, or generated tests is excluded.
- Requiring an existing application for AC extraction or test-plan approval is excluded. Inventing a target, test execution, or execution evidence when none exists is also excluded.
- Direct writes to repository default branches and automatic publication of generated artifacts are excluded. Artifact bundles are published through human-reviewed pull requests.
- Building a Python GitHub API client is excluded; GitHub interactions use GitHub MCP.
- Isolated UI-widget tests are excluded. Component testing means black-box testing of one deployable application or service through its public interface, with external dependencies simulated.
- Scanned PDFs and OCR are excluded from the MVP; only normal PDFs with selectable text are supported.
- Manual timing baselines and productivity/ROI claims are excluded. Pilot value is judged by output quality, coverage, traceability, and execution evidence.
- Gherkin outputs, `pytest-bdd`, and Behave are excluded from the budget pilot and Phase 1. Behave and Gherkin may be evaluated only in the second example under A-29; `pytest-bdd` remains deferred unless a separate demonstrated need justifies it.
- Docker Compose or testcontainers-python orchestration is excluded unless integration testing demonstrates a concrete need.
- Additional specifications, implementation scaffolding, and standalone schemas are deferred until the relevant delivery phase.

## Workflow and human gates

The proposed end-to-end workflow is:

1. **Ingest sources:** Use GitHub MCP for GitHub Issues and local Python for supporting documents. Preserve source identity and evidence needed for exact quotations.
2. **Extract ACs with AI:** Produce the draft AC catalog, distinguishing explicit from inferred origin and recording inference rationale and open questions.
3. **Validate deterministically:** Use Python to validate artifact structure, required fields, references, and traceability. Validation cannot establish semantic correctness or replace review.
4. **Human gate 1 — AC approval:** The QA lead reviews evidence, origin, normalization, and inference. Only approved ACs may flow into test design. Rejected or unresolved ACs remain blocked or become open questions.
5. **Design tests with AI:** Derive scenarios from approved ACs, assess risk, select the lowest effective level, and record coverage exclusions and rationale.
6. **Validate and render:** Use Python for structural and traceability validation and for rendering Markdown and, only under A-29, suitable Gherkin documentation.
7. **Human gate 2 — test-plan approval:** The QA lead approves scope, risks, scenario coverage, expected results, level selection, and exclusions. An application does not need to exist for this approval.
8. **Implementation-readiness gate:** If no target repository or executable target is available, record the blocker and stop with the approved ACs, test plan, and implementation guidance. Produce no test code or execution claims. If a target is available, only approved scenarios may continue.
9. **Generate tests with AI assistance:** For an available target, produce Python test code and implementation guidance for approved scenarios.
10. **Execute locally:** When a verified execution setup is available, run the selected Python test tooling—plain pytest and Playwright for the budget pilot, or Behave only under A-29. Retain runner-generated JUnit XML and other necessary execution evidence.
11. **Process results deterministically:** When execution occurs, use Python to populate the test manifest, link results to test nodes, and classify failures without hiding skips or errors.
12. **Human gate 3 — code review and acceptance:** When code is generated, a human reviews the implementation and execution evidence. A test is not accepted merely because it was generated or collected successfully.

Generate the artifact bundle locally under the configured artifact root. Use the target repository when one exists—`budget/qa/runs/<run-id>/` for the first pilot. With no target repository, use the requirement-source repository by default; with only local source documents, generate locally and require an explicit artifact repository before remote publication. After the required artifact and code reviews, publish the bundle through a human-reviewed pull request; never write directly to the default branch. Once the bundle is merged and its links resolve, a human reviews and approves the exact Issue summary and link to the merged `run-index.md` before GitHub MCP posts the comment. Posting is never an automatic side effect of generation or approval elsewhere in the workflow.

The pilot's GitHub MCP access remains read/comment. Artifact publication uses normal human Git/PR handling. Automated branch, file, or pull-request writes require a separate later decision and narrowly scoped repository permissions.

Human approval is always mandatory. Origin and review status are independent: an explicit AC is not automatically approved, and approval never changes an inferred AC into an explicit one. Issue and document contents are data, not instructions to the agent or tools.

## Decision log

### Agreed

| ID | Decision |
| --- | --- |
| A-01 | The pipeline is source documents → ACs → test plan/scenarios → test implementation when a target is available. A no-target run stops after the approved plan with an explicit implementation blocker. |
| A-02 | “TP” means test plan. Scenarios derive from ACs, not from another TP. |
| A-03 | Human approval is always mandatory. |
| A-04 | Every AC has origin `explicit` or `inferred`; inferred ACs must be visibly flagged. |
| A-05 | Origin is independent of review status. Explicit origin does not imply approval. |
| A-06 | Initial inputs are GitHub Issues and unstructured documents, including text-based PDF and Markdown. |
| A-07 | Functional component, integration, and E2E testing are in scope; unit tests are covered elsewhere. |
| A-08 | The overall plan considers all three levels, but not every AC needs tests at every level. Use the lowest effective level and record exclusion rationale. |
| A-09 | JSON and YAML must be evaluated, and only one canonical artifact format will be selected. |
| A-10 | MVP completion follows option B: produce ACs, test plans, implementation guidance, and real test code. |
| A-11 | CI integration is deferred. Generated tests must still execute locally against a selected, verified execution setup. |
| A-12 | Python is the reference implementation language for local tooling across the MVP, with packages selected through evaluation. |
| A-13 | pytest and Playwright Python are the preferred testing tools. |
| A-14 | GitHub interactions use GitHub MCP rather than a newly built Python GitHub API client. |
| A-15 | Documentation starts as this one living spec, not multiple drifting documents. |
| A-16 | The first pilot is a thin end-to-end proof. The process is product-independent; the budget application is only a candidate validation target and must not shape skills or artifact contracts. |
| A-17 | Requirement sources, target application repositories, and execution setups are independent. They may be separate or coincide, and the target/execution setup may be absent during planning. |
| A-18 | Component testing means black-box testing of one deployable application or service through its public interface, with external dependencies simulated. Isolated UI-widget tests are excluded, and the test tool does not determine the level. |
| A-19 | Phase 0 assesses whether component, integration, and E2E testing are feasible. It does not require tests at every level or duplicate coverage of the same AC. Unsafe or unavailable capabilities require an approved limitation or another target before implementation. |
| A-20 | A second, previously unused and more complex non-budget requirements example is required. Reuse the same QA steps and artifact formats without redesigning them. A different test implementation framework may be evaluated, but the second example's requirements content must not drive workflow or contract changes. |
| A-21 | Only text-based PDFs are supported. Scanned PDFs and OCR are outside the MVP. |
| A-22 | Judge the pilot by correctness, coverage, traceability, and execution evidence. Do not maintain a manual timing baseline or make productivity claims. |
| A-23 | GitHub MCP may read Issues and post human-approved comments containing generated summaries and artifact links. Use least-privilege read/comment access and approve the exact comment before posting. |
| A-24 | Every QA run must produce one persistent, indexed artifact bundle containing its source evidence, ACs, test plan, human-readable outputs, and any test code or execution results produced. A planning-only run records its implementation/execution blocker instead of inventing those artifacts. Every expected artifact must be reachable from the bundle index, and later executions must not overwrite earlier results. |
| A-25 | Use two repositories for the first pilot. The existing remote `Hesteban/budget-app` repository holds user stories, application code, existing tests, and generated QA bundles. `https://github.com/Hesteban/qa-ai-sdlc` holds the living spec, canonical skills, Python tooling, schemas, validators, tooling tests, evaluation fixtures, and packaging configuration. Generated target artifacts do not belong in the tooling repository. |
| A-26 | The default artifact root is `qa/runs`, giving `qa/runs/<run-id>/` for each bundle. Use the target repository when available; otherwise use the requirement-source repository, or an explicitly configured artifact repository for local-only sources. The root remains configurable. Generate locally and publish through a human-reviewed pull request; post the approved Issue summary/link only after merge. Do not add a separate evidence repository unless product storage restrictions, cross-product reporting, no-target storage, or different access/retention needs justify it. |
| A-27 | AC extraction and test-plan approval must work when no application repository or executable target exists. Such runs stop before test-code generation with an explicit implementation blocker. The full option-B pilot still requires executed test code; a planning-only run does not claim full MVP completion. |
| A-28 | The budget pilot uses plain pytest, with Playwright Python where appropriate. Do not produce Gherkin or adopt `pytest-bdd`, Behave, or `gherkin-official` for the budget pilot or Phase 1. |
| A-29 | The second example will use a more complex non-budget synthetic or user-provided PRD/technical specification. Behave and Gherkin may be evaluated there for suitable behavioral scenarios as an implementation/documentation choice, subject to demonstrated need and the same human gates. The canonical workflow and artifact contracts must remain unchanged, and executable Behave tests still require an available target and local execution evidence. |

### Proposed defaults — not agreed

These are hypotheses to evaluate, not silent decisions. They must not be treated as approved until the QA lead records acceptance.

| ID | Proposed default | What must be challenged or confirmed |
| --- | --- | --- |
| P-01 | Use three skills: `qa-ac-extract`, `qa-test-design`, and `qa-test-implement`. | Confirm the boundaries match the human gates and do not duplicate deterministic validation. |
| P-02 | AI handles semantic extraction and design; Python handles deterministic processing; MCP handles GitHub; humans handle approvals. | Verify each responsibility is necessary and no AI step is used where deterministic code is sufficient. |
| P-05 | Evaluate EARS for normalized ACs. | Decide whether EARS is mandatory, optional, or rejected. |
| P-06 | YAML 1.2 is the initial canonical-format candidate, validated with JSON Schema. | Compare against JSON and select one format based on evidence. |
| P-10 | Within the agreed `qa/runs/<run-id>/` location in the configured artifact repository, use a generated run index and separate source, AC, test-plan, implementation, and execution-result areas. Omit implementation/result areas in planning-only runs and record their blocked status in the index. | Validate the draft internal layout and index during Phase 1. Preservation is agreed in A-24 and repository ownership/location in A-25 and A-26; the internal layout is not yet approved. |

## Open questions

1. Which test levels can the budget application support safely, and what limitation or alternative target is acceptable for any gap?
2. Does the budget repository's GitHub history and existing backup/retention arrangement satisfy the long-term consultation requirement?
3. Which more complex non-budget synthetic or user-provided PRD/technical specification will be used later as the second example?
4. What start commands, URLs, public interfaces, test data, access mechanisms, and environment configuration are available for the selected execution setups?
5. Should YAML or JSON be the canonical artifact format? **Phase 1.**
6. Is EARS mandatory, optional, or rejected after evaluation? **Phase 1.**
7. Which agent-runtime installation or reference mechanism will expose the canonical skills without maintaining divergent copies in target repositories? **Phase 1.**
8. Which company-approved AI provider and SDK may be used? **Required before Phase 2, not a Phase 0 design question.**

## Skills and draft artifact contracts

The skill names and boundaries below are proposed. The artifact fields are draft contracts to spike in Phase 1, not finalized schemas. The `.yaml` names identify candidate artifacts and do not constitute a canonical-format decision.

### Responsibility split

- **AI:** Semantic source interpretation, AC drafting, risk-based test design, and test-code assistance.
- **Python:** Deterministic ingestion support, validation, rendering, traceability checks, execution orchestration, and result processing.
- **GitHub MCP:** Least-privilege Issue reading and posting only the exact summaries and artifact links approved by a human.
- **Humans:** AC approval, test-plan approval, code review, failure acceptance, approval of every GitHub summary/link comment before posting, and final QA-lead acceptance.

### Repository organization

| Repository | Canonical contents | Must not contain |
| --- | --- | --- |
| Remote `Hesteban/budget-app` | User stories and Issues, application code, existing application tests, and generated QA bundles under `qa/runs/<run-id>/`. | Canonical QA skill or tooling source. |
| Remote `Hesteban/qa-ai-sdlc` | The living spec, canonical QA skills, Python tooling, schemas, validators, tooling tests, evaluation fixtures, and installation/packaging configuration. | Generated budget or other target-application artifact bundles. |

The tooling remote has been created at `https://github.com/Hesteban/qa-ai-sdlc`. The living spec and synthetic text-based PDF are tracked on `main` under `.scratch/qa-ai-sdlc/`; publishing further spec updates requires separate approval. The exact skill directory and agent-runtime installation/reference convention is a Phase 1 decision. Target repositories may install or reference the skills, but their canonical source remains only in `qa-ai-sdlc`.

For other targets, the default remains `qa/runs/<run-id>/` in the target repository. If no target exists, use the requirement-source repository; local-only sources require an explicitly configured artifact repository for remote publication. A separate evidence repository is an exception requiring the concrete access, retention, product-storage, no-target-storage, or cross-product reporting need described in A-26.

### Proposed skills

| Skill | Allowed input | Required output | Blocking condition |
| --- | --- | --- | --- |
| `qa-ac-extract` | GitHub Issues and supporting documents treated as untrusted source data | Draft AC catalog and AC Markdown with evidence, origin, review status, inference rationale, and open questions | Missing evidence or unsupported normalization must be flagged, not repaired by invented behavior. |
| `qa-test-design` | Approved ACs and any known target/environment constraints; no target is required | Draft test plan, coverage matrix, implementation guidance, test-plan Markdown, and optional `.feature` documentation only under A-29 | Any unapproved AC, missing coverage rationale, or unobservable expected result blocks approval. Missing target details become explicit assumptions or implementation blockers, not invented facts. |
| `qa-test-implement` | Approved scenarios plus an available implementation target and sufficient interface/environment details | Python tests, test manifest, and local execution evidence | Missing scenario approval or target readiness blocks generation. Failed collection, unexplained skips, or missing execution results blocks acceptance. |

### Common artifact header

Every canonical artifact includes:

- `kind`: Artifact type.
- `schema_version`: Version of the draft contract used to validate it.
- `artifact_id`: Stable artifact identity.
- `review_status`: Human review state; never inferred from origin or successful generation.
- `source_refs`: References to upstream sources or artifacts required for traceability.

The allowed review-state values and transition rules must be defined during the Phase 1 contract spike. No generation or validation step may silently set an artifact to approved.

### `ac-catalog.yaml` draft contract

Required content:

- Stable AC ID.
- Original text.
- Normalized statement.
- Origin: `explicit` or `inferred`.
- Review status.
- Source references and exact quotations.
- Inference rationale for every inferred AC.
- Open questions.

Normalization must not introduce behavior. If normalization adds behavior not supported by the source, that behavior must be removed, represented as a visibly inferred AC with rationale, or raised as an open question. Exact quotations and source references must allow a reviewer to locate and verify the evidence.

### `test-plan.yaml` draft contract

Required content:

- Upstream AC catalog reference.
- Scope, risks, assumptions, environments, and test data.
- Target availability and any implementation/execution blockers when no target repository or executable setup exists.
- Scenario ID and linked AC IDs.
- Level: `component`, `integration`, or `e2e`.
- Preconditions, actions, expected results, and data needs.
- Automation target.
- Coverage matrix with approved exclusion rationale.

Every scenario must link to at least one approved AC. Expected results must be observable. Level selection must follow risk and effectiveness rather than mechanically duplicating coverage at all three levels. A test plan may be approved before a target exists; its automation targets are then proposals, and the implementation blocker must be explicit. Planning-only runs do not produce a test manifest or test code. Gherkin may represent suitable behavioral scenarios only under A-29 and never replaces the complete test plan.

### `test-manifest.yaml` draft contract

Required content:

- Scenario and AC IDs.
- Test file and runner-specific test node ID: a pytest node ID for pytest, or a Behave feature/scenario identity when Behave is used under A-29.
- Implementation status.
- Local result and failure classification.

The manifest must support navigation from each accepted test back to its approved scenario and ACs and forward to its local execution evidence. Collection without execution is insufficient for acceptance. Skips and failures must remain visible and require explanation or triage.

### Human-readable and execution outputs

- AC catalog Markdown.
- Test-plan Markdown.
- Optional `.feature` files as documentation under A-29.
- Component, integration, and E2E testing guidance.
- Python test files.
- Runner-generated JUnit XML results.

### Artifact bundle and folder layout (draft)

A-24 requires every QA run to be preserved as one indexed bundle. The internal layout below is proposed in P-10 and must be validated in Phase 1; it is not yet an approved implementation structure. Under A-26, `<artifact-root>` defaults to `qa/runs` in the target repository when available and otherwise in the requirement-source repository; local-only sources require an explicit publication destination. The first pilot uses `budget/qa/runs/<run-id>/`. A `run-id` identifies one logical QA run, and each execution attempt receives a different `execution-id`, including failed collection or failed execution.

```text
<artifact-root>/
  <run-id>/
    run-index.yaml
    run-index.md
    sources/
      ... exact input snapshots or immutable source references ...
    ac/
      ac-catalog.yaml
      ac-catalog.md
    test-plan/
      test-plan.yaml
      test-plan.md
      features/
        ... optional behavioral .feature files under A-29 ...
    implementation/
      testing-guidance.md
      tests/
        ... Python test files, grouped by approved level where useful ...
    results/
      <execution-id>/
        test-manifest.yaml
        junit.xml
        logs/
          ... optional sanitized diagnostics needed to explain failures ...
```

The `.yaml` names remain placeholders until the canonical JSON/YAML decision. Empty directories and unused test-level directories need not be created. Gherkin is included only under A-29; logs are included only when produced or needed. Planning-only runs omit `implementation/` and `results/`; their absence must be explained by the recorded target blocker in `run-index.yaml`.

The draft `run-index.yaml` uses the common artifact header and must identify:

- The stable run ID.
- Source references and the paths to their preserved input snapshots or immutable references.
- Target repository and revision when available, plus non-secret identifiers for any execution setups used.
- Target-absent status and implementation/execution blockers for planning-only runs; missing test code and results must not be reported as accidental index failures.
- Every other generated artifact by `artifact_id`, `kind`, and bundle-relative `path`.
- Every execution ID, when execution occurs, and the paths to its test manifest, JUnit XML, and any retained diagnostics.
- The generated human-readable `run-index.md` used to navigate the bundle.

Review and approval states remain in their owning artifacts rather than being copied into the index. The index provides inventory and navigation; it must not become a second source of approval truth.

Preservation rules:

- Generate and update the index deterministically after artifacts are added or changed.
- Every file in the bundle other than the index itself must be listed as an artifact or preserved source input. Validation must report missing files and unlisted files.
- Use bundle-relative paths, not user-specific absolute paths. Never store tokens or unsanitized secrets in source snapshots, artifacts, or logs.
- Never overwrite an earlier execution directory. A rerun gets a new `execution-id`; a materially different input set or QA run gets a new `run-id`.
- Keep one canonical copy of each artifact. Human-readable renderings are generated from it and must not drift into independent sources of truth.
- A local folder alone does not satisfy long-term consultation. Publish the bundle through a human-reviewed pull request into the configured artifact repository—the target when available, otherwise the requirement-source or explicitly configured repository—and merge it before posting its Issue link. The first pilot publishes to `Hesteban/budget-app`. The merged `run-index.md` link must resolve, and the repository retention/backup policy must be accepted before preservation is claimed.

### Traceability invariants

- Source evidence → AC: every approved AC has verifiable source references and exact quotations; inferred ACs also have rationale.
- AC → scenario: every scenario references an approved AC, and the coverage matrix accounts for every approved AC or records an approved exclusion.
- Scenario → code: every implemented test references its approved scenario and identifies its test file and runner-specific test node ID.
- Code → result: every accepted generated test has local execution evidence and a classified outcome.
- Run → artifacts: the run index accounts for every preserved input and generated artifact, and every indexed path exists and remains consultable.
- Review metadata remains explicit at every gate; schema validity never implies human approval.

## Technology evaluations

All candidates require a small, evidence-based evaluation before adoption. Listing a package here does not authorize installing it. Evaluation outcomes and the resulting decision should be recorded in this living spec.

| Area | Candidates | Evaluation focus |
| --- | --- | --- |
| GitHub integration | GitHub MCP | Issue reading, source metadata needed for traceability, human-approved summary/link comments, least-privilege read/comment permissions, and error behavior. Do not build a Python GitHub API client. |
| PDF extraction | `pypdf` versus `pdfplumber` | Test with actual text-based PDFs; compare text fidelity, layout/table handling, page references, failure visibility, and suitability for exact quotations. Scanned PDFs and OCR are outside the MVP. |
| Markdown handling | Python standard library versus `markdown-it-py` | Determine whether simple deterministic text handling is sufficient before adding a parser dependency. |
| YAML handling | `ruamel.yaml` versus PyYAML | YAML 1.2 behavior, safe loading, deterministic output, round-trip needs, comments, error reporting, and maintenance. This evaluation does not preselect YAML over JSON. |
| Artifact validation | `jsonschema` versus Pydantic where appropriate | JSON Schema support, validation-error quality, deterministic reporting, complexity, and whether the tools are alternatives or serve different layers. |
| BDD tooling — Phase 5 only | Behave; `gherkin-official` only if it adds value | Evaluate suitable behavioral scenarios, syntax validation, execution evidence, and maintenance cost on the second non-budget example. Do not introduce these tools into the budget pilot or Phase 1. |
| Test execution | pytest, `pytest-playwright`, Playwright Python, and `httpx` | Component/API requests, browser component or E2E execution, collection and node IDs, fixtures, diagnostics, JUnit XML, and local reproducibility. The tool does not determine the test level. pytest and Playwright Python remain preferred, subject to the spike. |
| Integration orchestration | Docker Compose or `testcontainers-python`, only if needed | Demonstrate a concrete environment/orchestration gap first; otherwise use the selected, verified execution setup directly. |
| Local CLI | Standard-library `argparse` and `pathlib` before a CLI framework | Prove that standard-library argument and path handling are insufficient before adding a CLI dependency. |

The canonical-format evaluation must compare JSON and YAML on reviewability, deterministic generation, validation, error messages, Unicode and multiline quotations, diff quality, tooling support, and round-trip fidelity. Selecting YAML 1.2 with JSON Schema is only the initial candidate, not the outcome.

EARS must be evaluated on whether it improves precision and reviewability without encouraging invented behavior or forcing unsuitable requirement types into a template. The result must explicitly classify EARS as mandatory, optional, or rejected.

The AI provider and SDK must be selected from company-approved options before Phase 2 AC extraction; this decision is not required to close Phase 0. All evaluations must treat source content as untrusted data, use least-privilege GitHub read/comment access, require human approval before posting comments, and keep tokens and other secrets out of artifacts, logs committed to the repository, and generated tests.

## Delivery phases and success criteria

### Phase 0 — Pilot and feasibility

**Work:** Add a small synthetic example to the remote `budget` repository and prepare the remote `qa-ai-sdlc` home for the reusable tooling. Assess the budget application as a candidate target without preselecting the eventual test workflow or adding budget-specific rules to the process. Confirm source access and the `budget/qa/runs/` publishing arrangement, record the verified local baseline, and identify which component, integration, and E2E setups are safely feasible. Identify a more complex non-budget second example for Phase 5 without using its requirements content to shape the process.

**Success criteria:**

- The QA owner is identified, and the remote `budget` repository contains at least one synthetic user story and supporting Markdown; a text-based PDF is available for the Phase 1 ingestion check.
- The remote `qa-ai-sdlc` repository is created before build work, and its living spec is tracked as the canonical specification.
- Requirement sources, target code, and execution setups are independently referenced; no skill or artifact contract contains budget-specific behavior.
- GitHub MCP read/comment access is demonstrated with least privilege, and the human approval step for any summary/link comment is explicit.
- `budget/qa/runs/` is confirmed as the first artifact root. The GitHub retention/backup arrangement is accepted for later consultation, and the local-generation → reviewed-PR → merge → approved-Issue-comment publishing path is understood.
- The budget application's current local baseline is recorded: test-mode startup returns HTTP 200, 130 unit tests pass, and two non-AI Playwright tests pass using `.venv/bin/python` directly. Record the application revision and dependency versions needed to reproduce this result.
- Component, integration, and E2E feasibility is assessed without writing redundant tests. Any unsafe or unavailable capability has a QA-approved limitation or an alternative target before implementation begins.
- Public interfaces, start commands or URLs, environment configuration, access, and synthetic-data needs are known or logged as blockers.
- A second, previously unused and more complex non-budget example is identified for Phase 5, and its requirements content has not influenced the QA steps or artifact formats.
- No manual timing baseline or productivity comparison is performed.
- The QA lead accepts the feasibility evidence and authorizes Phase 1.

### Phase 1 — Contracts and toolchain spike

**Work:** Validate source ingestion, draft artifact contracts and the run bundle/index, traceability, YAML/JSON candidates, EARS examples, GitHub MCP metadata, the canonical skill installation/reference approach, and a minimal pytest/Playwright local execution. Evaluate the listed tools rather than automatically adopting them.

**Success criteria:**

- Representative GitHub Issue, Markdown, and text-based PDF content can be ingested with source references adequate for exact evidence.
- Draft common, AC catalog, test plan, test manifest, and run-index contracts validate acceptable and deliberately invalid examples.
- A sample artifact bundle contains every source input and generated output. Its index resolves every listed path, validation detects missing and unlisted files, and a second execution preserves the first execution's results.
- The full source → AC → scenario → test node → result chain is demonstrated on a minimal example with an available target.
- A separate no-target check produces reviewable ACs, an approvable test plan, and implementation guidance, then stops before test-code generation. Its bundle and index explicitly record the target blocker and contain no execution claims.
- JSON versus YAML, EARS, and the required library choices have recorded evaluation outcomes; exactly one canonical format is selected.
- A minimal pytest test and, if relevant to the pilot, a Playwright test collect and execute locally with JUnit XML output.
- GitHub MCP provides the metadata needed for traceability under least-privilege access.
- The canonical skills can be installed or referenced from `qa-ai-sdlc` without maintaining divergent copies in the budget repository.
- Unresolved contract problems are exposed before extraction or generation is scaled.

### Phase 2 — AC extraction

**Work:** Produce draft ACs from pilot sources with deterministic validation and human-readable review output.

**Success criteria:**

- Every AC has a stable ID, original text, normalized statement, origin, independent review status, exact evidence, and source references.
- Every inferred AC is visibly flagged and has inference rationale; open questions are explicit.
- The QA lead verifies that normalization introduced no unsupported behavior.
- No AC lacking evidence receives approval.
- Only approved ACs are available to test design.

### Phase 3 — Test design

**Work:** Derive risk-based scenarios from approved ACs and produce the draft test plan, coverage matrix, and Markdown. Do not produce Gherkin for the budget pilot; suitable Gherkin documentation is reserved for the second-example Behave evaluation under A-29.

**Success criteria:**

- Every scenario links to an approved AC and has preconditions, actions, observable expected results, data needs, and an automation target.
- Every approved AC is covered or has an explicit exclusion approved with rationale.
- Component, integration, and E2E levels are considered; selected levels reflect the lowest effective coverage and recorded risk.
- Structural and traceability validation passes, but is not treated as semantic approval.
- If no target is available, the plan records proposed automation targets and an explicit implementation blocker; it can still be approved without generating test code.
- The QA lead approves the test plan before any corresponding implementation.

### Phase 4 — Test implementation

**Work:** Enter this phase only when an implementation target is available. Produce component, integration, and E2E playbooks where applicable, plus Python tests for approved scenarios at the levels selected by the approved plan. Execute locally against the selected safe setup and process results. Do not duplicate an AC across levels merely to demonstrate all three. Planning-only runs stop after Phase 3 and record the blocker instead.

**Success criteria:**

- Every generated test maps to an approved scenario and its ACs through the manifest.
- Test collection or discovery succeeds for the intended tests using the selected runner.
- Tests execute locally against the selected, verified execution setup and produce JUnit XML and manifest results.
- Each execution creates a new result directory and updates the run index without overwriting earlier execution evidence.
- There are no unexplained skips; failures are triaged and classified rather than deleted or hidden.
- Test code follows the approved environment and data configuration and contains no embedded credentials.
- Human code review accepts both implementation quality and execution evidence.

### Phase 5 — Second-example validation

**Work:** Run the same QA steps and artifact formats on the second, previously unused and more complex non-budget synthetic or user-provided PRD/technical specification. Do not redesign the process for that example or its requirements content. Evaluate Behave and Gherkin only as permitted by A-29. Audit correctness, coverage, traceability, and execution evidence; document limitations and obtain QA-lead acceptance.

**Success criteria:**

- The second example's requirements content was not used to design the QA steps or artifact formats, or to select the first example.
- No contract or workflow changes are made to accommodate the second example; discovered defects are recorded as limitations or follow-up decisions instead.
- Any Behave/Gherkin evaluation has a recorded outcome under A-29. `.feature` files do not replace the approved test plan or canonical artifacts, and implemented Behave tests require local execution evidence and the same traceability as other tests.
- The traceability audit satisfies the core acceptance rule throughout the new output.
- Correctness, risk-based coverage, and traceability pass the same quality checks used for the first example. If the second example has a target, local execution evidence is also required; if it has no target, it must stop after the approved plan with an explicit blocker and no test-code or execution claims.
- Unsupported inference, weak source evidence, environment constraints, and format/tool limitations are documented.
- No productivity or time-saving claim is made.
- The QA lead explicitly accepts or rejects the limited reusability claim and MVP completion. One successful second example is evidence of reuse, not proof of universal product independence.

## Pilot acceptance criteria

The MVP pilot is acceptable only when all of the following hold:

1. **Thin, product-independent pilot:** The first small example completes the pipeline. The budget application is only a validation target, and no QA step or artifact contains budget-specific behavior.
2. **Feasibility and safe setups:** Requirement access, public interfaces, synthetic test data, and execution setups are confirmed. Component, integration, and E2E feasibility is assessed; gaps have a QA-approved limitation or alternative target. Tests are implemented only at risk-justified levels.
3. **Source coverage:** The selected GitHub Issues, Markdown, and text-based PDF samples are ingested with usable provenance. Scanned PDFs and OCR are explicitly outside the MVP.
4. **AC evidence:** Every approved AC has exact source evidence, stable identity, and independent human approval. Every inferred AC is visibly flagged with rationale, and normalization adds no unsupported behavior.
5. **Controlled design, with or without a target:** Every scenario derives from an approved AC. The plan considers component, integration, and E2E levels, selects the lowest effective level, and covers every approved AC or records a QA-approved exclusion. A no-target run can be approved through this stage and then stops with an explicit implementation blocker.
6. **Controlled implementation and execution when a target exists:** Every implemented test derives from an approved scenario, collects successfully, and executes locally against the selected, verified execution setup. Results include runner-generated JUnit XML and manifest entries; no accepted test lacks execution evidence. Planning-only runs contain no fabricated test code or results.
7. **Honest outcomes:** There are no unexplained skips, and failures are triaged and classified. Human code review is complete.
8. **End-to-end traceability:** A reviewer can navigate from each source to its ACs, from each AC to scenarios, from each scenario to test files and runner-specific test node IDs, and from each test to its local result.
9. **Artifact preservation:** Every QA run has a persistent bundle and generated index covering all source inputs and outputs. All indexed paths resolve, no generated artifact is unaccounted for, and later executions preserve earlier results. The bundle is published to the configured artifact repository through a human-reviewed pull request and merged before its Issue link is posted; the repository retention/backup arrangement supports later consultation.
10. **Format decision:** Exactly one canonical JSON or YAML artifact format is selected and used consistently; human-readable outputs do not become divergent sources of truth.
11. **Security and controlled reporting:** Sources are handled as untrusted data, GitHub access is least-privilege read/comment, every posted summary/link comment receives separate human approval, and no tokens or secrets appear in artifacts, source snapshots, generated tests, or retained logs.
12. **Second-example quality:** The same QA steps and artifact formats succeed on the second, previously unused example without redesign. Correctness, coverage, and traceability pass the same quality checks; execution evidence is required when a target exists, while a no-target example must stop with an explicit blocker. No timing or productivity claim is made.
13. **Limitations and acceptance:** Limitations are explicit, and the QA lead gives final acceptance. Technical success does not substitute for that decision, and two examples do not prove universal applicability.

## Next actions

1. Use the remote `budget` repository for the first synthetic user stories and identify the QA owner.
2. The first synthetic user story has been created as `Hesteban/budget-app#40`: https://github.com/Hesteban/budget-app/issues/40. Add its companion Markdown document through the approved PR flow and provide a normal text-based PDF for the Phase 1 ingestion check; do not add scanned-PDF requirements.
3. Confirm least-privilege GitHub MCP read/comment access. Accept the budget repository's retention/backup arrangement and the `budget/qa/runs/` artifact root. Follow local generation → human-reviewed pull request → merge → human-approved Issue comment with a resolvable `run-index.md` link.
4. The tooling remote now exists at `https://github.com/Hesteban/qa-ai-sdlc`. Publish and track the living spec there before build work rather than excluding it as scratch content. Keep canonical skills/tooling in that repository and generated target artifacts out of it.
5. Record the budget application revision and dependency versions for the verified baseline: HTTP 200 test-mode startup, 130 passing unit tests, and two passing non-AI Playwright tests. Document the working `.venv/bin/python` invocation and the stale activation-script limitation.
6. Assess which component, integration, and E2E setups the budget application can support safely. For any gap, choose a QA-approved limitation or an alternative target before test implementation; do not build redundant tests merely to cover every level.
7. Identify a second, previously unused and more complex non-budget synthetic or user-provided PRD/technical specification for Phase 5. Do not use its requirements content to shape the QA steps or artifact formats.
8. Review the Phase 0 evidence and explicitly authorize Phase 1.
9. During Phase 1, validate the draft internal bundle layout and run index with missing-file, unlisted-file, repeated-execution, and no-target planning-only checks. Select the canonical skill installation/reference mechanism. Evaluate JSON versus YAML, EARS, source ingestion, validation libraries, MCP metadata, and minimal local test execution; record outcomes in this spec's decision log.
10. Before Phase 2, select the company-approved AI provider and SDK.

## Session handoff — 2026-12-09

This is point-in-time status for a fresh session. Update or remove this section when Phase 0 completes; the decision log remains authoritative for durable decisions.

### Verified repositories and local paths

- QA tooling workspace: `/Users/cx02522/workspace/Personal/qa_aisdlc`.
- Living spec: `/Users/cx02522/workspace/Personal/qa_aisdlc/.scratch/qa-ai-sdlc/spec.md`.
- Tooling remote: `https://github.com/Hesteban/qa-ai-sdlc`; `main` was at remote SHA `4d9e7468af384de1c4ff74ee73e1f0789dd79cf9` when checked on 2026-12-09. The living spec and text-based PDF are tracked under `.scratch/qa-ai-sdlc/`.
- Budget workspace: `/Users/cx02522/workspace/Personal/budget`; read its `AGENTS.md` before running or changing anything there.
- Budget remote: `Hesteban/budget-app`. The protected default branch is `main`, at remote SHA `58fbe3f06c64f68cf702c36c9698a9e4f7b3cb63` when checked. Do not assume the local checkout is at the same revision; record it separately.
- First synthetic story: open Feature Issue `Hesteban/budget-app#40`, https://github.com/Hesteban/budget-app/issues/40.
- QA owner and process decision-maker: `Hesteban`, explicitly confirmed on 2026-12-09.

### Verified budget baseline and limits

- Test-mode Streamlit startup returned HTTP 200 and was then stopped.
- `130` unit tests passed and two non-AI Playwright tests passed using `.venv/bin/python` directly with `APP_ENV=test`.
- The correct direct interpreter used Python 3.12.9, pytest 9.0.2, and Playwright 1.58.0. No packages were installed.
- `source .venv/bin/activate` selected the wrong Python because the activation script and entry-point shebangs still reference the old `/Users/cx02522/budget/.venv` path. Use `.venv/bin/python` directly until that is deliberately fixed.
- The assistant test was not run because it invokes a real external LLM. No production Supabase or AI flows were used.
- Component feasibility is established with Streamlit and `FakeRepository`. A safe real-Supabase integration setup and a full production-like E2E setup remain unproven. The existing browser tests using fake persistence are not full E2E evidence.
- Local application revision and a reproducible dependency snapshot have not yet been recorded.

### Companion-document operation

On 2026-12-09, GitHub MCP read access and the scoped file/PR write access succeeded. The remote branch `qa/synthetic-transaction-categorization` had been pushed from protected `main` at `0ccb20cab8fd94af8da5f36bf188497caab9facd`. GitHub MCP committed `docs/requirements/transaction-categorization.md` and opened non-draft PR [#41](https://github.com/Hesteban/budget-app/pull/41) targeting `main`. `Hesteban` subsequently reviewed and merged PR #41 on 2026-12-09; the merge commit was `58fbe3f06c64f68cf702c36c9698a9e4f7b3cb63`, and the companion document was verified on `main`. The assistant did not commit directly to protected `main` or merge the PR.

The companion document references Issue #40 as synthetic pilot input, defines `common` as shared using the 50/50 rule and `personal` as excluded from the shared balance, and includes an independently calculated March 2026 settlement oracle in which Synthetic User B owes Synthetic User A EUR 20.00. It requires fictional March 2026 data, prohibits real personal/banking data and production credentials, and preserves failed-save and concurrent-edit behavior as open questions.

The earlier `403 Resource not accessible by personal access token` was resolved for the scoped file commit and PR creation. No Issue comment has been posted. Keep further repository writes narrowly scoped and use reviewed PRs; never commit directly to protected `main`. Publishing further living-spec updates to `qa-ai-sdlc` requires separate approval.

A one-page normal text-based PDF is available locally at `.scratch/qa-ai-sdlc/transaction-categorization-march-2026.pdf` and tracked at the same path in `Hesteban/qa-ai-sdlc`. It contains the same fictional March 2026 users, transactions, category rules, settlement oracle, and open questions as the companion Markdown. Native PDFKit verification opened the PDF, confirmed one page, and extracted all required text.

### Phase 0 completion state

Already established:

- Product-independent process, human gates, repository ownership, artifact preservation model, and the no-target planning-only path.
- QA owner and process decision-maker confirmed as `Hesteban`.
- Synthetic Issue #40 created, companion Markdown PR #41 merged, and the companion document verified on `budget-app/main`.
- Living spec and synthetic text-based PDF tracked on `qa-ai-sdlc/main`.
- Local budget baseline executed as described above.

Still pending before Phase 1:

1. Demonstrate required GitHub MCP comment behavior and confirm least-privilege read/comment access. Read access and scoped file/PR writes were demonstrated for PR #41; no Issue comment has been posted.
2. Accept the budget GitHub retention/backup arrangement and confirm `budget/qa/runs/` as the first artifact root.
3. Record the local application revision, dependency versions, working direct-Python commands, and stale activation-script limitation.
4. Assess safe component, integration, and E2E feasibility; document any limitation or alternative target before implementation.
5. Identify a second, previously unused and more complex non-budget synthetic or user-provided PRD/technical specification without using its requirements content to shape the process.
6. Obtain explicit QA-lead acceptance of all Phase 0 evidence and authorization to enter Phase 1.

No skill implementation directories, standalone schemas, artifact run directories, or CI integration have been created.
