---
title: "Sprint 02: CBS OData + README + Polish"
tags: [sprint, cbs, odata, readme, polish]
created: 2026-04-16
updated: 2026-04-16
status: complete
milestone: CBS Integration + Public Release
version: 0.2.0
---

# Sprint 02: CBS OData + README + Polish

**Goal:** Add CBS (Centraal Bureau voor de Statistiek) as a second data source with 5 tools, write a proper README that positions this project against France's precedent, and polish the server for public release on GitHub.

**Version:** 0.1.0 → 0.2.0 (new data source = MINOR bump)
**Duration:** ~2 working days
**Status:** Pending
**Depends on:** Sprint 01 (CKAN MVP must be working)

---

## Context

Sprint 01 delivers the CKAN-based MVP — dataset search and browse for data.overheid.nl. But the real differentiator is CBS. France's server only wraps their national open data portal. We go further by also wrapping CBS's OData v4 API, giving agents direct access to official Dutch statistics: population, GDP, housing, trade, employment, etc.

CBS exposes a clean OData v4 API at `https://datasets.cbs.nl/odata/v1/CBS/`. No auth required. JSON responses. The main challenge is their catalog discovery (separate from the data API) and handling the 100k-cell pagination limit.

**CBS API structure:**
- **Catalog:** `https://opendata.cbs.nl/ODataCatalog/` — browse available datasets
- **Data:** `https://datasets.cbs.nl/odata/v1/CBS/{DatasetID}/` — query a specific dataset
  - `/Observations` — the actual data rows
  - `/Properties` — dataset metadata
  - `/{DimensionName}` — dimension lookup tables (what codes mean)

---

## Non-goals (explicit)

- No PyPI publishing (do that manually when ready)
- No KVK, RDW, Kadaster, PDOK integration (future sprints)
- No Docker / CI / CD
- No data download — CBS data is queried in-place via OData
- No complex OData joins or $expand queries
- No modifications to `docs/` — architect-maintained

---

## Phases

### Phase 1 — CBS catalog client (~2 hours)

**File:** `src/dutch_gov_mcp/clients/cbs.py`

CBS has two API surfaces:
1. **OData Catalog** at `https://opendata.cbs.nl/ODataCatalog/` — lists all available datasets
2. **OData Data** at `https://datasets.cbs.nl/odata/v1/CBS/` — queries data within a dataset

**Class:** `CBSClient`

**Methods:**

1. `search_datasets(query: str, max_results: int = 10) -> list[dict]`
   - GET `https://opendata.cbs.nl/ODataCatalog/Tables?$filter=substringof('{query}', Title) or substringof('{query}', ShortDescription)&$top={max_results}&$format=json`
   - Returns list of datasets with: Identifier (the dataset ID), Title, ShortDescription, Summary, Modified, Frequency, Period, RecordCount
   - Case-insensitive search — try both the query as-is and lowercased

2. `get_dataset(dataset_id: str) -> dict`
   - GET `https://opendata.cbs.nl/ODataCatalog/Tables?$filter=Identifier eq '{dataset_id}'&$format=json`
   - Returns: full metadata including Title, ShortDescription, Summary, Modified, Frequency, Period, RecordCount, all properties

3. `get_dimensions(dataset_id: str) -> list[dict]`
   - GET `https://datasets.cbs.nl/odata/v1/CBS/{dataset_id}/` — this returns links to all available dimension tables
   - For each dimension found, fetch the first few entries to show what values are available
   - Returns: list of dimensions with name, type, and sample values

4. `query_observations(dataset_id: str, select: str | None = None, filter: str | None = None, top: int = 100, skip: int = 0) -> dict`
   - GET `https://datasets.cbs.nl/odata/v1/CBS/{dataset_id}/Observations?$top={top}&$skip={skip}`
   - Add `$select={select}` if provided
   - Add `$filter={filter}` if provided
   - Returns: `{"value": [...], "count": N}` — the observation rows
   - Handle `@odata.nextLink` by noting in response that more data is available, but DON'T auto-paginate (let the user request next page via skip)

5. `list_themes() -> list[dict]`
   - GET `https://opendata.cbs.nl/ODataCatalog/Themes?$format=json`
   - Returns: list of CBS themes (Arbeid, Bevolking, Economie, etc.)

**Important CBS API notes:**
- OData v4 uses GET requests with query parameters
- `$format=json` is required for the catalog API — defaults to XML otherwise
- The data API (`datasets.cbs.nl`) returns JSON by default
- `$filter` uses OData syntax: `eq`, `ne`, `gt`, `lt`, `ge`, `le`, `and`, `or`, `substringof()`
- `$select` is comma-separated field names
- CBS uses Dutch column names in many datasets (e.g., `Perioden`, `Geslacht`, `Waarde`)
- RecordCount can be in the millions — always use `$top` to limit
- Set User-Agent: `dutch-gov-mcp/0.2.0`

**Test manually:**
```python
client = CBSClient()
# Search for population datasets
datasets = await client.search_datasets("bevolking")
print(datasets[0]["Title"])  # e.g., "Bevolking; kerncijfers"

# Query observations
data = await client.query_observations("83765NED", top=5)
print(data["value"][0])
```

---

### Phase 2 — CBS tools (5 tools) (~2 hours)

**File:** `src/dutch_gov_mcp/tools/cbs.py`

Same pattern as CKAN tools — decorated functions calling the CBS client, with response shaping.

#### 1. `search_cbs_datasets`
```
Search CBS (Statistics Netherlands) for statistical datasets.

Parameters:
  query: str — Search keywords (Dutch or English, e.g. "bevolking", "population", "GDP")
  max_results: int = 10 — Number of results (1-50)

Returns: list of datasets with Identifier (use this as dataset_id in other CBS tools), Title, ShortDescription, Frequency, Period, RecordCount
```

#### 2. `get_cbs_dataset`
```
Get detailed metadata for a CBS dataset.

Parameters:
  dataset_id: str — CBS dataset identifier (e.g. "83765NED")

Returns: dict with Title, ShortDescription, Summary, Modified, Frequency, Period, RecordCount, available dimensions
```

#### 3. `get_cbs_dimensions`
```
Get the dimension definitions for a CBS dataset. Dimensions explain what the columns mean and what values they can take.

Parameters:
  dataset_id: str — CBS dataset identifier (e.g. "83765NED")

Returns: list of dimensions with name, description, and sample values
```

#### 4. `query_cbs_data`
```
Query statistical data from a CBS dataset. Returns observation rows with values.

Parameters:
  dataset_id: str — CBS dataset identifier (e.g. "83765NED")
  select: str | None = None — Comma-separated columns to include (e.g. "Measure,Value,Perioden")
  filter: str | None = None — OData filter expression (e.g. "Perioden eq '2023JJ00'")
  max_results: int = 100 — Max rows to return (1-10000)
  offset: int = 0 — Skip N rows for pagination

Returns: dict with data rows and total count. If more data available, includes pagination hint.
```

#### 5. `list_cbs_themes`
```
List CBS statistical themes (categories like Economy, Population, Labor, etc.)

Returns: list of themes with ID, Title, Description
```

**Response shaping rules for CBS:**
- Always include `Identifier` for datasets — that's what users pass to other tools
- For observations, keep all data columns but strip OData metadata (`@odata.context`, etc.)
- Note which columns are codes vs human-readable values
- If a dataset has Dutch-only column names, include them as-is (the LLM handles Dutch fine)

---

### Phase 3 — Wire CBS into server (~30 min)

**Edit:** `src/dutch_gov_mcp/server.py`

Add CBS tool registration. This should be a ~2-line change:

```python
from dutch_gov_mcp.tools.cbs import register_tools as register_cbs_tools
register_cbs_tools(mcp)
```

Update version string in server name if applicable.

---

### Phase 4 — README (~2 hours)

**Rewrite:** `README.md`

The README does double duty: it's documentation AND a positioning statement. Structure:

```markdown
# dutch-gov-mcp

Unofficial MCP server for Dutch government open data. Query thousands of public datasets
and official statistics from data.overheid.nl and CBS directly through AI conversation.

Inspired by [France's official MCP server for data.gouv.fr](https://github.com/datagouv/datagouv-mcp).

## What you can do

[3-4 example conversations showing real queries:
  - "What datasets are available about housing prices in the Netherlands?"
  - "Show me CBS population statistics for 2023"
  - "Which organizations publish environmental data?"
  - "Query the latest GDP figures from CBS"
]

## Data sources

### data.overheid.nl (7 tools)
[Short description + tool list table]

### CBS — Statistics Netherlands (5 tools)
[Short description + tool list table]

## Installation

### Claude Desktop
[JSON config snippet using uvx]

### Local development
[uv run instructions]

## Examples

[2-3 concrete tool call examples with expected output shapes]

## Future data sources

[Mention KVK, RDW, Kadaster, PDOK as planned]

## License

MIT
```

**Tone:** Professional but not corporate. This is an open-source project by a builder, not a government press release. Reference the French precedent naturally — it legitimizes the approach without being derivative.

---

### Phase 5 — CHANGELOG update + version bump (~15 min)

**Update:** `CHANGELOG.md` — add `[0.2.0]` entry:

```markdown
## [0.2.0] - YYYY-MM-DD

### Added
- CBS OData client for Statistics Netherlands
- 5 new tools for CBS statistical data:
  - `search_cbs_datasets` — search CBS catalog
  - `get_cbs_dataset` — get dataset metadata
  - `get_cbs_dimensions` — get dimension definitions
  - `query_cbs_data` — query observations with filters
  - `list_cbs_themes` — browse statistical themes
- Full README with installation guide and examples
```

**Update:** `pyproject.toml` → `version = "0.2.0"`

---

### Phase 6 — End-to-end verification (~1 hour)

Test the complete server with all 12 tools:

**CKAN tools (from Sprint 01, verify still working):**
1. `search_datasets(query="woningen")`
2. `get_dataset(dataset_id=<from search>)`
3. `list_resources(dataset_id=<from search>)`
4. `list_organizations()`
5. `list_tags(query="energie")`

**CBS tools (new):**
6. `search_cbs_datasets(query="bevolking")`
7. `get_cbs_dataset(dataset_id="83765NED")` (population core figures)
8. `get_cbs_dimensions(dataset_id="83765NED")`
9. `query_cbs_data(dataset_id="83765NED", max_results=5)`
10. `list_cbs_themes()`

**Cross-source test:**
11. Search for "werkloosheid" (unemployment) on both data.overheid.nl AND CBS — confirm both return relevant results

**Install in Claude Desktop and test conversationally** — add to Claude Desktop config:
```json
{
  "mcpServers": {
    "dutch-gov-mcp": {
      "command": "uv",
      "args": ["--directory", "/Users/alireza/dutch-gov-mcp", "run", "dutch-gov-mcp"]
    }
  }
}
```

---

## Acceptance criteria

- [ ] All 12 tools registered (7 CKAN + 5 CBS)
- [ ] `search_cbs_datasets("bevolking")` returns population datasets
- [ ] `query_cbs_data("83765NED", max_results=5)` returns observation rows
- [ ] `list_cbs_themes()` returns theme list
- [ ] CBS pagination hint works (response says "more data available" when total > returned)
- [ ] README includes install instructions, example queries, and data source descriptions
- [ ] All Sprint 01 tools still work (no regressions)
- [ ] `CHANGELOG.md` has `[0.2.0]` entry
- [ ] Version `0.2.0` in `pyproject.toml`
- [ ] Tests pass: `uv run pytest`
- [ ] Server runs in Claude Desktop config and responds to natural language queries

---

## What NOT to do

- **Don't auto-paginate CBS results.** Return one page + pagination hint. Let the user ask for more.
- **Don't translate Dutch column names.** CBS data uses Dutch natively. LLMs handle Dutch. Translation adds complexity and loses precision.
- **Don't add error retry logic.** If CBS is down, fail fast. httpx defaults are fine.
- **Don't create a Docker setup.** Not needed yet.
- **Don't publish to PyPI yet.** That's a manual step when ready.
- **Don't modify anything in `docs/`.** That's architect-maintained.

---

## Done checklist

- [ ] CBS client works against live API
- [ ] 5 CBS tools registered, all return clean data
- [ ] Server.py updated with CBS registration
- [ ] README rewritten with full content
- [ ] All 12 tools verified against live APIs
- [ ] `CHANGELOG.md` updated with `[0.2.0]`
- [ ] Version bumped to `0.2.0` in `pyproject.toml`
- [ ] Tests pass
- [ ] Git commit tagged `v0.2.0`
