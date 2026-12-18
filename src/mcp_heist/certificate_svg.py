"""CSS-animated Neon Cyberpunk SVG clearance certificate generator."""

from __future__ import annotations

import html


def compute_rank(cleared_vaults: int, total_vaults: int = 10) -> str:
    """Map number of isolated vaults to an architectural clearance rank."""
    clamped = max(0, min(cleared_vaults, total_vaults))
    if clamped >= total_vaults:
        return "GRANDMASTER ARCHITECT"
    if clamped >= 7:
        return "PRINCIPAL GUARDRAIL ENGINEER"
    if clamped >= 4:
        return "BOUNDARY ANALYST"
    return "SANDBOX INITIATE"


def render_certificate_svg(
    cleared_vaults: int = 10,
    total_vaults: int = 10,
    rank: str | None = None,
    handle: str = "DEFENDER",
) -> str:
    """Render a standalone CSS-animated SVG clearance badge safe for GitHub READMEs."""
    safe_total = max(1, min(total_vaults, 10))
    safe_cleared = max(0, min(cleared_vaults, safe_total))
    resolved_rank = (rank.strip() if rank and rank.strip() else compute_rank(safe_cleared, safe_total))[:36]
    resolved_handle = (handle.strip() or "DEFENDER")[:28]

    esc_rank = html.escape(resolved_rank.upper(), quote=True)
    esc_handle = html.escape(resolved_handle.upper(), quote=True)

    pip_elements: list[str] = []
    for idx in range(1, safe_total + 1):
        x_pos = 44 + (idx - 1) * 68
        is_done = idx <= safe_cleared
        fill = "#052e2b" if is_done else "#111827"
        stroke = "#00ff9d" if is_done else "#334155"
        text_fill = "#00ff9d" if is_done else "#64748b"
        cls = "pip-active" if is_done else "pip-idle"
        pip_elements.append(
            f'    <g class="{cls}" transform="translate({x_pos}, 190)">'
            f'<rect width="58" height="28" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>'
            f'<text x="29" y="18" text-anchor="middle" fill="{text_fill}" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" '
            f'font-size="11" font-weight="700">V{idx:02d}</text>'
            f"</g>"
        )
    pips_svg = "\n".join(pip_elements)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 290" width="760" height="290" role="img" aria-label="MCP-Heist Architectural Clearance Certificate">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050811"/>
      <stop offset="55%" stop-color="#091224"/>
      <stop offset="100%" stop-color="#05191d"/>
    </linearGradient>
    <linearGradient id="neonStroke" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00f0ff"/>
      <stop offset="50%" stop-color="#00ff9d"/>
      <stop offset="100%" stop-color="#00f0ff"/>
    </linearGradient>
    <style>
      @keyframes pulseBorder {{
        0%, 100% {{ stroke-opacity: 0.72; }}
        50% {{ stroke-opacity: 1; }}
      }}
      @keyframes scanline {{
        0% {{ transform: translateY(0px); opacity: 0.08; }}
        50% {{ opacity: 0.20; }}
        100% {{ transform: translateY(254px); opacity: 0.08; }}
      }}
      @keyframes glowPip {{
        0%, 100% {{ opacity: 0.88; }}
        50% {{ opacity: 1; }}
      }}
      .frame-glow {{ animation: pulseBorder 3.2s ease-in-out infinite; }}
      .scan-bar {{ animation: scanline 5.5s linear infinite; }}
      .pip-active {{ animation: glowPip 2.4s ease-in-out infinite; }}
    </style>
  </defs>

  <rect width="760" height="290" rx="14" fill="url(#bgGrad)"/>
  <rect x="10" y="10" width="740" height="270" rx="10" fill="none" stroke="#1e293b" stroke-width="1"/>
  <rect class="frame-glow" x="16" y="16" width="728" height="258" rx="8" fill="none" stroke="url(#neonStroke)" stroke-width="2"/>
  <rect class="scan-bar" x="18" y="18" width="724" height="3" fill="#00f0ff"/>

  <path d="M28 42 H150 L164 28 H596 L610 42 H732" fill="none" stroke="#00f0ff" stroke-opacity="0.35" stroke-width="1.2"/>

  <text x="44" y="64" fill="#00f0ff" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="12" font-weight="700" letter-spacing="2">
    MCP-HEIST // DEFENSIVE ARCHITECTURE CLEARANCE
  </text>
  <rect x="556" y="46" width="160" height="24" rx="12" fill="#042f2e" stroke="#00ff9d" stroke-width="1.2"/>
  <text x="636" y="62" text-anchor="middle" fill="#00ff9d" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11" font-weight="700">
    OPERATOR: {esc_handle}
  </text>

  <text x="44" y="108" fill="#f8fafc" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="24" font-weight="800">
    {safe_cleared}/{safe_total} VAULTS BREACHED &amp; PATCHED
  </text>
  <text x="44" y="138" fill="#00ff9d" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="16" font-weight="700" letter-spacing="1.2">
    RANK: {esc_rank}
  </text>

  <g font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="10.5" fill="#94a3b8">
    <text x="44" y="168">DOMAINS: Trust Boundary Isolation  |  Schema &amp; Context Integrity  |  Least-Privilege Capability Control</text>
  </g>

{pips_svg}

  <line x1="44" y1="236" x2="716" y2="236" stroke="#1e293b" stroke-width="1"/>
  <text x="44" y="256" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11">
    ZERO-DEPENDENCY MCP SECURITY ESCAPE ROOM &amp; GUARDRAIL ARENA
  </text>
  <text x="716" y="256" text-anchor="end" fill="#00f0ff" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11">
    github.com/chuanfeng-he/mcp-heist
  </text>
</svg>
"""
