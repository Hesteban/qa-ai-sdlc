import json
import re
from pathlib import Path, PurePosixPath


def test_cross_repo_skill_reference_is_version_pinned_and_remote():
    reference = json.loads(
        (Path(__file__).parents[1] / "fixtures/skill-reference.json").read_text(
            encoding="utf-8"
        )
    )

    assert set(reference) == {"repo", "commit_sha", "skill_path", "version"}
    assert reference["repo"] == "Hesteban/qa-ai-sdlc"
    assert re.fullmatch(r"[0-9a-f]{40}", reference["commit_sha"])
    assert re.fullmatch(r"\d+\.\d+\.\d+", reference["version"])
    path = PurePosixPath(reference["skill_path"])
    assert not path.is_absolute() and ".." not in path.parts

    url = (
        f"https://raw.githubusercontent.com/{reference['repo']}/"
        f"{reference['commit_sha']}/{reference['skill_path']}"
    )
    assert reference["commit_sha"] in url
    assert url.endswith("/skills/qa-ac-extract/SKILL.md")
