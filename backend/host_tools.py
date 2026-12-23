"""Controlled execution of selected tools installed on the host.

Only explicitly allowlisted executables are callable. No shell is involved: arguments
are passed directly to execve. Challenge paths are translated into the per-solver
workspace or read-only challenge files.
"""
from __future__ import annotations

import asyncio
import os
import shlex
import shutil
from pathlib import Path

HOST_TOOL_ALLOWLIST = {
    "nmap", "curl", "wget", "openssl", "xxd", "strings", "file", "exiftool",
    "binwalk", "steghide", "zsteg", "pngcheck", "tesseract", "ffmpeg", "sox",
    "gdb", "objdump", "readelf", "checksec", "ropper", "ROPgadget", "rabin2",
    "radare2", "r2", "sqlite3", "jq", "unzip", "7z", "tar", "gzip", "xz",
    "dig", "host",
    "whois", "tcpdump", "tshark", "capinfos", "volatility", "foremost",
    "scalpel", "z3", "sage", "RsaCtfTool", "qemu-aarch64", "qemu-arm",
}

MAX_OUTPUT = 24_000


def available_host_tools() -> list[str]:
    """Return allowlisted tools currently available through PATH."""
    return sorted(name for name in HOST_TOOL_ALLOWLIST if shutil.which(name))


def _translate_path(value: str, challenge_dir: Path, workspace_dir: Path) -> str:
    if value == "/challenge":
        return str(challenge_dir)
    if value.startswith("/challenge/distfiles/"):
        target = (challenge_dir / "distfiles" / value.removeprefix("/challenge/distfiles/")).resolve()
        if not target.is_relative_to((challenge_dir / "distfiles").resolve()):
            raise ValueError("Path escapes challenge distfiles")
        return str(target)
    if value == "/challenge/distfiles":
        return str(challenge_dir / "distfiles")
    if value.startswith("/challenge/workspace/"):
        target = (workspace_dir / value.removeprefix("/challenge/workspace/")).resolve()
        if not target.is_relative_to(workspace_dir.resolve()):
            raise ValueError("Path escapes solver workspace")
        return str(target)
    if value == "/challenge/workspace":
        return str(workspace_dir)
    if value.startswith("/"):
        raise ValueError("Host tool paths must stay under /challenge")
    if ".." in Path(value).parts:
        raise ValueError("Relative paths may not traverse parent directories")
    return value


async def run_host_tool(
    tool_name: str,
    arguments: list[str],
    challenge_dir: str,
    workspace_dir: str,
    timeout_seconds: int = 60,
) -> str:
    """Run one allowlisted host executable without a shell."""
    if tool_name not in HOST_TOOL_ALLOWLIST:
        return f"Tool not allowlisted: {tool_name}"
    executable = shutil.which(tool_name)
    if not executable:
        return f"Tool not installed on host: {tool_name}"

    challenge_root = Path(challenge_dir).resolve()
    workspace = Path(workspace_dir).resolve()
    workspace.mkdir(parents=True, exist_ok=True)
    try:
        translated = [_translate_path(str(arg), challenge_root, workspace) for arg in arguments]
        proc = await asyncio.create_subprocess_exec(
            executable, *translated,
            cwd=str(workspace),
            env={"PATH": os.environ.get("PATH", os.defpath), "HOME": str(workspace), "TMPDIR": str(workspace), "LANG": os.environ.get("LANG", "C.UTF-8"), "LC_ALL": os.environ.get("LC_ALL", "C.UTF-8")},
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=max(1, min(timeout_seconds, 300)))
        except TimeoutError:
            proc.kill()
            await proc.communicate()
            return f"{tool_name}: timed out"
        out = stdout.decode(errors="replace")
        err = stderr.decode(errors="replace")
        combined = out + (("\n[stderr]\n" + err) if err else "")
        if proc.returncode:
            combined += f"\n[exit {proc.returncode}]"
        return combined[:MAX_OUTPUT] if combined else "(no output)"
    except (OSError, ValueError) as exc:
        return f"{tool_name}: {exc}"
