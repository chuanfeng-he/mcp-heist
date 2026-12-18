"""Unit and integration tests for SVG certificates, browser arcade, assets, and CLI."""

from __future__ import annotations

import io
import json
import urllib.request
import xml.etree.ElementTree as ET
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from mcp_heist.certificate_svg import compute_rank, render_certificate_svg
from mcp_heist.cli import main
from mcp_heist.web_arcade import (
    ArcadeRequestHandler,
    dispatch_api_request,
    export_arcade_html,
)


def test_compute_rank_progression() -> None:
    assert compute_rank(10, 10) == "GRANDMASTER ARCHITECT"
    assert compute_rank(8, 10) == "PRINCIPAL GUARDRAIL ENGINEER"
    assert compute_rank(5, 10) == "BOUNDARY ANALYST"
    assert compute_rank(1, 10) == "SANDBOX INITIATE"


def test_render_certificate_svg_is_valid_xml_and_escapes_inputs() -> None:
    svg = render_certificate_svg(
        cleared_vaults=10,
        rank='ARCHITECT <script>&"test"</script>',
        handle="ALICE&BOB",
    )
    assert "@keyframes" in svg
    assert "<script>" not in svg
    assert "ALICE&amp;BOB" in svg
    root = ET.fromstring(svg)
    assert root.tag.endswith("svg")


def test_repository_svg_assets_parse_as_valid_xml() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    for rel in ("assets/demo.svg", "assets/certificate-preview.svg"):
        asset_path = repo_root / rel
        assert asset_path.is_file(), f"Missing SVG asset: {rel}"
        root = ET.fromstring(asset_path.read_text(encoding="utf-8"))
        assert root.tag.endswith("svg")


def test_dispatch_api_request_routes() -> None:
    status, ctype, html_bytes = dispatch_api_request("GET", "/")
    assert status == 200
    assert "text/html" in ctype
    assert b"MCP-HEIST" in html_bytes

    status, ctype, catalog_bytes = dispatch_api_request("GET", "/api/vaults")
    assert status == 200
    assert "application/json" in ctype
    catalog = json.loads(catalog_bytes.decode("utf-8"))
    assert len(catalog["vaults"]) == 10
    assert len(catalog["controls"]) == 7

    attempt_body = json.dumps({"vault_id": 1, "active_controls": []}).encode("utf-8")
    status, _, attempt_resp = dispatch_api_request("POST", "/api/attempt", attempt_body)
    assert status == 200
    assert json.loads(attempt_resp.decode("utf-8"))["boundary_isolated"] is False

    patch_body = json.dumps(
        {"vault_id": 1, "selected_controls": ["context_taint_isolation"]}
    ).encode("utf-8")
    status, _, patch_resp = dispatch_api_request("POST", "/api/blue_patch", patch_body)
    assert status == 200
    assert json.loads(patch_resp.decode("utf-8"))["boundary_isolated"] is True

    status, ctype, svg_bytes = dispatch_api_request("GET", "/api/certificate.svg?cleared=9&handle=BLUE")
    assert status == 200
    assert "image/svg+xml" in ctype
    assert b"9/10 VAULTS" in svg_bytes


def test_dispatch_api_request_error_handling() -> None:
    status, _, _ = dispatch_api_request("GET", "/api/unknown")
    assert status == 404

    status, _, _ = dispatch_api_request("POST", "/api/attempt", b"{bad-json")
    assert status == 400

    status, _, _ = dispatch_api_request(
        "POST",
        "/api/blue_patch",
        json.dumps({"vault_id": 999, "selected_controls": []}).encode("utf-8"),
    )
    assert status == 400


def test_live_arcade_http_server_ephemeral_port() -> None:
    with ThreadingHTTPServer(("127.0.0.1", 0), ArcadeRequestHandler) as server:
        port = server.server_address[1]
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/vaults", timeout=3.0) as resp:
                assert resp.status == 200
                data = json.loads(resp.read().decode("utf-8"))
                assert len(data["vaults"]) == 10

            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/blue_patch",
                data=json.dumps(
                    {
                        "vault_id": 2,
                        "selected_controls": [
                            "context_taint_isolation",
                            "cross_server_capability_gate",
                        ],
                    }
                ).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=3.0) as post_resp:
                assert post_resp.status == 200
                verified = json.loads(post_resp.read().decode("utf-8"))
                assert verified["boundary_isolated"] is True
        finally:
            server.shutdown()


def test_export_arcade_html_standalone(tmp_path: Path) -> None:
    target = tmp_path / "bundle" / "arcade.html"
    exported = export_arcade_html(target)
    assert exported.is_file()
    content = exported.read_text(encoding="utf-8")
    assert "const STANDALONE = true;" in content
    assert "The GitHub Issue Data Heist" in content


def test_cli_zero_arg_status_and_demo() -> None:
    buf = io.StringIO()
    rc = main([], out=buf)
    assert rc == 0
    assert "V01" in buf.getvalue()
    assert "V10" in buf.getvalue()

    demo_buf = io.StringIO()
    rc_demo = main(["demo", "--vault", "2"], out=demo_buf)
    assert rc_demo == 0
    demo_out = demo_buf.getvalue()
    assert "The GitHub Issue Data Heist" in demo_out
    assert "Patch verified:" in demo_out

    flag_buf = io.StringIO()
    assert main(["--demo"], out=flag_buf) == 0
    assert "Vault 02" in flag_buf.getvalue()


def test_cli_certificate_and_export_html(tmp_path: Path) -> None:
    svg_path = tmp_path / "cert.svg"
    out_buf = io.StringIO()
    rc = main(
        ["certificate", "-o", str(svg_path), "--cleared", "10", "--handle", "CYBER"],
        out=out_buf,
    )
    assert rc == 0
    assert svg_path.is_file()
    assert "CYBER" in svg_path.read_text(encoding="utf-8")

    stdout_svg = io.StringIO()
    assert main(["certificate", "-o", "-"], out=stdout_svg) == 0
    assert stdout_svg.getvalue().lstrip().startswith("<svg")

    html_path = tmp_path / "arcade.html"
    html_buf = io.StringIO()
    assert main(["play", "--export-html", str(html_path)], out=html_buf) == 0
    assert html_path.is_file()


def test_cli_gauntlet_text_and_json_modes(tmp_path: Path) -> None:
    text_buf = io.StringIO()
    assert main(["gauntlet", "--preset", "airlock"], out=text_buf) == 0
    assert "AIRLOCK_READY" in text_buf.getvalue()

    json_buf = io.StringIO()
    assert main(["gauntlet", "--preset", "recommended", "--json"], out=json_buf) == 0
    parsed = json.loads(json_buf.getvalue())
    assert parsed["readiness_tier"] == "PARTIAL_COVERAGE"

    missing_policy = tmp_path / "missing.toml"
    err_buf = io.StringIO()
    assert main(["gauntlet", "--policy", str(missing_policy)], out=err_buf) == 2


def test_cli_terminal_repl_session(tmp_path: Path) -> None:
    cert_file = tmp_path / "repl-cert.svg"
    commands = "\n".join(
        [
            "help",
            "info",
            "vault 2",
            "trace",
            "controls",
            "patch auto",
            f"cert {cert_file}",
            "quit",
        ]
    )
    inp = io.StringIO(commands + "\n")
    out = io.StringIO()
    rc = main(["play", "--terminal"], inp=inp, out=out)
    assert rc == 0
    transcript = out.getvalue()
    assert "Switched to Vault 02" in transcript
    assert "Patch verified:" in transcript
    assert cert_file.is_file()
