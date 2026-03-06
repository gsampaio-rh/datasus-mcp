# DATASUS-MCP: Research & Reference Documentation

> Comprehensive research on the **Model Context Protocol (MCP)** and **DATASUS** (Brazil's Department of Health Informatics), compiled to inform the design and implementation of a DATASUS MCP Server.

---

## Table of Contents

1. [Model Context Protocol (MCP)](#model-context-protocol-mcp)
   - [What is MCP](#what-is-mcp)
   - [Architecture](#architecture)
   - [Transport Layer](#transport-layer)
   - [Data Layer & Primitives](#data-layer--primitives)
   - [Lifecycle Management](#lifecycle-management)
   - [SDKs & Tooling](#sdks--tooling)
   - [Security & Trust](#security--trust)
2. [DATASUS](#datasus)
   - [What is DATASUS](#what-is-datasus)
   - [Information Systems](#information-systems)
   - [Data Access Methods](#data-access-methods)
   - [File Formats](#file-formats)
   - [Data Dictionaries](#data-dictionaries)
   - [Python Ecosystem (PySUS)](#python-ecosystem-pysus)
3. [Intersection: DATASUS + MCP](#intersection-datasus--mcp)
   - [Why an MCP Server for DATASUS](#why-an-mcp-server-for-datasus)
   - [Existing Health MCP Servers](#existing-health-mcp-servers)
   - [Potential Tools, Resources, and Prompts](#potential-tools-resources-and-prompts)
4. [References](#references)

---

## Model Context Protocol (MCP)

### What is MCP

The **Model Context Protocol (MCP)** is an open protocol created by Anthropic that standardizes how LLM applications integrate with external data sources and tools. It draws inspiration from the Language Server Protocol (LSP) — just as LSP standardized how IDEs interact with language tooling, MCP standardizes how AI applications access context and capabilities.

**Key value proposition:** Instead of building N custom integrations for N data sources, developers build one MCP server per data source, and any MCP-compatible host (Claude Desktop, VS Code, Cursor, etc.) can use it.

**Current specification version:** `2025-11-25`

### Architecture

MCP follows a **client-host-server** architecture with three participants:

| Participant | Role | Example |
|-------------|------|---------|
| **MCP Host** | The AI application that coordinates multiple clients | Claude Desktop, VS Code, Cursor |
| **MCP Client** | Component within the host that maintains a 1:1 connection to one server | SDK client instance |
| **MCP Server** | Program that provides context, tools, and data | A DATASUS server, filesystem server, Sentry server |

```
┌─────────────────────────────────────────┐
│           MCP Host (AI App)             │
│                                         │
│  ┌──────────┐  ┌──────────┐             │
│  │ Client 1 │  │ Client 2 │  ...        │
│  └────┬─────┘  └────┬─────┘             │
└───────┼──────────────┼──────────────────┘
        │              │
   ┌────▼─────┐   ┌────▼─────┐
   │ Server A │   │ Server B │
   │ (Local)  │   │ (Remote) │
   └──────────┘   └──────────┘
```

Each host creates one MCP client per MCP server. Each client maintains a dedicated, stateful connection.

**Local vs Remote servers:**
- **Local (stdio):** Server runs as a subprocess on the same machine. Example: filesystem server.
- **Remote (Streamable HTTP):** Server runs on a separate machine/service. Example: Sentry MCP server.

### Transport Layer

MCP defines two standard transport mechanisms:

#### 1. stdio Transport

- Client launches the server as a **subprocess**
- Communication via **stdin/stdout** using newline-delimited JSON-RPC messages
- Server may write logs to **stderr**
- Best for: local integrations, CLI tools, development
- No network overhead

```
Client ──stdin──▸ Server Process
Client ◂─stdout── Server Process
         stderr── (logs, optional)
```

#### 2. Streamable HTTP Transport

- Server is an **independent HTTP process** (can serve multiple clients)
- Single endpoint (e.g., `https://example.com/mcp`) supporting POST and GET
- Client sends JSON-RPC messages as **HTTP POST** requests
- Server can respond with `application/json` (single response) or `text/event-stream` (SSE streaming)
- Supports **session management** via `Mcp-Session-Id` header
- Supports **resumability** via SSE event IDs and `Last-Event-ID`
- Best for: production deployments, remote services, multi-client scenarios

**Security requirements for Streamable HTTP:**
- Implement proper authentication (OAuth recommended)
- Bind to localhost when running locally (prevent DNS rebinding)
- Validate `Origin` header on all connections

### Data Layer & Primitives

The data layer implements **JSON-RPC 2.0** for message exchange. The most important concept is **primitives** — the building blocks that define what clients and servers can offer each other.

#### Server Primitives

| Primitive | Purpose | Control | Methods |
|-----------|---------|---------|---------|
| **Tools** | Executable functions the AI model can invoke | Model-controlled | `tools/list`, `tools/call` |
| **Resources** | Read-only contextual data | Application-controlled | `resources/list`, `resources/read` |
| **Prompts** | Reusable interaction templates | User-controlled | `prompts/list`, `prompts/get` |

**Tools** are the most commonly used primitive. They allow the AI to perform actions — query databases, call APIs, run calculations. Each tool has:
- `name`: Unique identifier (e.g., `datasus_query_mortality`)
- `title`: Human-readable display name
- `description`: What the tool does (guides the LLM)
- `inputSchema`: JSON Schema defining expected parameters

**Resources** provide read-only data — file contents, database schemas, configuration. They use URI-based addressing (e.g., `datasus://sim/schema`).

**Prompts** are templated messages — system prompts, few-shot examples, workflows. They help structure LLM interactions with domain-specific context.

#### Client Primitives

| Primitive | Purpose |
|-----------|---------|
| **Elicitation** | Server asks the user for additional information |
| **Sampling** | Server requests LLM completions from the host |
| **Logging** | Server sends log messages to the client |

#### Notifications

Servers can send real-time notifications without being asked. For example, `notifications/tools/list_changed` informs clients when available tools change. Notifications are JSON-RPC messages with no `id` (no response expected).

### Lifecycle Management

MCP is a **stateful protocol** with a defined lifecycle:

1. **Initialize** — Client sends `initialize` request with its capabilities and protocol version
2. **Capability negotiation** — Server responds with its capabilities (tools, resources, prompts)
3. **Initialized notification** — Client confirms it's ready
4. **Operation** — Normal request/response exchange
5. **Shutdown** — Connection termination

```json
// Client → Server: Initialize
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2025-11-25",
    "capabilities": { "elicitation": {} },
    "clientInfo": { "name": "cursor", "version": "1.0.0" }
  }
}

// Server → Client: Response with capabilities
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "protocolVersion": "2025-11-25",
    "capabilities": {
      "tools": { "listChanged": true },
      "resources": {}
    },
    "serverInfo": { "name": "datasus-mcp", "version": "0.1.0" }
  }
}
```

### SDKs & Tooling

#### Official SDKs

| Language | Package | Status |
|----------|---------|--------|
| **TypeScript** | `@modelcontextprotocol/sdk` | v1.x stable, v2 pre-alpha |
| **Python** | `mcp` (PyPI) | Stable |
| **Go** | `mcp-go` | Community |
| **Rust** | `mcp-sdk` | Community |

#### TypeScript SDK Quick Example

```typescript
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const server = new McpServer({
  name: "datasus-mcp",
  version: "0.1.0",
});

// Register a tool
server.tool(
  "query_mortality",
  { state: z.string(), year: z.number() },
  async ({ state, year }) => ({
    content: [{ type: "text", text: `Mortality data for ${state}/${year}` }],
  })
);

// Register a resource
server.resource("sim-schema", "datasus://sim/schema", async (uri) => ({
  contents: [{ uri: uri.href, text: "SIM Schema: CAUSABAS, DTOBITO, ..." }],
}));

// Connect via stdio
const transport = new StdioServerTransport();
await server.connect(transport);
```

#### Development Tools

- **MCP Inspector**: Interactive debugging tool for testing MCP servers
- **MCP CLI**: Command-line tools for server development
- **Reference servers**: Official examples (filesystem, database, etc.)

### Security & Trust

Key principles that MCP implementors must follow:

1. **User Consent** — Users must explicitly approve all data access and tool execution
2. **Data Privacy** — Hosts must not transmit resource data elsewhere without consent
3. **Tool Safety** — Tool descriptions (including annotations) are untrusted unless from a trusted server
4. **LLM Sampling Controls** — Users control whether sampling occurs and what the server can see

---

## DATASUS

### What is DATASUS

**DATASUS** (Departamento de Informática do SUS) is Brazil's Department of Health Informatics, responsible for managing the technology infrastructure of the **SUS** (Sistema Único de Saúde — Unified Health System). It is one of the largest public health data systems in the world, covering a population of ~215 million people.

DATASUS collects, processes, and distributes health data across the entire Brazilian territory, including mortality, hospital admissions, outpatient procedures, disease notifications, vaccinations, and health facility registries.

**Key portals:**
- Main site: [datasus.saude.gov.br](https://datasus.saude.gov.br)
- Open Data: [opendatasus.saude.gov.br](https://opendatasus.saude.gov.br)
- TabNet: [datasus.saude.gov.br/home/tabnet](https://datasus.saude.gov.br/home/tabnet/)
- FTP: `ftp.datasus.gov.br`

### Information Systems

DATASUS operates **eight major information systems**, each capturing data from a specific source document:

| System | Full Name (PT) | English | Source Document | Coverage |
|--------|----------------|---------|-----------------|----------|
| **SIM** | Sistema de Informação sobre Mortalidade | Mortality Information System | Death Declaration (DO) | 1996–2024 |
| **SINASC** | Sistema de Informações sobre Nascidos Vivos | Live Births Information System | Live Birth Declaration (DN) | 1996–2024 |
| **SIH** | Sistema de Informações Hospitalares | Hospital Information System | Hospital Authorization (AIH) | 2008–2024 |
| **SIA** | Sistema de Informações Ambulatoriais | Outpatient Information System | Ambulatory Records (BPA/APAC) | 2008–2024 |
| **SINAN** | Sistema de Informação de Agravos de Notificação | Notifiable Diseases System | Notification Form (FIN) | 2007–2024 |
| **CNES** | Cadastro Nacional de Estabelecimentos de Saúde | National Health Facility Registry | Facility Registry | 2005–2024 |
| **SI-PNI** | Sistema de Informação do Programa Nacional de Imunizações | National Immunization Program | Vaccination Records | 1994–2025 |
| **SISAB** | Sistema de Informação em Saúde para a Atenção Básica | Primary Care Information System | Primary Care Reports | 2007–present |

#### SIM — Mortality

Captures all deaths occurring in Brazil. Key variables:
- `CAUSABAS` — Underlying cause of death (ICD-10 code)
- `DTOBITO` — Date of death
- `SEXO` — Sex
- `IDADE` — Age
- `CODMUNRES` — Municipality of residence (IBGE code)
- `RACACOR` — Race/ethnicity
- `ESC2010` — Education level
- `LOCOCOR` — Place of death (hospital, home, street, etc.)

#### SINASC — Live Births

Captures all live births. Key variables:
- `DTNASC` — Date of birth
- `SEXO` — Sex of newborn
- `PESO` — Birth weight (grams)
- `APGAR1`, `APGAR5` — Apgar scores at 1 and 5 minutes
- `GESTACAO` — Gestational age (weeks)
- `RACACOR` — Race/ethnicity
- `IDANOMAL` — Congenital anomaly indicator
- `PARTO` — Type of delivery (vaginal/cesarean)

#### SIH — Hospital Admissions

Captures all SUS-funded hospitalizations. Key variables:
- `N_AIH` — Authorization number
- `DIAG_PRINC` — Principal diagnosis (ICD-10)
- `DIAG_SECUN` — Secondary diagnosis
- `PROC_REA` — Procedure performed
- `DT_INTER` — Admission date
- `DT_SAIDA` — Discharge date
- `QT_DIARIAS` — Length of stay (days)
- `MORTE` — Death during hospitalization indicator
- `VAL_TOT` — Total cost

#### SIA — Outpatient Services

Captures ambulatory/outpatient procedures. Groups include:
- **BPA** (Boletim de Produção Ambulatorial) — Aggregate outpatient production
- **APAC** (Autorização de Procedimentos de Alta Complexidade) — High-complexity procedures

#### SINAN — Notifiable Diseases

Captures cases of mandatory notification diseases (dengue, tuberculosis, HIV/AIDS, malaria, Zika, Chikungunya, COVID-19, etc.). Data is organized by disease type.

#### CNES — Health Facility Registry

Master registry of all health facilities in Brazil. Contains:
- Facility identification and location
- Available services and specialties
- Equipment inventory
- Professional workforce

### Data Access Methods

#### 1. FTP Download (Microdata)

The primary method for accessing raw microdata files. Files are hosted at `ftp.datasus.gov.br`.

**Directory structure** varies by system but generally follows:
```
/dissemin/publicos/{SYSTEM}/{DATA_TYPE}/{UFYYMM}.dbc
```

**File naming convention** (varies by system):
- `{GROUP}{UF}{YYMM}.dbc` — e.g., `DOSP2301.dbc` (Deaths, São Paulo, Jan 2023)
- `{GROUP}{UF}{YYYY}.dbc` — e.g., `DOSP2023.dbc` (annual files)

Each system uses different group codes and naming patterns, making automated collection non-trivial.

#### 2. TabNet (Interactive Queries)

Web-based tabulation tool at `datasus.saude.gov.br/home/tabnet/`. Allows users to:
- Select indicators, rows, columns, and filters
- Generate cross-tabulation reports
- Export results as CSV/HTML

Categories include: Health Assistance, Epidemiology & Morbidity, Vital Statistics, Demographics, Supplementary Health.

Available on desktop and mobile (m.tabnet.datasus.gov.br).

#### 3. OpenDataSUS (REST API)

The portal at `opendatasus.saude.gov.br` provides REST API endpoints for some datasets. Organized by thematic groups:
- Arboviruses (Dengue, Zika, Chikungunya)
- Health Assistance
- Pharmaceutical Assistance
- Primary Care (Atenção Básica)
- Science & Technology

**Limitations:** Not all DATASUS systems are available via API. Some have rate limits and volume restrictions.

#### 4. e-SUS Notifica API

Specific REST API for COVID-19 notifications with endpoints organized by state and municipality (cities > 300,000 inhabitants).

### File Formats

#### DBC Format

DATASUS distributes microdata in **DBC format** — a compressed version of DBF (dBase) files using the **PKWare BLAST** (implode) compression algorithm. This is a legacy format not supported by standard compression libraries.

**Conversion pipeline:**
```
.dbc (BLAST compressed) → .dbf (dBase) → DataFrame (pandas/R)
```

**Python tools for DBC decompression:**

| Package | Implementation | Install |
|---------|---------------|---------|
| `datasus-dbc` | Python bindings to Rust | `pip install datasus-dbc` |
| `dbc-to-dbf` | Pure Python BLAST implementation | `pip install dbc-to-dbf` |

```python
import datasus_dbc

# Decompress to file
datasus_dbc.decompress("input.dbc", "output.dbf")

# Decompress to bytes
with open("input.dbc", "rb") as f:
    dbf_bytes = datasus_dbc.decompress_bytes(f.read())
```

After decompression to DBF, files can be read with `dbfread`, `simpledbf`, or converted to CSV/Parquet.

### Data Dictionaries

Each system has associated data dictionaries that map coded values to human-readable labels. Access patterns:

| Function | Purpose |
|----------|---------|
| `*_variables()` | Lists all variables with descriptions |
| `*_dictionary()` | Category labels and coded values for specific variables |
| `*_info()` | Module information and usage tips |

Data dictionaries are critical for interpreting coded fields like `CAUSABAS` (ICD-10), `CODMUNRES` (IBGE municipality codes), `RACACOR` (race/ethnicity codes), etc.

### Python Ecosystem (PySUS)

**PySUS** (`pip install PySUS`) is the main Python library for accessing DATASUS data. Current version: 0.1.13.

**Supported databases:**
- SIM, SINASC, SIH, SIA, SINAN, CNES, SI-PNI

**Key functions per database:**
```python
from pysus.ftp.databases.sim import SIM

sim = SIM()

# List available files
files = sim.get_files(uf="SP", year=2022)

# Describe a file
sim.describe(file)

# Download and load
parquet_file = sim.load(files)

# Convert to DataFrame
df = parquet_file.to_dataframe()
```

**Output format:** PySUS downloads DBC files, decompresses them, and stores as **Parquet** files for efficient access.

**Other Python packages:**
- `datasus-dbc` — DBC decompression
- `dbc-to-dbf` — DBC to DBF conversion
- `opendatasus` (R package) — REST API access

---

## Intersection: DATASUS + MCP

### Why an MCP Server for DATASUS

DATASUS data is **critically important** for public health research, policy-making, and healthcare analytics in Brazil. However, accessing and interpreting this data has significant barriers:

1. **Complex access patterns** — FTP downloads, DBC decompression, inconsistent file naming
2. **Coded data** — Most fields use numeric codes (ICD-10, IBGE, etc.) requiring data dictionaries
3. **Volume** — Hundreds of thousands of files spanning decades
4. **No unified API** — Different systems have different access patterns
5. **Domain expertise required** — Understanding which system, variables, and codes to use

An MCP server can **bridge AI assistants and DATASUS data**, enabling natural language queries against Brazil's public health data. An AI assistant could answer questions like:
- "What were the leading causes of death in São Paulo in 2023?"
- "Show the trend of cesarean deliveries in the Northeast region over the last 10 years"
- "Compare dengue hospitalization rates between states in 2024"

### Existing Health MCP Servers

Several MCP servers for health data already exist as reference:

| Server | Focus | Key Features |
|--------|-------|--------------|
| **HealthEx** | Patient records (FHIR) | OAuth 2.0, FHIR R4, per-patient isolation |
| **Medical MCP** (JamesANZ) | FDA, PubMed, WHO | Drug info, medical literature, no API keys |
| **Healthcare MCP** (Cicatriiz) | FDA, PubMed, ICD-10 | Caching, stdio + HTTP/SSE support |
| **MedCalc MCP** | Clinical calculators | 56 validated medical calculators |

None of these serve Brazilian public health data (DATASUS), confirming a clear opportunity.

### Potential Tools, Resources, and Prompts

#### Tools (AI-executable functions)

| Tool | Description | Parameters |
|------|-------------|------------|
| `query_mortality` | Query SIM mortality data | `state`, `year`, `cause_icd10`, `age_range`, `sex` |
| `query_hospitalizations` | Query SIH hospital admissions | `state`, `year`, `diagnosis_icd10`, `procedure` |
| `query_births` | Query SINASC live births data | `state`, `year`, `delivery_type`, `birth_weight_range` |
| `query_diseases` | Query SINAN notifiable diseases | `disease`, `state`, `year` |
| `query_vaccinations` | Query SI-PNI vaccination coverage | `vaccine`, `state`, `year` |
| `search_facilities` | Search CNES health facilities | `state`, `city`, `facility_type`, `specialty` |
| `lookup_icd10` | Look up ICD-10 code descriptions | `code` or `search_term` |
| `lookup_municipality` | Look up IBGE municipality codes | `code` or `search_term` |
| `compare_indicators` | Compare health indicators across regions | `indicator`, `regions[]`, `years[]` |

#### Resources (Read-only context)

| Resource URI | Description |
|-------------|-------------|
| `datasus://sim/schema` | SIM variable dictionary and field descriptions |
| `datasus://sih/schema` | SIH variable dictionary |
| `datasus://sinasc/schema` | SINASC variable dictionary |
| `datasus://icd10/chapters` | ICD-10 chapter listing |
| `datasus://states` | Brazilian states and IBGE codes |
| `datasus://municipalities/{uf}` | Municipalities for a given state |

#### Prompts (Interaction templates)

| Prompt | Description |
|--------|-------------|
| `epidemiological_analysis` | Template for conducting epidemiological analysis with DATASUS data |
| `mortality_report` | Template for generating mortality reports by region/cause |
| `health_indicator_comparison` | Template for comparing health indicators across regions |

---

## References

### MCP Protocol
- [MCP Specification (2025-11-25)](https://modelcontextprotocol.io/specification/2025-11-25)
- [MCP Architecture Overview](https://modelcontextprotocol.io/docs/learn/architecture)
- [MCP Transports](https://modelcontextprotocol.io/docs/concepts/transports)
- [TypeScript SDK](https://github.com/modelcontextprotocol/typescript-sdk)
- [Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Inspector](https://github.com/modelcontextprotocol/inspector)
- [Reference Servers](https://github.com/modelcontextprotocol/servers)

### DATASUS
- [DATASUS Portal](https://datasus.saude.gov.br)
- [OpenDataSUS](https://opendatasus.saude.gov.br)
- [TabNet](https://datasus.saude.gov.br/home/tabnet/)
- [FTP File Transfer](https://datasus.saude.gov.br/transferencia-de-arquivos)
- [PySUS Documentation](https://pysus.readthedocs.io/en/stable)
- [PySUS GitHub](https://github.com/AlertaDengue/PySUS)
- [healthbR DATASUS Modules](https://cran.r-project.org/web/packages/healthbR/vignettes/datasus-modules.html)
- [microdatasus (R)](https://rfsaldanha.github.io/microdatasus/)
- [datasus-dbc (Python)](https://pypi.org/project/datasus-dbc/)
- [PCDaS Data Dictionaries](https://pcdas.icict.fiocruz.br)

### Existing Health MCP Servers
- [HealthEx MCP](https://docs.healthex.io/mcp-server)
- [Medical MCP (JamesANZ)](https://github.com/JamesANZ/medical-mcp)
- [Healthcare MCP (Cicatriiz)](https://juheapi.com/mcp-servers/Cicatriiz/healthcare-mcp-public)
- [MedCalc MCP](https://playbooks.com/mcp/winninghealth/medcalcmcp)
