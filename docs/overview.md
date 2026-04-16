---
title: dutch-gov-mcp
status: v0.3.0 — CKAN + CBS + KVK, PyPI ready
version: 0.3.0
created: 2026-04-16
updated: 2026-04-16
---

# dutch-gov-mcp

Unofficial MCP server for Dutch government open data, inspired by [France's official datagouv-mcp](https://github.com/datagouv/datagouv-mcp) — the first government MCP server.

## What It Is

A Python MCP server that wraps Dutch public data APIs and makes them queryable by AI agents (Claude, ChatGPT, etc.) with zero onboarding. No API key needed.

## Data Sources (v1)

### data.overheid.nl — National Open Data Portal
- CKAN API v3 at `https://data.overheid.nl/data/api/3/action/`
- Thousands of public datasets: tax, real estate, environment, transport, health
- 7 tools: search datasets, get metadata, list resources, browse organizations/tags
- CC-0 licensed metadata

### CBS (Centraal Bureau voor de Statistiek) — Statistical Data
- OData v4 at `https://datasets.cbs.nl/odata/v1/CBS/`
- Population, economy, trade, housing, labor — all official Dutch statistics
- 5 tools: search datasets, get dimensions, query observations with filtering/pagination
- 100k cell limit per request, automatic pagination

## Architecture

- **Stack:** Python 3.11+ / FastMCP / httpx
- **Transport:** stdio (Claude Desktop) + streamable-http (remote)
- **Pattern:** Mirrors France's datagouv-mcp — one tool per API action, clean response shaping, modular client/tool separation
- **Install:** `uvx dutch-gov-mcp` or local `uv run`

## Versioning

This project follows [Semantic Versioning (SemVer)](https://semver.org/):

- **MAJOR** (X.0.0) — breaking changes to tool interfaces or removal of tools
- **MINOR** (0.X.0) — new tools, new data sources, backwards-compatible feature additions
- **PATCH** (0.0.X) — bug fixes, response shaping improvements, dependency updates

Version is tracked in `pyproject.toml` and `CHANGELOG.md`.

## Future Data Sources (v2+)

| API | What | Status |
|-----|------|--------|
| KVK | Business registry (Chamber of Commerce) | Planned |
| RDW | Vehicle registration data | Planned |
| Kadaster BAG | Addresses and buildings | Planned |
| PDOK | Geospatial / GIS data | Planned |

## Why This Exists

France defined what "government AI readiness" looks like. Every government sits on massive public data behind unusable APIs. MCP makes that data accessible to agents. This project brings that playbook to the Netherlands — unofficial, open-source, MIT-licensed.

## Sprints

- [Sprint 01: Project Scaffold + CKAN MVP](sprints/sprint-01.md) — **complete** (v0.1.0)
- [Sprint 02: CBS OData + README + Polish](sprints/sprint-02.md) — **complete** (v0.2.0)
- [Sprint 03: KVK Business Registry + PyPI](sprints/sprint-03.md) — **complete** (v0.3.0)

## References

- [France's datagouv-mcp](references/datagouv-mcp.md) — the direct inspiration
