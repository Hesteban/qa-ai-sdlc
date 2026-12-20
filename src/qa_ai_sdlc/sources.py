"""Source ingestion with pre-persistence redaction and exact sanitized snapshots.

GitHub Issue payloads are supplied by the workspace MCP integration. This module
contains no GitHub client, OCR, or external-model integration.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pypdf import PdfReader

from .contracts import Redaction, SourceInput


class UnsupportedSourceError(ValueError):
    """Raised when a source has no supported selectable text."""


_SECRET_PATTERN = re.compile(
    r"""
    (?P<assignment>
        \b(?P<key>api[_-]?key|access[_-]?token|refresh[_-]?token|
            client[_-]?secret|password|passwd|secret|token)\b
        (?P<separator>\s*[:=]\s*)
        (?P<value>"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|[^\s,;#]+)
    )
    |
    (?P<bearer>\bBearer\s+[A-Za-z0-9._~+/=-]+)
    |
    (?P<github>\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}))
    """,
    re.IGNORECASE | re.VERBOSE,
)
_SOURCE_ID_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


def _location(text: str, offset: int, *, paged: bool) -> str:
    before = text[:offset]
    if not paged:
        return f"line {before.count(chr(10)) + 1}"
    page = before.count("\f") + 1
    page_start = before.rfind("\f") + 1
    line = before[page_start:].count("\n") + 1
    return f"page {page}, line {line}"


def _default_snapshot_path(source_id: str, suffix: str) -> str:
    if not _SOURCE_ID_PATTERN.fullmatch(source_id):
        raise ValueError("source_id must contain only letters, digits, dots, underscores, or hyphens")
    return f"sources/{source_id}.{suffix}"


def sanitize_text(text: str, *, paged: bool = False) -> tuple[str, list[Redaction]]:
    """Replace supported secret forms and retain only safe location/type metadata."""
    redactions: list[Redaction] = []

    def replace(match: re.Match[str]) -> str:
        if match.group("assignment") is not None:
            key = re.sub(r"[^a-z]", "", match.group("key").lower())
            if "password" in key or key == "passwd":
                kind = "password"
            elif "apikey" in key:
                kind = "api_key"
            elif "secret" in key:
                kind = "secret"
            else:
                kind = "token"
            replacement = (
                f"{match.group('key')}{match.group('separator')}[REDACTED:{kind}]"
            )
        elif match.group("bearer") is not None:
            kind = "bearer_token"
            replacement = "Bearer [REDACTED:bearer_token]"
        else:
            kind = "github_token"
            replacement = "[REDACTED:github_token]"
        redactions.append(
            Redaction(
                location=_location(text, match.start(), paged=paged),
                redaction_type=kind,
            )
        )
        return replacement

    return _SECRET_PATTERN.sub(replace, text), redactions


@dataclass(frozen=True)
class SourceSnapshot:
    """An immutable source identity and its exact sanitized in-memory snapshot."""

    metadata: SourceInput
    text: str
    paged: bool = False

    def locator_for(self, quote: str) -> str:
        """Locate an exact quotation in the sanitized snapshot."""
        if not quote:
            raise ValueError("evidence quotation must not be empty")
        start = self.text.find(quote)
        if start < 0:
            raise ValueError("quotation does not match sanitized snapshot")
        first = _location(self.text, start, paged=self.paged)
        last = _location(self.text, start + len(quote) - 1, paged=self.paged)
        return first if first == last else f"{first} to {last}"


def _snapshot(
    text: str,
    *,
    source_id: str,
    source_locator: str,
    snapshot_path: str,
    paged: bool = False,
) -> SourceSnapshot:
    if not text.strip():
        raise UnsupportedSourceError("source contains no supported text")
    if any(
        sanitize_text(value)[0] != value
        for value in (source_locator, snapshot_path)
    ):
        raise ValueError("source identity and snapshot path must not contain secrets")
    sanitized, redactions = sanitize_text(text, paged=paged)
    metadata = SourceInput(
        source_id=source_id,
        source_locator=source_locator,
        snapshot_path=snapshot_path,
        redactions=redactions,
    )
    return SourceSnapshot(metadata=metadata, text=sanitized, paged=paged)


def ingest_text(
    text: str,
    *,
    source_id: str,
    source_locator: str,
    snapshot_path: str | None = None,
) -> SourceSnapshot:
    """Sanitize Markdown or other selectable UTF-8 text without writing the raw input."""
    return _snapshot(
        text,
        source_id=source_id,
        source_locator=source_locator,
        snapshot_path=snapshot_path or _default_snapshot_path(source_id, "md"),
    )


def ingest_markdown(
    path: str | Path,
    *,
    source_id: str,
    source_locator: str,
    snapshot_path: str | None = None,
) -> SourceSnapshot:
    """Read a UTF-8 Markdown file, then sanitize it before any snapshot is persisted."""
    return ingest_text(
        Path(path).read_text(encoding="utf-8"),
        source_id=source_id,
        source_locator=source_locator,
        snapshot_path=snapshot_path,
    )


def ingest_issue(issue: Mapping[str, Any], *, repository: str) -> SourceSnapshot:
    """Convert an Issue payload already retrieved through GitHub MCP into a snapshot."""
    number = issue.get("number")
    title = issue.get("title")
    body = issue.get("body")
    url = issue.get("html_url")
    if (
        not isinstance(number, int)
        or not isinstance(title, str)
        or not title.strip()
        or not isinstance(url, str)
        or not url.strip()
        or (body is not None and not isinstance(body, str))
    ):
        raise ValueError("invalid GitHub Issue payload")
    source_id = f"github-{repository.replace('/', '-')}-{number}"
    return ingest_text(
        f"# {title}\n\n{body or ''}",
        source_id=source_id,
        source_locator=url,
    )


def ingest_pdf(
    path: str | Path,
    *,
    source_id: str,
    source_locator: str,
    snapshot_path: str | None = None,
) -> SourceSnapshot:
    """Extract selectable page text with pypdf; reject empty/scanned pages without OCR."""
    reader = PdfReader(str(path))
    pages: list[str] = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        if text is None or not text.strip():
            raise UnsupportedSourceError(
                f"PDF page {page_number} has no selectable text; scanned PDFs/OCR are unsupported"
            )
        pages.append(text)
    if not pages:
        raise UnsupportedSourceError("PDF has no pages with selectable text")
    return _snapshot(
        "\f\n".join(pages),
        source_id=source_id,
        source_locator=source_locator,
        snapshot_path=snapshot_path or _default_snapshot_path(source_id, "txt"),
        paged=True,
    )


def write_source_snapshot(source: SourceSnapshot, bundle_root: str | Path) -> Path:
    """Persist only the exact sanitized snapshot at its bundle-relative path."""
    if source.metadata.snapshot_path is None:
        raise ValueError("source snapshot_path is required")
    target = Path(bundle_root) / source.metadata.snapshot_path
    content = source.text.encode("utf-8")
    if target.exists():
        if target.read_bytes() != content:
            raise ValueError("source snapshot already exists with different content")
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    return target
