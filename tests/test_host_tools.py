from pathlib import Path

import pytest

from backend.host_tools import _translate_path, available_host_tools


def test_challenge_paths_are_mapped(tmp_path: Path) -> None:
    challenge = tmp_path / "challenge"
    workspace = tmp_path / "workspace"
    challenge.mkdir()
    workspace.mkdir()
    assert _translate_path("/challenge/distfiles/sample.bin", challenge, workspace) == str(
        challenge / "distfiles" / "sample.bin"
    )
    assert _translate_path("/challenge/workspace/out.txt", challenge, workspace) == str(
        workspace / "out.txt"
    )


def test_host_tool_paths_cannot_escape(tmp_path: Path) -> None:
    challenge = tmp_path / "challenge"
    workspace = tmp_path / "workspace"
    challenge.mkdir()
    workspace.mkdir()
    with pytest.raises(ValueError):
        _translate_path("/etc/passwd", challenge, workspace)
    with pytest.raises(ValueError):
        _translate_path("/challenge/workspace/../../etc/passwd", challenge, workspace)
    with pytest.raises(ValueError):
        _translate_path("../outside.txt", challenge, workspace)


def test_host_tool_detection_returns_sorted_unique_names() -> None:
    tools = available_host_tools()
    assert tools == sorted(set(tools))