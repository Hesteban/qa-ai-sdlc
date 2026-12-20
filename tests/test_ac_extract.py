import copy
import json

import pytest
from pydantic import ValidationError

from qa_ai_sdlc.ac_extract import (
    catalog_from_draft,
    render_ac_markdown,
    write_ac_artifacts,
)
from qa_ai_sdlc.contracts import (
    ACCatalog,
    Origin,
    ReviewStatus,
    canonical_json,
    validate_ac_catalog,
)
from qa_ai_sdlc.sources import ingest_text, write_source_snapshot

SOURCE_TEXT = (
    "When a user saves a preference, the saved preference remains unchanged after reload.\n"
    "Failure behavior is unspecified.\n"
)


def make_source():
    return ingest_text(
        SOURCE_TEXT,
        source_id="source-1",
        source_locator="https://example.invalid/sources/source-1",
    )


def draft_payload():
    return {
        "kind": "ac-catalog",
        "schema_version": "untrusted-draft-version",
        "artifact_id": "draft-supplied-id",
        "review_status": "approved",
        "reviewed_by": "untrusted-draft",
        "reviewed_at": "2026-01-01T00:00:00Z",
        "source_refs": [],
        "acceptance_criteria": [
            {
                "ac_id": "draft-supplied-ac-id",
                "original_text": (
                    "When a user saves a preference, the saved preference remains unchanged after reload."
                ),
                "normalized_statement": (
                    "When a user saves a preference, the system shall preserve the saved preference after reload."
                ),
                "origin": "explicit",
                "review_status": "approved",
                "reviewed_by": "untrusted-draft",
                "reviewed_at": "2026-01-01T00:00:00Z",
                "evidence": [
                    {
                        "source_id": "source-1",
                        "snapshot_path": "untrusted/path.md",
                        "locator": "untrusted locator",
                        "quote": "the saved preference remains unchanged after reload",
                    }
                ],
                "open_questions": ["What should happen when the save fails?"],
            }
        ],
        "open_questions": ["What should happen when the save fails?"],
    }


def test_harness_draft_has_stable_ids_exact_evidence_and_draft_only_state():
    draft_json = json.dumps(draft_payload())

    first = catalog_from_draft([make_source()], draft_json)
    second = catalog_from_draft([make_source()], draft_json)

    assert first == second
    assert first.source_refs == ["source-1"]
    assert first.artifact_id.startswith("ac-catalog-")
    assert first.artifact_id != "draft-supplied-id"
    assert first.acceptance_criteria[0].ac_id.startswith("AC-")
    assert first.acceptance_criteria[0].ac_id != "draft-supplied-ac-id"
    assert first.review_status is ReviewStatus.DRAFT
    assert first.reviewed_by is None and first.reviewed_at is None
    assert all(ac.review_status is ReviewStatus.DRAFT for ac in first.acceptance_criteria)
    assert all(ac.reviewed_by is None and ac.reviewed_at is None for ac in first.acceptance_criteria)

    ac = first.acceptance_criteria[0]
    assert ac.evidence[0].snapshot_path == "sources/source-1.md"
    assert ac.evidence[0].locator == "line 1"
    assert ac.evidence[0].quote in SOURCE_TEXT
    assert ac.open_questions == ["What should happen when the save fails?"]


def test_semantic_change_gets_a_new_stable_ac_id():
    original = draft_payload()
    changed = copy.deepcopy(original)
    changed["acceptance_criteria"][0]["normalized_statement"] = (
        "When a user saves a preference, the system shall discard it after reload."
    )

    first = catalog_from_draft([make_source()], json.dumps(original))
    successor = catalog_from_draft([make_source()], json.dumps(changed))

    assert first.acceptance_criteria[0].ac_id != successor.acceptance_criteria[0].ac_id


def test_inferred_ac_retains_rationale_and_unresolved_questions():
    payload = draft_payload()
    ac = payload["acceptance_criteria"][0]
    ac["origin"] = "inferred"
    ac["inference_rationale"] = (
        "The normalized wording is a behavioral interpretation that requires human confirmation."
    )

    catalog = catalog_from_draft([make_source()], json.dumps(payload))

    assert catalog.acceptance_criteria[0].origin is Origin.INFERRED
    assert catalog.acceptance_criteria[0].inference_rationale == ac["inference_rationale"]
    assert catalog.open_questions == ["What should happen when the save fails?"]

    del ac["inference_rationale"]
    with pytest.raises(ValidationError, match="inference_rationale"):
        catalog_from_draft([make_source()], json.dumps(payload))


def test_malformed_json_unknown_sources_and_inexact_quotes_are_rejected():
    with pytest.raises(json.JSONDecodeError):
        catalog_from_draft([make_source()], "{not-json")

    payload = draft_payload()
    payload["acceptance_criteria"][0]["evidence"][0]["source_id"] = "unknown"
    with pytest.raises(ValueError, match="unknown source"):
        catalog_from_draft([make_source()], json.dumps(payload))

    payload = draft_payload()
    payload["acceptance_criteria"][0]["evidence"][0]["quote"] = "invented quotation"
    with pytest.raises(ValueError, match="quotation does not match"):
        catalog_from_draft([make_source()], json.dumps(payload))


def test_canonical_json_and_generated_markdown_round_trip(tmp_path):
    source = make_source()
    catalog = catalog_from_draft([source], json.dumps(draft_payload()))

    snapshot_path = write_source_snapshot(source, tmp_path)
    json_path, markdown_path = write_ac_artifacts(catalog, tmp_path)
    canonical_bytes = canonical_json(catalog).encode("utf-8")

    assert json_path.read_bytes() == canonical_bytes
    assert markdown_path.read_text(encoding="utf-8") == render_ac_markdown(catalog)
    loaded = ACCatalog.model_validate(json.loads(json_path.read_text(encoding="utf-8")))
    validate_ac_catalog(loaded, {"source-1": snapshot_path.read_text(encoding="utf-8")})
    assert loaded == catalog
    assert loaded.review_status is ReviewStatus.DRAFT

    markdown = markdown_path.read_text(encoding="utf-8")
    assert "Canonical source of truth: `ac/ac-catalog.json`" in markdown
    assert "the saved preference remains unchanged after reload" in markdown
    assert markdown.count("What should happen when the save fails?") == 1
    assert "## Open questions" in markdown
    assert "**Open questions**" not in markdown
    assert f"Related ACs: `{loaded.acceptance_criteria[0].ac_id}`" in markdown
    assert "untrusted-draft" not in markdown


def test_markdown_groups_exact_duplicate_questions_with_ac_relationships():
    payload = draft_payload()
    first = payload["acceptance_criteria"][0]
    second = copy.deepcopy(first)
    second["normalized_statement"] = (
        "When a user saves a preference, the system shall keep that preference available after reload."
    )
    first["open_questions"] = ["Shared question?", "First only?", "Shared question?"]
    second["open_questions"] = ["Shared question?", "Second only?"]
    payload["acceptance_criteria"].append(second)
    payload["open_questions"] = ["Shared question?", "Catalog only?", "Shared question?"]
    catalog = catalog_from_draft([make_source()], json.dumps(payload))
    canonical_before = canonical_json(catalog)

    markdown = render_ac_markdown(catalog)

    assert canonical_json(catalog) == canonical_before
    for question in ("Shared question?", "Catalog only?", "First only?", "Second only?"):
        assert markdown.count(question) == 1
    assert "**Open questions**" not in markdown

    first_id = next(ac.ac_id for ac in catalog.acceptance_criteria if "First only?" in ac.open_questions)
    second_id = next(ac.ac_id for ac in catalog.acceptance_criteria if "Second only?" in ac.open_questions)
    related = ", ".join(f"`{ac_id}`" for ac_id in sorted([first_id, second_id]))
    assert f"  - Related ACs: {related}" in markdown
    assert f"  - Related ACs: `{first_id}`" in markdown
    assert f"  - Related ACs: `{second_id}`" in markdown
    assert "  - Related ACs: not explicitly assigned" in markdown
    assert markdown.count("  - Scope: `catalog-level`") == 2
