---
title: datagouv-mcp (France)
type: reference
created: 2026-04-16
---

# datagouv-mcp — France's Official Government MCP Server

The first official government MCP server, built by Etalab for data.gouv.fr.

## Key Facts

- **Repo:** github.com/datagouv/datagouv-mcp (older etalab-ia version archived Feb 2026)
- **Public instance:** `https://mcp.data.gouv.fr/mcp`
- **10 tools** across 3 categories: datasets (5), dataservices (3), metrics (1)
- **74,000+ datasets** — tax brackets, real estate, fiscal doctrine, etc.
- **No API key required.** MIT license.
- **Stack:** Python 3.13+, FastMCP, httpx, streamable HTTP transport

## Tools

| Tool | Purpose |
|------|---------|
| `search_datasets` | Keyword search with intelligent query preprocessing |
| `get_dataset_info` | Full metadata for a dataset |
| `list_dataset_resources` | List files in a dataset |
| `get_resource_info` | Details about a specific file |
| `query_resource_data` | Query tabular data with filtering/sorting |
| `search_dataservices` | Discover registered external APIs |
| `get_dataservice_info` | API metadata and documentation |
| `get_dataservice_openapi_spec` | Retrieve and summarize OpenAPI specs |
| `get_metrics` | Usage statistics (production only) |

## Architecture Pattern

- Modular: one `.py` file per tool in `tools/` directory
- Each tool has a `register_*_tool()` function
- Separate `helpers/` for API clients, config, logging
- Stateless HTTP mode (`stateless_http=True`)
- Matomo analytics middleware, Sentry error tracking

## Significance

A national government looked at the AI agent ecosystem and decided to build infrastructure for it. This defined what "government AI readiness" looks like and is the direct inspiration for dutch-gov-mcp.
