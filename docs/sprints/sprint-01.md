---
title: "Sprint 01: Project Scaffold + CKAN MVP"
tags: [sprint, ckan, scaffold, mvp]
created: 2026-04-16
updated: 2026-04-16
status: complete
milestone: CKAN MVP
version: 0.1.0
---

# Sprint 01: Project Scaffold + CKAN MVP

**Goal:** Stand up the project structure and implement a working MCP server that wraps data.overheid.nl's CKAN API with 7 tools. This is the minimum viable product — an agent can search, browse, and inspect Dutch government open datasets through natural conversation.

**Version:** 0.0.0 → 0.1.0 (first release)
**Duration:** ~2 working days
**Status:** Pending
**Depends on:** Nothing (greenfield)

---

## Context

France shipped the first official government MCP server (datagouv-mcp) — 10 tools wrapping data.gouv.fr's CKAN API. Nobody has built the Dutch equivalent. data.overheid.nl runs the same CKAN platform, exposes the same API shape, and requires no authentication. This sprint mirrors France's approach for the Dutch portal.

The CKAN Action API v3 is POST-based, returns JSON, and has well-documented endpoints. Base URL: `https://data.overheid.nl/data/api/3/action/`

Key endpoints we wrap:
- `package_search` — full-text search with facets
- `package_show` — dataset metadata by ID
- `resource_show` — individual resource/file details
- `organization_list` / `organization_show` — browse publishers
- `tag_list` — browse tags

---

## Non-goals (explicit)

- No CBS OData integration (Sprint 02)
- No PyPI publishing yet
- No Docker / containerization
- No analytics, Sentry, or observability middleware
- No dataservice/OpenAPI tools (may add later)
- No data download/preview — just metadata and discovery
- No authentication layer (all APIs are public)

---

## Versioning

This project uses [Semantic Versioning (SemVer)](https://semver.org/):
- **MAJOR** — breaking changes to tool interfaces
- **MINOR** — new tools, new data sources
- **PATCH** — bug fixes, response improvements

Version is tracked in TWO places (keep in sync):
1. `pyproject.toml` → `version = "X.Y.Z"`
2. `CHANGELOG.md` → new section header `## [X.Y.Z] - YYYY-MM-DD`

---

## Project structure (target end state)

```
dutch-gov-mcp/
├── pyproject.toml                    ← REWRITE (add deps, entry point, hatch config)
├── .python-version                   ← EXISTS (3.11)
├── README.md                         ← MINIMAL (install + run, expand in Sprint 02)
├── LICENSE                           ← NEW (MIT)
├── CHANGELOG.md                      ← NEW (track every version)
├── src/
│   └── dutch_gov_mcp/
│       ├── __init__.py               ← NEW
│       ├── server.py                 ← NEW (FastMCP app + tool registration + main())
│       ├── clients/
│       │   ├── __init__.py           ← NEW
│       │   └── ckan.py              ← NEW (httpx async client for data.overheid.nl)
│       └── tools/
│           ├── __init__.py           ← NEW
│           └── datasets.py           ← NEW (7 CKAN tools)
├── tests/
│   └── test_datasets.py              ← NEW (basic smoke tests)
└── docs/                             ← EXISTS (architect-maintained, do not modify)
```

---

## Phases

### Phase 1 — Project scaffold (~2 hours)

**pyproject.toml** — rewrite the uv-generated file:

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "dutch-gov-mcp"
version = "0.1.0"
description = "Unofficial MCP server for Dutch government open data (data.overheid.nl + CBS)"
readme = "README.md"
license = "MIT"
requires-python = ">=3.11"
keywords = ["mcp", "open-data", "netherlands", "government", "ckan", "cbs"]
dependencies = [
    "fastmcp>=2.0.0",
    "httpx>=0.27.0",
]

[project.scripts]
dutch-gov-mcp = "dutch_gov_mcp.server:main"

[tool.hatch.build.targets.wheel]
packages = ["src/dutch_gov_mcp"]
```

**CHANGELOG.md** — create with initial entry:

```markdown
# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-04-16

### Added
- Initial project scaffold
- CKAN API client for data.overheid.nl
- 7 tools for dataset search and discovery:
  - `search_datasets` — search by keyword with filters
  - `get_dataset` — get full dataset metadata
  - `list_resources` — list files in a dataset
  - `get_resource` — get resource details
  - `list_organizations` — browse publishing organizations
  - `get_organization` — get organization details
  - `list_tags` — browse available tags
- FastMCP server with stdio transport
- MIT license
```

Create the directory structure, `__init__.py` files, LICENSE (MIT, copyright 2026), and a minimal README with just the project name and one-line description.

Run `uv sync` to install dependencies and verify the environment works.

**Delete** the uv-generated `main.py` in the project root — we use `src/` layout.

---

### Phase 2 — CKAN API client (~3 hours)

**File:** `src/dutch_gov_mcp/clients/ckan.py`

Build an async HTTP client wrapping data.overheid.nl's CKAN Action API v3.

**Base URL:** `https://data.overheid.nl/data/api/3/action/`

**Class:** `CKANClient`
- Constructor takes optional `base_url` (default to data.overheid.nl)
- Uses `httpx.AsyncClient` with reasonable timeout (30s)
- All methods return the `result` field from CKAN's `{"success": true, "result": {...}}` envelope — strip the wrapper
- Raise on `success: false` responses

**Methods:**

1. `search_packages(query: str, rows: int = 10, start: int = 0, filter_query: str | None = None) -> dict`
   - POST to `package_search`
   - Params: `q`, `rows`, `start`, `fq` (if filter_query provided)
   - Returns: `{"count": N, "results": [...]}`

2. `show_package(package_id: str) -> dict`
   - POST to `package_show` with `id=package_id`
   - Returns: full dataset metadata dict

3. `show_resource(resource_id: str) -> dict`
   - POST to `resource_show` with `id=resource_id`
   - Returns: resource metadata dict

4. `list_organizations(all_fields: bool = False) -> list`
   - POST to `organization_list` with `all_fields=all_fields`
   - Returns: list of org names (or dicts if all_fields)

5. `show_organization(org_id: str, include_datasets: bool = False) -> dict`
   - POST to `organization_show` with `id=org_id`, `include_datasets=include_datasets`
   - Returns: organization metadata dict

6. `list_tags(query: str | None = None) -> list`
   - POST to `tag_list` with optional `query` param
   - Returns: list of tag names

**Important CKAN API notes:**
- CKAN v3 Action API uses POST with form-encoded or JSON body
- The `fq` (filter query) param uses Solr query syntax: e.g. `tags:economie` or `organization:cbs`
- Response always wrapped in `{"help": "...", "success": true/false, "result": ...}`
- Set User-Agent header: `dutch-gov-mcp/0.1.0`

**Test manually** after implementation:
```python
client = CKANClient()
result = await client.search_packages("woningen")
print(result["count"])  # should return > 0
```

---

### Phase 3 — CKAN tools (7 tools) (~3 hours)

**File:** `src/dutch_gov_mcp/tools/datasets.py`

Each tool is a function decorated with `@mcp.tool()`. The tool functions should:
- Accept clean, typed parameters
- Call the CKAN client
- Shape the response — strip fields that are useless to an LLM (internal IDs, revision timestamps, CKAN-specific metadata)
- Return a dict or list that reads naturally in conversation

**Tool definitions:**

#### 1. `search_datasets`
```
Search for Dutch government datasets on data.overheid.nl.

Parameters:
  query: str — Search keywords (Dutch or English)
  max_results: int = 10 — Number of results (1-100)
  offset: int = 0 — Pagination offset
  filter: str | None = None — Solr filter query (e.g. "tags:economie", "organization:cbs")

Returns: dict with count + list of datasets (title, name/slug, description, organization, tags, num_resources, last_modified)
```

#### 2. `get_dataset`
```
Get detailed metadata for a specific dataset.

Parameters:
  dataset_id: str — Dataset ID or slug/name

Returns: dict with title, description, organization, tags, license, resources list (name, format, url, size), metadata_created, metadata_modified, notes
```

#### 3. `list_resources`
```
List all files and resources in a dataset.

Parameters:
  dataset_id: str — Dataset ID or slug/name

Returns: list of resources (id, name, description, format, url, size, last_modified)
```
Implementation: calls `show_package()` and extracts the `resources` array.

#### 4. `get_resource`
```
Get details about a specific file/resource.

Parameters:
  resource_id: str — Resource ID

Returns: dict with name, description, format, url, size, last_modified, mimetype
```

#### 5. `list_organizations`
```
List organizations that publish data on data.overheid.nl.

Parameters:
  include_details: bool = False — Include full org details (description, image, package count)

Returns: list of organizations
```

#### 6. `get_organization`
```
Get details about a specific publishing organization.

Parameters:
  organization_id: str — Organization ID or slug
  include_datasets: bool = False — Include list of organization's datasets

Returns: dict with name, title, description, image_url, package_count, and optionally datasets
```

#### 7. `list_tags`
```
List available tags for filtering datasets, optionally filtered by a search term.

Parameters:
  query: str | None = None — Filter tags by prefix/substring

Returns: list of tag names
```

**Response shaping rules:**
- Always include `title` and `name` (slug) for datasets — the slug is what users pass to `get_dataset`
- Truncate long `description`/`notes` fields to ~500 chars
- Strip internal CKAN fields: `creator_user_id`, `revision_id`, `state`, `type` (always "dataset"), `relationships_as_*`
- Convert `metadata_created`/`metadata_modified` to readable dates
- For resources, always include `format`, `url`, `name`

---

### Phase 4 — Server entry point (~1 hour)

**File:** `src/dutch_gov_mcp/server.py`

```python
from fastmcp import FastMCP

mcp = FastMCP("dutch-gov-mcp")

# Register all tools from tools modules
from dutch_gov_mcp.tools.datasets import register_tools

register_tools(mcp)

def main():
    mcp.run(transport="stdio")

if __name__ == "__main__":
    main()
```

The `register_tools(mcp)` pattern: each tools module exports a function that takes the `mcp` instance and registers tools on it via decorators or `mcp.tool()`. This keeps `server.py` clean and makes it easy to add CBS tools in Sprint 02.

**Alternative approach:** if FastMCP supports defining tools as standalone decorated functions and importing them, that's also fine. Match whatever the current FastMCP docs recommend. The key requirement is that adding CBS tools in Sprint 02 should be a 2-line change in `server.py`.

---

### Phase 5 — Smoke test + verify (~1 hour)

**Verify the server starts:**
```bash
uv run dutch-gov-mcp
```
Should start and listen on stdio without errors.

**Test with MCP Inspector (if available):**
```bash
npx @modelcontextprotocol/inspector uv run dutch-gov-mcp
```

**Manual verification — run each tool and confirm it returns sensible data:**

1. `search_datasets(query="woningen")` — should return housing-related datasets
2. `search_datasets(query="belasting")` — should return tax-related datasets
3. `get_dataset(dataset_id=<pick one from search results>)` — should return full metadata
4. `list_resources(dataset_id=<same>)` — should return resource list
5. `list_organizations()` — should return list of Dutch government organizations
6. `list_tags(query="energie")` — should return energy-related tags

**Write basic tests** in `tests/test_datasets.py`:
- Test that the client can be instantiated
- Test response shaping functions (if any) with mock data
- Optionally: integration test against live API (mark with `@pytest.mark.integration`)

---

## Acceptance criteria

- [ ] `uv run dutch-gov-mcp` starts without errors
- [ ] All 7 CKAN tools are registered and callable
- [ ] `search_datasets("woningen")` returns results with count > 0
- [ ] `get_dataset` returns clean metadata (no CKAN internal fields)
- [ ] `list_organizations` returns a non-empty list
- [ ] `list_tags` returns a non-empty list
- [ ] Response shaping strips boilerplate, returns readable data
- [ ] `CHANGELOG.md` has `[0.1.0]` entry with all tools listed
- [ ] Version in `pyproject.toml` matches `CHANGELOG.md`
- [ ] Tests pass: `uv run pytest`

---

## What NOT to do

- **Don't add CBS tools yet.** That's Sprint 02. Keep the server CKAN-only for now.
- **Don't over-engineer the client.** No retry logic, no caching, no connection pooling config. httpx defaults are fine.
- **Don't write a detailed README yet.** Sprint 02 handles that. Just project name + one-liner + how to run.
- **Don't add type stubs or mypy config.** Keep it simple.
- **Don't create a Docker setup.** Not needed for MVP.
- **Don't modify anything in `docs/`.** That's architect-maintained.

---

## Done checklist

- [ ] Directory structure matches spec above
- [ ] `pyproject.toml` has correct deps, entry point, and version `0.1.0`
- [ ] `CHANGELOG.md` created with `[0.1.0]` entry
- [ ] `uv sync` installs without errors
- [ ] CKAN client works against live data.overheid.nl
- [ ] 7 tools registered, all return clean data
- [ ] Tests pass
- [ ] MIT LICENSE file present
- [ ] Git commit with working MVP tagged `v0.1.0`
