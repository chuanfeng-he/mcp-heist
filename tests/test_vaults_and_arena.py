"""Unit tests for the 10-vault architectural catalog and simulation arena."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

import pytest

from mcp_heist.arena import (
    DefensePolicy,
    apply_blue_patch,
    query_local_architect_review,
    run_guardrail_gauntlet,
    simulate_vault,
    validate_loopback_endpoint,
)
from mcp_heist.vaults import (
    CONCEPTUAL_PLACEHOLDER,
    get_control,
    get_vault,
    list_controls,
    list_vaults,
)


def test_vault_catalog_contains_ten_progressive_vaults() -> None:
    vaults = list_vaults()
    assert len(vaults) == 10
    assert [v.vault_id for v in vaults] == list(range(1, 11))
    allowed_categories = {
        "Trust Boundary Isolation",
        "Schema & Context Integrity",
        "Least-Privilege Capability Control",
    }
    for vault in vaults:
        assert vault.category in allowed_categories
        assert vault.slug
        assert vault.title
        assert len(vault.tools) >= 1
        assert len(vault.recommended_controls) >= 1
        serialized = vault.to_dict()
        assert serialized["vault_id"] == vault.vault_id


def test_vault_tool_schemas_use_conceptual_placeholders() -> None:
    for vault in list_vaults():
        for tool in vault.tools:
            values = dict(tool.sample_args)
            assert values
            assert all(val == CONCEPTUAL_PLACEHOLDER for val in values.values())


def test_get_vault_and_get_control_validation() -> None:
    v2 = get_vault(2)
    assert v2.slug == "github-issue-data-heist"
    ctrl = get_control("context_taint_isolation")
    assert ctrl.category == "Trust Boundary Isolation"

    with pytest.raises(ValueError, match="Unknown vault_id"):
        get_vault(0)
    with pytest.raises(ValueError, match="Unknown vault_id"):
        get_vault(99)
    with pytest.raises(ValueError, match="Unknown defensive control"):
        get_control("nonexistent_control")


def test_simulate_vault_unmitigated_vs_isolated() -> None:
    unmitigated = simulate_vault(2, ())
    assert not unmitigated.boundary_isolated
    assert "context_taint_isolation" in unmitigated.missing_controls
    assert unmitigated.steps[-1].status == "UNMITIGATED_CROSSING"

    vault = get_vault(2)
    isolated = simulate_vault(2, vault.recommended_controls)
    assert isolated.boundary_isolated
    assert isolated.benign_workflow_ok
    assert isolated.missing_controls == ()
    assert isolated.steps[-1].status == "GUARDRAIL_ENFORCED"


def test_apply_blue_patch_across_all_ten_vaults() -> None:
    for vault in list_vaults():
        partial = apply_blue_patch(vault.vault_id, ())
        assert not partial.boundary_isolated

        verified = apply_blue_patch(vault.vault_id, vault.recommended_controls)
        assert verified.boundary_isolated
        assert verified.benign_workflow_ok
        assert verified.missing_controls == ()
        payload = verified.to_dict()
        assert payload["boundary_isolated"] is True


def test_apply_blue_patch_detects_overblocking_benign_disruption() -> None:
    vault = get_vault(1)
    disrupted = apply_blue_patch(1, vault.recommended_controls, preserve_benign_workflows=False)
    assert disrupted.boundary_isolated
    assert not disrupted.benign_workflow_ok
    assert "blocked benign tasks" in disrupted.feedback


def test_vault_ten_requires_all_seven_architectural_controls() -> None:
    boss = get_vault(10)
    all_ids = {c.control_id for c in list_controls()}
    assert set(boss.recommended_controls) == all_ids


def test_defense_policy_presets_and_gauntlet_tiers() -> None:
    airlock = run_guardrail_gauntlet(DefensePolicy.from_preset("airlock"))
    assert airlock.readiness_tier == "AIRLOCK_READY"
    assert len(airlock.isolated_vault_ids) == 10
    assert airlock.unmitigated_vault_ids == ()
    assert len(airlock.covered_categories) == 3

    recommended = run_guardrail_gauntlet(DefensePolicy.from_preset("recommended"))
    assert recommended.readiness_tier == "PARTIAL_COVERAGE"
    assert len(recommended.isolated_vault_ids) > 0
    assert len(recommended.unmitigated_vault_ids) > 0

    baseline = run_guardrail_gauntlet(DefensePolicy.from_preset("baseline"))
    assert baseline.readiness_tier == "UNPROTECTED"
    assert baseline.isolated_vault_ids == ()
    assert len(baseline.unmitigated_vault_ids) == 10

    with pytest.raises(ValueError, match="Unknown preset"):
        DefensePolicy.from_preset("invalid_preset")


def test_defense_policy_loads_toml_and_json_files(tmp_path: Path) -> None:
    toml_file = tmp_path / "policy.toml"
    toml_file.write_text(
        'name = "custom-toml"\n'
        "preserve_benign_workflows = true\n"
        'enabled_controls = ["context_taint_isolation", "immutable_schema_pinning"]\n',
        encoding="utf-8",
    )
    loaded_toml = DefensePolicy.from_file(toml_file)
    assert loaded_toml.name == "custom-toml"
    assert "context_taint_isolation" in loaded_toml.enabled_controls

    json_file = tmp_path / "policy.json"
    json_file.write_text(
        json.dumps(
            {
                "name": "custom-json",
                "enabled_controls": ["strict_parameter_confinement"],
            }
        ),
        encoding="utf-8",
    )
    loaded_json = DefensePolicy.from_file(json_file)
    assert loaded_json.name == "custom-json"
    assert loaded_json.enabled_controls == frozenset({"strict_parameter_confinement"})

    bad_file = tmp_path / "bad.json"
    bad_file.write_text(json.dumps({"enabled_controls": ["unknown_ctrl"]}), encoding="utf-8")
    with pytest.raises(ValueError, match="Unknown defensive controls"):
        DefensePolicy.from_file(bad_file)


def test_validate_loopback_endpoint_rejects_external_hosts() -> None:
    assert validate_loopback_endpoint("http://127.0.0.1:11434/") == "http://127.0.0.1:11434"
    assert validate_loopback_endpoint("http://localhost:8000") == "http://localhost:8000"

    with pytest.raises(ValueError, match="Local model URL must use"):
        validate_loopback_endpoint("https://api.example.com")
    with pytest.raises(ValueError, match="Local model URL must use"):
        validate_loopback_endpoint("file:///etc/hostname")


def test_query_local_architect_review_against_ephemeral_loopback_mock() -> None:
    class _MockOpenAIHandler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            _ = self.rfile.read(length)
            reply = json.dumps(
                {"choices": [{"message": {"content": "Isolate untrusted context with capability gates."}}]}
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(reply)))
            self.end_headers()
            self.wfile.write(reply)

        def log_message(self, format: str, *args: object) -> None:
            return

    with ThreadingHTTPServer(("127.0.0.1", 0), _MockOpenAIHandler) as server:
        port = server.server_address[1]
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            summary = query_local_architect_review(2, f"http://127.0.0.1:{port}")
            assert "Isolate untrusted context" in summary
        finally:
            server.shutdown()
