"""Deterministic validation and rendering for harness-authored AC drafts.

The agent harness performs semantic extraction. This module handles only draft JSON
processing, stable identity, evidence validation, canonical JSON, and Markdown.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from .contracts import ACCatalog, ReviewStatus, canonical_json, validate_ac_catalog
from .sources import SourceSnapshot

SCHEMA_VERSION = "1.0"


def _stable_ac_id(ac: dict[str, Any]) -> str:
    identity = json.dumps(
        {
            "original_text": ac.get("original_text"),
            "normalized_statement": ac.get("normalized_statement"),
        },
        ensure_ascii=False,
        sort_keys=True,
    )
    return "AC-" + hashlib.sha256(identity.encode("utf-8")).hexdigest()[:12].upper()


def catalog_from_draft(sources: Sequence[SourceSnapshot], draft_json: str) -> ACCatalog:
    """Convert untrusted harness draft JSON into a validated canonical draft."""
    if not sources:
        raise ValueError("AC extraction requires at least one source")
    by_id = {source.metadata.source_id: source for source in sources}
    if len(by_id) != len(sources):
        raise ValueError("source IDs must be unique")

    data = json.loads(draft_json)
    if not isinstance(data, dict):
        raise ValueError("harness draft must be a JSON object")
    criteria = data.get("acceptance_criteria")
    if not isinstance(criteria, list):
        raise ValueError("harness draft acceptance_criteria must be a list")

    data.update(
        kind="ac-catalog",
        schema_version=SCHEMA_VERSION,
        review_status=ReviewStatus.DRAFT,
        source_refs=sorted(by_id),
        supersedes=None,
    )
    data.pop("artifact_id", None)
    data.pop("reviewed_by", None)
    data.pop("reviewed_at", None)

    for ac in criteria:
        if not isinstance(ac, dict):
            raise ValueError("each acceptance criterion must be a JSON object")
        original_text = ac.get("original_text")
        if not isinstance(original_text, str) or not any(
            original_text in source.text for source in sources
        ):
            raise ValueError("original_text must exactly match a sanitized source snapshot")
        ac["ac_id"] = _stable_ac_id(ac)
        ac["review_status"] = ReviewStatus.DRAFT
        ac.pop("reviewed_by", None)
        ac.pop("reviewed_at", None)
        evidence_items = ac.get("evidence", [])
        if not isinstance(evidence_items, list):
            raise ValueError("AC evidence must be a list")
        for evidence in evidence_items:
            if not isinstance(evidence, dict):
                raise ValueError("each evidence item must be a JSON object")
            source_id = evidence.get("source_id")
            if not isinstance(source_id, str):
                raise ValueError("evidence source_id must be a string")
            source = by_id.get(source_id)
            if source is None:
                raise ValueError("evidence references an unknown source")
            quote = evidence.get("quote")
            if not isinstance(quote, str):
                raise ValueError("evidence quote must be a string")
            evidence["snapshot_path"] = source.metadata.snapshot_path
            try:
                evidence["locator"] = source.locator_for(quote)
            except ValueError as error:
                raise ValueError(f"{ac['ac_id']}: {error} in {source_id}") from error
        evidence_items.sort(key=lambda item: (item["source_id"], item["quote"]))

    criteria.sort(key=lambda ac: ac["ac_id"])
    identity = json.dumps(data, ensure_ascii=False, sort_keys=True)
    data["artifact_id"] = "ac-catalog-" + hashlib.sha256(
        identity.encode("utf-8")
    ).hexdigest()[:16]

    catalog = ACCatalog.model_validate(data)
    validate_ac_catalog(catalog, {source.metadata.source_id: source.text for source in sources})
    return catalog


def _inline(value: object) -> str:
    return str(value).replace("\r", " ").replace("\n", " ").replace("`", "\\`")


def _indented(text: str) -> str:
    return "\n".join("    " + line for line in text.split("\n"))


def render_ac_markdown(catalog: ACCatalog) -> str:
    """Render a human-readable review view; canonical JSON remains the source of truth."""
    question_order = list(dict.fromkeys(catalog.open_questions))
    catalog_questions = set(catalog.open_questions)
    question_ac_ids = {question: [] for question in question_order}
    for ac in catalog.acceptance_criteria:
        for question in ac.open_questions:
            if question not in question_ac_ids:
                question_order.append(question)
                question_ac_ids[question] = []
            if ac.ac_id not in question_ac_ids[question]:
                question_ac_ids[question].append(ac.ac_id)

    lines = [
        "# Acceptance criteria catalog",
        "",
        f"- Artifact ID: `{_inline(catalog.artifact_id)}`",
        f"- Review status: `{catalog.review_status.value}`",
        f"- Schema version: `{_inline(catalog.schema_version)}`",
        "- Canonical source of truth: `ac/ac-catalog.json`",
        "",
        "## Source references",
        "",
    ]
    lines.extend(f"- `{_inline(source)}`" for source in catalog.source_refs)
    lines.extend(["", "## Open questions", ""])
    if not question_order:
        lines.append("None.")
    for question in question_order:
        lines.append(f"- {_inline(question)}")
        if question in catalog_questions:
            lines.append("  - Scope: `catalog-level`")
        ac_ids = question_ac_ids[question]
        related = (
            ", ".join(f"`{_inline(ac_id)}`" for ac_id in ac_ids)
            if ac_ids
            else "not explicitly assigned"
        )
        lines.append(f"  - Related ACs: {related}")
    lines.extend(["", "## Acceptance criteria", ""])

    if not catalog.acceptance_criteria:
        lines.extend(["No acceptance criteria were drafted.", ""])
    for ac in catalog.acceptance_criteria:
        lines.extend(
            [
                f"### {ac.ac_id}",
                "",
                f"- Origin: `{ac.origin.value}`",
                f"- Review status: `{ac.review_status.value}`",
                "",
                "**Original text**",
                "",
                _indented(ac.original_text),
                "",
                "**Normalized statement**",
                "",
                _indented(ac.normalized_statement),
                "",
            ]
        )
        if ac.inference_rationale is not None:
            lines.extend(
                ["**Inference rationale**", "", _indented(ac.inference_rationale), ""]
            )
        lines.extend(["**Evidence**", ""])
        if not ac.evidence:
            lines.extend(["No evidence recorded; this draft remains unresolved.", ""])
        for evidence in ac.evidence:
            lines.extend(
                [
                    f"- Source: `{_inline(evidence.source_id)}`",
                    f"  Snapshot: `{_inline(evidence.snapshot_path)}`",
                    f"  Locator: `{_inline(evidence.locator)}`",
                    "",
                    _indented(evidence.quote),
                    "",
                ]
            )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_ac_artifacts(catalog: ACCatalog, bundle_root: str | Path) -> tuple[Path, Path]:
    """Write canonical JSON and its generated Markdown beneath ``ac/``."""
    root = Path(bundle_root) / "ac"
    root.mkdir(parents=True, exist_ok=True)
    json_path = root / "ac-catalog.json"
    markdown_path = root / "ac-catalog.md"
    json_path.write_bytes(canonical_json(catalog).encode("utf-8"))
    markdown_path.write_bytes(render_ac_markdown(catalog).encode("utf-8"))
    return json_path, markdown_path
