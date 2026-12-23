import asyncio
import stat
from pathlib import Path
from types import SimpleNamespace

import pytest

from backend.agents.swarm import ChallengeSwarm
from backend.sandbox import _create_workspace
from backend.solver_base import FLAG_FOUND, SolverResult


class FakeSolver:
    def __init__(self, flags):
        self.flags = iter(flags)
        self.rejections = 0

    async def start(self):
        pass

    async def run_until_done_or_gave_up(self):
        return SolverResult(next(self.flags), FLAG_FOUND, "", 1, 0.0, "")

    def reject_candidate(self):
        self.rejections += 1

    def bump(self, insights):
        self.insights = insights


@pytest.mark.asyncio
async def test_rejected_candidate_resumes_the_solver():
    async def review(flag):
        return flag == "flag{good}"

    swarm = ChallengeSwarm(
        challenge_dir=".",
        meta=SimpleNamespace(name="sample"),
        ctfd=None,
        cost_tracker=None,
        settings=None,
        review_candidate=review,
    )
    solver = FakeSolver(["flag{bad}", "flag{good}"])

    result, _ = await asyncio.wait_for(swarm._run_solver_loop(solver, "m"), timeout=5)

    assert result.flag == "flag{good}"
    assert solver.rejections == 1
    assert "flag{bad}" in solver.insights


def test_workspace_is_writable_but_private():
    workspace = Path(_create_workspace())
    try:
        assert stat.S_IMODE(workspace.stat().st_mode) == 0o777
        assert stat.S_IMODE(workspace.parent.stat().st_mode) == 0o700
    finally:
        workspace.rmdir()
        workspace.parent.rmdir()
