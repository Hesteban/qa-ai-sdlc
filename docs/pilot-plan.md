# QA AI SDLC — Delivery Plan & Pilot Bindings

Status: **Delivery Phase 3 test-design harness workflow and tooling implemented; Human Gate 2 complete for `test-plan-6826856aada2cd50`; Phase 4 not authorized.**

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

These are candidate defaults unless explicitly marked accepted. (`P-03`, `P-04`, `P-07`–`P-09` are unused.)

| ID | Proposed default | Evaluation & confirmation goal |
| --- | --- | --- |
| P-01 | Decompose AI capabilities into three skills: `qa-ac-extract` (Phase 2), `qa-test-design` (Phase 3), and `qa-test-implement` (Phase 4). | Confirm boundaries align with Human Gates 1–3 without duplicating deterministic Python validation. |
| P-02 | Split responsibilities across AI (semantic extraction/design/code), Python (deterministic ingestion, validation, rendering, result processing), and Humans (approvals). | Verify no AI step is used where deterministic code suffices. |
| P-05 | **Accepted:** EARS syntax is `optional`, recommended for behavioral ACs where triggers improve reviewability, and never forced on constraints or open questions. | Four Pilot 1 behavioral ACs supported the recommendation; QA lead `Hesteban` approved it on 2026-12-14. It must not encourage invented behavior. |
| P-06 | **Accepted:** Use deterministic JSON through Python stdlib `json` as the canonical artifact serialization. | Authoritative rule: Core Spec A-09. No YAML comparison spike. |
| P-10 | Use the draft internal bundle layout (`run-index`, `sources/`, `ac/`, `test-plan/`, `implementation/`, `results/<execution-id>/`) under `qa/runs/<run-id>/`. | Validate missing-file, unlisted-file, rerun preservation, and the approved planning-only layout in Phase 1. |
| P-11 | **Accepted for the harness workflow:** The agent harness model performs semantic AC extraction directly through the canonical skill. Repository tooling accepts harness-authored draft JSON; it contains no provider API, SDK, endpoint, API-key, or model-environment configuration. The QA member explicitly selects each source, and only that source's required connector is used. | Issue-only harness execution is complete. PDF-only and mixed-source sessions are nice-to-have checks during later testing phases, not Phase 2 blockers. |
| P-12 | **Accepted:** Derive stable AC IDs from original/normalized content and artifact IDs from draft catalog content using SHA-256; ignore draft-supplied identity/review metadata and derive evidence paths/locators from sanitized snapshots. | QA lead `Hesteban` accepted the deterministic identity behavior and snapshot-derived locators on 2026-12-18. IDs are stable for identical drafted content, not guaranteed across independently worded drafts. |
| P-13 | **Accepted for generated AC Markdown:** Centralize exact duplicate open questions, list their explicitly related AC IDs, and preserve catalog-level scope. Catalog-only questions remain `not explicitly assigned`; no applicability is inferred and canonical JSON associations remain unchanged. | Verify duplicate questions appear once, distinct questions remain separate, and rendering does not change canonical JSON or review state. |
| P-14 | **Accepted for the Phase 3 harness workflow:** The harness performs semantic test design from an exact approved catalog. Deterministic tooling derives SHA-256 scenario/plan IDs, remaps temporary coverage links, carries exact open questions, and forces plan/scenario drafts. Scenarios require risk and lowest-effective-level rationale; stdlib rendering produces only canonical plan JSON plus generated plan/guidance Markdown. Human Gate 2 owns plan and contained scenario review together. | Synthetic tests cover approved/unapproved inputs, complete and inconsistent coverage, dispositions, observable results/data needs, both target modes, planning-only blockers and absences, rendering, and approval with open questions. Pilot 1 Human Gate 2 evidence is recorded in the handoff. |
| P-15 | **Accepted:** Keep optional EARS at the AC layer. Use Gherkin-friendly structured scenario wording, with `preconditions` → `Given`, `actions` → `When`, and `expected_results` → `Then`; generated Markdown supplies `And` for additional steps. Canonical JSON stores only the structured text. Actual Gherkin files/tools still require separate authorization. | The evaluation note records the rationale. Renderer tests verify all keywords, unchanged JSON, and observable assertions without EARS `shall` wording. |
| P-16 | **Accepted implementation for A-38:** `refresh_run_index` loads current canonical AC/plan artifacts, derives the current gate and next action, and regenerates `run-index.md` plus canonical inventory. Source/AC-only planning-only indexes omit guidance until a test-plan artifact exists. | Synthetic disk-only tests cover Gate 1, Gate 2, rejection/rework, planning-only completion, target readiness, external blockers, and byte-identical resume regeneration. |

### 3. Technology & format selections and evaluations

The QA lead has pre-selected the MVP JSON, validation, PDF, and Markdown toolchain below for direct use without side-by-side library benchmarks. Remaining candidates require small, evidence-based spikes before adoption. Listing a package does not authorize installing it.

| Area | Selection or candidates | Evaluation focus |
| --- | --- | --- |
| **Canonical serialization** | **Selected:** JSON via Python stdlib `json` | UTF-8, sorted keys, 2-space indentation, direct Unicode, and deterministic diffs (A-09). |
| **Artifact validation & models** | **Selected:** Pydantic v2 | Draft schemas plus custom cross-reference and review-state invariants. |
| **PDF extraction** | **Selected:** `pypdf` | Pure-Python, page-level selectable-text extraction; revisit only if readable-text layout proves unusable. |
| **Markdown handling** | **Selected:** Python stdlib | No Markdown parser dependency. |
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
  - Apply the selected JSON/Pydantic v2/`pypdf`/stdlib-Markdown toolchain; complete the lightweight EARS check and minimal `pytest`/Playwright JUnit XML spike.
- **Exit gate:** Both a minimal target-available end-to-end chain and a no-target planning-only blocker run pass structural and traceability checks; canonical format and EARS decisions are recorded.

#### Phase 2 — AC extraction (`qa-ac-extract`)
- **Build / setup deliverables:** Use the agent harness model for semantic extraction; build explicitly selected source ingestion (GitHub Issues, Markdown, selectable-text PDF) and the `qa-ac-extract` skill + deterministic AC validation and Markdown renderer. No repository-level AI provider integration is required.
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
    run-index.json
    run-index.md
    sources/                     # Exact sanitized snapshots or immutable references
    ac/
      ac-catalog.json
      ac-catalog.md
    test-plan/
      test-plan.json
      test-plan.md
      testing-guidance.md        # Canonical guidance location, including planning-only runs
      features/                  # Optional .feature files (Phase 5 / A-29 only)
    implementation/              # Generated test code only; omitted in planning-only runs
      tests/
    results/                     # Omitted in planning-only runs
      <execution-id>/
        test-manifest.json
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
| A-35 | Use Pydantic v2 for draft artifact models, structural validation, and custom cross-reference/review-state invariants; no comparative validation-library spike. |
| A-36 | Use `pypdf` for page-level selectable-text extraction; revisit only if readable-text layout proves unusable. Scanned PDFs/OCR remain excluded. |
| A-37 | Use Python stdlib string/regex handling for Markdown; do not add `markdown-it-py`. |

### 7. Overall pilot acceptance criteria

The MVP pilot succeeds only when all phases complete and:
1. **Product independence & reuse:** Pilot 1 completes end-to-end and Pilot 2 runs the same workflow and artifact contracts without redesign or target-specific rules in canonical skills/schemas.
2. **Feasibility & safe execution:** Test levels are risk-justified, unsupported levels have approved limitations, and local tests run safely against verified setups with zero production data or leaked secrets.
3. **End-to-end traceability & honesty:** Every approved AC has exact source evidence; every scenario links to approved ACs; every accepted test has runner node IDs and local execution evidence; skips/failures are visible and triaged.
4. **Controlled publication & preservation:** Run bundles are indexed, preserve prior executions, merge via human-reviewed PR into `qa/runs/<run-id>/`, and link from human-approved Issue comments.
5. **Explicit QA-lead sign-off:** Limitations are documented and `Hesteban` explicitly accepts MVP completion.

### 8. Open design questions & contract ambiguities

1. **Pilot-specific open items:** Phase 0 is closed and Validation Target 2 remains deferred to Phase 5. Provider/SDK selection is not a Phase 2 blocker under accepted P-11 because the harness supplies the model. Canonical JSON is resolved under A-09; the EARS decision and cross-repo skill-reference spike are complete.
2. **Contract edge cases resolved for Phase 1:** Guidance location, scenario/test approval granularity, material-edit invalidation and supersession, per-execution manifest lifecycle, and sanitized exact snapshots are normative in the Core Spec §§3.2–3.7 (A-30–A-34). Phase 1 models and validators enforce those rules rather than redefine them here.
