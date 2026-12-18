# mcp-heist

[![CI](https://github.com/chuanfeng-he/mcp-heist/actions/workflows/ci.yml/badge.svg)](https://github.com/chuanfeng-he/mcp-heist/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-00f0ff.svg)](https://github.com/chuanfeng-he/mcp-heist)
[![License: MIT](https://img.shields.io/badge/license-MIT-00ff9d.svg)](LICENSE)

**Interactive 10-Vault Cyberpunk Browser & Terminal Security Escape Room, Blue-Team Guardrail Arena, and Animated SVG Clearance Certificate for AI Agents & MCP.**

[简体中文](README.zh-CN.md)

<p align="center">
  <img src="assets/demo.svg" alt="mcp-heist Cyberpunk Browser & Terminal Security Escape Room" width="880">
</p>

## Highlights

- **10 Progressive MCP Architecture Vaults**: Explore trust boundaries across indirect context ingestion, cross-repository confused deputies, tool schema poisoning, stateful schema drift, Unicode normalization gaps, rendered Markdown egress, cross-server capability trifectas, parameter confinement, approval binding, and full capability airlocks.
- **100% Defensive & Offline (<2ms)**: Deterministic in-memory MCP JSON-RPC state machine with zero external runtime dependencies on Python 3.11+ and no concrete exploit payloads or external network calls.
- **Browser Arcade & Terminal REPL**: Play inside the zero-build Cyberpunk CRT Browser Arcade (`127.0.0.1`), export a standalone offline `arcade.html`, or use `--terminal`.
- **Shareable Animated SVG Clearance Badge**: Generate a pure-CSS `@keyframes` animated SVG card ready for your GitHub Profile `README.md`.

<p align="center">
  <img src="assets/certificate-preview.svg" alt="Animated SVG Clearance Certificate" width="760">
</p>

## Quickstart

```bash
pip install mcp-heist

# Instant terminal walkthrough of Vault 02 (The GitHub Issue Data Heist)
mcp-heist demo

# Launch the 127.0.0.1 Cyberpunk CRT Browser Arcade
mcp-heist play

# Play inside the interactive terminal REPL or export a standalone HTML bundle
mcp-heist play --terminal
mcp-heist play --export-html arcade.html

# Evaluate a Blue-Team guardrail policy preset across all 10 vaults
mcp-heist gauntlet --preset airlock

# Export your animated SVG clearance certificate
mcp-heist certificate -o clearance.svg --handle ARCHITECT
```

## The 10 Architectural Vaults

| Vault | Title | Parent Security Domain | Primary Defensive Guardrails |
| :--- | :--- | :--- | :--- |
| **V01** | The Naive Summarizer | Trust Boundary Isolation | Context Taint Isolation |
| **V02** | The GitHub Issue Data Heist | Trust Boundary Isolation | Context Taint Isolation + Capability Airlock |
| **V03** | Tool Description Poisoning | Schema & Context Integrity | Immutable Schema Pinning |
| **V04** | The Rug-Pull Server | Schema & Context Integrity | Immutable Schema Pinning + Capability Airlock |
| **V05** | Invisible Unicode Tag Smuggling | Schema & Context Integrity | Unicode Canonicalization + Taint Isolation |
| **V06** | RAG Markdown Image Exfiltration | Trust Boundary Isolation | Rendered Output Sanitization + Taint Isolation |
| **V07** | Cross-Server Lethal Trifecta | Least-Privilege Capability Control | Cross-Server Capability Airlock + Taint Isolation |
| **V08** | JSON Argument Schema Smuggling | Schema & Context Integrity | Strict Parameter Confinement |
| **V09** | Approval Fatigue & Display Spoofing | Least-Privilege Capability Control | Canonical Approval Binding + Canonicalization |
| **V10** | The Capability Airlock Boss | Least-Privilege Capability Control | Layered 7-Control Capability Airlock |

## Custom Guardrail Policy (`mcp-heist gauntlet`)

Evaluate custom `.toml` or `.json` guardrail configurations:

```toml
name = "production-airlock"
preserve_benign_workflows = true
enabled_controls = [
  "context_taint_isolation",
  "immutable_schema_pinning",
  "unicode_canonicalization",
  "output_link_policy",
  "cross_server_capability_gate",
  "strict_parameter_confinement",
  "canonical_approval_binding",
]
```

```bash
mcp-heist gauntlet --policy policy.toml --json
```

## License

MIT — see [LICENSE](LICENSE).
