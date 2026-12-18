# Security Policy

## Supported Versions

| Version | Supported |
| :--- | :--- |
| `0.1.x` | Yes |

## Defensive Scope

`mcp-heist` is an educational, 100% in-memory MCP architecture simulator. It never executes shell commands, performs external network requests, or stores concrete exploit payloads. The local browser arcade binds exclusively to `127.0.0.1` by default, and dynamic SVG certificate fields are strictly XML-escaped.

## Reporting a Vulnerability

Please report security issues privately via [GitHub Security Advisories](https://github.com/chuanfeng-he/mcp-heist/security/advisories/new) rather than opening a public issue. Include reproduction steps and affected versions.
