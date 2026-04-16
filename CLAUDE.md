# dutch-gov-mcp

Unofficial MCP server for Dutch government open data (data.overheid.nl + CBS).

## Roles

- **You (VS Code Claude) are the coder.** Read sprint specs in `docs/sprints/` and implement them.
- The architect maintains `docs/` — do not modify files in `docs/`.

## Current sprint

No active sprint. v0.3.0 is the current release (14 tools: 7 CKAN + 5 CBS + 2 KVK).

Deferred: direct resource data query — see `docs/decisions/001-deferred-resource-query.md`.

Completed:
- Sprint 01 (CKAN MVP) — v0.1.0
- Sprint 02 (CBS OData + README) — v0.2.0
- Sprint 03 (KVK + PyPI) — v0.3.0

## Versioning

SemVer. Version tracked in `pyproject.toml` and `CHANGELOG.md`. Tag releases as `v0.1.0`, etc.

## Stack

- Python 3.11+ / FastMCP / httpx
- Package manager: uv
- `src/` layout with `dutch_gov_mcp` package
