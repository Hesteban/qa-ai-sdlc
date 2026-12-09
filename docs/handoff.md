# QA AI SDLC — Session Handoff

Last updated: **2026-12-09** | Current gate: **Delivery Phase 0 complete → Ready to authorize Phase 1**

Point-in-time operational state for resuming work across sessions. Update this file at milestone transitions; promote durable rules to [`docs/qa-ai-sdlc-spec.md`](qa-ai-sdlc-spec.md) or [`docs/pilot-plan.md`](pilot-plan.md).

---

## 1. Repositories & Workspace Paths

| Item | Location / Identifier | Current state |
| --- | --- | --- |
| **QA tooling repo** | `Hesteban/qa-ai-sdlc` (`~/workspace/Personal/qa_aisdlc`) | Living docs organized under `docs/` (`qa-ai-sdlc-spec.md`, `pilot-plan.md`, `handoff.md`) and `fixtures/`; ready for review/commit. |
| **Validation Target 1** | `Hesteban/budget-app` (`~/workspace/Personal/budget`) | `HEAD -> main, origin/main` at `58fbe3f` (`58fbe3f06c64f68cf702c36c9698a9e4f7b3cb63`, Merge PR `#41`). Read its `AGENTS.md` before changes. |
| **Pilot 1 inputs** | Issue `Hesteban/budget-app#40`, `docs/requirements/transaction-categorization.md` (merged via PR `#41`), `fixtures/transaction-categorization-march-2026.pdf` | Fictional March 2026 dataset only (settlement oracle: User B owes User A EUR 20.00). |
| **Artifact root** | `qa/runs/<run-id>/` in `Hesteban/budget-app` | Created on first run and published via human-reviewed PR (not pre-created empty). |
| **QA owner** | `Hesteban` | Sole approval authority for gates and external posts. |

---

## 2. Verified `budget-app` Baseline & Scope Boundaries

- **Baseline revision:** `58fbe3f` (`Merge pull request #41 from Hesteban/qa/synthetic-transaction-categorization`).
- **Baseline test status:** `126` unit tests and `4` non-AI Playwright acceptance tests pass locally using `APP_ENV=test` and `.venv/bin/python` directly.
- **Virtualenv caveat:** Do **not** run `source .venv/bin/activate`; its activation script and entry-point shebangs point to an old `/Users/cx02522/budget/.venv` path. Always invoke `.venv/bin/python` directly.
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
- [ ] **QA-lead sign-off (`Hesteban`):** Authorize **Phase 1 — Contracts, bundle & toolchain spike** (and update status headers in `docs/pilot-plan.md` and `docs/handoff.md` once authorized).

### Phase 1 next actions (once authorized)
1. Spike canonical format (`JSON` vs. `YAML 1.2`) and `EARS` normalization on the Pilot 1 inputs.
2. Define draft schemas and deterministic validators for `ac-catalog`, `test-plan`, `test-manifest`, and `run-index`.
3. Validate bundle indexing (missing/unlisted file detection, rerun preservation under `<execution-id>`, and planning-only blocker output).
4. Run a minimal `pytest` / Playwright spike producing JUnit XML and verify skill referencing from `qa-ai-sdlc`.