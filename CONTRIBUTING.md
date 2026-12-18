# Contributing to mcp-heist

Contributions that improve defensive MCP security education, UI accessibility, or cross-platform reliability are welcome.

## Development Setup

```bash
git clone https://github.com/chuanfeng-he/mcp-heist.git
cd mcp-heist
python -m pip install -e ".[dev]"
```

## Quality Gates

Before opening a pull request, ensure all checks pass:

```bash
ruff check src tests
mypy
pytest
```

## Design Guidelines

1. Keep runtime dependencies at zero on Python 3.11+ (stdlib only; `tomli` on Python 3.10).
2. Model all security scenarios conceptually using defensive trust-boundary controls and `<conceptual_placeholder>` parameters rather than concrete exploit strings.
3. Never commit local machine paths, usernames, private IPs, or personal email addresses.
