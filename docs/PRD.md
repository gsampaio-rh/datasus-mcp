# DATASUS MCP Server — Product Requirements Document

> **Status:** Draft
> **Last updated:** 2026-03-06
> **Author:** Gabriel Sampaio

---

## 1. Problem Statement

Brazil's public health data (DATASUS) is one of the richest population-level health datasets in the world — covering 215 million people, 8 information systems, and decades of records. Yet accessing it remains painful:

- **Fragmented access** — FTP downloads of compressed binary files (DBC), a web tabulation tool (TabNet), and partial REST APIs. No unified interface.
- **Legacy file formats** — DBC files require specialized decompression (PKWare BLAST algorithm), then DBF parsing, then code-to-label mapping.
- **Coded fields everywhere** — ICD-10 diagnoses, IBGE municipality codes, race/ethnicity codes, procedure codes. Raw data is unreadable without dictionaries.
- **System expertise required** — Knowing that mortality lives in SIM, hospitalizations in SIH, births in SINASC, and that each has different file naming conventions, field structures, and coverage periods.

Researchers, journalists, policy analysts, and developers who want to ask simple questions about Brazilian health — "What are the top causes of death in Rio de Janeiro?" — face hours of data engineering before they can even begin analysis.

## 2. Vision

**Make Brazilian public health data conversational.**

A DATASUS MCP Server connects AI assistants (Claude, Cursor, VS Code, etc.) directly to DATASUS, enabling natural language access to mortality, hospitalization, birth, disease, vaccination, and facility data. The AI handles the complexity — FTP downloads, DBC decompression, code lookups, aggregation — and returns human-readable answers.

## 3. Target Users

| User | Pain Point | Value |
|------|-----------|-------|
| **Health researchers** | Spend days downloading and cleaning DATASUS files before analysis can begin | Instant access to clean, labeled data via natural language |
| **Data journalists** | Need quick answers about health trends for stories on deadline | Ask questions, get answers with source attribution |
| **Policy analysts** | Compare indicators across states/regions requires manual TabNet work | Multi-region comparisons in one query |
| **Developers** | Building health dashboards requires understanding 8 different data systems | Programmatic access through a standard protocol |
| **Public health students** | Learning barrier to work with DATASUS data is too high | Explore data conversationally, learn as they go |

## 4. Goals & Non-Goals

### Goals

1. Expose DATASUS data through the Model Context Protocol so any MCP-compatible AI host can query it
2. Abstract away all data engineering complexity (FTP, DBC, file naming, code mapping)
3. Return human-readable, labeled results (not raw codes)
4. Start with the two most impactful systems (SIM and SINASC) and expand incrementally
5. Work locally via stdio transport (no server infrastructure needed to start)

### Non-Goals

- Building a web UI or dashboard (the AI host IS the UI)
- Real-time data streaming (DATASUS data is retrospective, updated periodically)
- Replacing PySUS or TabNet (this complements them via a different interface)
- Patient-level clinical data (DATASUS is population-level, de-identified)
- Data storage/warehousing (query on demand, cache for performance)

## 5. Architecture

### Technology Choice: Python

Python is the right choice for this project because:
- **PySUS** is the mature, battle-tested library for DATASUS access (Python only)
- The MCP Python SDK (`mcp` on PyPI) is stable and well-documented
- The data pipeline (download → decompress → parse → aggregate) is pandas-native
- The target user community (researchers, analysts) primarily works in Python

### High-Level Architecture

```
┌─────────────────────────────────┐
│  MCP Host (Claude / Cursor)    │
│         ┌───────────┐          │
│         │ MCP Client│          │
│         └─────┬─────┘          │
└───────────────┼────────────────┘
                │ stdio (JSON-RPC)
┌───────────────▼────────────────┐
│      DATASUS MCP Server        │
│                                │
│  ┌──────────┐  ┌────────────┐  │
│  │  Tools   │  │ Resources  │  │
│  └────┬─────┘  └──────┬─────┘  │
│       │               │        │
│  ┌────▼───────────────▼─────┐  │
│  │    Domain Layer          │  │
│  │  (query, aggregate,      │  │
│  │   decode, format)        │  │
│  └────────────┬─────────────┘  │
│               │                │
│  ┌────────────▼─────────────┐  │
│  │  Infrastructure Layer    │  │
│  │  (PySUS, FTP, DBC,      │  │
│  │   cache, dictionaries)   │  │
│  └──────────────────────────┘  │
└────────────────────────────────┘
```

### Project Structure

```
datasus-mcp/
├── src/
│   └── datasus_mcp/
│       ├── __init__.py
│       ├── server.py              # MCP server entry point
│       ├── domain/
│       │   ├── __init__.py
│       │   ├── models.py          # Domain models (QueryResult, Indicator, etc.)
│       │   ├── aggregations.py    # Data aggregation logic
│       │   └── formatters.py      # Result formatting (codes → labels)
│       ├── infrastructure/
│       │   ├── __init__.py
│       │   ├── datasus_client.py  # PySUS wrapper / FTP access
│       │   ├── cache.py           # Local file/data cache
│       │   └── dictionaries.py    # ICD-10, IBGE, code lookups
│       ├── tools/
│       │   ├── __init__.py
│       │   ├── mortality.py       # SIM query tools
│       │   ├── births.py          # SINASC query tools
│       │   ├── hospitalizations.py # SIH query tools
│       │   ├── diseases.py        # SINAN query tools
│       │   ├── facilities.py      # CNES query tools
│       │   └── lookups.py         # ICD-10, municipality lookups
│       ├── resources/
│       │   ├── __init__.py
│       │   └── schemas.py         # Data dictionary resources
│       └── prompts/
│           ├── __init__.py
│           └── templates.py       # Analysis prompt templates
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
├── docs/
│   ├── RESEARCH.md
│   ├── PRD.md
│   └── PROJECT_CHECKLIST.md
├── pyproject.toml
└── README.md
```

### Layered Design (Hexagonal)

| Layer | Responsibility | Dependencies |
|-------|---------------|--------------|
| **Tools / Resources / Prompts** | MCP primitive definitions, input validation | Domain |
| **Domain** | Business logic — query building, aggregation, formatting | None (pure) |
| **Infrastructure** | External systems — PySUS, FTP, file I/O, caching | Domain interfaces |

The domain layer defines **ports** (interfaces) that the infrastructure layer implements. This keeps business logic testable without FTP connections or file downloads.

## 6. MCP Primitives

### 6.1 Tools

Tools are the primary interface. Each tool maps to a specific query against a DATASUS system.

#### Sprint 1 — Core (SIM + SINASC)

| Tool | Description | Input Parameters | Output |
|------|-------------|-----------------|--------|
| `query_mortality` | Query death records from SIM | `state` (UF), `year`, `cause_icd10?`, `sex?`, `age_group?` | Aggregated counts with labeled causes, demographics |
| `query_births` | Query birth records from SINASC | `state` (UF), `year`, `delivery_type?`, `sex?` | Aggregated counts with labeled fields |
| `lookup_icd10` | Look up ICD-10 code description or search by term | `code?`, `search_term?` | Code + description matches |
| `lookup_municipality` | Look up IBGE municipality code or search by name | `code?`, `search_term?`, `state?` | Municipality name, code, state |
| `list_available_data` | List what data is available for a system/state/year | `system`, `state?`, `year?` | Available files and coverage |

#### Sprint 2 — Expansion (SIH + CNES)

| Tool | Description |
|------|-------------|
| `query_hospitalizations` | Query hospital admission records from SIH |
| `search_facilities` | Search health facilities from CNES |

#### Sprint 3 — Full Coverage

| Tool | Description |
|------|-------------|
| `query_diseases` | Query notifiable disease records from SINAN |
| `query_vaccinations` | Query vaccination coverage from SI-PNI |
| `compare_indicators` | Compare health indicators across states/years |

### 6.2 Resources

Resources provide static reference data that enriches the AI's context.

| Resource | URI Pattern | Description |
|----------|------------|-------------|
| System schemas | `datasus://systems/{system}/schema` | Variable names, types, descriptions for each system |
| ICD-10 chapters | `datasus://references/icd10/chapters` | ICD-10 chapter listing with code ranges |
| Brazilian states | `datasus://references/states` | State names, abbreviations (UF), IBGE codes |
| Municipalities | `datasus://references/municipalities/{uf}` | Municipality list for a given state |
| Data coverage | `datasus://systems/{system}/coverage` | Available years and states per system |

### 6.3 Prompts

Prompts guide the AI toward effective analysis patterns.

| Prompt | Description | Arguments |
|--------|-------------|-----------|
| `epidemiological_analysis` | Step-by-step epidemiological analysis workflow | `topic`, `region?`, `period?` |
| `mortality_report` | Generate a structured mortality report | `state`, `year` |
| `regional_comparison` | Compare health indicators across regions | `indicator`, `regions[]` |

## 7. Sprint Plan

### Sprint 0 — Foundation (Week 1)

**Goal:** Project scaffolding, dev environment, and a working MCP server that responds to `tools/list`.

- [ ] Initialize Python project with `pyproject.toml` (dependencies: `mcp`, `pysus`, `pandas`, `zod` equivalent)
- [ ] Set up project structure (src, tests, docs)
- [ ] Create minimal MCP server (`server.py`) with stdio transport
- [ ] Register one placeholder tool (`list_available_data`) that returns hardcoded data
- [ ] Verify the server works with MCP Inspector
- [ ] Set up testing framework (pytest)
- [ ] Write README with setup and usage instructions

**Definition of Done:** `python -m datasus_mcp` starts a working MCP server. MCP Inspector can connect, list tools, and call `list_available_data`.

### Sprint 1 — Core Data Access (Weeks 2-3)

**Goal:** Real data access for SIM (mortality) and SINASC (births) with human-readable output.

- [ ] Implement `datasus_client.py` — PySUS wrapper for downloading and loading data
- [ ] Implement local file cache (avoid re-downloading)
- [ ] Implement `dictionaries.py` — ICD-10 and IBGE code lookups
- [ ] Implement `query_mortality` tool with real data
- [ ] Implement `query_births` tool with real data
- [ ] Implement `lookup_icd10` and `lookup_municipality` tools
- [ ] Implement system schema resources
- [ ] Add unit tests for domain logic (aggregation, formatting)
- [ ] Add integration tests (with cached test fixtures)

**Definition of Done:** A user can connect Claude/Cursor to the server and ask "What were the top 10 causes of death in São Paulo in 2022?" and get a correct, labeled answer.

### Sprint 2 — Hospitalizations & Facilities (Weeks 4-5)

**Goal:** Add SIH (hospitalizations) and CNES (facility registry).

- [ ] Implement `query_hospitalizations` tool
- [ ] Implement `search_facilities` tool
- [ ] Add schema resources for SIH and CNES
- [ ] Implement prompt templates (epidemiological analysis, mortality report)
- [ ] Performance optimization — caching, lazy loading
- [ ] Error handling hardening

**Definition of Done:** Users can query hospitalizations by diagnosis and search for health facilities by location/type.

### Sprint 3 — Full Coverage & Polish (Weeks 6-7)

**Goal:** SINAN, SI-PNI, cross-system comparisons, production readiness.

- [ ] Implement `query_diseases` tool (SINAN)
- [ ] Implement `query_vaccinations` tool (SI-PNI)
- [ ] Implement `compare_indicators` tool
- [ ] Add Streamable HTTP transport option
- [ ] Documentation and usage examples
- [ ] Package for distribution (PyPI)

## 8. Data Flow

### Typical Query Lifecycle

```
User asks: "Top causes of death in RJ, 2023"
                    │
                    ▼
         ┌─ AI Host (Claude) ─┐
         │ Parses intent       │
         │ Calls query_mortality│
         │ args: {state:"RJ",  │
         │        year:2023}   │
         └─────────┬───────────┘
                   │ tools/call (JSON-RPC)
                   ▼
         ┌─ DATASUS MCP Server ────────────────────┐
         │                                          │
         │  1. Check cache for RJ/2023 SIM data     │
         │  2. If miss: PySUS downloads from FTP    │
         │     - DBC → Parquet (PySUS handles this) │
         │  3. Load DataFrame                       │
         │  4. Aggregate: group by CAUSABAS, count   │
         │  5. Decode: CAUSABAS → ICD-10 labels     │
         │  6. Sort by count descending, top 10     │
         │  7. Format as structured text             │
         │                                          │
         └─────────┬────────────────────────────────┘
                   │ content: [{type: "text", text: "..."}]
                   ▼
         ┌─ AI Host (Claude) ─┐
         │ Presents results    │
         │ to user in natural  │
         │ language             │
         └────────────────────┘
```

### Caching Strategy

| Layer | What | TTL | Storage |
|-------|------|-----|---------|
| **Raw files** | Downloaded Parquet files (from PySUS) | Indefinite (historical data doesn't change) | `~/.datasus-mcp/data/` |
| **Aggregations** | Pre-computed query results | 24 hours (in case of data corrections) | `~/.datasus-mcp/cache/` |
| **Dictionaries** | ICD-10 codes, IBGE municipalities | 30 days | `~/.datasus-mcp/dicts/` |

Historical DATASUS data is immutable once published (barring corrections), so aggressive caching is safe.

## 9. Error Handling

| Scenario | Behavior |
|----------|----------|
| FTP server unreachable | Return cached data if available; otherwise clear error message with retry suggestion |
| Data not yet available for requested year | Return message listing available years for that system/state |
| Invalid state code | Return error with list of valid state codes |
| Invalid ICD-10 code | Return error with suggestion ("did you mean...?") |
| Download timeout | Configurable timeout; return partial results or error |
| Large result set | Automatically aggregate/summarize; offer to refine query |

## 10. Configuration

Configuration via environment variables and/or a config file at `~/.datasus-mcp/config.toml`:

| Variable | Description | Default |
|----------|-------------|---------|
| `DATASUS_CACHE_DIR` | Directory for cached data files | `~/.datasus-mcp/` |
| `DATASUS_CACHE_TTL_HOURS` | TTL for aggregation cache | `24` |
| `DATASUS_MAX_DOWNLOAD_SIZE_MB` | Max download size per query | `500` |
| `DATASUS_FTP_TIMEOUT_SECONDS` | FTP connection timeout | `30` |
| `DATASUS_LOG_LEVEL` | Logging verbosity | `INFO` |

## 11. Quality Attributes

| Attribute | Target | How |
|-----------|--------|-----|
| **Correctness** | Results match TabNet/PySUS for same query | Integration tests comparing outputs |
| **Latency** | < 5s for cached queries, < 60s for first-time downloads | Caching, lazy loading, progress notifications |
| **Reliability** | Graceful degradation when FTP is down | Multi-layer cache, clear error messages |
| **Usability** | Non-expert users get meaningful results | Human-readable labels, smart defaults, guided prompts |
| **Testability** | 80%+ code coverage on domain layer | Hexagonal architecture, fixture-based tests |

## 12. Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| Tool coverage | 6+ DATASUS systems accessible | Count of implemented tools |
| Query accuracy | 100% match vs TabNet for supported queries | Automated comparison tests |
| First-query latency | < 30s including download | Benchmark suite |
| Cached-query latency | < 3s | Benchmark suite |
| MCP Inspector pass | All tools callable with valid results | CI integration test |

## 13. Risks & Mitigations

| Risk | Impact | Likelihood | Mitigation |
|------|--------|------------|------------|
| DATASUS FTP downtime / instability | Can't download new data | Medium | Aggressive caching; fallback to cached data with staleness warning |
| PySUS API changes / breakage | Download pipeline breaks | Low | Pin versions; wrap PySUS in thin adapter (easy to swap) |
| Large data volumes overwhelm memory | OOM on low-memory machines | Medium | Chunked processing; configurable limits; aggregation at download time |
| DBC format changes | Can't decompress new files | Very Low | PySUS/datasus-dbc handle this; monitor for updates |
| ICD-10 / IBGE code table updates | Stale labels | Low | Periodic dictionary refresh; configurable TTL |

## 14. Future Considerations

Items explicitly out of scope for the initial release, captured for future sprints:

- **Streamable HTTP transport** — Enable remote deployment (cloud-hosted server)
- **OpenDataSUS API integration** — Complement FTP access with REST API where available
- **Data visualization** — Return chart-ready data structures or embedded images
- **Multi-language support** — Portuguese and English labels (currently Portuguese-first)
- **Incremental data updates** — Download only new files since last sync
- **Docker packaging** — Containerized deployment with pre-loaded cache
- **Community data dictionaries** — Crowdsourced improvements to code-to-label mappings
