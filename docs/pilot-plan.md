# QA AI SDLC — Pilot Plan, Evaluations & Session Handoff

Status: **Delivery Phase 0; Phase 1 is not authorized.** Session status is current to **2026-12-09**.

The [core process and contract specification](qa-ai-sdlc-spec.md) governs reusable behavior. This file owns pilot bindings, technology evaluations, delivery phases, proposed defaults, open questions, and point-in-time handoff facts. It does not create a second core process.

## 1. Pilot Plan & Decision Bindings

### 1.1 Current focus and next milestone

**Current focus:** Prove the product-independent process on one thin end-to-end example. The budget application is a candidate validation target, not part of the process contract; no canonical skill or artifact contract may contain budget-specific rules. Implementation scaffolding is not yet in scope.

**Next milestone:** Complete the remaining Phase 0 checklist: confirm the required GitHub comment operation and artifact publishing arrangement, finish the reproducible budget baseline record, assess safe test-level feasibility, identify the second example, and obtain explicit QA-lead acceptance. Any capability gap needs a QA-approved limitation or an alternative target before implementation. Phase 1 starts only after that authorization.

### 1.2 Agreed pilot and tooling decisions

These decisions are agreed but deliberately excluded from the product-agnostic core.

| ID | Pilot or tooling decision |
| --- | --- |
| A-10 | MVP completion follows option B: produce ACs, test plans, implementation guidance, and real test code. The full option-B pilot also requires executed test code under A-27; a planning-only run does not claim full MVP completion. |
| A-11 | CI integration is deferred. Generated tests must still execute locally against a selected, verified execution setup. |
| A-12 | Python is the reference implementation language for local tooling across the MVP, with packages selected through evaluation. |
| A-13 | pytest and Playwright Python are the preferred testing tools, subject to the required spike. |
| A-16 | The first pilot is a thin end-to-end proof. The process is product-independent; the budget application is only a candidate validation target and must not shape skills or artifact contracts. |
| A-19 | Phase 0 assesses whether component, integration, and E2E testing are feasible. It does not require tests at every level or duplicate coverage of the same AC. Unsafe or unavailable capabilities require an approved limitation or another target before implementation. |
| A-20 | A second, previously unused and more complex non-budget requirements example is required. Reuse the same QA steps and artifact formats without redesigning them. A different test implementation framework may be evaluated, but the second example's requirements content must not drive workflow or contract changes. |
| A-22 | Judge the pilot by correctness, coverage, traceability, and execution evidence. Do not maintain a manual timing baseline or make productivity claims. |
| A-25 | Use two repositories for the first pilot. `Hesteban/budget-app` holds user stories, application code, existing tests, and generated QA bundles. `https://github.com/Hesteban/qa-ai-sdlc` holds the living specification, canonical skills, Python tooling, schemas, validators, tooling tests, evaluation fixtures, and packaging configuration. Generated target artifacts do not belong in the tooling repository. |
| A-28 | The budget pilot uses plain pytest, with Playwright Python where appropriate. Do not produce Gherkin or adopt `pytest-bdd`, Behave, or `gherkin-official` for the budget pilot or Phase 1. |
| A-29 | The second example will use a more complex non-budget synthetic or user-provided PRD/technical specification. Behave and Gherkin may be evaluated there for suitable behavioral scenarios as an implementation/documentation choice, subject to demonstrated need and the same human gates. The canonical workflow and artifact contracts must remain unchanged, and executable Behave tests still require an available target and local execution evidence. |

A-14 was absent from the pre-refactor working draft; this refactor does not reintroduce it.

### 1.3 Pilot repository and artifact bindings

| Repository | Canonical contents | Must not contain |
| --- | --- | --- |
| `Hesteban/budget-app` | User stories and Issues, application code, existing application tests, and generated QA bundles under `qa/runs/<run-id>/`. | Canonical QA skill or tooling source. |
| `Hesteban/qa-ai-sdlc` | Living specification, canonical QA skills, Python tooling, schemas, validators, tooling tests, evaluation fixtures, and installation/packaging configuration. | Generated budget or other target-application artifact bundles. |

The first pilot's candidate bundle location is written in the source as `budget/qa/runs/<run-id>/`; its repository-relative root is `qa/runs/<run-id>/`. The first pilot publishes to `Hesteban/budget-app` after the core review and pull-request requirements are satisfied. Target repositories may install or reference canonical skills, but their only canonical source is `qa-ai-sdlc`. The exact skill directory and agent-runtime installation/reference convention is a Phase 1 decision.

Current implementation limits:

- Building a custom Python GitHub client is excluded. GitHub MCP is the current workspace integration, not a core-process requirement.
- Gherkin outputs, `pytest-bdd`, and Behave are excluded from the budget pilot and Phase 1. Behave and Gherkin may be evaluated only in the second example under A-29; `pytest-bdd` remains deferred unless a separate demonstrated need justifies it.
- Docker Compose or `testcontainers-python` orchestration is excluded unless integration testing demonstrates a concrete need.
- Additional specifications beyond this refactor, implementation scaffolding, and standalone schemas are deferred until the relevant delivery phase.
- Until the relevant phase is authorized, do not create skill implementation directories, standalone schemas, artifact run directories, or CI integration.
- Use only synthetic March 2026 budget-pilot data. Never use real financial data, production credentials, tokens, or unsanitized secrets in pilot sources, artifacts, tests, or logs.

### 1.4 Proposed defaults — not agreed

These are hypotheses to evaluate, not silent decisions. They are not approved until the QA lead records acceptance. P-03, P-04, P-07, P-08, and P-09 are absent from the source and have no implied requirements.

| ID | Proposed default | What must be challenged or confirmed |
| --- | --- | --- |
| P-01 | Use three skills: `qa-ac-extract`, `qa-test-design`, and `qa-test-implement`. | Confirm the boundaries match the human gates and do not duplicate deterministic validation. |
| P-02 | AI handles semantic extraction and design; Python handles deterministic processing; humans handle approvals. | Verify each responsibility is necessary and no AI step is used where deterministic code is sufficient. |
| P-05 | Evaluate EARS for normalized ACs. | Decide whether EARS is mandatory, optional, or rejected. |
| P-06 | YAML 1.2 is the initial canonical-format candidate, validated with JSON Schema. | Compare against JSON and select one format based on evidence. |
| P-10 | Within the agreed `qa/runs/<run-id>/` location in the configured artifact repository, use a generated run index and separate source, AC, test-plan, implementation, and execution-result areas. Omit implementation/result areas in planning-only runs and record their blocked status in the index. | Validate the draft internal layout and index during Phase 1. Preservation is agreed in A-24 and repository ownership/location in A-25 and A-26; the internal layout is not yet approved. |

## 2. Technology & Format Evaluations

All candidates require a small, evidence-based evaluation before adoption. Listing a package does not authorize installing it. Record evaluation outcomes and resulting decisions without promoting candidates silently. All evaluations inherit the core untrusted-data, exact-comment-approval, and secret-handling rules.

| Area | Candidates | Evaluation focus |
| --- | --- | --- |
| GitHub integration | Available GitHub integration | Issue reading, source metadata needed for traceability, human-approved summary/link comments, and error behavior. |
| PDF extraction | `pypdf` versus `pdfplumber` | Test with actual text-based PDFs; compare text fidelity, layout/table handling, page references, failure visibility, and suitability for exact quotations. Scanned PDFs and OCR are outside the MVP. |
| Markdown handling | Python standard library versus `markdown-it-py` | Determine whether simple deterministic text handling is sufficient before adding a parser dependency. |
| YAML handling | `ruamel.yaml` versus PyYAML | YAML 1.2 behavior, safe loading, deterministic output, round-trip needs, comments, error reporting, and maintenance. This evaluation does not preselect YAML over JSON. |
| Artifact validation | `jsonschema` versus Pydantic where appropriate | JSON Schema support, validation-error quality, deterministic reporting, complexity, and whether the tools are alternatives or serve different layers. |
| BDD tooling — Phase 5 only | Behave; `gherkin-official` only if it adds value | Evaluate suitable behavioral scenarios, syntax validation, execution evidence, and maintenance cost on the second non-budget example. Do not introduce these tools into the budget pilot or Phase 1. |
| Test execution | pytest, `pytest-playwright`, Playwright Python, and `httpx` | Component/API requests, browser component or E2E execution, collection and node IDs, fixtures, diagnostics, JUnit XML, and local reproducibility. The tool does not determine the test level. pytest and Playwright Python remain preferred, subject to the spike. |
| Integration orchestration | Docker Compose or `testcontainers-python`, only if needed | Demonstrate a concrete environment/orchestration gap first; otherwise use the selected, verified execution setup directly. |
| Local CLI | Standard-library `argparse` and `pathlib` before a CLI framework | Prove that standard-library argument and path handling are insufficient before adding a CLI dependency. |

### 2.1 Canonical serialization

A-09 requires exactly one canonical format. Compare JSON and YAML on:

- Reviewability and diff quality.
- Deterministic generation.
- Validation and error messages.
- Unicode and multiline quotations.
- Tooling support.
- Round-trip fidelity.

YAML 1.2 with JSON Schema is only the initial P-06 candidate, not the outcome.

### 2.2 EARS

Evaluate EARS under P-05 for whether it improves precision and reviewability without encouraging invented behavior or forcing unsuitable requirement types into a template. The outcome must explicitly classify EARS as **mandatory**, **optional**, or **rejected**.

### 2.3 AI provider and SDK

Select the AI provider and SDK from company-approved options before Phase 2 AC extraction. This decision is not required to close Phase 0.

### 2.4 Draft artifact layout for evaluation

The following is the unapproved P-10 layout, not a core contract. `.yaml` names are placeholders pending A-09. Empty directories and unused test-level directories need not be created. Gherkin appears only under A-29; logs appear only when produced or needed.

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

Planning-only runs omit `implementation/` and `results/`; the index must explain their absence with the target blocker. The resulting ambiguity about where planning-only implementation guidance lives is flagged in §5.2.

Pilot runner outputs include runner-generated JUnit XML. The test manifest uses a pytest node ID for pytest or a Behave feature/scenario identity when Behave is evaluated under A-29.

## 3. Delivery Phases & Success Criteria

### Phase 0 — Pilot and feasibility

**Work:** Add a small synthetic example to the remote `budget` repository and prepare the remote `qa-ai-sdlc` home for reusable tooling. Assess the budget application as a candidate target without preselecting the eventual test workflow or adding budget-specific rules to the process. Confirm source access and the `budget/qa/runs/` publishing arrangement, record the verified local baseline, and identify which component, integration, and E2E setups are safely feasible. Identify a more complex non-budget second example for Phase 5 without using its requirements content to shape the process.

**Success criteria:**

- The QA owner is identified, and the remote `budget` repository contains at least one synthetic user story and supporting Markdown; a text-based PDF is available for the Phase 1 ingestion check.
- The remote `qa-ai-sdlc` repository is created before build work, and its living specification is tracked as the canonical specification.
- Requirement sources, target code, and execution setups are independently referenced; no skill or artifact contract contains budget-specific behavior.
- The human approval step for any Issue summary/link comment is explicit.
- `budget/qa/runs/` is confirmed as the first artifact root. The GitHub retention/backup arrangement is accepted for later consultation, and the local-generation → reviewed-PR → merge → approved-Issue-comment publishing path is understood.
- The budget application's current local baseline is recorded: test-mode startup returns HTTP 200, 130 unit tests pass, and two non-AI Playwright tests pass using `.venv/bin/python` directly. Record the application revision and dependency versions needed to reproduce this result.
- Component, integration, and E2E feasibility is assessed without writing redundant tests. Any unsafe or unavailable capability has a QA-approved limitation or an alternative target before implementation begins.
- Public interfaces, start commands or URLs, environment configuration, access, and synthetic-data needs are known or logged as blockers.
- A second, previously unused and more complex non-budget example is identified for Phase 5, and its requirements content has not influenced the QA steps or artifact formats.
- No manual timing baseline or productivity comparison is performed.
- The QA lead accepts the feasibility evidence and authorizes Phase 1.

### Phase 1 — Contracts and toolchain spike

**Work:** Validate source ingestion, draft artifact contracts and the run bundle/index, traceability, YAML/JSON candidates, EARS examples, GitHub metadata, the canonical skill installation/reference approach, and a minimal pytest/Playwright local execution. Evaluate the listed tools rather than automatically adopting them.

**Success criteria:**

- Representative GitHub Issue, Markdown, and text-based PDF content can be ingested with source references adequate for exact evidence.
- Draft common, AC catalog, test plan, test manifest, and run-index contracts validate acceptable and deliberately invalid examples.
- Allowed review-state values and transition rules are defined during the Phase 1 contract spike.
- A sample artifact bundle contains every source input and generated output. Its index resolves every listed path, validation detects missing and unlisted files, and a second execution preserves the first execution's results.
- The full source → AC → scenario → test node → result chain is demonstrated on a minimal example with an available target.
- A separate no-target check produces reviewable ACs, an approvable test plan, and implementation guidance, then stops before test-code generation. Its bundle and index explicitly record the target blocker and contain no execution claims.
- JSON versus YAML, EARS, and the required library choices have recorded evaluation outcomes; exactly one canonical format is selected.
- A minimal pytest test and, if relevant to the pilot, a Playwright test collect and execute locally with JUnit XML output.
- The GitHub integration provides the metadata needed for traceability.
- The canonical skills can be installed or referenced from `qa-ai-sdlc` without maintaining divergent copies in the budget repository.
- Unresolved contract problems are exposed before extraction or generation is scaled.

During Phase 1, specifically validate the draft internal bundle layout and run index with missing-file, unlisted-file, repeated-execution, and no-target planning-only checks.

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

## 4. Consolidated Pilot Acceptance Criteria

The MVP pilot is acceptable only when all of the following hold:

1. **Thin, product-independent pilot:** The first small example completes the pipeline. The budget application is only a validation target, and no QA step or canonical artifact contract contains budget-specific behavior.
2. **Feasibility and safe setups:** Requirement access, public interfaces, synthetic test data, and execution setups are confirmed. Component, integration, and E2E feasibility is assessed; gaps have a QA-approved limitation or alternative target. Tests are implemented only at risk-justified levels.
3. **Source coverage:** The selected GitHub Issues, Markdown, and text-based PDF samples are ingested with usable provenance. Scanned PDFs and OCR are explicitly outside the MVP.
4. **AC evidence:** Every approved AC has exact source evidence, stable identity, and independent human approval. Every inferred AC is visibly flagged with rationale, and normalization adds no unsupported behavior.
5. **Controlled design, with or without a target:** Every scenario derives from an approved AC. The plan considers component, integration, and E2E levels, selects the lowest effective level, and covers every approved AC or records a QA-approved exclusion. A no-target run can be approved through this stage and then stops with an explicit implementation blocker.
6. **Controlled implementation and execution when a target exists:** Every implemented test derives from an approved scenario, collects successfully, and executes locally against the selected, verified execution setup. Results include runner-generated JUnit XML and manifest entries; no accepted test lacks execution evidence. Planning-only runs contain no fabricated test code or results.
7. **Honest outcomes:** There are no unexplained skips, and failures are triaged and classified. Human code review is complete.
8. **End-to-end traceability:** A reviewer can navigate from each source to its ACs, from each AC to scenarios, from each scenario to test files and runner-specific test node IDs, and from each test to its local result.
9. **Artifact preservation:** Every QA run has a persistent bundle and generated index covering all source inputs and outputs. All indexed paths resolve, no generated artifact is unaccounted for, and later executions preserve earlier results. The bundle is published to the configured artifact repository through a human-reviewed pull request and merged before its Issue link is posted; the repository retention/backup arrangement supports later consultation.
10. **Format decision:** Exactly one canonical JSON or YAML artifact format is selected and used consistently; human-readable outputs do not become divergent sources of truth.
11. **Security and controlled reporting:** Sources are handled as untrusted data, every posted summary/link comment receives separate human approval, and no tokens or secrets appear in artifacts, source snapshots, generated tests, or retained logs.
12. **Second-example quality:** The same QA steps and artifact formats succeed on the second, previously unused example without redesign. Correctness, coverage, and traceability pass the same quality checks; execution evidence is required when a target exists, while a no-target example must stop with an explicit blocker. No timing or productivity claim is made.
13. **Limitations and acceptance:** Limitations are explicit, and the QA lead gives final acceptance. Technical success does not substitute for that decision, and two examples do not prove universal applicability.

## 5. Open Questions & Restructuring Flags

### 5.1 Source open questions

1. Which test levels can the budget application support safely, and what limitation or alternative target is acceptable for any gap?
2. Does the budget repository's GitHub history and existing backup/retention arrangement satisfy the long-term consultation requirement?
3. Which more complex non-budget synthetic or user-provided PRD/technical specification will be used later as the second example?
4. What start commands, URLs, public interfaces, test data, access mechanisms, and environment configuration are available for the selected execution setups?
5. Should YAML or JSON be the canonical artifact format? **Phase 1.**
6. Is EARS mandatory, optional, or rejected after evaluation? **Phase 1.**
7. Which agent-runtime installation or reference mechanism will expose the canonical skills without maintaining divergent copies in target repositories? **Phase 1.**
8. Which company-approved AI provider and SDK may be used? **Required before Phase 2, not a Phase 0 design question.**

### 5.2 Contradictions and ambiguities requiring explicit resolution

These are observations, not new decisions.

| Topic | Contradiction or ambiguity |
| --- | --- |
| Target versus execution readiness | Some source passages permit test generation with an available target and execution only with a verified setup; others stop before generation when no executable target exists. Define whether an implementation-ready but execution-blocked state may contain draft tests. Until then, such tests cannot be accepted and no execution may be claimed. |
| Planning-only guidance location | The workflow requires implementation guidance on a no-target run, but P-10 places guidance in `implementation/testing-guidance.md` while requiring planning-only runs to omit `implementation/`. The guidance's artifact home is unresolved. |
| First-pilot completion | A-27 requires executed test code for full option-B completion, while conditional pilot-acceptance wording could be read as allowing a no-target first pilot to pass. The conservative reading is that no-target runs are valid generally, but the first full pilot still requires execution. Confirm this interpretation. |
| Tool maturity | A-13 calls pytest/Playwright “preferred,” A-28 says the budget pilot “uses” them, and the evaluation sections still require a spike before adoption. Distinguish candidate, spike authorization, evaluated selection, and final adoption. |
| Write authorization versus capability | The handoff demonstrates scoped file/PR write capability, while the process requires separate authorization for each scoped automated write. Record the authorization for the completed operation if it is not already captured elsewhere; capability alone does not authorize further writes. |
| Artifact specificity | Source wording sometimes prohibits budget behavior in any “artifact,” while other passages correctly limit the prohibition to canonical skills and artifact contracts. This refactor uses the latter reading because generated target ACs, plans, and tests must contain budget behavior. Confirm it. |
| Artifact-root spelling | The remote is `Hesteban/budget-app`, the local workspace is named `budget`, and the source alternates between `qa/runs/<run-id>/` and `budget/qa/runs/<run-id>/`. Clarify whether `budget/` is only a filesystem prefix. The root is also described as both the default and still awaiting confirmation. |
| Approval scope | A-03 says human approval is “always mandatory,” while the workflow names specific gates and permits deterministic ingestion, validation, rendering, and processing. The core interprets this as approval at every defined gate, not a separate approval for every deterministic operation. Confirm that reading. |
| Scenario and test approval | Implementation requires “approved scenarios,” but the explicit gate approves the plan as a whole. The draft has no per-scenario review state or explicit per-test acceptance field. Define whether plan approval approves every contained scenario and where test acceptance is recorded. |
| Approval invalidation | Stable IDs and review states are required, but material-edit rules are absent. Define when edits reset approval, when revisions receive new identities, and how execution references the exact reviewed implementation. |
| Manifest lifecycle | The implementation skill outputs a manifest, result processing later populates it, and the draft layout stores it per execution. Clarify whether an implementation-time manifest exists, whether every execution gets a distinct manifest, and how reruns affect earlier acceptance. |
| Run-index contract | Every canonical artifact has `review_status`, but index approval state must not be copied from owning artifacts. There are also canonical and human-readable index files, while the inventory exemption says only “the index itself.” Define index review semantics and precisely which index files list or exempt one another. |
| Source-to-AC navigation | Acceptance asks for navigation “from each source to its ACs,” while formal invariants require every approved AC to have evidence and every source to be indexed. Clarify whether context-only sources need no outgoing AC edge. |
| Exact snapshots versus redaction | Exact input snapshots can conflict with secret removal. Define how redaction affects exactness, quotations, provenance, and later verification for sensitive sources. |
| Supporting-document locality | The source workflow said local supporting documents, while the pilot Markdown is repository-hosted and the PDF is tracked in the tooling repository. Clarify the logical source/acquisition boundary and local snapshot expectation. |
| Integration and E2E definitions | Component testing is defined, but integration and full production-like E2E boundaries are not. The handoff's assertion that fake-persistence browser tests are not full E2E needs a durable classification criterion. |
| Second-example change control | A-20 and Phase 5 prohibit workflow/contract changes for the second example, even when a genuine core defect is found. Clarify whether a separately approved, versioned correction is allowed without invalidating the reuse evaluation. |

### 5.3 Editorial inconsistencies normalized in this refactor

- The source status “Defining intent” is superseded by the explicit Delivery Phase 0 status; completed story/document/repository actions are recorded as handoff facts rather than pending work.
- Exact Python, pytest, and Playwright versions and the direct-interpreter limitation are already recorded. The actual baseline gaps are the local application revision, a reproducible dependency snapshot, and complete reproducible commands.
- A-15's anti-drift rule is preserved as one coherent specification with separate core and pilot/status files and a single entry point.

## 6. Session Handoff — 2026-12-09

Update or remove this section when Phase 0 completes. Durable decisions remain in the applicable decision log.

### 6.1 Verified repositories and local paths

- QA tooling workspace: `/Users/cx02522/workspace/Personal/qa_aisdlc`.
- Living-spec entry point: `/Users/cx02522/workspace/Personal/qa_aisdlc/.scratch/qa-ai-sdlc/spec.md`. After this refactor it points to the core and pilot/handoff files in the same directory.
- Tooling remote: `https://github.com/Hesteban/qa-ai-sdlc`; `main` was at remote SHA `4d9e7468af384de1c4ff74ee73e1f0789dd79cf9` when checked on 2026-12-09. The living specification and text-based PDF are tracked under `.scratch/qa-ai-sdlc/`.
- Budget workspace: `/Users/cx02522/workspace/Personal/budget`; read its `AGENTS.md` before running or changing anything there.
- Budget remote: `Hesteban/budget-app`. The protected default branch is `main`, at remote SHA `58fbe3f06c64f68cf702c36c9698a9e4f7b3cb63` when checked. Do not assume the local checkout is at the same revision; record it separately.
- First synthetic story: open Feature Issue `Hesteban/budget-app#40`, https://github.com/Hesteban/budget-app/issues/40.
- QA owner and process decision-maker: `Hesteban`, explicitly confirmed on 2026-12-09.

### 6.2 Verified budget baseline and limits

- Test-mode Streamlit startup returned HTTP 200 and was then stopped.
- `130` unit tests passed and two non-AI Playwright tests passed using `.venv/bin/python` directly with `APP_ENV=test`.
- The correct direct interpreter used Python 3.12.9, pytest 9.0.2, and Playwright 1.58.0. No packages were installed.
- `source .venv/bin/activate` selected the wrong Python because the activation script and entry-point shebangs still reference the old `/Users/cx02522/budget/.venv` path. Use `.venv/bin/python` directly until that is deliberately fixed.
- The assistant test was not run because it invokes a real external LLM. No production Supabase or AI flows were used.
- Component feasibility is established with Streamlit and `FakeRepository`. A safe real-Supabase integration setup and a full production-like E2E setup remain unproven. The existing browser tests using fake persistence are not full E2E evidence.
- Local application revision and a reproducible dependency snapshot have not yet been recorded.

### 6.3 Companion-document operation

On 2026-12-09, GitHub MCP read access and scoped file/PR write access succeeded. The remote branch `qa/synthetic-transaction-categorization` had been pushed from protected `main` at `0ccb20cab8fd94af8da5f36bf188497caab9facd`. GitHub MCP committed `docs/requirements/transaction-categorization.md` and opened non-draft PR [#41](https://github.com/Hesteban/budget-app/pull/41) targeting `main`. `Hesteban` subsequently reviewed and merged PR #41 on 2026-12-09; the merge commit was `58fbe3f06c64f68cf702c36c9698a9e4f7b3cb63`, and the companion document was verified on `main`. The assistant did not commit directly to protected `main` or merge the PR.

The companion document references Issue #40 as synthetic pilot input, defines `common` as shared using the 50/50 rule and `personal` as excluded from the shared balance, and includes an independently calculated March 2026 settlement oracle in which Synthetic User B owes Synthetic User A EUR 20.00. It requires fictional March 2026 data, prohibits real personal/banking data and production credentials, and preserves failed-save and concurrent-edit behavior as open questions.

The earlier `403 Resource not accessible by personal access token` was resolved for the scoped file commit and PR creation. No Issue comment has been posted. Keep further repository writes narrowly scoped and use reviewed PRs; never commit directly to protected `main`. Publishing further living-spec updates to `qa-ai-sdlc` requires separate approval.

### 6.4 PDF status

A one-page normal text-based PDF is available locally at `.scratch/qa-ai-sdlc/transaction-categorization-march-2026.pdf` and tracked at the same path in `Hesteban/qa-ai-sdlc`. It contains the same fictional March 2026 users, transactions, category rules, settlement oracle, and open questions as the companion Markdown. Native PDFKit verification opened the PDF, confirmed one page, and extracted all required text.

### 6.5 Phase 0 completion state

Already established:

- Product-independent process, human gates, repository ownership, artifact preservation model, and the no-target planning-only path.
- QA owner and process decision-maker confirmed as `Hesteban`.
- Synthetic Issue #40 created, companion Markdown PR #41 merged, and the companion document verified on `budget-app/main`.
- Living specification and synthetic text-based PDF tracked on `qa-ai-sdlc/main`.
- Local budget baseline executed as described above.

Still pending before Phase 1:

1. Demonstrate required GitHub MCP comment behavior and confirm least-privilege read/comment access. Read access and scoped file/PR writes were demonstrated for PR #41; no Issue comment has been posted.
2. Accept the budget GitHub retention/backup arrangement and confirm `budget/qa/runs/` as the first artifact root.
3. Record the local application revision, dependency versions, working direct-Python commands, and stale activation-script limitation. The versions and limitation already verified are in §6.2; complete the reproducible record rather than repeating those checks unnecessarily.
4. Assess safe component, integration, and E2E feasibility; document any limitation or alternative target before implementation.
5. Identify a second, previously unused and more complex non-budget synthetic or user-provided PRD/technical specification without using its requirements content to shape the process.
6. Obtain explicit QA-lead acceptance of all Phase 0 evidence and authorization to enter Phase 1.

No skill implementation directories, standalone schemas, artifact run directories, or CI integration have been created. No reusable implementation or tooling test suite exists yet.
