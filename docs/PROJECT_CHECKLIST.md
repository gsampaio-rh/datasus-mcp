# Project Checklist — DATASUS MCP Server

## Sprint 0 — Foundation

- [x] Initialize Python project (`pyproject.toml`)
- [x] Set up project structure (src, tests, docs)
- [x] Create domain models (SystemInfo, DataFile, constants)
- [x] Create infrastructure layer (PySUS wrapper, cache)
- [x] Create MCP server with stdio transport
- [x] Register `list_available_data` tool
- [x] Register states and systems resources
- [x] Set up pytest with async support
- [x] Write unit tests for domain models
- [x] Write integration tests for MCP server
- [x] Write eval tests (accuracy, protocol compliance)
- [x] Write README with setup instructions
- [ ] Verify with MCP Inspector

## Sprint 1 — Core Data Access (SIM + SINASC)

- [x] Build ICD-10 dictionary data (14K+ entries from DATASUS)
- [x] Build IBGE municipality dictionary data (5,570 entries)
- [x] Implement ICD-10 dictionary (lookup, search, chapters)
- [x] Implement IBGE municipality dictionary (lookup, search)
- [x] Add MortalityQuery, BirthsQuery, QueryResult domain models
- [x] Implement aggregation functions (aggregate_mortality, aggregate_births)
- [x] Implement result formatters (markdown tables with ICD-10 labels)
- [x] Expand DatasusClient with download_data() and PySUS group mapping
- [x] Implement parquet caching in cache.py
- [x] Implement `query_mortality` tool
- [x] Implement `query_births` tool
- [x] Implement `lookup_icd10` tool
- [x] Implement `lookup_municipality` tool
- [x] Add system schema resources (SIM, SINASC field definitions)
- [x] Add ICD-10 chapters resource
- [x] Unit tests for aggregation functions (test_aggregations.py)
- [x] Unit tests for formatters (test_formatters.py)
- [x] Unit tests for dictionaries (test_dictionaries.py)
- [x] Integration tests for query tools with mocked DataFrames (test_query_tools.py)
- [x] Eval tests for query accuracy (test_query_accuracy.py)
- [x] Eval tests for dictionary accuracy (test_dictionary_accuracy.py)
- [x] All 142 tests passing
- [x] Update README and PROJECT_CHECKLIST

## Sprint 2 — Hospitalizations & Facilities

- [ ] Implement `query_hospitalizations` tool (SIH)
- [ ] Implement `search_facilities` tool (CNES)
- [ ] Add prompt templates
- [ ] Performance optimization
- [ ] Error handling hardening

## Sprint 3 — Full Coverage & Polish

- [ ] Implement `query_diseases` tool (SINAN)
- [ ] Implement `query_vaccinations` tool (SI-PNI)
- [ ] Implement `compare_indicators` tool
- [ ] Add Streamable HTTP transport
- [ ] Package for PyPI
