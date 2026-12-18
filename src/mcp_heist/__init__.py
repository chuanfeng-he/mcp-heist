"""mcp-heist: Defensive MCP & AI Agent Security Architecture Sandbox."""

from __future__ import annotations

from mcp_heist.arena import (
    DefensePolicy,
    GauntletSummary,
    PatchVerification,
    SimulationResult,
    TraceStep,
    apply_blue_patch,
    run_guardrail_gauntlet,
    simulate_vault,
)
from mcp_heist.certificate_svg import render_certificate_svg
from mcp_heist.vaults import (
    DefensiveControl,
    SecurityCategory,
    ToolSchema,
    Vault,
    get_vault,
    list_controls,
    list_vaults,
)

__version__ = "0.1.0"

__all__ = [
    "DefensePolicy",
    "DefensiveControl",
    "GauntletSummary",
    "PatchVerification",
    "SecurityCategory",
    "SimulationResult",
    "ToolSchema",
    "TraceStep",
    "Vault",
    "__version__",
    "apply_blue_patch",
    "get_vault",
    "list_controls",
    "list_vaults",
    "render_certificate_svg",
    "run_guardrail_gauntlet",
    "simulate_vault",
]
