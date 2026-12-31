# QA AI SDLC — Session Handoff

Last updated: **2026-12-30** | Current gate: **Delivery Phase 3 implementation and Human Gate 2 complete for `test-plan-6826856aada2cd50`; Phase 4 not authorized**

Point-in-time operational state for resuming work across sessions. Update this file at milestone transitions; promote durable rules to [`docs/qa-ai-sdlc-spec.md`](qa-ai-sdlc-spec.md) or [`docs/pilot-plan.md`](pilot-plan.md).

---

## 1. Repositories & Workspace Paths

| Item | Location / Identifier | Current state |
| --- | --- | --- |
| **QA tooling repo** | `Hesteban/qa-ai-sdlc` (`~/workspace/Personal/qa_aisdlc`) | Phase 2 is reachable through normal PR #5 merge `c60f3dc42075053f9735aabf48f0c06f0b05ff38`; the AC skill remains pinned to `b48618c544a6e562691020555638fa31de0aca28`. Phase 3 implementation and hardening are on `feat/phase-3-test-design`. |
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
- `fixtures/skill-reference.json` contains only `repo`, full commit SHA, skill path, and version. Its test constructs a commit-pinned raw HTTPS URL for `Hesteban/qa-ai-sdlc`, with no copied skill or submodule. The Phase 1 spike validated the reference mechanism before the canonical skill existed; the Phase 2 pin now targets implementation commit A and will remain reachable after a normal PR merge.
- Verified command: `.venv/bin/python -m pytest -q` → **20 passed**, no warnings. Canonical code and tests contain no Pilot 1 domain logic.
- Architecture-flow integration verification on 2026-12-15:
  - Pre-edit baseline: `.venv/bin/python -m pytest -q` → **20 passed**, no warnings.
  - Focused: `.venv/bin/python -m pytest -q tests/test_architecture_flows.py` → **2 passed**, no warnings.
  - Final full suite: `.venv/bin/python -m pytest -q` → **22 passed**, no warnings.
  - Synthetic bundle round trips produced byte-identical `run-index.json` files on reindexing; the target-available manifest stayed `draft` with every test `pending`.
- **Transition:** `Hesteban` approved the Phase 1 exit and authorized Phase 2 on 2026-12-18. PR `#2` and documentation follow-ups PR `#3`/`#4` were merged and present at clean base `ec81320` before Phase 2 edits began.

#### Lightweight EARS evaluation (P-05, accepted)

| Sample source | EARS formulation used for the check |
| --- | --- |
| Issue `#40` AC 1 — `common` persistence | **When** a user saves a transaction categorized as `common`, the system **shall** preserve the `common` category **when** the transaction is reloaded. |
| Issue `#40` AC 3 — shared split | The system **shall** include `common` expenses in the shared-expense settlement using a 50/50 split between the two users. |
| Issue `#40` AC 4 — personal exclusion | The system **shall** exclude `personal` expenses from the shared-expense balance. |
| Issue `#40` AC 5 — recalculation | **When** the monthly settlement is recalculated, the system **shall** use each transaction's saved category to calculate the monthly summary. |

**Decision (`Hesteban`, 2026-12-14):** EARS syntax is **optional**, recommended for behavioral ACs where triggers improve reviewability, and never forced on constraints or open questions. Making it mandatory would add boilerplate without improving precision and could encourage unsupported triggers or behavior. Failed saves and concurrent edits remain open questions; no behavior was inferred.

### Phase 2 checklist (tooling implemented; Human Gate 1 review complete)

1. [x] Add MCP-payload Issue ingestion, UTF-8 Markdown ingestion, and `pypdf` selectable-text ingestion with pre-persistence redaction, safe metadata, exact sanitized snapshots, and page/line locators.
2. [x] Add canonical `skills/qa-ac-extract/SKILL.md`, stable content-derived IDs, forced draft states, canonical contract/evidence validation, and stdlib Markdown rendering. No skill or tooling was copied into a target repository.
3. [x] Add synthetic tests for stable IDs, exact quotations, inferred rationale, open questions, redaction, malformed drafts, unsupported PDFs, draft-only generation, canonical JSON, and Markdown round trips. Fixed harness-draft fixtures keep tests deterministic; no external model or production service is called.
4. [x] **Harness alignment:** P-11 now uses the agent harness model directly for semantic extraction, with no repository provider API, SDK, endpoint, API-key, or model-environment configuration. The skill ingests only an explicit QA-member source list and invokes only each selected source's required connector.
5. [x] **Human Gate 1:** Review the local draft catalog and either approve/reject its ACs or request changes. Phase 3 remains unauthorized.
6. [x] **Publication follow-up:** Implementation commit A is `b48618c544a6e562691020555638fa31de0aca28`, and `fixtures/skill-reference.json` is pinned to A in the reference-update commit. Human PR review and a normal merge commit remain pending; do not auto-merge.

#### Phase 2 working state — 2026-12-18

- Previous local draft location: `<temporary-root>/pilot-1-ac-draft/` with three sanitized snapshots under `sources/`, canonical `ac/ac-catalog.json`, and generated `ac/ac-catalog.md`. That temporary pre-alignment review output is not a published or preservation-approved run bundle and can be regenerated for the selected sources when review resumes; no `budget-app` or remote repository write occurred.
- The previous draft was harness-authored in this agent session from the three explicitly selected synthetic Pilot 1 inputs. The aligned deterministic entry point is now `catalog_from_draft`, re-verified with fixed synthetic fixtures; no external provider SDK or separate model API is used. Artifact `ac-catalog-5b2b3607922c49d8` and all seven ACs remain `draft` with no reviewer metadata. Five behavioral ACs use EARS where useful; two synthetic-data/security constraints remain non-EARS.
- Previous draft canonical model validation and exact-quote validation passed for all `25` evidence items. Every AC had evidence from all three sources (`Issue #40`, commit-pinned companion Markdown, and commit-pinned selectable-text PDF); source coverage was `7/7` for each source. The sources required `0` redactions. Unsupported-blank-PDF rejection and redaction behavior are covered separately by synthetic tests.
- Unresolved catalog questions: **What should happen when saving a category fails?** and **What should happen when two users edit the same transaction concurrently?** No failure, concurrency, or conflict-resolution behavior was inferred. The draft has `7` explicit and `0` inferred ACs; inferred-AC rationale enforcement is covered by tests.
- Verification: focused Phase 2 tests `.venv/bin/python -m pytest -q tests/test_sources.py tests/test_ac_extract.py` → **11 passed**, no warnings. Full suite `.venv/bin/python -m pytest -q` → **33 passed**, no warnings.
- `docs/architecture.md` now records explicit source selection → conditional ingestion → harness-authored draft → canonical JSON/validation → Markdown and its filesystem effects. P-11 records harness-managed semantic extraction and selected-source boundaries. P-12 is accepted: IDs are stable for identical drafted content, independently worded drafts may receive new IDs, and evidence locators derive from sanitized snapshots.
- Source-mode coverage: the Issue-only harness run is complete. PDF-only and mixed-source harness runs are nice-to-have checks for later testing phases, not Phase 2 blockers.
- Generated AC Markdown now centralizes exact duplicate open questions with explicit AC relationships under accepted P-13. Catalog-only questions remain visibly unassigned, per-AC presentation repetition is removed, and canonical JSON associations and review states are unchanged. Regenerating Markdown applies this presentation without migrating the canonical artifact.
- **QA-lead clarification:** Open questions are nonblocking review flags independent of AC/catalog approval. Core Spec §2.2 now records that rule, and the AC contract no longer rejects human-approved ACs with open questions; evidence remains required for approval.
- **Stop point:** Human Gate 1 review is recorded complete; Phase 3 remains unauthorized. No test design has started. Local implementation/reference commits are complete, but PR review and merge remain pending; no Issue comment or target-repository write was performed.

### Phase 3 checklist (implementation and Human Gate 2 complete)

1. [x] Start from clean merged `main` at `c60f3dc42075053f9735aabf48f0c06f0b05ff38`; verify both Phase 2 commits are reachable, the pinned `qa-ac-extract` skill resolves at implementation commit `b48618c544a6e562691020555638fa31de0aca28`, and the baseline suite passes. Create authorized branch `feat/phase-3-test-design`.
2. [x] Add canonical `skills/qa-test-design/SKILL.md` and `src/qa_ai_sdlc/test_design.py`. The harness owns semantic design; deterministic tooling owns stable identities, exact catalog references, draft states, coverage validation, canonical JSON, and generated plan/guidance Markdown. No provider integration or target-specific behavior was added.
3. [x] Extend the existing scenario/plan contracts with review metadata, risk/level rationale, explicit data needs, and plan open questions. Strengthen `validate_test_plan` to reject scenario links omitted from coverage; reuse the existing serializer and bundle indexer.
4. [x] Add synthetic approved-catalog tests for approval inputs, coverage, dispositions/rationale, observable results, level selection, exclusions, draft-only output, both target modes, planning-only blockers/absences, rendering, and nonblocking open questions.
5. [x] **Human Gate 2:** Review and approve a concrete draft test-plan revision before any implementation. Phase 4 remains unauthorized.
6. [x] **Pilot 1 input blocker:** Supply an exact approved Pilot 1 AC-catalog revision with explicit human reviewer identity and timestamp. The previous Issue-only `ac-catalog-ecdb6918fecd207c` remains draft and was not used.

#### Phase 3 working state — 2026-12-30

- Preconditions at clean merged base: `.venv/bin/python -m pytest -q` → **33 passed**, no warnings. PR #5 contains handoff `f0142b90ea9206488200976091b979de4a4cf5b3` and was merged through normal merge commit `c60f3dc`. GitHub has no submitted PR #5 review record; `Hesteban` explicitly directed continuation on 2026-12-30, so no review is inferred or claimed.
- Draft generation ignores supplied identity/review metadata, derives stable `S-*` scenario and `test-plan-*` artifact IDs, remaps temporary coverage IDs, and carries exact catalog/AC/plan open questions. Plans and scenarios always start as `draft`; validation leaves review states unchanged. Human Gate 2 approves the plan and contained scenarios together.
- Synthetic draft artifacts are written only to pytest temporary roots as `test-plan/test-plan.json`, `test-plan/test-plan.md`, and `test-plan/testing-guidance.md`. Both target-available and planning-only indexes pass bundle validation. Neither mode creates implementation code, manifests, results, or execution claims during Phase 3; planning-only guidance contains both explicit blockers.
- Synthetic coverage checks include an `in_scope` component scenario linked to an approved AC, complete coverage, explicit AC exclusion, deferred/excluded rationale, and rejection of missing, unknown, non-`in_scope`, contradictory, and scenario-omitting matrix links. These are tooling fixtures, not Pilot 1 coverage or human approvals.
- Open questions remain visible and nonblocking. Pilot 1 questions about save failure and concurrent edits remain unresolved; no behavior was inferred. The later Issue-only run `budget-app-issue-40` produced approved catalog `ac-catalog-6df09b1a6750d91d` with seven approved ACs and exact evidence, followed by approved plan `test-plan-6826856aada2cd50` with three approved scenarios, five scenario-covered ACs, and two explicit exclusions. Both canonical artifacts and the plan/catalog chain validated successfully; Human Gate 2 is complete for this revision.
- Verification: focused `.venv/bin/python -m pytest -q tests/test_test_design.py` → **21 passed**, no warnings. Full `.venv/bin/python -m pytest -q` → **54 passed**, no warnings. `git diff --check` passed.
- `docs/architecture.md` records the Phase 3 data flow and filesystem effects; P-14 records the durable harness/design decisions. No commit, push, merge, target-repository write, or Issue comment was performed.
- **Stop point:** Phase 3 and Human Gate 2 are complete for the exact revisions above. The local temporary bundle is not a durable published bundle. Phase 4 implementation still requires separate authorization and target-readiness verification.

### Phase 3 hardening — notation and durable run status (2026-12-30)

- QA lead accepted the evaluation in `docs/test-plan-notation-evaluation.md`. P-15 keeps optional EARS at the AC layer and maps structured scenario preconditions/actions/results to generated `Given`/`When`/`Then`, with `And` for additional steps. Canonical JSON and gates are unchanged; no `.feature` files, Gherkin dependencies, or execution tooling were added.
- A-38/P-16 now make `run-index.md` the generated human run home. `refresh_run_index` reads current canonical AC/plan artifacts, revalidates their chain, and writes derived current gate, next action, exact revisions, review metadata, sources, questions, and blockers before refreshing canonical `run-index.json`. No derived status or copied approval fields were added to canonical index JSON.
- Gate derivation covers AC extraction, Human Gate 1, AC/plan rework and supersession, test design, Human Gate 2, planning-only stop, implementation blocked, and implementation readiness. Delivery authorization is never inferred; external blockers can remain in `RunIndex` without editing an approved plan.
- Planning-only `RunIndex` validation now requires testing guidance once a test-plan artifact exists, while allowing source/AC-only Gate 1 bundles before guidance exists. Implementation/results remain forbidden.
- Both canonical skills now require index/status refreshes after artifact generation and review-only changes. `qa-ac-extract` also requires explicit run identity and target/planning inventory inputs rather than inferring target availability.
- Verification: focused `.venv/bin/python -m pytest -q tests/test_test_design.py tests/test_bundles.py tests/test_contracts.py` → **44 passed**, no warnings. Full `.venv/bin/python -m pytest -q` → **59 passed**, no warnings. Disk-only tests reconstruct Gate 1/Gate 2 and produce byte-identical indexes on repeated refresh. Derived status rejects implementation/execution inventories until Phase 4 extends it; low-level JSON indexing remains available.
- `docs/architecture.md`, `docs/qa-ai-sdlc-spec.md`, `docs/pilot-plan.md`, `README.md`, and the notation evaluation record the implemented boundaries. No commit, push, merge, target-repository write, or Issue comment was performed. Phase 4 remains unauthorized.
