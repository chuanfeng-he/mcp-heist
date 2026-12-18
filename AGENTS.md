# AGENTS.md — mcp-heist

Canonical engineering instructions for AI coding agents working on `mcp-heist`.

## Project Overview

`mcp-heist` is a zero-dependency Python (`>=3.10`) defensive MCP and AI agent security architecture sandbox, browser/terminal escape room, guardrail policy arena, and animated SVG clearance certificate generator.

- `src/mcp_heist/vaults.py` — 10 progressive MCP trust-boundary vaults and 7 defensive architectural controls.
- `src/mcp_heist/arena.py` — Deterministic in-memory MCP JSON-RPC trace simulator, Blue-Team patch verifier, and guardrail policy gauntlet.
- `src/mcp_heist/web_arcade.py` — Loopback (`127.0.0.1`) Cyberpunk CRT Browser Arcade and standalone HTML exporter.
- `src/mcp_heist/certificate_svg.py` — CSS-animated Neon Cyberpunk SVG clearance card generator.
- `src/mcp_heist/cli.py` — CLI entrypoints (`status`, `demo`, `play`, `gauntlet`, `certificate`).
- `tests/` — Deterministic `pytest` suite across Linux, macOS, and Windows.
- `assets/` — Cyberpunk showcase and animated SVG clearance preview graphics.

## Verification Commands

```bash
pytest
ruff check src tests
mypy
```

## Guardrails

- **Defensive Sandbox Only**: Keep all vault traces purely conceptual and in-memory; never add functional exploit payloads, shell execution, or outbound internet requests.
- **Zero Runtime Dependencies on Python 3.11+**: Use Python standard library only (`tomli` backport permitted solely for Python `<3.11`).
- **Privacy Hygiene**: Never embed local workstation paths, OS usernames, internal hostnames, private IPs, or personal emails in code, assets, tests, or documentation.
