# Maestro

Open-source multi-agent CTF solving platform, initially based on [Veria Labs' CTF Agent](https://github.com/verialabs/ctf-agent).

Maestro is being adapted incrementally. This branch focuses on safe defaults for the maintainer's 8 GB RAM laptop, manual flag handling, and a reliable first Gemini solver path.

## Current starter profile

- One default solver: `google/gemini-3-flash-preview`
- One active challenge by default
- Docker sandbox limit: 2 GB RAM and 1 CPU
- Docker build parallelism capped at two jobs for native builds
- Flags are reported as candidates and are **never submitted automatically**
- Sandbox drops all Linux capabilities except `SYS_PTRACE` and `NET_RAW`; `no-new-privileges` is enabled

Gemini API access, model availability, and free-tier quotas depend on account, region, and Google's current policies. A free tier is not guaranteed.

## Requirements

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)
- Docker Engine (for isolated shell execution)
- Host CTF tools are optional; supported tools are detected automatically
- A Gemini API key for the default solver
- A CTFd token if you want to retrieve challenges from a CTFd instance

## Install

```bash
uv sync
cp .env.example .env
```

Add your `GEMINI_API_KEY` and CTFd settings to `.env`.

## Host-first tool execution

When enabled, Maestro detects selected CTF utilities already installed on the host through `PATH` and exposes them through the `host_tool` function. Calls use an explicit allowlist and pass arguments directly to the executable without invoking a shell. Challenge paths under `/challenge/distfiles` and `/challenge/workspace` are mapped to the local challenge and solver workspace.

Host tools are **disabled by default**; set `ENABLE_HOST_TOOLS=true` to enable them. The allowlist is not a sandbox: several listed tools can execute commands (`tar`, `gdb`) or read any file (`curl file://`). Enable only inside a disposable VM or for challenges you fully trust. Host tools run with the current user's privileges. Use them for trusted installed utilities and file analysis; run untrusted challenge binaries and scripts through the isolated Docker `bash` tool instead.

## Build the lightweight sandbox

Run from the repository root:

```bash
docker build -f sandbox/Dockerfile.sandbox.core -t ctf-sandbox .
```

This image contains only the shell and basic utilities needed for isolated execution. The complete self-contained toolchain remains available as an optional fallback:

```bash
docker build -f sandbox/Dockerfile.sandbox -t ctf-sandbox-full .
```

## First run: one challenge

First pull a challenge into the local `challenges/` directory (or place a challenge there manually). The challenge directory must contain `metadata.yml` and, if applicable, a `distfiles/` directory.

```bash
uv run ctf-solve \
  --ctfd-url https://ctf.example.com \
  --ctfd-token YOUR_CTFD_TOKEN \
  --challenge challenges/CHALLENGE_SLUG \
  --models google/gemini-3-flash-preview \
  --no-submit \
  -v
```

The solver reports a flag candidate in its output. Verify and submit it yourself on the CTF platform.

## Coordinator limitation

The existing full-competition coordinator currently uses Claude Agent SDK or Codex App Server. Gemini is supported as a solver, **not yet as a coordinator backend**. Without Claude/Codex CLI access, use the single-challenge workflow above for now. A provider-neutral Python coordinator is a planned Maestro adaptation.

## Configuration

Environment variables are loaded from `.env`. Important settings:

```env
GEMINI_API_KEY=
CTFD_URL=https://ctf.example.com
CTFD_TOKEN=
MAX_CONCURRENT_CHALLENGES=1
CONTAINER_MEMORY_LIMIT=2g
CONTAINER_CPU_LIMIT=1.0
```

You can override the solver model with repeated `--models` options. Increasing concurrency or sandbox limits on an 8 GB machine can cause memory pressure; change these only after testing.

## Project direction

Planned work includes specialist agents (Web, Crypto, Forensics, OSINT, Reverse, Pwn, Misc, Stego, Network), a reusable CTF skills catalogue, persistent Failure Ledger, evidence-backed reports (`result.json`, `readmectf.md`, artifacts), and additional challenge-platform connectors.

The host-tool interface is currently integrated into the Pydantic AI solver path. Claude SDK and Codex solver backends still use the Docker execution path; host-tool parity for those backends remains follow-up work.

## License

This fork retains the upstream MIT license and notices. See [LICENSE](LICENSE).
