# Future Work — DATASUS MCP Server

Prioritized by impact. Items are independent unless noted.

---

## High Priority

### Publish to PyPI
Make the server installable with `pip install datasus-mcp`. The package already builds (`datasus_mcp-0.1.0-py3-none-any.whl`), just needs an account and upload.

### CI/CD Pipeline
GitHub Actions workflow for:
- Run tests on every PR (240 tests)
- Lint check with ruff
- Build verification
- Automated PyPI publish on tagged releases

### SIA (Outpatient) Tool
Add `query_outpatient` for ambulatory procedures (BPA) and high-complexity treatments (APAC). PySUS already has an SIA adapter. This is the largest uncovered system by volume.

### SISAB (Primary Care) Tool
Add `query_primary_care` for atenção básica activities and coverage data. May require direct FTP access if PySUS doesn't support it.

---

## Medium Priority

### Population-Adjusted Rates
Raw counts (deaths, births, admissions) are less meaningful without per-capita normalization. Requires:
- IBGE population estimates by state and year
- Rate calculation (per 100K inhabitants)
- Comparative metrics (mortality rate, birth rate, hospitalization rate)

### Age Group Filtering
The `query_mortality` tool accepts `age_group` in the PRD but it's not implemented. DATASUS encodes age as `1XX`=minutes, `2XX`=hours, `3XX`=months, `4XX`=years. Needs a user-friendly abstraction (e.g., "0-4", "5-14", "15-24", "65+").

### Configuration via Environment Variables
The PRD defines config options that aren't wired up yet:
- `DATASUS_CACHE_DIR` — custom cache directory
- `DATASUS_CACHE_TTL_HOURS` — TTL for aggregation cache
- `DATASUS_MAX_DOWNLOAD_SIZE_MB` — download size limits
- `DATASUS_FTP_TIMEOUT_SECONDS` — connection timeout
- `DATASUS_LOG_LEVEL` — logging verbosity

### Aggregation Cache with TTL
Currently we cache raw parquet files indefinitely (correct — historical data doesn't change). The PRD also specifies a 24-hour TTL cache for pre-computed aggregation results to speed up repeated queries.

### Fuzzy ICD-10 Matching
When a user provides an invalid ICD-10 code, suggest the closest match ("did you mean...?") using Levenshtein distance or prefix matching against the 14K+ code dictionary.

---

## Low Priority

### OpenDataSUS REST API Integration
Complement FTP access with the newer REST API endpoints where available. Some datasets (especially COVID-19) are more reliably accessible via REST than FTP.

### Data Visualization
Return chart-ready data structures or embedded images (base64 PNG) for the AI to present. Could use matplotlib or plotly to generate:
- Bar charts for top causes of death
- Line charts for trends over years
- Maps for geographic distribution

### Multi-Language Support
Add English labels alongside Portuguese for ICD-10 descriptions, facility types, and classification codes. Currently Portuguese-first, which is correct for the primary user base but limits international use.

### Docker Packaging
Containerized deployment with:
- Pre-loaded parquet cache for common queries
- Bundled dictionaries
- Configurable via environment variables
- Ready for cloud deployment with HTTP transport

### Incremental Data Updates
Download only new/changed files since last sync instead of full re-download. Would require tracking last-modified timestamps from the FTP server.

### Community Data Dictionaries
Crowdsourced improvements to code-to-label mappings. The bundled dictionaries (ICD-10, municipalities, facility types) are static — a contribution workflow would keep them current.
