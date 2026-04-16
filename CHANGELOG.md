# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [0.3.0] - 2026-04-16

### Added
- KVK (Chamber of Commerce) client for Dutch business registry
- 2 new tools for company lookup:
  - `lookup_company` — basic company info by KVK number
  - `lookup_company_finances` — financial statement metadata by KVK number
- PyPI package metadata (authors, classifiers, project URLs)
- Package builds with `uv build --no-sources`

### Changed
- Total tools: 14 (7 CKAN + 5 CBS + 2 KVK)

## [0.2.0] - 2026-04-16

### Added
- CBS OData client for Statistics Netherlands
- 5 new tools for CBS statistical data:
  - `search_cbs_datasets` — search CBS catalog
  - `get_cbs_dataset` — get dataset metadata
  - `get_cbs_dimensions` — get dimension definitions with sample values
  - `query_cbs_data` — query observations with filter, select, pagination
  - `list_cbs_themes` — browse statistical themes
- Full README with installation guide, example queries, and data source descriptions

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
