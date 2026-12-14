"""Deterministic filesystem inventory for QA run bundles.

Owns run-index ordering and bundle completeness checks only; artifact content
validation remains in ``contracts``.
"""

from pathlib import Path

from .contracts import RunIndex, canonical_json


def _indexed_paths(index: RunIndex) -> set[str]:
    return {
        index.human_index_path,
        *(source.snapshot_path for source in index.source_inputs if source.snapshot_path),
        *(artifact.path for artifact in index.artifacts),
        *(
            path
            for execution in index.executions
            for path in [
                execution.manifest_path,
                execution.runner_results_path,
                *execution.diagnostic_paths,
            ]
            if path is not None
        ),
    }


def validate_bundle(bundle_root: str | Path, index: RunIndex) -> list[str]:
    """Inspect bundle completeness without modifying files.

    Reports sorted bundle-relative errors for missing or unlisted files and forbidden
    planning-only directories.
    """
    root = Path(bundle_root)
    indexed = _indexed_paths(index)
    present = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file()
    }
    present.discard("run-index.json")

    errors = [f"missing: {path}" for path in sorted(indexed - present)]
    errors.extend(f"unlisted: {path}" for path in sorted(present - indexed))
    if index.planning_only:
        errors.extend(
            f"planning-only directory must be absent: {name}"
            for name in ("implementation", "results")
            if (root / name).exists()
        )
    return sorted(errors)


def index_bundle(bundle_root: str | Path, index: RunIndex) -> RunIndex:
    """Validate, deterministically order, and write ``run-index.json`` without touching any other bundle file.

    Raises ``ValueError`` on validation failure without writing or changing any files.
    """
    root = Path(bundle_root)
    normalized = index.model_copy(
        update={
            "source_inputs": sorted(index.source_inputs, key=lambda source: source.source_id),
            "artifacts": sorted(index.artifacts, key=lambda artifact: artifact.path),
            "executions": [
                execution.model_copy(
                    update={"diagnostic_paths": sorted(execution.diagnostic_paths)}
                )
                for execution in sorted(index.executions, key=lambda item: item.execution_id)
            ],
        }
    )
    errors = validate_bundle(root, normalized)
    if errors:
        raise ValueError("invalid bundle:\n" + "\n".join(errors))
    (root / "run-index.json").write_text(canonical_json(normalized), encoding="utf-8")
    return normalized
