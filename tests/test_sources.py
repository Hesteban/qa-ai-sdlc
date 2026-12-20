from pathlib import Path

import pytest
from pypdf import PdfWriter

from qa_ai_sdlc.sources import (
    UnsupportedSourceError,
    ingest_issue,
    ingest_markdown,
    ingest_pdf,
    ingest_text,
    write_source_snapshot,
)


def test_redaction_precedes_persistence_and_preserves_safe_line_metadata(tmp_path):
    raw = tmp_path / "raw.md"
    raw.write_text(
        'api_key = "synthetic-secret-value"\n'
        "A saved value remains unchanged after reload.\n"
        "Authorization: Bearer synthetic-bearer-secret\n",
        encoding="utf-8",
    )

    source = ingest_markdown(
        raw,
        source_id="synthetic-markdown",
        source_locator="https://example.invalid/sources/raw.md",
    )
    snapshot_path = write_source_snapshot(source, tmp_path / "bundle")

    persisted = snapshot_path.read_text(encoding="utf-8")
    assert persisted == source.text
    assert "synthetic-secret-value" not in persisted
    assert "synthetic-bearer-secret" not in persisted
    assert "api_key = [REDACTED:api_key]" in persisted
    assert [(item.location, item.redaction_type) for item in source.metadata.redactions] == [
        ("line 1", "api_key"),
        ("line 3", "bearer_token"),
    ]
    assert source.locator_for("saved value remains unchanged") == "line 2"
    assert str(tmp_path) not in source.metadata.source_locator

    write_source_snapshot(source, tmp_path / "bundle")
    raw.write_text("Changed requirement.\n", encoding="utf-8")
    changed = ingest_markdown(
        raw,
        source_id="synthetic-markdown",
        source_locator="https://example.invalid/sources/raw.md",
    )
    with pytest.raises(ValueError, match="different content"):
        write_source_snapshot(changed, tmp_path / "bundle")


def test_mcp_issue_payload_preserves_identity_and_exact_body_locators():
    source = ingest_issue(
        {
            "number": 7,
            "title": "Synthetic requirement",
            "body": "First requirement.\nSecond requirement.",
            "html_url": "https://example.invalid/org/repo/issues/7",
        },
        repository="org/repo",
    )

    assert source.metadata.source_id == "github-org-repo-7"
    assert source.metadata.source_locator == "https://example.invalid/org/repo/issues/7"
    assert source.text == "# Synthetic requirement\n\nFirst requirement.\nSecond requirement."
    assert source.locator_for("Second requirement.") == "line 4"


def test_text_pdf_has_exact_page_and_line_locators():
    source = ingest_pdf(
        Path(__file__).parents[1] / "fixtures/transaction-categorization-march-2026.pdf",
        source_id="synthetic-pdf",
        source_locator="https://example.invalid/sources/synthetic.pdf",
    )
    quote = "Expected result: Synthetic User B owes Synthetic User A EUR 20.00."

    assert source.paged
    assert quote in source.text
    assert source.locator_for(quote) == "page 1, line 24"
    assert source.metadata.snapshot_path == "sources/synthetic-pdf.txt"


def test_secret_bearing_source_identity_is_rejected_before_persistence():
    with pytest.raises(ValueError, match="must not contain secrets"):
        ingest_text(
            "Synthetic requirement.",
            source_id="safe-source",
            source_locator="https://example.invalid/source?token=synthetic-secret",
        )


def test_blank_pdf_is_rejected_without_ocr_or_snapshot(tmp_path):
    raw = tmp_path / "scanned.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=100, height=100)
    with raw.open("wb") as stream:
        writer.write(stream)

    with pytest.raises(UnsupportedSourceError, match="page 1.*scanned PDFs/OCR"):
        ingest_pdf(
            raw,
            source_id="scanned",
            source_locator="https://example.invalid/sources/scanned.pdf",
        )
    assert not (tmp_path / "sources").exists()
