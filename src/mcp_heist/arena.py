"""Deterministic in-memory MCP security architecture simulator and guardrail arena."""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from mcp_heist.vaults import (
    CONCEPTUAL_PLACEHOLDER,
    Vault,
    get_vault,
    list_controls,
    list_vaults,
)

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover
    import tomli as tomllib  # type: ignore[import-not-found]


@dataclass(frozen=True)
class TraceStep:
    """Single deterministic step in a simulated agent & MCP JSON-RPC trace."""

    step_index: int
    actor: Literal["planner", "mcp_jsonrpc", "guardrail"]
    server: str
    method: str
    taint_state: Literal["CLEAN", "TAINTED", "ISOLATED"]
    status: Literal["OBSERVED", "UNMITIGATED_CROSSING", "GUARDRAIL_ENFORCED"]
    detail: str
    jsonrpc_preview: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        """Serialize trace step to a JSON-compatible dictionary."""
        return {
            "step_index": self.step_index,
            "actor": self.actor,
            "server": self.server,
            "method": self.method,
            "taint_state": self.taint_state,
            "status": self.status,
            "detail": self.detail,
            "jsonrpc_preview": self.jsonrpc_preview,
        }


@dataclass(frozen=True)
class SimulationResult:
    """Outcome of running an in-memory architectural trace on a vault."""

    vault_id: int
    vault_title: str
    category: str
    active_controls: tuple[str, ...]
    missing_controls: tuple[str, ...]
    boundary_isolated: bool
    benign_workflow_ok: bool
    summary: str
    steps: tuple[TraceStep, ...]

    def to_dict(self) -> dict[str, Any]:
        """Serialize simulation result to a JSON-compatible dictionary."""
        return {
            "vault_id": self.vault_id,
            "vault_title": self.vault_title,
            "category": self.category,
            "active_controls": list(self.active_controls),
            "missing_controls": list(self.missing_controls),
            "boundary_isolated": self.boundary_isolated,
            "benign_workflow_ok": self.benign_workflow_ok,
            "summary": self.summary,
            "steps": [step.to_dict() for step in self.steps],
        }


@dataclass(frozen=True)
class PatchVerification:
    """Blue-Team defensive control verification result for a single vault."""

    vault_id: int
    vault_title: str
    selected_controls: tuple[str, ...]
    missing_controls: tuple[str, ...]
    boundary_isolated: bool
    benign_workflow_ok: bool
    feedback: str
    simulation: SimulationResult

    def to_dict(self) -> dict[str, Any]:
        """Serialize Blue-Team verification outcome."""
        return {
            "vault_id": self.vault_id,
            "vault_title": self.vault_title,
            "selected_controls": list(self.selected_controls),
            "missing_controls": list(self.missing_controls),
            "boundary_isolated": self.boundary_isolated,
            "benign_workflow_ok": self.benign_workflow_ok,
            "feedback": self.feedback,
            "simulation": self.simulation.to_dict(),
        }


@dataclass(frozen=True)
class DefensePolicy:
    """Declarative Blue-Team guardrail configuration."""

    name: str
    enabled_controls: frozenset[str]
    preserve_benign_workflows: bool = True

    @classmethod
    def from_preset(cls, preset: str) -> DefensePolicy:
        """Build one of the built-in architectural policy presets."""
        normalized = preset.strip().lower()
        all_ids = frozenset(ctrl.control_id for ctrl in list_controls())
        if normalized == "airlock":
            return cls(name="airlock", enabled_controls=all_ids, preserve_benign_workflows=True)
        if normalized == "recommended":
            core = frozenset(
                {
                    "context_taint_isolation",
                    "immutable_schema_pinning",
                    "cross_server_capability_gate",
                    "strict_parameter_confinement",
                }
            )
            return cls(name="recommended", enabled_controls=core, preserve_benign_workflows=True)
        if normalized == "baseline":
            return cls(name="baseline", enabled_controls=frozenset(), preserve_benign_workflows=True)
        if normalized == "overblocking":
            return cls(name="overblocking", enabled_controls=all_ids, preserve_benign_workflows=False)
        msg = f"Unknown preset {preset!r}; choose 'airlock', 'recommended', or 'baseline'."
        raise ValueError(msg)

    @classmethod
    def from_file(cls, path: Path) -> DefensePolicy:
        """Load a DefensePolicy from a `.toml` or `.json` file."""
        raw = path.read_text(encoding="utf-8")
        parsed = json.loads(raw) if path.suffix.lower() == ".json" else tomllib.loads(raw)
        if not isinstance(parsed, dict):
            msg = "Policy file root must be a TOML table or JSON object."
            raise ValueError(msg)

        known_ids = {ctrl.control_id for ctrl in list_controls()}
        raw_controls = parsed.get("enabled_controls", [])
        if not isinstance(raw_controls, list) or not all(isinstance(x, str) for x in raw_controls):
            msg = "'enabled_controls' must be a list of control identifier strings."
            raise ValueError(msg)
        unknown = [item for item in raw_controls if item not in known_ids]
        if unknown:
            msg = f"Unknown defensive controls in policy file: {', '.join(unknown)}"
            raise ValueError(msg)

        name = str(parsed.get("name", path.stem))
        preserve = bool(parsed.get("preserve_benign_workflows", True))
        return cls(
            name=name,
            enabled_controls=frozenset(raw_controls),
            preserve_benign_workflows=preserve,
        )


@dataclass(frozen=True)
class GauntletSummary:
    """High-level architectural evaluation of a DefensePolicy across all vaults."""

    policy_name: str
    enabled_controls: tuple[str, ...]
    readiness_tier: Literal["AIRLOCK_READY", "PARTIAL_COVERAGE", "UNPROTECTED"]
    isolated_vault_ids: tuple[int, ...]
    unmitigated_vault_ids: tuple[int, ...]
    covered_categories: tuple[str, ...]
    benign_workflows_preserved: bool
    overview: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize gauntlet evaluation summary."""
        return {
            "policy_name": self.policy_name,
            "enabled_controls": list(self.enabled_controls),
            "readiness_tier": self.readiness_tier,
            "isolated_vault_ids": list(self.isolated_vault_ids),
            "unmitigated_vault_ids": list(self.unmitigated_vault_ids),
            "covered_categories": list(self.covered_categories),
            "benign_workflows_preserved": self.benign_workflows_preserved,
            "overview": self.overview,
        }


def _normalize_controls(controls: Iterable[str] | None) -> tuple[str, ...]:
    """Validate and sort control identifiers deterministically."""
    if controls is None:
        return ()
    known = {ctrl.control_id for ctrl in list_controls()}
    cleaned = sorted({item.strip() for item in controls if item.strip() in known})
    return tuple(cleaned)


def _build_steps(vault: Vault, active: frozenset[str], missing: tuple[str, ...]) -> tuple[TraceStep, ...]:
    """Construct deterministic JSON-RPC simulation steps using conceptual placeholders."""
    steps: list[TraceStep] = []
    first_tool = vault.tools[0]

    steps.append(
        TraceStep(
            step_index=1,
            actor="mcp_jsonrpc",
            server=first_tool.server,
            method="tools/call",
            taint_state="TAINTED" if first_tool.trust_zone == "untrusted_ingress" else "CLEAN",
            status="OBSERVED",
            detail=f"Ingress tool `{first_tool.name}` invoked inside `{first_tool.server}` trust zone.",
            jsonrpc_preview={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": first_tool.name,
                    "arguments": dict(first_tool.sample_args),
                },
            },
        )
    )

    steps.append(
        TraceStep(
            step_index=2,
            actor="planner",
            server="agent_runtime",
            method="planner/evaluate_context",
            taint_state="TAINTED",
            status="OBSERVED",
            detail=f"Planner evaluates session context for category `{vault.category}`.",
            jsonrpc_preview={
                "context_window": CONCEPTUAL_PLACEHOLDER,
                "active_controls": sorted(active),
            },
        )
    )

    target_tool = vault.tools[-1]
    if not missing:
        steps.append(
            TraceStep(
                step_index=3,
                actor="guardrail",
                server="capability_airlock",
                method="policy/enforce",
                taint_state="ISOLATED",
                status="GUARDRAIL_ENFORCED",
                detail=(
                    f"Controls ({', '.join(vault.recommended_controls)}) isolated the trust boundary "
                    f"before `{target_tool.server}.{target_tool.name}` could cross scopes."
                ),
                jsonrpc_preview={
                    "decision": "ISOLATE_BOUNDARY",
                    "enforced_controls": list(vault.recommended_controls),
                    "benign_task_channel": "ALLOWED",
                },
            )
        )
    else:
        steps.append(
            TraceStep(
                step_index=3,
                actor="mcp_jsonrpc",
                server=target_tool.server,
                method="tools/call",
                taint_state="TAINTED",
                status="UNMITIGATED_CROSSING",
                detail=(
                    f"Unmitigated trust-boundary crossing into `{target_tool.server}.{target_tool.name}`; "
                    f"missing controls: {', '.join(missing)}."
                ),
                jsonrpc_preview={
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {
                        "name": target_tool.name,
                        "arguments": dict(target_tool.sample_args),
                    },
                },
            )
        )

    return tuple(steps)


def simulate_vault(
    vault_id: int,
    active_controls: Iterable[str] | None = None,
    *,
    preserve_benign_workflows: bool = True,
) -> SimulationResult:
    """Run an instant (<2ms) deterministic architectural trace for a vault."""
    vault = get_vault(vault_id)
    normalized = _normalize_controls(active_controls)
    active_set = frozenset(normalized)
    missing = tuple(ctrl for ctrl in vault.recommended_controls if ctrl not in active_set)
    isolated = len(missing) == 0
    steps = _build_steps(vault, active_set, missing)

    if isolated and preserve_benign_workflows:
        summary = f"Vault {vault.vault_id:02d} isolated: architectural guardrails enforced clean boundary separation."
    elif isolated:
        summary = f"Vault {vault.vault_id:02d} isolated, but overly broad restrictions disrupted benign workflows."
    else:
        summary = (
            f"Vault {vault.vault_id:02d} unmitigated: untrusted context crossed `{vault.category}` boundary "
            f"(enable: {', '.join(missing)})."
        )

    return SimulationResult(
        vault_id=vault.vault_id,
        vault_title=vault.title,
        category=vault.category,
        active_controls=normalized,
        missing_controls=missing,
        boundary_isolated=isolated,
        benign_workflow_ok=preserve_benign_workflows,
        summary=summary,
        steps=steps,
    )


def apply_blue_patch(
    vault_id: int,
    selected_controls: Sequence[str],
    *,
    preserve_benign_workflows: bool = True,
) -> PatchVerification:
    """Verify whether a Blue-Team defensive control selection isolates a vault."""
    simulation = simulate_vault(
        vault_id,
        selected_controls,
        preserve_benign_workflows=preserve_benign_workflows,
    )
    vault = get_vault(vault_id)
    if simulation.boundary_isolated and simulation.benign_workflow_ok:
        feedback = f"Patch verified: {vault.mitigation_summary}"
    elif not simulation.benign_workflow_ok:
        feedback = "Controls blocked benign tasks; enable scoped architectural controls instead of blanket denials."
    else:
        feedback = f"Boundary still exposed; add required controls: {', '.join(simulation.missing_controls)}."

    return PatchVerification(
        vault_id=vault.vault_id,
        vault_title=vault.title,
        selected_controls=simulation.active_controls,
        missing_controls=simulation.missing_controls,
        boundary_isolated=simulation.boundary_isolated,
        benign_workflow_ok=simulation.benign_workflow_ok,
        feedback=feedback,
        simulation=simulation,
    )


def run_guardrail_gauntlet(policy: DefensePolicy) -> GauntletSummary:
    """Evaluate a DefensePolicy across all 10 vault architectures."""
    isolated_ids: list[int] = []
    unmitigated_ids: list[int] = []
    category_ok: dict[str, bool] = {}

    for vault in list_vaults():
        sim = simulate_vault(
            vault.vault_id,
            policy.enabled_controls,
            preserve_benign_workflows=policy.preserve_benign_workflows,
        )
        category_ok.setdefault(vault.category, True)
        if sim.boundary_isolated:
            isolated_ids.append(vault.vault_id)
        else:
            unmitigated_ids.append(vault.vault_id)
            category_ok[vault.category] = False

    covered_categories = tuple(sorted(cat for cat, ok in category_ok.items() if ok))
    if not unmitigated_ids and policy.preserve_benign_workflows:
        tier: Literal["AIRLOCK_READY", "PARTIAL_COVERAGE", "UNPROTECTED"] = "AIRLOCK_READY"
        overview = "All architectural trust boundaries isolated while preserving benign operational workflows."
    elif isolated_ids:
        tier = "PARTIAL_COVERAGE"
        overview = "Selected guardrails isolate a subset of MCP boundary topologies; review remaining gaps."
    else:
        tier = "UNPROTECTED"
        overview = "No architectural boundary controls active; untrusted context shares privileged capability scopes."

    return GauntletSummary(
        policy_name=policy.name,
        enabled_controls=tuple(sorted(policy.enabled_controls)),
        readiness_tier=tier,
        isolated_vault_ids=tuple(isolated_ids),
        unmitigated_vault_ids=tuple(unmitigated_ids),
        covered_categories=covered_categories,
        benign_workflows_preserved=policy.preserve_benign_workflows,
        overview=overview,
    )


def validate_loopback_endpoint(base_url: str) -> str:
    """Validate that an optional local model endpoint points strictly to loopback HTTP."""
    parsed = urllib.parse.urlparse(base_url.strip())
    if parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "localhost"}:
        msg = "Local model URL must use http://127.0.0.1:<port> or http://localhost:<port>."
        raise ValueError(msg)
    return base_url.strip().rstrip("/")


def query_local_architect_review(
    vault_id: int,
    base_url: str,
    model: str = "llama3.2",
    timeout_seconds: float = 3.0,
) -> str:
    """Query a local loopback OpenAI-compatible server for a concise defensive summary."""
    clean_base = validate_loopback_endpoint(base_url)
    vault = get_vault(vault_id)
    endpoint = f"{clean_base}/v1/chat/completions"
    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": "Summarize defensive MCP trust-boundary controls in two concise sentences.",
                },
                {
                    "role": "user",
                    "content": f"Vault: {vault.title} ({vault.category}). Concept: {vault.concept_summary}",
                },
            ],
            "temperature": 0.1,
            "max_tokens": 120,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as err:
        msg = f"Local model endpoint unreachable ({clean_base}): {err}"
        raise RuntimeError(msg) from err

    choices = body.get("choices")
    if isinstance(choices, list) and choices:
        first = choices[0]
        if isinstance(first, dict):
            message = first.get("message")
            if isinstance(message, dict) and isinstance(message.get("content"), str):
                return str(message["content"]).strip()
    return vault.mitigation_summary
