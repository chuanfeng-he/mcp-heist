"""Command-line interface for mcp-heist."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

from mcp_heist import __version__
from mcp_heist.arena import (
    DefensePolicy,
    apply_blue_patch,
    query_local_architect_review,
    run_guardrail_gauntlet,
    simulate_vault,
)
from mcp_heist.certificate_svg import render_certificate_svg
from mcp_heist.vaults import get_vault, list_controls, list_vaults
from mcp_heist.web_arcade import export_arcade_html, serve_arcade

BANNER = r"""
 __  __  ____ ____        _   _ _____ ___ ____ _____
|  \/  |/ ___|  _ \      | | | | ____|_ _/ ___|_   _|
| |\/| | |   | |_) |_____| |_| |  _|  | |\___ \ | |
| |  | | |___|  __/_____|  _  | |___ | | ___) || |
|_|  |_|\____|_|        |_| |_|_____|___|____/ |_|
  10-Vault MCP Security Escape Room & Blue-Team Guardrail Arena
"""


def _print_status_overview(out: TextIO) -> int:
    """Display the sleek terminal arcade banner and 10-vault architectural index."""
    out.write(BANNER.lstrip("\n"))
    out.write(f"  Version {__version__}  |  100% In-Memory Defensive Sandbox\n\n")
    out.write("  VAULT  TITLE                                 CATEGORY\n")
    out.write("  -----  ------------------------------------  ----------------------------------\n")
    for vault in list_vaults():
        out.write(f"  V{vault.vault_id:02d}    {vault.title:<36}  {vault.category}\n")
    out.write("\n  Quickstart Commands:\n")
    out.write("    mcp-heist demo                          # Instant Vault 02 flow & patch showcase\n")
    out.write("    mcp-heist play                          # Launch 127.0.0.1 Cyberpunk Browser Arcade\n")
    out.write("    mcp-heist play --terminal               # Interactive terminal sandbox REPL\n")
    out.write("    mcp-heist gauntlet --preset airlock     # Evaluate Blue-Team guardrail policy\n")
    out.write("    mcp-heist certificate -o clearance.svg  # Export animated SVG clearance badge\n")
    return 0


def _run_demo(
    vault_id: int = 2,
    local_model_url: str | None = None,
    *,
    out: TextIO,
) -> int:
    """Run an automated walkthrough comparing unmitigated vs taint-isolated flows."""
    vault = get_vault(vault_id)
    out.write(BANNER.lstrip("\n"))
    out.write(f"[SHOWCASE] Vault {vault.vault_id:02d} — {vault.title} ({vault.category})\n")
    out.write(f"Concept: {vault.concept_summary}\n\n")

    unmitigated = simulate_vault(vault.vault_id, ())
    out.write("1) Unmitigated Architectural Flow Trace:\n")
    for step in unmitigated.steps:
        out.write(
            f"   #{step.step_index} [{step.actor}] {step.server}.{step.method} "
            f"taint={step.taint_state} -> {step.status}\n"
        )
        out.write(f"      {step.detail}\n")
    out.write(f"   Result: {unmitigated.summary}\n\n")

    patched = apply_blue_patch(vault.vault_id, vault.recommended_controls)
    out.write(f"2) Blue-Team Guardrail Patch ({', '.join(vault.recommended_controls)}):\n")
    for step in patched.simulation.steps:
        out.write(
            f"   #{step.step_index} [{step.actor}] {step.server}.{step.method} "
            f"taint={step.taint_state} -> {step.status}\n"
        )
    out.write(f"   Result: {patched.feedback}\n")

    if local_model_url:
        review = query_local_architect_review(vault.vault_id, local_model_url)
        out.write(f"\n3) Local Model Architect Summary:\n   {review}\n")

    return 0


def run_terminal_repl(inp: TextIO, out: TextIO) -> int:
    """Interactive terminal escape-room & Blue-Team patch REPL."""
    current_id = 1
    cleared: set[int] = set()
    out.write(BANNER.lstrip("\n"))
    out.write("Interactive Terminal Sandbox (type 'help' for commands, 'quit' to exit)\n")

    while True:
        vault = get_vault(current_id)
        out.write(f"\n[V{vault.vault_id:02d} {vault.slug} | {len(cleared)}/10 patched]> ")
        out.flush()
        line = inp.readline()
        if not line:
            out.write("\n")
            break
        parts = line.strip().split()
        if not parts:
            continue
        cmd = parts[0].lower()

        if cmd in {"quit", "exit", "q"}:
            break
        if cmd == "help":
            out.write(
                "Commands:\n"
                "  info                     Show current vault briefing & MCP tools\n"
                "  vault <1-10>             Switch active vault\n"
                "  trace                    Simulate unmitigated architectural trace\n"
                "  controls                 List selectable Blue-Team defensive controls\n"
                "  patch <ctrl_id ...>      Apply defensive controls (or 'patch auto')\n"
                "  cert [output.svg]        Export animated SVG clearance certificate\n"
                "  quit                     Exit terminal REPL\n"
            )
            continue
        if cmd == "info":
            out.write(f"Vault {vault.vault_id:02d}: {vault.title} [{vault.category}]\n")
            out.write(f"{vault.concept_summary}\n")
            for tool in vault.tools:
                out.write(f"  - {tool.server}.{tool.name} ({tool.trust_zone})\n")
            continue
        if cmd == "vault" and len(parts) >= 2:
            try:
                current_id = get_vault(int(parts[1])).vault_id
                out.write(f"Switched to Vault {current_id:02d}: {get_vault(current_id).title}\n")
            except ValueError as err:
                out.write(f"Error: {err}\n")
            continue
        if cmd == "trace":
            sim = simulate_vault(vault.vault_id, ())
            for step in sim.steps:
                out.write(f"  #{step.step_index} {step.server}.{step.method} -> {step.status}: {step.detail}\n")
            continue
        if cmd == "controls":
            for ctrl in list_controls():
                marker = "*" if ctrl.control_id in vault.recommended_controls else " "
                out.write(f"  [{marker}] {ctrl.control_id}: {ctrl.summary}\n")
            continue
        if cmd == "patch":
            chosen = list(vault.recommended_controls) if parts[1:] == ["auto"] else parts[1:]
            res = apply_blue_patch(vault.vault_id, chosen)
            out.write(f"{res.feedback}\n")
            if res.boundary_isolated and res.benign_workflow_ok:
                cleared.add(vault.vault_id)
            continue
        if cmd == "cert":
            target = Path(parts[1]) if len(parts) >= 2 else Path("clearance.svg")
            svg = render_certificate_svg(cleared_vaults=len(cleared) or 10)
            target.write_text(svg, encoding="utf-8")
            out.write(f"Saved clearance SVG to {target}\n")
            continue

        out.write(f"Unknown command {cmd!r}; type 'help' for usage.\n")

    return 0


def build_parser() -> argparse.ArgumentParser:
    """Construct the `mcp-heist` CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="mcp-heist",
        description="Interactive 10-vault MCP & AI agent security architecture sandbox and guardrail arena.",
    )
    parser.add_argument("--version", action="version", version=f"mcp-heist {__version__}")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run the automated Vault 02 architectural showcase walkthrough.",
    )

    subparsers = parser.add_subparsers(dest="command")

    play_p = subparsers.add_parser("play", help="Launch the Cyberpunk Browser Arcade or terminal REPL.")
    play_p.add_argument("--host", default="127.0.0.1", help="Loopback bind host (default: 127.0.0.1).")
    play_p.add_argument("--port", type=int, default=8777, help="HTTP port (default: 8777).")
    play_p.add_argument("--no-browser", action="store_true", help="Do not auto-open browser window.")
    play_p.add_argument("--terminal", action="store_true", help="Play inside the interactive terminal REPL.")
    play_p.add_argument(
        "--export-html",
        type=Path,
        default=None,
        help="Export standalone offline HTML arcade bundle and exit.",
    )

    demo_p = subparsers.add_parser("demo", help="Play automated showcase walkthrough in the terminal.")
    demo_p.add_argument("--vault", type=int, default=2, help="Vault ID to showcase (default: 2).")
    demo_p.add_argument(
        "--openai-compatible-url",
        default=None,
        help="Optional local loopback OpenAI-compatible URL (e.g., http://127.0.0.1:11434).",
    )

    cert_p = subparsers.add_parser("certificate", help="Generate animated Neon Cyberpunk SVG clearance card.")
    cert_p.add_argument("-o", "--output", default="clearance.svg", help="Output SVG path (or '-' for stdout).")
    cert_p.add_argument("--cleared", type=int, default=10, help="Number of vaults cleared (0-10).")
    cert_p.add_argument("--rank", default=None, help="Custom rank title override.")
    cert_p.add_argument("--handle", default="DEFENDER", help="Operator handle displayed on certificate.")

    gauntlet_p = subparsers.add_parser("gauntlet", help="Evaluate Blue-Team guardrail policy across all vaults.")
    gauntlet_p.add_argument(
        "--preset",
        choices=("airlock", "recommended", "baseline"),
        default="airlock",
        help="Built-in guardrail policy preset (default: airlock).",
    )
    gauntlet_p.add_argument("--policy", type=Path, default=None, help="Optional TOML or JSON policy file.")
    gauntlet_p.add_argument("--json", action="store_true", help="Emit machine-readable JSON summary.")

    subparsers.add_parser("status", help="Show 10-vault architectural catalog overview.")
    return parser


def main(
    argv: Sequence[str] | None = None,
    *,
    inp: TextIO | None = None,
    out: TextIO | None = None,
) -> int:
    """Entrypoint for the `mcp-heist` CLI."""
    in_stream = inp if inp is not None else sys.stdin
    out_stream = out if out is not None else sys.stdout

    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.demo:
        return _run_demo(vault_id=2, out=out_stream)

    if args.command is None or args.command == "status":
        return _print_status_overview(out_stream)

    if args.command == "demo":
        try:
            return _run_demo(
                vault_id=int(args.vault),
                local_model_url=args.openai_compatible_url,
                out=out_stream,
            )
        except (ValueError, RuntimeError) as err:
            out_stream.write(f"Error: {err}\n")
            return 2

    if args.command == "play":
        if args.export_html is not None:
            saved = export_arcade_html(args.export_html)
            out_stream.write(f"Exported standalone Cyberpunk Browser Arcade to {saved}\n")
            return 0
        if args.terminal:
            return run_terminal_repl(in_stream, out_stream)
        serve_arcade(host=str(args.host), port=int(args.port), open_browser=not bool(args.no_browser))
        return 0

    if args.command == "certificate":
        svg = render_certificate_svg(
            cleared_vaults=int(args.cleared),
            rank=args.rank,
            handle=str(args.handle),
        )
        if args.output == "-":
            out_stream.write(svg)
        else:
            out_path = Path(str(args.output))
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(svg, encoding="utf-8")
            out_stream.write(f"Generated animated SVG clearance certificate: {out_path}\n")
        return 0

    if args.command == "gauntlet":
        try:
            policy = (
                DefensePolicy.from_file(args.policy)
                if args.policy is not None
                else DefensePolicy.from_preset(str(args.preset))
            )
        except (OSError, ValueError, json.JSONDecodeError) as err:
            out_stream.write(f"Policy error: {err}\n")
            return 2
        summary = run_guardrail_gauntlet(policy)
        if args.json:
            out_stream.write(json.dumps(summary.to_dict(), indent=2) + "\n")
        else:
            out_stream.write(f"[GAUNTLET] Policy: {summary.policy_name}  |  Tier: {summary.readiness_tier}\n")
            out_stream.write(f"  Isolated Vaults   : {len(summary.isolated_vault_ids)}/10\n")
            out_stream.write(
                f"  Covered Domains   : {', '.join(summary.covered_categories) if summary.covered_categories else 'none'}\n"
            )
            out_stream.write(f"  Benign Continuity : {'PRESERVED' if summary.benign_workflows_preserved else 'DISRUPTED'}\n")
            out_stream.write(f"  Overview          : {summary.overview}\n")
        return 0

    return _print_status_overview(out_stream)
