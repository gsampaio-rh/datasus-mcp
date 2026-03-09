# DATASUS MCP Server

MCP server that gives AI assistants access to Brazilian public health data (DATASUS). Ask questions about mortality, births, hospitalizations, diseases, vaccinations, and health facilities — the server handles FTP downloads, file decompression, code-to-label mapping, and data aggregation.

## Quick Start

### Install

```bash
# Clone and install in development mode
git clone git@github.com:gsampaio-rh/datasus-mcp.git
cd datasus-mcp
pip install -e ".[dev]"
```

### Run the server

```bash
# Via entry point (stdio transport, default)
datasus-mcp

# Or as a module
python -m datasus_mcp

# With Streamable HTTP transport (remote access)
datasus-mcp --transport streamable-http --host 0.0.0.0 --port 8000
```

### Connect from Claude Desktop

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "datasus": {
      "command": "datasus-mcp"
    }
  }
}
```

### Connect from Cursor

Add to MCP settings:

```json
{
  "mcpServers": {
    "datasus": {
      "command": "datasus-mcp"
    }
  }
}
```

## Available Tools

| Tool | Description |
|------|-------------|
| `list_available_data` | List available DATASUS data files for a system, filtered by state and year |
| `query_mortality` | Query death records from SIM — top causes of death with ICD-10 descriptions |
| `query_births` | Query birth records from SINASC — delivery type statistics with counts |
| `query_hospitalizations` | Query hospital admissions from SIH — top diagnoses, costs, avg stay |
| `search_facilities` | Search health facilities from CNES — facility counts by type |
| `query_diseases` | Query notifiable disease records from SINAN (Dengue, Zika, TB, etc.) |
| `query_vaccinations` | Query vaccination records from SI-PNI — doses by immunobiological |
| `compare_indicators` | Compare mortality, births, or hospitalizations across states |
| `lookup_icd10` | Look up an ICD-10 code or search by disease name (Portuguese) |
| `lookup_municipality` | Look up an IBGE municipality code or search by city name |

## Available Resources

| Resource | Description |
|----------|-------------|
| `datasus://references/states` | Brazilian states with UF codes |
| `datasus://references/systems` | DATASUS information systems overview |
| `datasus://references/icd10/chapters` | ICD-10 chapter listing with code ranges |
| `datasus://systems/{system}/coverage` | Coverage info for a specific system |
| `datasus://systems/{system}/schema` | Variable names and descriptions for SIM, SINASC, SIH, CNES, SINAN, SI-PNI |

## Prompt Templates

| Prompt | Description |
|--------|-------------|
| `epidemiological_analysis` | General epidemiological analysis workflow |
| `mortality_investigation` | Mortality pattern investigation using SIM |
| `maternal_health_analysis` | Maternal and neonatal health analysis |
| `hospital_utilization_analysis` | Hospital utilization and cost analysis using SIH |
| `facility_assessment` | Health facility infrastructure assessment using CNES |
| `disease_surveillance` | Disease surveillance analysis using SINAN |
| `vaccination_coverage` | Vaccination coverage analysis using SI-PNI |
| `regional_comparison` | Multi-state health indicator comparison |

## Example Queries

Once connected to an AI assistant, you can ask:

- "What were the top 10 causes of death in São Paulo in 2022?"
- "How many births were cesarean vs vaginal in Rio de Janeiro in 2021?"
- "What are the most common reasons for hospitalization in Minas Gerais?"
- "How many hospitals are there in Bahia?"
- "How many dengue cases were confirmed in Ceará in 2023?"
- "What vaccines were most administered in São Paulo in 2022?"
- "Compare mortality rates between SP, RJ, and MG in 2022"
- "What does ICD-10 code I219 mean?"
- "Which municipalities are in the state of Minas Gerais?"

## Development

### Setup

```bash
pip install -e ".[dev]"
```

### Run tests

```bash
# All tests (240 tests)
pytest

# Unit tests only
pytest tests/unit/

# Integration tests
pytest tests/integration/

# Eval tests
pytest tests/evals/ -m eval

# With coverage
pytest --cov=datasus_mcp
```

### Test with MCP Inspector

```bash
npx @modelcontextprotocol/inspector datasus-mcp
```

## Architecture

```
src/datasus_mcp/
├── server.py              # MCP server entry point (FastMCP)
├── domain/                # Pure business logic (no external deps)
│   ├── models.py          # Domain models, system registry, constants
│   ├── aggregations.py    # DataFrame aggregation functions
│   └── formatters.py      # QueryResult -> markdown formatting
├── infrastructure/        # External dependencies (PySUS, FTP, cache)
│   ├── datasus_client.py  # PySUS wrapper with download & caching
│   ├── cache.py           # Local parquet file cache
│   └── dictionaries.py    # ICD-10 and IBGE municipality dictionaries
├── data/                  # Bundled reference data (JSON)
│   ├── cid10_subcategorias.json  # 14K+ ICD-10 codes
│   ├── cid10_capitulos.json      # 22 ICD-10 chapters
│   └── municipios.json           # 5,570 IBGE municipalities
├── tools/                 # MCP tool definitions
│   ├── mortality.py       # query_mortality (SIM)
│   ├── births.py          # query_births (SINASC)
│   ├── hospitalizations.py # query_hospitalizations (SIH)
│   ├── facilities.py      # search_facilities (CNES)
│   ├── diseases.py        # query_diseases (SINAN)
│   ├── vaccinations.py    # query_vaccinations (SI-PNI)
│   ├── comparisons.py     # compare_indicators (cross-system)
│   └── lookups.py         # lookup_icd10, lookup_municipality
├── resources/             # MCP resource definitions
│   └── schemas.py         # System schemas (SIM, SINASC, SIH, CNES, SINAN, SI-PNI)
└── prompts/               # MCP prompt templates
    └── templates.py       # Guided analysis workflows (8 templates)
```

## License

MIT
