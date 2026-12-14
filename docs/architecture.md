# Implementation Architecture & Data Flows

Non-normative guide to the current Python implementation. The [Core Specification](qa-ai-sdlc-spec.md) remains authoritative for workflow, approval, and artifact rules; this document explains how the code presently implements parts of those contracts.

## 1. Module boundaries

| Module | Single responsibility | Filesystem and external effects |
| --- | --- | --- |
| `src/qa_ai_sdlc/contracts.py` | Define artifact models, review and traceability invariants, and canonical JSON serialization. | Pure in-memory processing. No filesystem, network, target-application, or AI access. |
| `src/qa_ai_sdlc/bundles.py` | Validate bundle inventory and write a deterministically ordered run index. | Reads the bundle tree. Writes only `run-index.json`, and only after successful validation. |
| `src/qa_ai_sdlc/junit.py` | Convert one existing pytest-file JUnit report into a draft test manifest. | Reads the supplied XML report. Does not execute tests or write the manifest. |

The models carry human-review and per-test acceptance metadata, but validation and execution never approve an artifact or accept a test. The normative gates remain in the Core Specification.

## 2. Contract and traceability validation

A typical caller validates the AC catalog before using it for test-plan and manifest traceability. `validate_test_manifest` revalidates the supplied plan/catalog chain itself.

```mermaid
flowchart LR
    S["Sanitized snapshot texts"] --> AV["validate_ac_catalog"]
    C["ACCatalog"] --> AV
    AV -->|"caller proceeds on success"| PV["validate_test_plan"]
    C --> PV
    P["TestPlan"] --> PV
    PV --> MV["validate_test_manifest"]
    C --> MV
    P --> MV
    M["TestManifest"] --> MV
```

### Inputs and checks

1. **AC evidence:** `validate_ac_catalog` receives snapshot text already loaded by its caller. It rejects undeclared evidence sources, missing snapshots, and quotations that do not exactly match the sanitized text.
2. **Plan traceability:** `validate_test_plan` requires the exact approved catalog revision, approved AC links for scenarios, and complete coverage whose scenario references and dispositions agree.
3. **Manifest traceability:** `validate_test_manifest` requires an approved plan with an available target and execution setup. It rejects ineligible scenarios and test AC links outside those declared by the scenario.

Pydantic model construction raises `ValidationError` for structural or model-level invariant failures. Cross-artifact validators raise `ValueError` for the checks above. These functions perform no file reads or writes and do not change review states.

## 3. Deterministic bundle indexing

`index_bundle` accepts an already populated `RunIndex` and a bundle root. Artifact metadata is supplied by the caller; the indexer does not infer artifact identity from filenames.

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
- Planning-only bundles must not contain `implementation/` or `results/`, including empty directories. Their `RunIndex` model separately enforces blockers and forbids execution records.

### Ordering and rerun preservation

The indexer sorts source inputs by source ID, artifacts by bundle-relative path, executions by execution ID, and each execution's diagnostics by path. It writes canonical JSON without modifying any other bundle file.

Previous execution directories remain part of the inventory. Omitting an existing earlier execution makes its files unlisted and fails validation rather than silently discarding the attempt. A rerun therefore adds a new execution directory and index record while preserving earlier manifests and evidence.

## 4. JUnit evidence to draft manifest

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

## 5. Canonical serialization boundary

`canonical_json` converts a Pydantic model to deterministic text using sorted keys, two-space indentation, direct Unicode, omitted null fields, and one trailing newline. It only returns text; callers decide whether and where to persist it.

`bundles.py` uses this function for `run-index.json`. JUnit conversion returns an in-memory manifest so the caller retains control over validation and filesystem writes.

## 6. Current limits

The current modules do not implement source ingestion, AI-assisted AC or test generation, test execution orchestration, automatic manifest acceptance, or GitHub publication. The [Delivery Plan](pilot-plan.md) tracks those phases; their absence here is intentional rather than an implied successful execution.

Focused behavior checks live in:

- `tests/test_contracts.py` for model and cross-artifact invariants.
- `tests/test_bundles.py` for filesystem inventory and rerun behavior.
- `tests/test_junit.py` for runner outcome conversion and manifest serialization.
- `tests/test_skill_reference.py` for the static cross-repo reference fixture.
