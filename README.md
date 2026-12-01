# ArthSaathi

An English and Hindi financial education demo that brings loan calculations, cash-flow simulations, savings records, scam checks, and family asset planning into one dashboard.

The engineering question behind ArthSaathi is simple: how can a conversational interface explain money calculations while keeping the calculations inspectable? Python tools produce the financial values, a routing pipeline selects the relevant specialist, and an optional language model can help phrase the response. The core demo runs without an API key or downloaded AI models.

**🔗 Live app:** [https://arthsaathi-demo.onrender.com/](https://arthsaathi-demo.onrender.com/)

The hosted demo uses shared fictional profiles. Free hosting can take about a minute to wake after inactivity, and demo records can reset when the service restarts.

[![Python](https://img.shields.io/badge/Python-3.12-3776AB)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-19-149ECA)](https://react.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688)](https://fastapi.tiangolo.com/)
[![SQLite](https://img.shields.io/badge/SQLite-Database-003B57)](https://www.sqlite.org/)

![ArthSaathi dashboard showing a sample loan calculation](docs/preview.jpg)

## Engineering at a Glance

- **Seven specialist functions** for loans, risk, assets, schemes, scams, legacy planning, and general money questions.
- **1,000 simulated cash-flow paths** over a 12-month horizon, with a fixed seed for repeatable scenario comparisons.
- **Integer paise for stored money** and `Decimal` arithmetic for EMI calculations, with explicit rounding.
- **Four fictional profiles**, backed by SQLite tables and SQL reporting views.
- **One deployment service** serving the built frontend and FastAPI under the same origin.
- **A working core without model services**, with optional integrations for language models, retrieval, speech, OCR, and MCP.

These are implementation details, not claims about customer adoption, prediction accuracy, or real-world financial outcomes.

## Problem Statement

Everyday financial questions often involve several disconnected tasks: calculating a loan payment, checking whether a budget can withstand a bad month, keeping track of small savings, or understanding why a message looks suspicious. An accessible interface needs to explain the assumptions behind those answers as well as display the result.

ArthSaathi explores that problem through English and Hindi interaction and a dashboard built around fictional household profiles. Its calculations and rules remain visible in Python, so the reasoning can be inspected and tested independently of any model-generated wording.

## How It Works

```mermaid
flowchart LR
    B["Browser: React + Vite"] -->|"/api requests"| A["FastAPI"]
    A <-->|"profiles, savings, chat records"| D[("SQLite")]
    A --> G["Input guard + routing pipeline"]
    G --> T["Python specialists + tools"]
    T --> C["Optional response composition"]
    C --> V["Output critic"]
    V --> A
    L["Optional chat model"] -.-> C
```

For ordinary specialist chat:

1. FastAPI validates the request and loads the selected sample profile.
2. The input guard checks configured unsafe-content and injection patterns.
3. The router selects one specialist. That specialist runs a Python tool or reads recorded facts.
4. Optional composition rephrases the draft while checking that required formatted rupee amounts remain present.
5. The output critic checks configured safety patterns and literal rupee amounts against the tool-value allowlist. The API returns the reply with agent, tool, and trace metadata.

Expense logging and local document lookup have separate shortcut paths. The seven specialists are Python functions behind a router; they are not independently trained models.

## Key Features

| Feature | What it does | Implementation |
|---|---|---|
| Talk to Saathi | Answers supported questions in English or Hindi | Specialist routing, tool-backed templates, optional model phrasing |
| Loan EMI | Calculates a monthly payment and total interest from supplied inputs | `Decimal`, paise, basis points, explicit rounding |
| Safety Net | Compares illustrative cash-flow scenarios, including a loan or larger buffer | Seeded Monte Carlo simulation |
| Gullak | Records small savings and shows their total | SQLite ledger; no bank transfer |
| My Money | Displays saved income, expenses, and recorded spending categories | Profile queries and SQL summaries |
| My Things | Summarizes recorded assets and projects values using stored trend assumptions | Integer arithmetic; no live price feed |
| Scam Shield | Scores configured warning signals and explains what matched | Weighted keyword rules |
| Schemes and Benefits | Matches sample profile criteria and lists reasons and documents | Versioned demo predicates |
| Legacy | Produces a nominee checklist and printable family asset card | Recorded assets and educational guidance |

### Example: a loan question

```text
What is the EMI for a 100000 rupee loan at 10% for 24 months?
```

The loan specialist parses the supplied values and calls the EMI tool. For these inputs, the tool returns **₹4,614.49 per month** and **₹10,747.76 total interest**. The interface displays whole-rupee summaries; the API retains paise values. Fees and other lender-specific charges are outside this calculation.

### Example: comparing a safety buffer

Run Safety Net with the same income and expenses, then increase only the buffer. Repeating identical inputs produces identical simulation results because each request uses the same seed. This makes comparisons reproducible; it does not make the simulation a forecast.

## Design Choices

| Choice | Reason | Tradeoff |
|---|---|---|
| Calculate financial values in Python | Keeps arithmetic, units, and assumptions explicit | Supported tools need structured validation and boundary tests |
| Store money in integer paise | Gives savings and spending records exact monetary units | Every API and display boundary must convert units consistently |
| Use a fixed simulation seed | Makes scenario comparisons repeatable | Results still depend on simplified, uncalibrated assumptions |
| Use SQLite for the demo | Keeps setup portable and requires no separate database service | Durable hosting and multiple replicas need a different storage design |
| Serve frontend and API together | Keeps browser calls under `/api` and simplifies deployment | The frontend must be rebuilt when its source changes |
| Preserve the prototype dashboard runtime | Retains the existing interface while connecting it to backend APIs | Global handlers and manual DOM updates create frontend maintenance debt |

## Tech Stack

| Layer | Tools | Role |
|---|---|---|
| Frontend | React, Vite, JavaScript, CSS | Dashboard, language selection, and API integration |
| Backend | Python 3.12, FastAPI, Pydantic | HTTP routes, validation, and response shaping |
| Workflow | LangGraph | Named chat stages, conditional paths, and traces |
| Storage | SQLite | Profiles, assets, spending, savings, chat records, and reporting views |
| Verification | Python `unittest`, frontend production build | Core behavior, runtime fallbacks, serving, and importer regression checks |
| Deployment | Docker, Render Blueprint configuration | Frontend build and a single Python web service |
| CI | GitHub Actions | Frontend build and Python tests on pushes and pull requests |

Exact core dependency versions are recorded in `package-lock.json` and `backend/requirements.lock.txt`.

## Demo Data

The application seeds four fictional profiles when its persona table is empty:

| Profile | Sample circumstances |
|---|---|
| Priya | Salaried teacher |
| Rajesh | Gig delivery rider |
| Kisan | Seasonal farmer with recorded land |
| Divya | Freelance writer with a disability flag |

Their stored income, spending, buffers, and assets exercise different application paths. They are synthetic examples, not a research dataset or evidence of user testing. The active schema has ten application tables and seven reporting views; see the [knowledge base](docs/KNOWLEDGE_BASE.md) and [data models](docs/DASHBOARD_MODELS.md).

## Running Locally

Use **Python 3.12**, **Node.js 22.12+ in the 22 release line or Node.js 24**, and npm. Run the commands from the project root, where `package.json` and `backend/` are located.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.lock.txt
npm.cmd ci
npm.cmd run build
$env:APP_MODE = "demo"
.\.venv\Scripts\python.exe backend\run.py
```

These commands call the environment's Python directly; PowerShell activation is optional. The `APP_MODE` setting applies to the current terminal session.

<details>
<summary><b>macOS / Linux commands</b></summary>

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.lock.txt
npm ci
npm run build
APP_MODE=demo .venv/bin/python backend/run.py
```

</details>

Open:

- **Dashboard:** [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **Health:** [http://127.0.0.1:8000/api/health](http://127.0.0.1:8000/api/health)
- **API documentation:** [http://127.0.0.1:8000/api/docs](http://127.0.0.1:8000/api/docs)

The core demo needs no API key or `.env` file. Startup creates the local SQLite database and sample profiles. In demo mode, health should report `app_mode: "demo"`, `documents_enabled: false`, and `auth_mode: "sample-profiles"`. Optional backend model services normally report `llm_on: false` and `voice_on: false`.

For frontend development, keep the backend running and use `npm.cmd run dev` in another Windows terminal (`npm run dev` on macOS/Linux). Vite proxies `/api` to port 8000.

## Checks

After installing dependencies, run these from the project root on Windows:

```powershell
npm.cmd run build
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pip check
```

The frontend build must exist before the deployment tests run. On macOS/Linux, use `npm` and `.venv/bin/python` in place of their Windows equivalents.

The suite covers core calculations and validation, persistence, demo restrictions, optional-service failure handling, production routes, and importers. These checks do not establish model quality, live microphone support, or successful hosting. The [verification report](docs/VERIFICATION.md) separates recorded checks from external checks.

## Deployment

The included `Dockerfile` builds the frontend and serves it with FastAPI. `render.yaml` describes one Docker web service with `APP_MODE=demo` and the health path `/api/health`.

Follow the [deployment guide](docs/DEPLOYMENT.md), check the provider's current plan limits, and verify the actual hosted health response after deployment. Use shared fictional profiles for a public demo. SQLite changes on an ephemeral host can disappear when the service restarts or redeploys.

The configured Free service sleeps after 15 minutes without incoming traffic and can take about a minute to wake. Its SQLite changes are also discarded when it spins down. See [Render's Free instance documentation](https://render.com/docs/free) for current limits.

## Optional Integrations

These extend the core application and require separate installation and verification:

| Capability | Components | Additional setup |
|---|---|---|
| Model-assisted phrasing | OpenAI-compatible chat endpoint; optional CrewAI | Configure an actual endpoint and model; keep credentials server-side |
| Semantic retrieval and memory | ChromaDB and an embedding endpoint | Review source documents, configure embeddings, and build the index |
| Server speech | faster-whisper and Piper | Install voice dependencies and obtain compatible model files |
| OCR | pytesseract and Tesseract | Install both the Python group and the system executable |
| MCP tools | Separate MCP server | Install the optional group and connect a client explicitly |

See [feature setup](docs/FULL_FUNCTIONAL.md) and the [retrieval runbook](RUNBOOK_GGUF.md). `backend/.env.example` documents configuration without credentials. Browser speech availability depends on the device, browser, permissions, and installed voices.

## Folder Structure

```text
ArthSaathi/
├── src/
│   ├── App.jsx                  # Dashboard markup and prototype runtime
│   ├── integration.js           # API-backed actions and response rendering
│   ├── main.jsx                 # React entry point
│   └── styles.css
├── backend/
│   ├── main.py                  # FastAPI routes and request coordination
│   ├── tools.py                 # Financial calculations and rule engines
│   ├── agents.py                # Specialist functions, routing, and critic
│   ├── graph.py                 # Chat workflow stages
│   ├── guardrails.py            # Configured input/output checks
│   ├── db.py                    # SQLite setup, queries, and writes
│   ├── serve.py                 # Built frontend and /api mounting
│   ├── run.py                   # Production process entry point
│   ├── rag.py                   # Optional retrieval and vector memory
│   ├── voice.py                 # Optional server speech
│   ├── mcp_server.py            # Optional MCP wrappers
│   ├── sql/                     # Reference schema and reporting views
│   ├── documents/               # Illustrative retrieval samples
│   ├── .env.example             # Configuration template
│   └── requirements*.txt        # Core lock and optional dependency groups
├── tests/                       # Core, runtime, serving, and importer checks
├── docs/                        # Technical documentation and preview
├── .github/workflows/ci.yml
├── package.json
├── package-lock.json
├── Dockerfile
├── render.yaml
└── THIRD_PARTY_NOTICES.md
```

Runtime databases, uploaded files, populated environment files, installed dependencies, build output, and local model weights belong outside version control.

## Known Limitations

- **Shared demo profiles:** selecting a profile or UI role does not authenticate a caller. Local OTP is a demonstration flow, and public demo mode disables it and document uploads.
- **A limited output critic:** it checks configured patterns and matching literal rupee strings. It does not verify every number, factual statement, translation, or financial assumption.
- **Simplified simulation:** the income distribution and shocks are illustrative and have not been fitted to observed household data.
- **Heuristic scam scores:** scores reflect matched rules, not measured fraud probabilities. A low score does not establish that a message is safe.
- **Sample scheme rules and educational legacy guidance:** results do not establish official eligibility, legal succession, or a right to claim an asset.
- **Recorded values:** asset trends are assumptions, and spending totals do not form a date-filtered monthly statement. The savings jar and profile safety buffer are separate records.
- **Prototype frontend structure:** the React wrapper uses global handlers, manual DOM updates, and runtime evaluation. A component refactor would improve maintainability.
- **External services are separate work:** WhatsApp/SMS delivery, government submission, DigiLocker, secure sign-in, and staffed human handoff are not connected.

For further development, the priorities are authenticated resource access and private storage for any real-user version, structured collection of ambiguous loan inputs, and gradual migration of the dashboard to React components.

## Documentation and Acknowledgments

- [Development setup](docs/SETUP.md): local installation, development servers, and mode selection.
- [Knowledge base](docs/KNOWLEDGE_BASE.md): architecture, calculations, APIs, and implementation boundaries.
- [Data models](docs/DASHBOARD_MODELS.md): screen data sources and SQL views.
- [Deployment](docs/DEPLOYMENT.md): hosting configuration and operational limits.
- [Feature setup](docs/FULL_FUNCTIONAL.md): core and optional capabilities.
- [Verification](docs/VERIFICATION.md): recorded checks and their scope.

The bundled retrieval PDFs contain illustrative text. Their filenames do not establish official SEBI or NCFE authorship. Optional models, dependencies, and fonts retain their own terms; see [third-party notices](THIRD_PARTY_NOTICES.md).

## License

A project-wide license has not yet been selected. Dependency and model licenses remain separate; no MIT or other open-source license is implied for this project.

## Maintainer

**Yash Shrivastava**

[GitHub](https://github.com/YashShrivastava4) · [LinkedIn](https://www.linkedin.com/in/yashshrivastava494) · [yash.shrivastava494@gmail.com](mailto:yash.shrivastava494@gmail.com)
