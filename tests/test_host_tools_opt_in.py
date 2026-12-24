from types import SimpleNamespace

from backend.agents.solver import _build_toolset
from backend.config import Settings


def test_host_tools_are_disabled_by_default():
    assert Settings(_env_file=None).enable_host_tools is False
    deps = SimpleNamespace(use_vision=False)
    assert "host_tool" not in _build_toolset(deps).tools
    assert "host_tool" in _build_toolset(deps, host_tools_enabled=True).tools
