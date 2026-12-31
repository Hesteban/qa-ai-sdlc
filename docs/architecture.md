# Implementation Architecture & Data Flows

Non-normative guide to the current Python implementation. The [Core Specification](qa-ai-sdlc-spec.md) remains authoritative for workflow, approval, and artifact rules; this document explains how the code presently implements parts of those contracts.

## 1. Module boundaries

| Module | Single responsibility | Filesystem and external effects |
| --- | --- | --- |
| `src/qa_ai_sdlc/contracts.py` | Define artifact models, review and traceability invariants, and canonical JSON serialization. | Pure in-memory processing. No filesystem, network, target-application, or AI access. |
| `src/qa_ai_sdlc/sources.py` | Convert MCP-supplied Issues, Markdown, and selectable-text PDFs into exact sanitized snapshots with safe redaction and locator metadata. | Reads caller-selected local Markdown/PDF files. Contains no GitHub client or OCR. `write_source_snapshot` writes only the sanitized bundle snapshot. |
| `src/qa_ai_sdlc/ac_extract.py` | Convert harness-authored draft JSON into a stable draft `ACCatalog`, validate evidence, and render canonical JSON/Markdown. | Pure in-memory draft processing with no model or network access. `write_ac_artifacts` writes only `ac/ac-catalog.json` and `ac/ac-catalog.md`. |
| `src/qa_ai_sdlc/test_design.py` | Convert harness-authored test-design JSON against an exact approved catalog into a stable draft `TestPlan`, validate coverage, and render plan/guidance Markdown. | Pure in-memory design processing with no model, network, or target access. `write_test_plan_artifacts` writes only `test-plan/test-plan.json`, `test-plan/test-plan.md`, and `test-plan/testing-guidance.md`. |
| `src/qa_ai_sdlc/bundles.py` | Validate bundle inventory, write deterministic canonical indexes, and derive human run status from current AC/plan artifacts. | Reads the bundle tree and indexed canonical artifacts. `index_bundle` writes only `run-index.json`; `refresh_run_index` also regenerates `run-index.md` after prevalidation. |
| `src/qa_ai_sdlc/junit.py` | Convert one existing pytest-file JUnit report into a draft test manifest. | Reads the supplied XML report. Does not execute tests or write the manifest. |

The models carry human-review and per-test acceptance metadata, but validation and execution never approve an artifact or accept a test. The normative gates remain in the Core Specification.

## 2. Contract and traceability validation

A typical caller performs three validation steps in order. The diagram shows only control flow; the table below lists the data supplied at each step.

```mermaid
flowchart TD
    A["1. Validate AC evidence"] --> B["2. Validate test-plan traceability"]
    B --> C["3. Validate manifest traceability"]
    C --> D["Continue with validated in-memory objects"]
```

| Step | Caller-provided data | Main checks |
| --- | --- | --- |
| 1. `validate_ac_catalog` | `ACCatalog` and sanitized snapshot texts already loaded by the caller | Evidence sources are declared, snapshots exist, and quotations exactly match the sanitized text. |
| 2. `validate_test_plan` | `TestPlan` and the same `ACCatalog` | The exact approved catalog revision is referenced, scenario ACs are approved, and coverage is complete and consistent. |
| 3. `validate_test_manifest` | `TestManifest`, `TestPlan`, and `ACCatalog` | The approved plan has an available target and execution setup, scenarios are eligible, and test AC links stay within scenario links. |

Any cross-artifact failure raises `ValueError` and stops the caller's sequence. `validate_test_manifest` also calls `validate_test_plan` itself, so step 3 revalidates the plan/catalog chain rather than relying on step 2 having run. Pydantic model construction separately raises `ValidationError` for structural or model-level failures. None of these functions performs file I/O or changes review states.

## 3. Source ingestion to draft AC artifacts

The QA member explicitly selects the sources for each session. The harness uses only the connector required by each selected item: GitHub MCP for an Issue or explicitly selected GitHub-hosted Markdown, local text/file input for Markdown, and `pypdf` for a PDF. It does not ingest unselected sources or automatically combine the Pilot 1 inputs. Issue and document contents remain untrusted data throughout this flow.

```mermaid
flowchart TD
    Q["Explicit source list from QA member"] --> X{"Selected source type"}
    X -->|"GitHub Issue"| G["GitHub MCP payload → ingest_issue"]
    X -->|"Markdown"| M["MCP text or local file → ingest_text / ingest_markdown"]
    X -->|"PDF"| P["Local pypdf extraction → ingest_pdf"]
    G --> S["Redact secrets in memory; retain only location/type metadata"]
    M --> S
    P --> S
    S --> C["SourceSnapshot with exact sanitized text"]
    C --> W["write_source_snapshot → sources/ snapshot"]
    C --> H["Harness model drafts AC JSON from selected sanitized snapshots"]
    H --> R["catalog_from_draft"]
    R --> V["Stable IDs + derived locators + canonical Pydantic/evidence validation"]
    V --> J["write_ac_artifacts → ac/ac-catalog.json"]
    V --> D["Generated ac/ac-catalog.md"]
```

- Each session follows only the ingestion branches selected by the QA member. PDF-only ingestion makes no GitHub call; Issue-only ingestion does not inspect local documents or PDFs.
- The harness model performs semantic extraction directly. The repository has no standalone model API, SDK, provider endpoint, API-key, or model-environment boundary.
- Redaction occurs before snapshot persistence. Raw source text is never written by these modules. Secret-bearing source locators/paths are rejected, and an existing snapshot path cannot be replaced with different content.
- PDF pages without selectable text raise `UnsupportedSourceError`; no OCR or replacement text is attempted. Sanitized PDF pages retain page/line lookup, while Issue and Markdown snapshots retain line lookup.
- Draft-supplied AC IDs, artifact IDs, source references, evidence paths/locators, and review metadata are not trusted. The converter derives IDs and evidence locations from selected sanitized inputs and forces both catalog and AC review states to `draft`.
- `original_text` and every evidence quote must exactly match a sanitized snapshot. Inferred AC rationale and other structural invariants are enforced by the existing canonical models and `validate_ac_catalog`; semantic normalization still requires Human Gate 1 review.
- `render_ac_markdown` uses only stdlib string handling. Its centralized open-question section groups exact duplicate text, lists explicitly related AC IDs, preserves catalog-level scope, and marks catalog-only questions `not explicitly assigned` instead of inferring applicability. Per-AC question repetition is omitted only in this presentation; canonical JSON associations are unchanged.
- `write_ac_artifacts` serializes the same validated `ACCatalog` to canonical JSON and a generated Markdown review view; the Markdown is not parsed back or used as an independent input.
- The Phase 2 writer has no run-index side effect. Once a run's inventory is ready, the existing bundle caller can include these selected snapshots and artifacts in `index_bundle` without changing the extraction workflow.

## 4. Approved AC catalog to draft test-plan artifacts

The harness supplies an approved `ACCatalog`, explicitly known target/environment constraints, and a draft JSON design. `plan_from_draft` derives stable scenario IDs, remaps temporary coverage links, carries exact catalog/AC open questions, fixes the upstream catalog reference, and forces the plan and every scenario to `draft` with no reviewer metadata. It then invokes the canonical model and `validate_test_plan`.

```mermaid
flowchart TD
    A["Exact approved ACCatalog + supplied constraints"] --> H["Harness model drafts test-design JSON"]
    H --> P["plan_from_draft"]
    P --> I["Stable scenario/plan IDs + remapped coverage + draft states"]
    I --> V["Pydantic validation + validate_test_plan"]
    V --> W["write_test_plan_artifacts"]
    W --> J["test-plan/test-plan.json"]
    W --> M["Generated test-plan/test-plan.md"]
    W --> G["Generated test-plan/testing-guidance.md"]
    J --> B["Existing index_bundle when inventory is ready"]
    M --> B
    G --> B
```

- Scenario `risk_rationale` and `level_rationale` make the semantic risk and lowest-effective-level decisions reviewable. Expected results and data needs are required; their semantic adequacy remains a Human Gate 2 concern.
- The validator checks the exact approved catalog revision, approved scenario ACs, complete approved-AC coverage, eligible coverage scenarios, and scenario/matrix agreement in both directions. Exclusions cannot coexist with an `in_scope` scenario for the same AC.
- An approved plan requires approved contained scenarios with explicit review metadata. Their review is owned by Human Gate 2 as one plan-level decision, not a separate scenario gate. Generation and validation never set those states.
- Open questions are preserved and do not block approval. Target and execution availability and all blockers come only from supplied draft constraints.
- Both Markdown views are stdlib-generated from the same `TestPlan` as the canonical JSON. The plan rendering maps the first precondition/action/result to `Given`/`When`/`Then` and later steps to `And`; JSON remains unchanged. The guidance references the exact plan revision and has no independent design or approval content.
- The writer creates only the three `test-plan/` outputs. In planning-only mode the existing bundle models and filesystem validator require both blockers and reject `implementation/`, `results/`, manifests, execution records, and execution claims. Phase 3 also generates none of those outputs for a target-available plan.

## 5. Deterministic bundle indexing

`index_bundle` accepts an already populated `RunIndex` and a bundle root. Artifact metadata is supplied by the caller; the indexer does not infer artifact identity from filenames. It remains the low-level canonical JSON writer. `refresh_run_index` adds the derived human status view described below.

```mermaid
flowchart TD
    I["RunIndex + bundle root"] --> N["Normalize inventory ordering in memory"]
    N --> V["validate_bundle scans bundle files"]
    V --> D{"Validation errors?"}
    D -->|"yes"| E["Raise ValueError; write nothing"]
    D -->|"no"| W["Write canonical run-index.json"]
    W --> R["Return normalized RunIndex"]
```

### Inventory comparison

The validator compares indexed paths with files beneath the bundle root:

- Indexed `human_index_path`, source snapshots, artifacts, execution manifests, runner results, and diagnostics must exist.
- Every file found must be listed in one of those inventory locations.
- `run-index.json` itself is excluded from the orphan check.
- Errors use sorted bundle-relative POSIX paths and report both missing and unlisted files.
- Planning-only bundles must not contain `implementation/` or `results/`, including empty directories. Their `RunIndex` model separately enforces blockers and forbids execution records. Testing guidance is required once a test-plan artifact is indexed, but not during earlier source/AC-only stages.

### Ordering and rerun preservation

The indexer sorts source inputs by source ID, artifacts by bundle-relative path, executions by execution ID, and each execution's diagnostics by path. It writes canonical JSON without modifying any other bundle file.

Previous execution directories remain part of the inventory. Omitting an existing earlier execution makes its files unlisted and fails validation rather than silently discarding the attempt. A rerun therefore adds a new execution directory and index record while preserving earlier manifests and evidence.

### Derived run status and gate resume

`refresh_run_index(bundle_root, index)` is the lifecycle entry point after artifact generation or review-only metadata changes. It prevalidates inventory, loads the current `ac/ac-catalog.json` and `test-plan/test-plan.json` when indexed, revalidates the plan/catalog chain, renders `run-index.md`, and then calls `index_bundle`. A missing human index is the only prevalidation error deferred until after rendering; other errors stop the refresh before writes.

The generated Markdown contains:

- Run ID, derived current gate, next permitted action, and planning-only flag.
- Exact active AC/plan revisions, review metadata, and links to canonical JSON and review Markdown.
- Source links, open questions, and deduplicated implementation/execution blockers.

The status derivation covers AC extraction, Human Gate 1, AC rework/successor, test design, Human Gate 2, test-plan rework/successor, planning-only stop, implementation blocked, and implementation readiness. It uses review states in owning artifacts plus indexed blockers; it does not infer delivery-phase authorization. `run-index.json` stores no derived gate or copied artifact approval fields. Repeating the refresh from the loaded on-disk index produces byte-identical outputs when nothing changed. The current renderer rejects test-code/execution inventories rather than guessing later states; Phase 4 must extend this derivation, while `index_bundle` continues to support those inventories.

## 6. JUnit evidence to draft manifest

Test execution is outside this module. A caller runs pytest separately, then supplies its report and the traceability metadata that JUnit XML does not contain.

```mermaid
flowchart LR
    R["External pytest execution"] --> X["results/execution-id/junit.xml"]
    X --> P["manifest_from_junit"]
    T["Caller-supplied plan, scenario, AC, file, and implementation metadata"] --> P
    P --> M["Draft TestManifest; every test pending"]
    M --> V["Cross-artifact validation for traceability and acceptance"]
    M --> J["canonical_json"]
    J --> W["Caller writes test-manifest.json"]
```

### Conversion behavior

- Each JUnit `testcase` becomes a `ManifestTest` with a pytest node ID composed from the supplied test file and the XML testcase name, including parameters such as `[chromium]`.
- Passed, failed, skipped, and error outcomes are preserved. Failures and errors receive deterministic classifications; skips receive an explanation from the runner message.
- Evidence paths point to `results/<execution-id>/junit.xml`. The manifest starts as `draft`, and every test starts with `pending` acceptance.
- The parser does not infer scenario or AC links, verify the approved plan chain, write `test-manifest.json`, or accept tests. Callers provide that context and invoke separate validators when required.

Missing files and malformed XML propagate their parsing errors. Missing testcase identities or invalid supplied metadata fail during conversion or Pydantic validation. The current converter supports one test file per call and labels a successfully parsed report `completed`; orchestration must handle collection/execution-failure status separately rather than inferring `not_run` entries from absent testcases.

## 7. Canonical serialization boundary

`canonical_json` converts a Pydantic model to deterministic text using sorted keys, two-space indentation, direct Unicode, omitted null fields, and one trailing newline. It only returns text; callers decide whether and where to persist it.

`bundles.py` uses this function for `run-index.json`, `ac_extract.py` uses it for `ac/ac-catalog.json`, and `test_design.py` uses it for `test-plan/test-plan.json`. JUnit conversion returns an in-memory manifest so the caller retains control over validation and filesystem writes.

## 8. Current limits

The current modules do not implement test generation, test execution orchestration, automatic manifest acceptance, or GitHub publication. The [Delivery Plan](pilot-plan.md) tracks those phases and blockers; their absence here is intentional rather than an implied successful execution. A standalone AI provider adapter is also intentionally absent because the harness supplies semantic extraction and test design.

Focused behavior checks live in:

- `tests/test_contracts.py` for model and cross-artifact invariants.
- `tests/test_sources.py` for sanitization, source identity, exact locators, and unsupported PDFs.
- `tests/test_ac_extract.py` for fixed harness-draft fixtures, stable draft generation, canonical JSON, and Markdown rendering.
- `tests/test_test_design.py` for synthetic approved catalogs, draft-only generation, coverage/disposition invariants, Gherkin-friendly rendering, both target layouts, and disk-only gate/status refreshes.
- `tests/test_bundles.py` for filesystem inventory, early-stage planning-only rules, and rerun behavior.
- `tests/test_junit.py` for runner outcome conversion and manifest serialization.
- `tests/test_skill_reference.py` for the static cross-repo reference fixture.

## Annex A. When and why deterministic bundle indexing runs

### Trigger model

The current implementation has no automatic trigger: there is no filesystem watcher, pytest hook, CI integration, or indexing CLI. A caller explicitly invokes `refresh_run_index(bundle_root, run_index)` after updating the bundle, its `RunIndex` inventory, or review metadata. Callers that need only canonical inventory can still invoke `index_bundle` directly. Artifact IDs and paths are caller-supplied; the indexer does not infer them from filenames.

The intended invocation points are:

1. After preserving source snapshots and generating AC artifacts.
2. After AC review metadata changes, including Human Gate 1 stops.
3. After generating the test plan, rendered Markdown, and testing guidance.
4. After test-plan review metadata changes, including Human Gate 2 stops.
5. Before publishing the pre-implementation bundle or using its index for navigation.

Until Phase 4 extends derived status, callers continue to use low-level `index_bundle` after adding implementation files or execution records.

For example, after a second execution, the caller supplies an index containing both execution records and calls `index_bundle` again. Successful indexing replaces only `run-index.json`; neither execution directory is modified.

### Invocation outcome

```text
Caller supplies RunIndex + bundle directory
        ↓
Prevalidate inventory and load current canonical artifacts
        ↓
   Errors? → raise before writes
        ↓ No
Derive and write run-index.md
        ↓
Sort inventory, revalidate, and write run-index.json
```

### Why it is needed

1. **Complete, navigable bundles:** Indexed snapshots, artifacts, manifests, results, diagnostics, and the human-readable index must exist. Missing paths are reported before publication.
2. **Accountability for every output:** Files present on disk but absent from the inventory are reported as unlisted, preventing evidence from becoming disconnected from the run.
3. **Rerun history:** Earlier execution records must remain indexed. If an earlier execution remains on disk but is omitted while indexing a rerun, its files become unlisted and validation stops rather than silently dropping the attempt from bundle navigation.
4. **Stable review diffs:** Deterministic source, artifact, execution, and diagnostic ordering makes repeated indexing byte-for-byte stable when the inventory has not changed.
5. **Planning-only honesty:** The filesystem check rejects `implementation/` and `results/`, including empty directories. The `RunIndex` model separately requires explicit blockers and rejects execution records for planning-only runs.

Validation errors use bundle-relative paths, for example:

```text
missing: test-plan/testing-guidance.md
unlisted: results/execution-2/junit.xml
```

### Responsibility boundary

Bundle indexing does not execute tests, parse JUnit XML, infer artifact semantics, approve artifacts or tests, prove application correctness, or publish the bundle. Its responsibility is deterministic, bundle-relative inventory plus derived pre-implementation gate navigation; execution history and human acceptance remain in their owning artifacts.
