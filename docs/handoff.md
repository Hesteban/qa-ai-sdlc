# QA AI SDLC — Session Handoff

Last updated: **2026-12-14** | Current gate: **Delivery Phase 1 implementation complete → QA-lead exit review pending; Phase 2 not authorized**

Point-in-time operational state for resuming work across sessions. Update this file at milestone transitions; promote durable rules to [`docs/qa-ai-sdlc-spec.md`](qa-ai-sdlc-spec.md) or [`docs/pilot-plan.md`](pilot-plan.md).

---

## 1. Repositories & Workspace Paths

| Item | Location / Identifier | Current state |
| --- | --- | --- |
| **QA tooling repo** | `Hesteban/qa-ai-sdlc` (`~/workspace/Personal/qa_aisdlc`) | Phase 1 contracts, bundle tooling, JUnit parser, tests, and skill-reference fixture are implemented; ready for QA-lead exit review. |
| **Validation Target 1** | `Hesteban/budget-app` (`~/workspace/Personal/budget`) | `HEAD -> main, origin/main` at `58fbe3f` (`58fbe3f06c64f68cf702c36c9698a9e4f7b3cb63`, Merge PR `#41`). Read its `AGENTS.md` before changes. |
| **Pilot 1 inputs** | Issue `Hesteban/budget-app#40`, `docs/requirements/transaction-categorization.md` (merged via PR `#41`), `fixtures/transaction-categorization-march-2026.pdf` | Fictional March 2026 dataset only (settlement oracle: User B owes User A EUR 20.00). |
| **Artifact root** | `qa/runs/<run-id>/` in `Hesteban/budget-app` | Created on first run and published via human-reviewed PR (not pre-created empty). |
| **QA owner** | `Hesteban` | Sole approval authority for gates and external posts. |

---

## 2. Verified `budget-app` Baseline & Scope Boundaries

- **Baseline revision:** `58fbe3f` (`Merge pull request #41 from Hesteban/qa/synthetic-transaction-categorization`).
- **Baseline test status:** `126` unit tests and `4` non-AI Playwright acceptance tests pass locally using `APP_ENV=test` and `.venv/bin/python` directly.
- **Virtualenv caveat:** Do **not** run `source .venv/bin/activate`; its activation script and entry-point shebangs point to an old `<legacy-workspace>/budget/.venv` path. Always invoke `.venv/bin/python` directly.
- **Feasibility & safety boundaries:**
  - Component and UI acceptance tests against the local test/fake setup are verified and safe.
  - Real external services (production Supabase, external LLM flows) and full production-like E2E are excluded from the MVP spike unless separately configured and approved.

---

## 3. Phase Transition & Immediate Next Actions

### Phase 0 status (closed)
- [x] Tooling and pilot target repositories established; synthetic Issue `#40`, companion Markdown (PR `#41`), and text-based PDF fixture ready.
- [x] GitHub MCP read/comment and scoped PR workflows verified.
- [x] `budget-app` baseline verified at `58fbe3f` (`130` unit + `3` Playwright tests) and safe test boundaries defined.
- [x] Validation Target 2 deferred to Phase 5 (core contracts kept product-independent).
- [x] **QA-lead sign-off (`Hesteban`):** Authorize **Phase 1 — Contracts, bundle & toolchain spike** (and update status headers in `docs/pilot-plan.md` and `docs/handoff.md` once authorized).

### Phase 1 checklist (implementation complete)
1. [x] Select deterministic JSON and complete the lightweight EARS check on four Pilot 1 ACs. **QA-lead decision:** `optional`, as recorded under P-05.
2. [x] Define draft Pydantic v2 models and deterministic validators for `ac-catalog`, `test-plan`, `test-manifest`, `run-index`, and review transitions in `src/qa_ai_sdlc/contracts.py`.
3. [x] Implement and test bundle indexing (missing/unlisted file detection, deterministic relative paths, rerun preservation under `<execution-id>`, and planning-only blocker/layout validation).
4. [x] Run a minimal `pytest` / Playwright spike producing JUnit XML and a valid draft test manifest; define and test the version-pinned cross-repo skill-reference fixture.

#### Phase 1 working state — 2026-12-14

- Core Spec A-09/A-30–A-34 and pilot tooling decisions A-35–A-37 are recorded. P-10 now places guidance at `test-plan/testing-guidance.md` and uses `.json` canonical artifacts.
- Local tooling environment: Python 3.11.4, Pydantic 2.14.4, `pypdf` 7.3.1, and `pytest` 9.2.0 in `.venv`. Dependency installation used `PIP_CONFIG_FILE=/dev/null` to bypass the user-level pip index configuration; no global configuration changed.
- `pypdf` extracted one readable selectable-text page from the Pilot 1 PDF. Native PDF attachment reading was unavailable, so extraction used the selected `pypdf` path directly.
- `src/qa_ai_sdlc/bundles.py` writes deterministic canonical `run-index.json` files and validates missing/unlisted files, planning-only absences, and multiple preserved execution directories. Tests also reject execution records or completion fields in planning-only indexes.
- Real target spike at budget revision `58fbe3f06c64f68cf702c36c9698a9e4f7b3cb63`: `APP_ENV=test .venv/bin/python -m pytest tests/e2e/test_summary.py::test_summary_page_shows_march_2026_report -q --junitxml=<temporary-root>/results/execution-1/junit.xml` → **1 passed**. No production service or external LLM flow was invoked, and no target-repository file changed.
- `src/qa_ai_sdlc/junit.py` parsed `tests/e2e/test_summary.py::test_summary_page_shows_march_2026_report[chromium]` as `passed` into `<temporary-root>/results/execution-1/test-manifest.json`; model validation passed. The structural-spike manifest remains `draft` with per-test acceptance `pending`; synthetic parser tests cover skips, failures, and errors.
- `fixtures/skill-reference.json` contains only `repo`, full commit SHA, skill path, and version. Its test constructs a commit-pinned raw HTTPS URL for `Hesteban/qa-ai-sdlc`, with no copied skill or submodule. The referenced canonical skill remains Phase 2 work; this spike validates the reference mechanism only.
- Verified command: `.venv/bin/python -m pytest -q` → **20 passed**, no warnings. Canonical code and tests contain no Pilot 1 domain logic.
- Architecture-flow integration verification on 2026-12-15:
  - Pre-edit baseline: `.venv/bin/python -m pytest -q` → **20 passed**, no warnings.
  - Focused: `.venv/bin/python -m pytest -q tests/test_architecture_flows.py` → **2 passed**, no warnings.
  - Final full suite: `.venv/bin/python -m pytest -q` → **22 passed**, no warnings.
  - Synthetic bundle round trips produced byte-identical `run-index.json` files on reindexing; the target-available manifest stayed `draft` with every test `pending`.
- **Stop point:** Phase 1 implementation is complete. Await `Hesteban`'s Phase 1 exit review; do not start Phase 2.

#### Lightweight EARS evaluation (P-05, accepted)

| Sample source | EARS formulation used for the check |
| --- | --- |
| Issue `#40` AC 1 — `common` persistence | **When** a user saves a transaction categorized as `common`, the system **shall** preserve the `common` category **when** the transaction is reloaded. |
| Issue `#40` AC 3 — shared split | The system **shall** include `common` expenses in the shared-expense settlement using a 50/50 split between the two users. |
| Issue `#40` AC 4 — personal exclusion | The system **shall** exclude `personal` expenses from the shared-expense balance. |
| Issue `#40` AC 5 — recalculation | **When** the monthly settlement is recalculated, the system **shall** use each transaction's saved category to calculate the monthly summary. |

**Decision (`Hesteban`, 2026-12-14):** EARS syntax is **optional**, recommended for behavioral ACs where triggers improve reviewability, and never forced on constraints or open questions. Making it mandatory would add boilerplate without improving precision and could encourage unsupported triggers or behavior. Failed saves and concurrent edits remain open questions; no behavior was inferred.
