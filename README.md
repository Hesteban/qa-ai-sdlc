# QA AI SDLC

Product-independent QA workflow specifications and deterministic Python tooling for acceptance-criteria traceability, test planning, execution evidence, and persistent QA run bundles.

The repository contains the living specification, artifact contracts, validators, tests, and synthetic fixtures. It does not contain generated target-application QA bundles or target-specific domain logic.

## Current Python tooling

- **`contracts.py`** — Pydantic artifact models, human-review and traceability invariants, and canonical JSON serialization.
- **`bundles.py`** — deterministic bundle inventory validation and `run-index.json` generation.
- **`junit.py`** — conversion of an existing pytest JUnit XML report into a draft test manifest with pending acceptance.

See [Implementation architecture and data flows](docs/architecture.md) for module boundaries, filesystem effects, and end-to-end walks through these capabilities.

## Setup and verification

Python 3.11 or newer is required.

```bash
python -m venv .venv
.venv/bin/python -m pip install -e '.[test]'
.venv/bin/python -m pytest -q
```

## Source layout

```text
src/qa_ai_sdlc/
  contracts.py       # Pure artifact and traceability contracts
  bundles.py         # Bundle filesystem inventory and index writing
  junit.py           # JUnit XML to draft-manifest conversion
tests/               # Contract, bundle, parser, and fixture checks
fixtures/            # Synthetic inputs and reference fixtures
docs/                # Specifications, roadmap, handoff, and architecture
```

## Documentation and authority

Read the living documentation in this order:

1. [Core Process & Contract Specification](docs/qa-ai-sdlc-spec.md) — normative workflow, human gates, and artifact contracts.
2. [Delivery Plan & Pilot Bindings](docs/pilot-plan.md) — delivery decisions, evaluations, and phase gates.
3. [Session Handoff](docs/handoff.md) — current revisions, verification results, and active blockers.
4. [Implementation Architecture & Data Flows](docs/architecture.md) — non-normative map of the current code.

[`AGENTS.md`](AGENTS.md) contains the operational and safety instructions for coding agents. Refer to it before changing files, running pilot-target checks, or publishing artifacts.
