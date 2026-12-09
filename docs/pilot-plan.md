# QA AI SDLC — Delivery Plan & Pilot Bindings

Status: **Delivery Phase 0; Phase 1 is not authorized.**

The [Core Process & Contract Specification](qa-ai-sdlc-spec.md) defines normative product-independent rules and artifact contracts. This document defines:
- **Part I — Delivery Roadmap & Evaluations (Target-Agnostic):** How the QA AI-SDLC tooling, skills, and contracts are built and validated across Phases 0–5.
- **Part II — Pilot Bindings & Acceptance Gates:** Concrete repository, fixture, and execution bindings for Pilot Target 1 (`budget-app`) and Pilot Target 2.

Live session state, commit revisions, and immediate Phase 0 checklists reside in [`docs/handoff.md`](handoff.md).

---

## Part I — Delivery Roadmap & Evaluations (Target-Agnostic)

### 1. Delivery strategy

Build the QA AI-SDLC incrementally as a thin end-to-end proof before scaling:
- **Target independence:** Part I references abstract roles (**Validation Target 1** for thin end-to-end proof; **Validation Target 2** for complex reuse validation). No target-specific rules may leak into canonical skills, schemas, or validators.
- **Quality over timing claims:** Pilot value is judged strictly by correctness, coverage, traceability, and execution evidence (A-22). Do not maintain manual timing baselines or productivity/ROI claims.
- **Controlled iteration:** If a phase exposes contract or workflow flaws, record them explicitly and revise the Core Spec or Delivery Plan through QA-lead approval before scaling.

### 2. Proposed defaults to evaluate (`P-*`)

These are candidate defaults, not approved decisions, until the QA lead records acceptance. (`P-03`, `P-04`, `P-07`–`P-09` are unused.)

| ID | Proposed default | Evaluation & confirmation goal |
| --- | --- | --- |
| P-01 | Decompose AI capabilities into three skills: `qa-ac-extract` (Phase 2), `qa-test-design` (Phase 3), and `qa-test-implement` (Phase 4). | Confirm boundaries align with Human Gates 1–3 without duplicating deterministic Python validation. |
| P-02 | Split responsibilities across AI (semantic extraction/design/code), Python (deterministic ingestion, validation, rendering, result processing), and Humans (approvals). | Verify no AI step is used where deterministic code suffices. |
| P-05 | Evaluate EARS syntax for normalized ACs. | Classify EARS explicitly as **mandatory**, **optional**, or **rejected** based on precision and reviewability without encouraging invented behavior. |
| P-06 | Evaluate YAML 1.2 + JSON Schema against JSON as the canonical artifact serialization format. | Select **one** canonical format (A-09) based on evidence. |
| P-10 | Use the draft internal bundle layout (`run-index`, `sources/`, `ac/`, `test-plan/`, `implementation/`, `results/<execution-id>/`) under `qa/runs/<run-id>/`. | Validate missing-file, unlisted-file, rerun preservation, and planning-only guidance placement in Phase 1. |

### 3. Technology & format evaluations

All candidates require small, evidence-based spikes before adoption. Listing a package does not authorize installing it.

| Area | Candidates | Evaluation focus |
| --- | --- | --- |
| **Canonical serialization** | JSON vs. YAML 1.2 (`ruamel.yaml` vs. PyYAML) | Reviewability, diff quality, deterministic generation, Unicode/multiline quotations, error reporting, round-trip fidelity (A-09). |
| **Artifact validation** | `jsonschema` vs. Pydantic | JSON Schema support, deterministic error messages, complexity, and layering. |
| **PDF extraction** | `pypdf` vs. `pdfplumber` | Selectable-text fidelity, table/layout handling, page references for exact quotations, failure visibility (scanned PDFs/OCR excluded). |
| **Markdown handling** | Python stdlib vs. `markdown-it-py` | Confirm whether stdlib string/regex handling suffices before adding a dependency. |
| **GitHub integration** | Workspace GitHub MCP integration | Issue reading, provenance metadata, human-approved summary/link comments, error behavior (custom Python client excluded). |
| **Test execution** | `pytest`, `pytest-playwright`, Playwright Python, `httpx` | Component/API requests, browser execution, node IDs, diagnostics, JUnit XML, local reproducibility (A-13). |
| **Integration orchestration** | Docker Compose / `testcontainers-python` (deferred) | Adopt only if integration testing proves a concrete gap; otherwise use verified setups directly. |
| **Local CLI** | Stdlib `argparse` + `pathlib` | Prove stdlib is insufficient before adding a CLI framework. |
| **BDD tooling (Phase 5 only)** | `behave` (and `gherkin-official` if needed) | Evaluate on Validation Target 2 only (A-29). Excluded from Validation Target 1 and Phase 1. |

### 4. Phased build & validation roadmap

#### Phase 0 — Feasibility & pilot readiness
- **Build / setup deliverables:** Prepare versioned homes for the QA tooling and Validation Target 1; provision synthetic Issue, Markdown, and selectable-text PDF inputs; record Target 1's verified local baseline; assess component, integration, and E2E feasibility; identify Validation Target 2 without letting its content shape the process.
- **Exit gate:** QA lead accepts feasibility evidence, approved limitations for any unsupported test levels, and authorizes Phase 1.

#### Phase 1 — Contracts, bundle & toolchain spike
- **Build / setup deliverables:**
  - Formalize schemas and deterministic validators for common headers, `ac-catalog`, `test-plan`, `test-manifest`, `run-index`, and review-state transitions.
  - Implement deterministic bundle indexing and validation (detecting missing files, unlisted files, and preserving prior `<execution-id>` directories).
  - Resolve the canonical skill installation/reference mechanism from the tooling repo without duplicating skills into target repos.
  - Complete format (JSON vs. YAML), EARS, PDF/Markdown/validation library, and minimal `pytest`/Playwright JUnit XML spikes.
- **Exit gate:** Both a minimal target-available end-to-end chain and a no-target planning-only blocker run pass structural and traceability checks; canonical format and EARS decisions are recorded.

#### Phase 2 — AC extraction (`qa-ac-extract`)
- **Build / setup deliverables:** Select company-approved AI provider/SDK; build source ingestion (GitHub Issues, Markdown, selectable-text PDF) and `qa-ac-extract` skill + deterministic AC validation and Markdown renderer.
- **Exit gate:** Draft ACs include stable IDs, exact quotes, `explicit`/`inferred` flags, rationale, and open questions; QA lead completes Human Gate 1 without unsupported behavior introduced by normalization.

#### Phase 3 — Test design (`qa-test-design`)
- **Build / setup deliverables:** Build `qa-test-design` skill, coverage-matrix validator, and test-plan Markdown renderer supporting both target-available and no-target planning-only modes.
- **Exit gate:** Scenarios map to approved ACs at the lowest effective level (`component`, `integration`, `e2e`) with recorded exclusions; QA lead completes Human Gate 2.

#### Phase 4 — Test implementation & local execution (`qa-test-implement`)
- **Build / setup deliverables:** Build `qa-test-implement` skill, implementation playbooks/guidance, local test runner orchestration (`pytest` / Playwright Python), JUnit XML result processor, and failure classifier.
- **Exit gate:** Generated tests map to approved scenarios, execute locally against Target 1's verified setup into a fresh `<execution-id>` directory, pass Human Gate 3 code/evidence review, and publish via reviewed PR + approved Issue comment.

#### Phase 5 — Second-example reuse validation
- **Build / setup deliverables:** Run the unchanged workflow and artifact contracts on Validation Target 2 (complex non-budget PRD/spec); optionally evaluate `behave`/Gherkin under A-29.
- **Exit gate:** Traceability and quality checks pass without process redesign (or with explicit documented limitations); QA lead accepts or rejects MVP completion.

#### Draft bundle layout under evaluation (P-10)

```text
<artifact-root>/                 # Default: qa/runs
  <run-id>/
    run-index.<ext>
    run-index.md
    sources/                     # Exact snapshots or immutable references
    ac/
      ac-catalog.<ext>
      ac-catalog.md
    test-plan/
      test-plan.<ext>
      test-plan.md
      features/                  # Optional .feature files (Phase 5 / A-29 only)
    implementation/              # Omitted in planning-only runs (see §5)
      testing-guidance.md
      tests/
    results/                     # Omitted in planning-only runs
      <execution-id>/
        test-manifest.<ext>
        junit.xml
        logs/                    # Optional sanitized diagnostics
```

---

## Part II — Pilot Bindings & Acceptance Gates

### 5. Concrete pilot bindings

| Role | Concrete binding | Rules & constraints |
| --- | --- | --- |
| **QA lead / owner** | `Hesteban` | Sole approval authority at all delivery and workflow gates. |
| **Tooling repository** | `https://github.com/Hesteban/qa-ai-sdlc` | Holds Core Spec (`docs/qa-ai-sdlc-spec.md`), Delivery Plan (`docs/pilot-plan.md`), Handoff (`docs/handoff.md`), fixtures (`fixtures/`), and future canonical skills/schemas/tooling. Must never contain generated target bundles. |
| **Validation Target 1** | `Hesteban/budget-app` | Candidate validation target only. Holds user stories/Issues, app code, existing tests, and generated bundles under `qa/runs/<run-id>/`. Must never contain canonical QA skill/tooling definitions. |
| **Pilot 1 inputs** | Issue `Hesteban/budget-app#40`, `docs/requirements/transaction-categorization.md` (in `budget-app`), and `fixtures/transaction-categorization-march-2026.pdf` (in `qa-ai-sdlc`). | Fictional March 2026 data only. Real financial data, production credentials, and external AI calls are prohibited. |
| **Pilot 1 runner stack** | Plain `pytest` + Playwright Python (`APP_ENV=test` via `.venv/bin/python`). | Gherkin, `pytest-bdd`, `behave`, and `gherkin-official` are excluded from Pilot 1 and Phase 1 (A-28). |
| **Validation Target 2** | Pending selection in Phase 0 | Must be a previously unused, more complex non-budget PRD/technical spec whose content has not shaped the process (A-20). `behave`/Gherkin may be evaluated here only (A-29). |

### 6. Pilot-specific agreed decisions (`A-*`)

Product-agnostic decisions reside in [`docs/qa-ai-sdlc-spec.md` §4](qa-ai-sdlc-spec.md). (`A-14` was never assigned.)

| ID | Pilot / tooling decision |
| --- | --- |
| A-10 | MVP completion follows Option B: ACs, test plans, implementation guidance, and executed test code (A-27); planning-only runs are valid but do not satisfy full MVP completion. |
| A-11 | CI integration is deferred; local execution against a verified setup is mandatory. |
| A-12 | Python is the reference implementation language for local QA tooling. |
| A-13 | `pytest` and Playwright Python are the preferred test tools, subject to the Phase 1 spike. |
| A-16 | Pilot 1 is a thin end-to-end proof; `budget-app` must not shape skills or artifact contracts. |
| A-19 | Phase 0 assesses component, integration, and E2E feasibility; unsafe/unavailable levels require an approved limitation or alternative target before implementation. |
| A-20 | Pilot 2 uses a previously unused, more complex non-budget example without redesigning workflow or artifact contracts. |
| A-22 | Judge the pilot by correctness, coverage, traceability, and execution evidence—never manual timing or ROI claims. |
| A-25 | Two-repo split: `Hesteban/budget-app` for target artifacts; `Hesteban/qa-ai-sdlc` for canonical spec, skills, and tooling. |
| A-28 | Pilot 1 uses plain `pytest` and Playwright Python; no Gherkin, `pytest-bdd`, `behave`, or `gherkin-official`. |
| A-29 | Pilot 2 may evaluate `behave` and Gherkin for suitable behavioral scenarios without altering canonical contracts. |

### 7. Overall pilot acceptance criteria

The MVP pilot succeeds only when all phases complete and:
1. **Product independence & reuse:** Pilot 1 completes end-to-end and Pilot 2 runs the same workflow and artifact contracts without redesign or target-specific rules in canonical skills/schemas.
2. **Feasibility & safe execution:** Test levels are risk-justified, unsupported levels have approved limitations, and local tests run safely against verified setups with zero production data or leaked secrets.
3. **End-to-end traceability & honesty:** Every approved AC has exact source evidence; every scenario links to approved ACs; every accepted test has runner node IDs and local execution evidence; skips/failures are visible and triaged.
4. **Controlled publication & preservation:** Run bundles are indexed, preserve prior executions, merge via human-reviewed PR into `qa/runs/<run-id>/`, and link from human-approved Issue comments.
5. **Explicit QA-lead sign-off:** Limitations are documented and `Hesteban` explicitly accepts MVP completion.

### 8. Open design questions & contract ambiguities to resolve in Phase 1

1. **Pilot-specific open items:** Safe test-level boundaries for `budget-app` (Phase 0); GitHub retention/backup acceptance (Phase 0); selection of Validation Target 2 (Phase 0); canonical format JSON vs. YAML (Phase 1); EARS classification (Phase 1); skill installation/reference mechanism across repos (Phase 1); company-approved AI provider/SDK selection (before Phase 2).
2. **Contract edge cases to lock in Phase 1 schemas:**
   - Where `testing-guidance.md` lives during a planning-only run if `implementation/` is omitted.
   - Whether approving a test plan approves all non-excluded scenarios inside it, and where per-test acceptance is recorded.
   - Material-edit rules that invalidate prior approvals and require new IDs.
   - Whether `test-manifest` is created at implementation time and updated per `<execution-id>`, or generated per execution.
   - How secret redaction interacts with exact input snapshots and quotation verification.