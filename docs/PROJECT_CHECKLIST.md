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

- [x] Add HospitalizationQuery, FacilityQuery domain models
- [x] Implement aggregate_hospitalizations (group by diagnosis, costs, avg stay)
- [x] Implement aggregate_facilities (group by type, search by name)
- [x] Implement format_hospitalizations_result (markdown with cost/stay columns)
- [x] Implement format_facilities_result (markdown with percentages)
- [x] Add CNES facility type dictionary (35+ facility types)
- [x] Add SIH and CNES data schemas
- [x] Add PySUS group mapping for SIH and CNES
- [x] Implement `query_hospitalizations` tool
- [x] Implement `search_facilities` tool
- [x] Add prompt templates (mortality, maternal health, hospital utilization, facility assessment)
- [x] Harden error handling (consistent messages, ConnectionError, download retries)
- [x] Unit tests for SIH/CNES aggregations and formatters
- [x] Integration tests for hospitalization and facility tools
- [x] Eval tests for query accuracy (SIH/CNES) and prompt completeness
- [x] All 184 tests passing
- [x] Update README and PROJECT_CHECKLIST

## Sprint 3 — Full Coverage & Polish

- [x] Add DiseaseQuery, VaccinationQuery, ComparisonQuery domain models
- [x] Implement aggregate_diseases (SINAN: classification, outcomes)
- [x] Implement aggregate_vaccinations (SI-PNI: by immunobiological)
- [x] Implement build_comparison_row (cross-state indicator comparison)
- [x] Implement format_diseases_result (markdown with outcomes)
- [x] Implement format_vaccinations_result (markdown with percentages)
- [x] Implement format_comparison_result (multi-state tables)
- [x] Add SINAN disease dictionary and classification/evolution decoders
- [x] Add SINAN and SI-PNI PySUS group mapping
- [x] Extend download_data with optional group parameter (for SINAN)
- [x] Add SI-PNI support to _get_pysus_db
- [x] Implement `query_diseases` tool (SINAN)
- [x] Implement `query_vaccinations` tool (SI-PNI)
- [x] Implement `compare_indicators` tool
- [x] Add SINAN and SI-PNI data schemas
- [x] Add prompt templates (disease_surveillance, vaccination_coverage, regional_comparison)
- [x] Add Streamable HTTP transport (--transport streamable-http CLI flag)
- [x] Package for PyPI (LICENSE, classifiers, URLs, pyproject.toml)
- [x] Unit tests for disease/vaccination/comparison aggregation and formatting
- [x] Integration tests for disease, vaccination, and comparison tools
- [x] Eval tests for query accuracy (SINAN, SI-PNI, comparison) and new prompts
- [x] All 240 tests passing
- [x] Update README and PROJECT_CHECKLIST
