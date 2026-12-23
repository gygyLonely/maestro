"""Pydantic AI wrapper for controlled host-installed tools."""
from pydantic_ai import RunContext

from backend.deps import SolverDeps
from backend.host_tools import available_host_tools, run_host_tool


async def host_tool(
    ctx: RunContext[SolverDeps],
    tool_name: str,
    arguments: list[str],
    timeout_seconds: int = 60,
) -> str:
    """Run an installed host CTF utility without a shell.

    Only allowlisted tools are supported. Use /challenge/distfiles/... for
    challenge inputs and /challenge/workspace/... for generated outputs.
    This runs on the host account, so use only trusted tool binaries and
    challenge files; use the Docker bash tool for untrusted executables.
    """
    if not ctx.deps.workspace_dir:
        return "Host tool workspace is not initialized."
    return await run_host_tool(
        tool_name,
        arguments,
        ctx.deps.challenge_dir,
        ctx.deps.workspace_dir,
        timeout_seconds,
    )
