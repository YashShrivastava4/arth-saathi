# ArthSaathi project and interview knowledge base

**Project owner: Yash Shrivastava**

ArthSaathi is a financial education and planning demo for people who benefit from simple explanations, Hindi or English interaction, and guided money tools. It brings loan calculations, a savings jar, cash-flow simulations, scam checks, scheme matching, asset summaries, and family planning into one dashboard.

The important design choice is to calculate financial results in Python and use a language model only where language or intent interpretation helps. The default application can answer its supported tool questions without a paid model API. Optional model services expand phrasing, document retrieval, conversation memory, and speech.

This guide explains the actual implementation, its assumptions, and the distinctions that matter in an interview. It does not establish competition results, usage numbers, measured accuracy, or a development history.

## Reading order

For a short preparation session, read the project pitch, architecture, financial calculations, safety limitations, and interview questions. For a technical discussion, also study the request flow, database, API, optional services, and file map. Use `README.md` for setup, `docs/DEPLOYMENT.md` for hosting, and the verification report for the checks performed on the delivered version.

- [Project pitch](#project-pitch)
- [Feature behavior](#what-the-features-actually-do)
- [Architecture and files](#architecture)
- [Frontend implementation](#frontend-implementation)
- [Chat request flow](#chat-request-flow)
- [Calculations](#financial-units-and-calculations)
- [Scam scoring](#scam-scoring)
- [Schemes and legacy](#scheme-matching-and-legacy-planning)
- [Database](#database)
- [API reference](#api-reference)
- [Language model and critic](#language-model-and-composition)
- [Guardrails and privacy](#guardrails-and-privacy)
- [Retrieval and memory](#retrieval-and-conversation-memory)
- [Speech](#speech)
- [Documents and OCR](#documents-and-ocr)
- [MCP](#mcp-and-skill-registry)
- [Running and hosting](#running-and-hosting)
- [Configuration](#configuration-reference)
- [Dependencies and repository](#dependency-and-repository-boundaries)
- [Verification and demo](#verification-and-demo-practice)
- [Interview questions](#interview-questions-and-answers)

## Project pitch

### Thirty second explanation

“ArthSaathi is a financial companion demo with English and Hindi interaction. It makes common tasks such as understanding an EMI, checking cash-flow risk, saving small amounts, spotting suspicious messages, and reviewing scheme criteria easier to understand. The backend calculates financial outputs with explicit Python tools. A routing pipeline chooses a specialist, and a critic checks rupee amounts in the specialist reply against the supplied tool values. Optional language and speech models support a more conversational experience.”

### Two minute explanation

The dashboard uses React and Vite, with FastAPI providing the backend. SQLite stores sample profiles, assets, spending, savings entries, chat records, and related metadata. Seven specialist functions cover loans, risk, assets, schemes, scams, legacy planning, and general money questions.

Normal specialist chat follows an input guard, intent routing, specialist execution, optional composition, and output checking. The EMI tool uses decimal arithmetic. The cash-flow simulator uses a fixed random seed so the same inputs can be compared consistently. Scam scoring and scheme matching use inspectable rules rather than a model verdict.

LangGraph expresses the core chat workflow. Optional integrations include an OpenAI-compatible chat endpoint, CrewAI for phrasing, ChromaDB with a llama.cpp embedding endpoint for semantic retrieval, faster-whisper for transcription, and Piper for speech synthesis. The application falls back to its supported deterministic behavior when optional services are unavailable. This is an interview/demo system; real authentication, authorization, verified scheme decisions, and human support operations require further work.

## What the features actually do

| Feature | Implemented behavior | Important boundary |
| --- | --- | --- |
| Chat | Routes a question to one of seven specialists and returns reply metadata | Supported templates are narrower than open-ended financial advice |
| EMI | Calculates monthly payment and total interest from principal, rate, and tenure | Chat has explicit demo defaults; the raw calculator accepts supplied parameters |
| Safety Net | Simulates monthly cash flow and compares two possible actions | An illustrative model, not a prediction of an individual’s financial future |
| Gullak | Adds savings entries and totals them in SQLite | A ledger for the demo; no bank transfer or payment happens |
| My Money | Shows saved profile income, expense, buffer, and spending categories | Logged transactions and saved monthly expense are separate records |
| My Things | Applies recorded annual trend assumptions to assets | No market prices or live valuation feed |
| Scam Shield | Adds weighted keyword signals and returns matched reasons | A heuristic score, not a trained fraud classifier or proof of safety |
| Scheme Finder | Evaluates fixed profile predicates and returns reasons and document lists | Simplified, versioned sample rules do not establish official eligibility |
| Legacy | Produces a nominee checklist and a family asset card | Educational guidance; no legal verification or transfer of ownership |
| Learn | Shows built-in educational content | Static lessons, not a learning management system |
| Document workspace | Local upload, text extraction, optional OCR, and simple field extraction | Local demo functionality; not a secure identity verification service |
| Roles | Changes the dashboard view for citizen, manager, educator, or administrator | Selecting a role does not grant or enforce server authorization |
| Channels | Records channel metadata such as chat or voice | WhatsApp, SMS delivery, and assisted-centre integrations are not implemented transports |
| Human escalation | Returns a refusal or escalation status and guidance | No staffed ticket queue or automatic connection to a person |

## Architecture

```text
Browser
  React mount and dashboard HTML
  Global dashboard handlers
  integration.js fetch calls
       |
       | /api requests
       v
FastAPI
  Request validation and feature routes
  SQLite profile and event storage
  Guard -> Plan -> Specialist -> Compose -> Critic -> Response
                 |                 |
                 v                 v
          Deterministic tools   Optional chat endpoint and CrewAI

Optional services
  ChromaDB <-> llama.cpp embeddings <-> source documents and user memories
  faster-whisper: recorded audio -> text
  Piper: text -> WAV audio
```

The delivered frontend pins React and React DOM 19.3.1, Vite 8.3.8, and the React Vite plugin 6.3.0. The package engine accepts Node `>=22.12.0 <25`; use the supported 22 or 24 release line. The backend/container targets Python 3.12, with exact core versions in its lockfile.

The frontend and backend share one HTTP origin in the deployment configuration. During development, Vite proxies `/api` to FastAPI. This keeps the API address out of individual components and avoids configuring a separate production frontend host.

### Main responsibilities

| File | Responsibility |
| --- | --- |
| `src/main.jsx` | Creates the React root and imports the stylesheet |
| `src/App.jsx` | Holds dashboard markup and the original JavaScript runtime; mounts them once |
| `src/integration.js` | Connects dashboard actions to backend endpoints and renders returned data |
| `src/styles.css` | Layout, typography, states, responsive behavior, and visual design |
| `index.html` | Browser shell, title, metadata, and font stylesheet links |
| `vite.config.js` | React plugin and local API proxy |
| `package.json` | Frontend dependencies and run/build commands |
| `package-lock.json` | Locked frontend dependency resolution used by `npm ci` |
| `backend/main.py` | FastAPI models, endpoints, document parsing, chat coordination, and response shaping |
| `backend/serve.py` | Production wrapper mounting `/api`, legacy API paths, and the built frontend |
| `backend/run.py` | Starts one Uvicorn worker on all interfaces using the host’s `PORT` |
| `backend/config.py` | Shared loading of the optional backend `.env` file without overriding host variables |
| `backend/db.py` | SQLite schema, initial sample data, queries, writes, and view access |
| `backend/tools.py` | EMI, simulation, asset projection, scheme rules, scam scoring, and family card |
| `backend/agents.py` | Seven specialists, routing, optional phrasing, and the critic |
| `backend/graph.py` | Chat state, pipeline stages, conditional paths, and traces |
| `backend/guardrails.py` | Input patterns, prompt boundaries, output patterns, and memory text cleaning |
| `backend/llm.py` | Shared OpenAI-compatible chat client and optional CrewAI LLM handle |
| `backend/rag.py` | Document parsing for indexing, embeddings, retrieval, and vector memory |
| `backend/voice.py` | Optional CPU transcription and Piper WAV synthesis |
| `backend/voice-check.py` | Optional local dependency/model download and speech checks |
| `backend/skills.py` | Descriptive registry mapping public skills to specialists and tools |
| `backend/mcp_server.py` | Optional MCP wrappers around existing tools and retrieval |
| `backend/sql/schema.sql` | Reference SQL schema; runtime setup is controlled by `db.py` |
| `backend/sql/views.sql` | Seven read-only financial and audit views |
| `backend/documents/` | Small sample documents for retrieval; not a live regulatory feed |
| `backend/seed_from_csv.py` | Optional bulk sample-data import from the documented CSV shape |
| `backend/seed_synthetic.py` | Optional import of a separately supplied synthetic-persona JSON file |
| `backend/.env.example` | Configuration template without credentials |
| `backend/requirements*.txt` | Core pins/lock and optional dependency groups |
| `tests/` | Core, optional-runtime failure, and production-serving regression tests |
| `Dockerfile` | Frontend build stage and non-root Python runtime stage |
| `render.yaml` | One Render Free Docker service and demo-mode health configuration |
| `.github/workflows/ci.yml` | Frontend build and Python tests on pushes and pull requests |
| `.gitignore`, `.dockerignore` | Keep local/private/generated material out of Git and the image |
| `docs/SETUP.md` | Local installation, development servers, mode selection, and checks |
| `THIRD_PARTY_NOTICES.md` | External dependency/model/font boundaries and project license status |

Do not run the seed utilities as part of normal startup. The default four personas are seeded by `db.init_db()`. The optional import scripts expect input datasets that are not required by the application.

## Frontend implementation

### React wrapper and dashboard runtime

`App.jsx` is a wrapper around a dashboard prototype. A `markup` string contains the HTML, and a `runtime` string defines its interactive JavaScript. React injects the HTML with `dangerouslySetInnerHTML`. Once the `convo` element exists, the boot function evaluates the runtime globally, dispatches a load event, and calls `installIntegration()`.

The boot process uses a ref to prevent repeated installation. Many buttons use inline handler names such as `runStress()` or `checkScam()`. The integration layer replaces corresponding functions on `window` with API-backed implementations. This is why changing `window.runStress` updates existing button behavior without rewriting the markup.

This structure preserved the prototype’s design and made backend integration straightforward. It also creates technical debt: handler names, element IDs, DOM structure, and installation order are coupled. A future component refactor should move a screen at a time to React state and event props, with behavior checks around each migration. A strict Content Security Policy would also need the inline handlers and runtime evaluation removed or redesigned.

### Browser state

The selected persona and local demo login information use `localStorage`. They are convenience state, not a secure session. `getUser()` chooses the explicit window override, stored selection, stored demo user, or default persona 3. The dashboard fetches the selected user’s data from the API.

Money is transported in paise. `fmtRupees` formats it for display using Indian digit grouping. Display values may be rounded to whole rupees; the API and database retain integer paise.

The interface supports English and Hindi. The language attribute and runtime language state drive labels, backend requests, and speech. Lists of other language names in model helper code do not mean those languages are supported throughout the product.

### Main screens and actions

- **Talk to Saathi:** typed chat, suggested questions, voice input, computed-value badges, and citations.
- **My Money:** profile totals, category spending, daily surplus display, and savings jar.
- **Safety Net:** editable scenario inputs, loan toggle, simulation result, and action comparison.
- **Schemes and Benefits:** per-profile sample eligibility, reasons, and document readiness checklist.
- **Scam Shield:** SMS text, heuristic verdict, warning, and saved alerts.
- **Learn:** short static lessons and read-aloud controls.
- **My Things:** recorded asset values and one-year projections.
- **Legacy:** checklist, illustrative survivor flow, and printable family card.
- **Profile and Safety:** setup, language/accessibility choices, and local document workspace.

`integration.js` escapes ordinary user text before inserting it into HTML. Any future HTML rendering must continue to escape dynamic profile, document, and asset values. Trusted-looking UI badges are presentation; server controls determine whether an action is actually authorized.

## Chat request flow

1. The browser sends `user_id`, `text`, `language`, and `channel` to `/chat`.
2. FastAPI validates the request and loads the selected profile.
3. The input guard checks obvious distress, injection, and unsafe-finance patterns.
4. The chat coordinator considers special local operations, including explicit expense logging and document-field lookup.
5. Ordinary specialist chat enters the routing pipeline. A saved rolling summary is included when the user asks about previous or personal information; optional vector recall can add relevant notes for that user.
6. The router selects a specialist. Recognized keywords take priority. An optional LLM can classify otherwise general messages, with a validated specialist name and deterministic fallback.
7. The specialist runs the relevant Python tool or reads available facts, then returns a draft, tool names, allowed rupee values, and citations.
8. Optional composition rephrases the draft. It is accepted only when required formatted rupee amounts remain present.
9. The critic checks the reply against allowed literal rupee strings and output safety patterns. The pipeline either returns the answer or returns refusal/handoff guidance.
10. The API applies selected-language handling, adds skill metadata, records the conversation, updates the rolling summary, and attempts optional vector memory storage.
11. The browser renders the response. A transcription request uses the same chat endpoint after converting speech to text.

Logging failures are handled separately so an unavailable audit or vector-memory write does not prevent the core response. This improves demo continuity but requires real logging and monitoring before relying on an audit trail operationally.

### Seven specialists

| Agent key | Main trigger | Data and tools |
| --- | --- | --- |
| `advisor` | Loan, EMI, borrowing, guaranteed-return claims | `compute_emi`, optional document facts |
| `risk` | Money lasting, survival, stress, bad-season questions | Saved income/expense/buffer and `monte_carlo` |
| `asset` | Assets, portfolio, gold, land, value | Recorded assets and `asset_insight` |
| `scheme` | Schemes, subsidy, pension, eligibility | Profile and `check_schemes` |
| `scam` | OTP, suspicious links, KYC, fraud | `scam_check`, optional document facts |
| `legacy` | Nominee, inheritance, will, family planning | Profile and `legacy_plan` |
| `general` | Greetings and other questions | Curated replies, optional retrieval, optional chat LLM |

Routing uses ordered rules, so the first matching topic matters. A message that mentions multiple topics is handled by one specialist in a single run. These are ordinary Python specialist functions with optional CrewAI phrasing agents; they are not seven independently trained models.

### Chat response fields

Typical responses contain `reply`, `citations`, `computed_numbers`, `status`, `agent`, `tool_calls`, `trace`, `language`, and sometimes `skill`. Status is typically `delivered`, `refused`, or `escalated`. A normal trace names the stages and chosen agent. Expense/document shortcuts have their own metadata and should not be described as taking every graph stage.

## Financial units and calculations

### Paise and basis points

One rupee is 100 paise. `5000000` paise means ₹50,000. One percentage point is 100 basis points, so `1200` basis points means 12% annual interest. Annual asset trends use the same basis-point unit.

Integer money storage avoids accumulating binary floating-point representation errors in a ledger. Calculations still choose a rounding rule explicitly. The EMI uses `Decimal`; the simulation deliberately works with floating-point estimates because it models uncertainty rather than a bank settlement.

### EMI

For principal `P` in paise, annual rate `b` in basis points, and `n` monthly installments:

```text
r = b / 120000
EMI = P / n                                when r = 0
EMI = P * r * (1 + r)^n / ((1 + r)^n - 1)   otherwise
```

The monthly payment is rounded to one paise with `ROUND_HALF_UP`. For a positive rate, total interest is the non-negative result of `rounded_monthly_payment * n - principal`; at zero rate, total interest is exactly zero. The result includes the input principal, rate, tenure, EMI, and interest. It is not a complete bank amortization schedule: fees, insurance, prepayment, late payments, and a final-payment adjustment are outside this calculation.

The loan specialist parses rupee amounts, `Rs`/`₹`/`INR` prefixes, lakh/crore expressions, decimal percentage rates, and whole month/year durations. It excludes rates and durations while finding the principal. Missing inputs use clearly labeled sample defaults: ₹50,000, 12% annual interest, and 12 months. This is a regular-expression parser, so complex or ambiguous language still needs a structured form. Chat accepts a narrower supported range than the raw tool: principal up to `10^12` paise, annual rate up to 100%, and one to 600 months. The raw API accepts principal up to `9 × 10^14` paise, rate up to 100,000 basis points, and one to 1,200 months. Use `/compute/emi` when exact structured inputs are required. The dashboard sample uses its stated 14% rate; chat uses 12% only when the user omits a rate, so compare results only with matching inputs.

### Cash flow Monte Carlo simulation

The default simulator runs 1,000 paths across 12 months with seed 42. Each month adds income multiplied by a uniform factor between 0.6 and 1.2 and subtracts monthly expenses. There is a 10% chance of an additional loss equal to the nominal monthly income. A path fails when balance becomes negative.

Outputs include:

- `p_ruin`: fraction of paths that fail before the horizon, rounded to three decimals.
- `months_survivable`: median number of months survived in the simulated paths.
- `histogram`: counts indexed by completed months, including the full-horizon bin.
- `top_action`: a simple comparison of baseline risk with spending reduced by 10%.

The stress endpoint also returns five histogram buckets for 0–2, 3–5, 6–8, 9–11, and all 12 completed months, whether loan EMI was added, and a recommendation comparison. The survival value is a median within the 12-month horizon, not a claim about how long the buffer alone lasts. It considers increasing the buffer toward approximately two months of expenses, rounded in ₹500 increments with a ₹500 minimum, and reducing spending by about 10%. It selects the candidate with lower simulated ruin probability and suppresses an action if the improvement is too small.

The what-if inputs affect that request only. A loan EMI is added to monthly expense for comparison. Editing the simulator does not update the saved profile.

The model does not fit observed income distributions, account for inflation, model correlated shocks, learn different distributions by profession, or estimate confidence intervals. `income_pattern` describes personas but does not change this simulation’s distribution. A request-local random generator keeps seeded runs independent of concurrent requests. A fixed seed aids repeatability; it does not validate the assumptions or make the result a forecast.

### Assets

For each asset:

```text
projected_value_paise = value_paise + value_paise * trend_bps // 10000
```

The tool returns recorded and projected values and a short insight about the asset with the highest trend. Trends are sample assumptions, not prices fetched from an exchange, valuation service, or forecasting model. Projection uses integer arithmetic, so fractional paise are truncated by the implemented expression.

### Money and savings

`/money/plan` reads saved profile totals and sums spending transactions by category. The frontend’s displayed daily surplus is approximately `(monthly_income - monthly_expense) / 30`, bounded at zero. This is a simple budgeting display rather than a personalized safe-spending guarantee.

The Gullak balance is the sum of `gullak.amount_paise` rows for a user. Adding to Gullak records a ledger entry; it does not debit an account. The visual jar goal is ₹8,000. The jar balance and `personas.buffer_paise` are separate concepts, so a saving entry does not automatically change the simulation’s saved buffer.

The expense shortcut recognizes an explicit English spending sentence with a verb, amount, and category, such as “I spent 500 rupees on food.” It rejects questions, negations, and future/conditional plans before adding a transaction. It uses Decimal for paise conversion. It is not a general natural-language accounting engine, and it does not automatically reconcile the profile’s monthly expense with the sum of all transaction rows. Transactions have no accounting-period field in the current runtime schema, so category totals are not a date-filtered monthly statement.

## Scam scoring

`scam_check` checks whether any keyword in each signal bucket occurs. A bucket contributes once even if several of its keywords match.

| Bucket | Points | Examples of signals |
| --- | --- | --- |
| Link | 40 | `http`, `www`, shortened-link markers |
| Secret | 30 | OTP, PIN, CVV, password, corresponding Hindi terms |
| Prize | 20 | Lottery, reward, winning/prize terms |
| Threat | 30 | Blocking, suspension, KYC, expiry terms |
| Urgency | 20 | Urgent, immediately, hurry, corresponding Hindi terms |
| Digit run | 10 | A regex span of 6 to 12 consecutive digits; longer digit strings can also match a span |

The total is capped at 100. A score of at least 60 produces `scam`; at least 30 produces `suspicious`; lower scores produce `safe`. The response includes matched reasons and a ready-written warning in English or Hindi. Scam results use a refused status for the scam verdict and are saved separately for the alerts feed.

The score is a sum of rules, not a probability or measured confidence. A legitimate OTP notification can match; a cleverly worded scam can avoid the keywords. A low score should therefore be interpreted as “few configured signals matched,” not proof that clicking or paying is safe. Earlier comments mention broader multilingual coverage, but the working interface, warning dictionaries, and main signal content support English and Hindi.

## Scheme matching and legacy planning

### Sample scheme predicates

The scheme engine loops over a list of named rules. Each includes a predicate, document list, rule version, and positive/negative reason.

| Scheme label in code | Simplified rule used by the demo |
| --- | --- |
| PM-KISAN | Positive land area, farmer category, and not marked taxpayer |
| Disability Pension NSAP | Disability flag is true |
| e-Shram card | Gig/farmer/self-employed category and not marked taxpayer |
| Atal Pension Yojana APY | Not marked taxpayer; the explanation explicitly assumes the relevant age range |
| PMSBY accident cover | Always matches the demo predicate |

The runtime profile does not capture every condition needed by these programs. Rules have 2024 version identifiers and must be reviewed against the official program before real use. The application does not verify land title, disability certification, age, income eligibility, bank enrollment, exclusions, or benefit receipt. Document checklists are preparation aids. Checking every box does not submit an application to a government service.

### Legacy checklist and family card

`legacy_plan` gives standard nominee and document-organization steps, adding a will-related step when land is recorded. `family_card` lists recorded assets, their values, category-specific claim guidance, suggested documents, and universal family steps. It totals the recorded values and provides a printable card.

Categories include investment, gold, land, vehicle, livestock, equipment, electronics, and inventory, with a default route for unknown categories. These are fixed educational text. Legal succession depends on the asset, institution, jurisdiction, title, nominee, and circumstances; the card does not certify an heir, create a will, or establish a right to claim. The visual survivor flow is illustrative rather than identity verification.

## Database

SQLite is the active database. `db.init_db()` creates ten application tables and seven views and seeds the four default personas only when the persona table is empty. It adds a few later columns with idempotent migration attempts. Unknown users return a 404 rather than another persona’s profile. Connections set a busy timeout to reduce short lock-contention failures. It is appropriate for a single-process demo; moving to another database requires deliberate schema and query work.

### Runtime tables

| Table | Main columns and purpose |
| --- | --- |
| `personas` | `user_id` primary key; name, occupation/persona, income pattern, income/expense/buffer in paise, dependents, land acres, category, taxpayer/disability flags, language |
| `assets` | User ID, name, category, current value in paise, annual trend in basis points |
| `transactions` | Incrementing ID, user ID, category, amount in paise |
| `gullak` | Incrementing ID, user ID, amount in paise, note |
| `scam_checks` | User ID, SMS text, risk score, verdict, language, status, creation time |
| `chat_messages` | User ID, role, text, agent, serialized tool calls/citations, critic status/reason, language, channel, creation time |
| `auth_identities` | Identity ID, user ID, provider label, unique identifier, verified flag, creation time |
| `auth_otps` | Identifier, generated code, expiry, consumed flag, creation time |
| `user_contexts` | One rolling summary per user, last agent/channel, update time |
| `user_documents` | Document ID and user ID; type, filename, stored path, MIME type, status, extracted text/fields, creation time |

Assets and several user-related tables use user IDs without the fully enforced relational constraints found in a production design. The reference SQL file is a faithful snapshot of the current runtime tables; startup still uses `db.py`, and schema equivalence is covered by a regression test. The project does not contain a tested automatic PostgreSQL migration.

### Default personas

All amounts in this table are rupees for readability. Code and storage use paise.

| ID | Persona | Monthly income | Monthly expense | Buffer | Distinguishing sample data |
| --- | --- | ---: | ---: | ---: | --- |
| 1 | Priya, salaried teacher | 48,000 | 36,000 | 2,20,000 | Stable, taxpayer, two dependents, Hindi |
| 2 | Rajesh, gig delivery rider | 28,000 | 24,000 | 15,000 | Volatile, gig worker, two dependents, Hindi |
| 3 | Kisan, seasonal farmer | 15,000 | 12,000 | 20,000 | Seasonal, three acres, four dependents, Hindi |
| 4 | Divya, freelance writer with low vision | 18,000 | 14,000 | 40,000 | Irregular, self-employed, disability flag, English |

The frontend defaults to Kisan. These personas demonstrate different recorded circumstances; their names are sample data, not project ownership attribution. Existing positive asset trends and saving entries are synthetic examples.

### Views

`ensure_views()` installs `sql/views.sql` during database initialization, rather than dropping/rebuilding the views for every read. `query_view()` only accepts a fixed allowlist of view names and parameterizes the user filter.

- `v_financial_health`: saved profile values, surplus, Gullak balance, buffer months, and savings rate.
- `v_spending_breakdown`: category totals and share of recorded spending.
- `v_asset_summary`: asset count and current/projected aggregate value.
- `v_scam_alerts`: warning feed with SMS preview.
- `v_chat_audit`: chat metadata and preview.
- `v_admin_fraud_trends`: counts and mean score grouped by scam verdict.
- `v_admin_critic_stats`: assistant-message counts grouped by critic status.

Views compute summaries over stored records. They do not train a fraud detector, validate a scheme, or recreate the Monte Carlo model. SQL `NULLIF` prevents division by zero for ratio displays.

## API reference

Paths below are the backend paths. Browser calls use the `/api` prefix. Interactive OpenAPI documentation is available from the running API’s `/docs` endpoint.

| Method | Path | Inputs | Purpose |
| --- | --- | --- | --- |
| GET | `/health` | None | Service state and optional capability status |
| GET | `/personas` | None | Available sample profiles |
| POST | `/chat` | `user_id`, `text`, `language`, `channel` | Main conversation flow |
| POST | `/agent/{agent_name}` | `user_id`, `text`, `language` | Explicit specialist call; valid keys are listed above |
| GET | `/context` | `user_id` | Stored rolling context |
| GET | `/chat/history` | `user_id`, optional `limit` | Recent audit records |
| POST | `/auth/start` | `identifier`, optional `provider` | Local demo OTP creation |
| POST | `/auth/verify` | `identifier`, `otp`, optional `name`/`provider` | Local demo identity/profile selection |
| POST | `/auth/logout` | None | Returns success; browser clears its local state |
| GET | `/skills` | None | Public skill metadata |
| GET | `/skills/route` | `q` | Shows which skill would handle a message |
| POST | `/compute/emi` | `principal_paise`, `annual_rate_bps`, `months` | Structured EMI calculation |
| GET | `/risk/stress` | `user_id`; optional loan EMI and scenario overrides | Runs the cash-flow simulation |
| GET | `/rag/search` | `q`, optional `k` | Document retrieval results |
| POST | `/documents/upload` | Multipart `user_id`, `doc_type`, `file` | Local document ingestion |
| GET | `/documents` | `user_id` | Active document metadata |
| DELETE | `/documents/{doc_id}` | `user_id` | Marks a document removed and deletes its stored file |
| POST | `/voice/transcribe` | Multipart `audio`, `language` | Audio to text |
| POST | `/voice/speak` | `text`, `language` | Text to WAV response |
| GET | `/assets` | `user_id` | Asset projection and insight |
| GET | `/legacy` | `user_id` | Nominee/legacy checklist |
| GET | `/legacy/card` | `user_id` | Family card |
| GET | `/scheme/eligible` | `user_id` | Sample eligibility results and reasons |
| POST | `/scam/check` | `user_id`, `sms_text`, `language` | Scores and logs a suspicious message |
| GET | `/scam/alerts` | `user_id`, optional `limit` | Recent scam-check history |
| GET | `/money/plan` | `user_id` | Saved monthly values and category allocations |
| GET | `/gullak` | `user_id` | Savings balance and entries |
| POST | `/gullak` | `user_id`, `amount_paise`, optional `note` | Adds a saving |
| GET | `/admin/analytics` | None | Aggregate fraud and critic statistics |
| GET | `/admin/view/{view_name}` | Optional `user_id` | A whitelisted SQL view |

Core request limits include positive user IDs; chat/direct-agent text up to 4,000 characters; scam text up to 8,000 characters; speech text up to 2,000 characters; and savings notes up to 300 characters. Unknown users return 404, invalid request models return 422, disabled local-only operations return 403, and oversized files return 413. Request constraints and error responses are defined by the delivered Pydantic models and route checks. Do not infer that a query’s `user_id` proves the caller’s identity. The OpenAPI schema is the precise machine-readable contract for the running version.

### Example requests

```json
{"user_id":3,"text":"What is the EMI for a 50000 loan?","language":"en","channel":"chat"}
```

```json
{"principal_paise":5000000,"annual_rate_bps":1200,"months":12}
```

```json
{"user_id":3,"amount_paise":5000,"note":"Sample saving"}
```

The last example records ₹50, not ₹5,000. Unit conversion is a common integration mistake.

## Language model and composition

`llm.py` owns a reusable HTTP client. It reads `LLM_BASE_URL`, `LLM_MODEL`, and optional `LLM_API_KEY`. It appends `/chat/completions` to the configured base. With no configured base/model, calls return an empty string and callers choose their fallback.

The raw request uses a system message and a user message, temperature zero, and an output-token limit. `guardrails.fortify()` adds the fixed app identity, boundaries around session data, and instructions to treat runtime content as untrusted data.

When CrewAI is installed and a model is configured, the composition layer lazily builds role/goal/backstory agents. Those agents rephrase drafts; deterministic tools already produced the financial values. `allow_delegation=False` and `max_iter=1` keep the task narrow. Exceptions fall back to the original reply.

The model can help select a specialist for a message that does not match the keyword router, respond to general conversation, translate some replies, or optionally summarize context. It is not used to produce EMI arithmetic or determine the rule engine’s eligibility flags. Configuring an external model can send the included request context to that provider; a local model is an alternative.

### Critic scope

The critic builds an allowlist of formatted rupee strings from `computed_numbers`, then scans the reply for literal amounts matching `₹`, optional whitespace, digits/commas, and optional decimals. An unlisted matching amount causes refusal. It also uses output safety patterns and distress checks.

This is a useful, inspectable provenance check with a deliberately narrow scope. It does not prove that a tool’s inputs or assumptions were appropriate. It does not verify every percentage, date, claim, spelling of “rupees,” translated number, or amount rendered in a different form. A citation does not itself prove a claim. The composition presence check also does not establish that the whole sentence preserves meaning. Language handling can also happen after the graph critic, so that graph result must not be described as validation of every later transformation. Financial quality still depends on tool tests, input validation, controlled templates, and honest UI wording.

The guaranteed-return question now returns a direct caution about promised returns, without creating an unsafe fabricated draft. Separate regression tests exercise the critic with untraceable rupee values. A cautionary response and a critic refusal are different outcomes.

## Guardrails and privacy

Input scans use English, Hindi, and some Hinglish regular expressions for obvious prompt injection, unsafe finance, and distress. Guards run before expense/document shortcuts and direct specialist execution, as well as in the graph. A blocked message returns a localized canned response. This is rule-based defense and can miss obfuscated or novel attacks. The prompt boundary is an instruction to the model, not an isolation mechanism.

Output scans look for known prompt-leak markers and identity-change patterns. Memory sanitization replaces flagged unsafe/injection text with a note and replaces angle brackets. Sanitizing text does not provide access control, encryption, or a guarantee against stored prompt injection.

The local OTP flow uses a six-digit code generated with `secrets`, valid for ten minutes by default. Issuing a new code consumes previous codes for that identifier, and successful verification consumes the matching code. Identifiers are normalized to lowercase and whitespace is trimmed. The code is returned to the browser for demo use. It has no SMS/email delivery, Google OAuth, or real server session. Local storage, a persona dropdown, and a `user_id` parameter do not prevent other callers from requesting the same data. With `APP_MODE=demo`, signup/OTP start and verification and document upload/list/delete return 403. The deployment uses that mode. Local mode preserves the original local demo features. An unknown mode also disables those local-only features. Shared sample-data chat, savings, and audit records remain visible to visitors; this mode is not a private multi-user service.

Before handling real users, the application needs authenticated server sessions, per-resource authorization, role enforcement, private storage, encryption/backups appropriate to the data, abuse controls, a reviewed retention policy, and operational monitoring. These are separate product requirements, not features implied by adding HTTPS to a demo.

## Retrieval and conversation memory

### Document retrieval

The semantic retrieval path uses a llama.cpp-compatible embeddings endpoint, defaulting to `http://127.0.0.1:8080/v1/embeddings`, and the `nomic-embed-text-v1.5` model identifier. Index text receives the `search_document:` prefix and queries receive `search_query:`.

`python rag.py build` reads PDFs recursively under `backend/documents`. It extracts selectable PDF text page by page. It also reads non-README TXT/Markdown files; Markdown sections become source sections. Text is split into approximately 800-character pieces with a 150-character overlap. Pieces shorter than 40 characters are skipped.

The vector index is the Chroma collection `regdocs`. Stored metadata includes a source label, filename, and page/section number. Search results include text, a source/page citation, and a score calculated as `1 / (1 + distance)`. This score is a transformed retrieval distance, not calibrated answer confidence. General money answers apply an additional minimum-score threshold of 0.58 and summarize a suitable top passage. This is a configured heuristic, not an evaluated accuracy guarantee.

The included PDFs are small sample educational documents with SEBI/NCFE-style filenames. They must not be represented as downloaded official publications or a complete legal/financial corpus. Source labels come from filenames, not authenticity verification. Real deployment content needs reviewed documents, accurate attribution, permissions, and updates.

### Short and long memory

SQLite `user_contexts` stores a compact rolling summary per user. The deterministic summary keeps a truncated record of the user’s question and selected agent. Optional LLM summarization is enabled only by its configuration flag. Saved context is brought into replies when personal/past-information cues are detected.

The optional `user_memory` Chroma collection stores short conversation summaries with a user ID and timestamp. Recall embeds a new query and applies a metadata filter for the selected user. This separates retrieval records logically, but the API still needs real authentication to establish who is allowed to choose that user ID.

SQLite and vector memory serve different purposes: one is a recent compact record, the other can retrieve semantically related past notes. Vector memory is optional and does not replace the relational source of financial facts.

## Speech

The server speech path uses faster-whisper on CPU with `int8` compute and a configurable Whisper model. It can decode browser audio through its audio dependencies. The browser captures a clip with `getUserMedia` and `MediaRecorder`, posts it to `/voice/transcribe`, then sends returned text through ordinary chat. HTTPS or a trusted local browser context and microphone permission are needed for capture.

Piper loads an ONNX voice and synthesizes a WAV file. English and Hindi voice stems and the model directory are configurable. Models are loaded lazily and cached with locks. The TTS route returns the file and schedules temporary-folder removal after transmission.

Whisper may download model weights on first use unless they are already cached. “Open source” and “runs locally” do not mean that first-time model setup needs no network or storage. Once model files and dependencies are present, inference can run on the host. CPU speed depends on the hardware and model choice; no real-time performance benchmark is claimed.

Browser speech capabilities can provide a lightweight fallback where configured in the delivered frontend. Browser availability, voices, language support, and any browser-vendor speech processing vary. Do not call such a fallback guaranteed offline speech.

## Documents and OCR

In local mode, the document workspace accepts configured types such as Aadhaar, PAN, property registry, passport, and bank statement, with PDF/PNG/JPEG content types. Each upload uses a unique stored filename and is cataloged in `user_documents`. Document and audio requests are limited to 10 MiB. The document limit bounds bytes, not OCR processing time or PDF page count.

Text-based PDFs use `pdfplumber`. Images and scanned PDFs can use `pytesseract` when the Tesseract executable and supporting packages are installed. Windows can use `TESSERACT_CMD`; a hosted Linux environment needs the binary installed in its image. OCR availability is separate from Python package availability.

Field extraction uses heuristics: a 12-digit Aadhaar-like pattern, a PAN-shaped pattern, and labeled bank statement values such as closing balance, total credits, and total debits. An Aadhaar-shaped result is not a checksum or government identity verification. Matching “salary” or “credits” on a statement does not reliably establish a monthly total or statement period.

Bank-summary fields can update known profile income/expense/buffer columns. The profile-update allowlist excludes identity numbers. Extracted identity text remains in the document record and can be returned by the local document lookup flow, which is another reason real documents must stay out of a public demo.

Removing a document marks it removed and deletes the stored file. A production privacy workflow would also need to consider retained extracted text, logs, summaries, backups, and any external model requests.

## MCP and skill registry

The Model Context Protocol server is optional and separate from the web app’s normal HTTP routes. It uses `FastMCP` and exposes `available_tools`, `available_skills`, `emi`, `schemes`, `search_facts`, `parivar_patra`, and `check_scam`.

The wrappers reuse the same tool functions rather than maintaining a second calculation implementation. Listing the internal tool registry does not automatically expose every listed function as an independently registered MCP endpoint. The MCP process must be started and connected explicitly; normal Docker web deployment does not publish it as an authenticated public service.

`skills.py` describes seven user-facing capabilities, example questions, tool names, and possible channel labels. These descriptions help discovery. A channel listed in metadata does not implement WhatsApp, SMS, or another transport.

## Running and hosting

The root README contains the exact supported installation commands and the deployment guide contains the Render Free Docker workflow. `docs/SETUP.md` expands the local installation, development workflow, and mode selection. Use the locked frontend packages and the backend lock file. Python 3.12 and Node 22 are the container’s selected runtimes; local Node must satisfy `>=22.12.0 <25`, with release line 22 or 24 recommended. Optional dependency groups are installed only for the capabilities they support.

The hosted app serves the built `dist` frontend and backend together. The container listens on the platform-required port and binds to all interfaces. Runtime data belongs in the configured writable data directory, not in the Git repository. A single worker avoids treating one SQLite file and in-process model caches as a multi-instance database architecture. The free service has 512 MB RAM, so the standard image leaves Whisper, Piper, ChromaDB, CrewAI, OCR, and MCP out. Browser speech is the lightweight option; API-key language model configuration is optional.

Free hosting can sleep, restart, or discard ephemeral disk. A working deployment does not imply durable storage, an uptime commitment, or free unlimited model inference. Use synthetic data for the free interview demo and follow the deployment guide’s current storage and restart notes.

## Configuration reference

Host environment variables take precedence over `backend/.env`. `config.py` loads that optional file with `python-dotenv`, preserving quoted values. Copy the example, then fill actual values rather than committing secrets.

| Variable | Purpose and default behavior |
| --- | --- |
| `APP_MODE` | `local` preserves local demo OTP/documents; `demo` disables them. The container sets `demo`; an unknown value also restricts those features |
| `PORT` | Port used by `backend/run.py`; defaults to 8000 and is overridden by the host where provided |
| `DATABASE_PATH` | SQLite file path; local default is `backend/arthsaathi.db`, container default is `/app/data/arthsaathi.db` |
| `UPLOAD_DIR` | Local upload directory; container uses `/app/data/uploads` |
| `CHROMA_DIR` | Optional persistent vector-store directory; container uses `/app/data/chroma_db` |
| `STATIC_DIR` | Built frontend directory; defaults to project `dist`, container uses `/app/dist` |
| `CORS_ORIGINS` | Comma-separated allowed browser origins; local Vite origins are the defaults |
| `LLM_BASE_URL`, `LLM_MODEL` | Optional OpenAI-compatible model endpoint and actual model identifier; empty disables model calls |
| `LLM_API_KEY` | Optional model credential, kept server-side |
| `LLM_TIMEOUT` | HTTP chat timeout in seconds, default 30 |
| `CONTEXT_LLM_SUMMARY` | Optional LLM context summarization; disabled by default |
| `LLAMACPP_EMBED_URL` | Optional embeddings URL, default `http://127.0.0.1:8080/v1/embeddings` |
| `LLAMACPP_EMBED_MODEL` | Model field for embeddings, default `nomic-embed-text-v1.5` |
| `WHISPER_MODEL` | Optional transcription model name, default `small` |
| `PIPER_VOICES_DIR` | Optional ONNX directory, default `backend/voices` |
| `PIPER_EN_VOICE`, `PIPER_HI_VOICE` | Voice stems; defaults `en_US-lessac-low` and `hi_IN-pratham-medium` |
| `TESSERACT_CMD` | Optional path to the OCR executable |
| `LANGCHAIN_TRACING_V2`, `LANGSMITH_TRACING` | Disabled in the deployment configuration |

`window.ARTHSAATHI_API` can override the browser API base when explicitly configured before application load. `window.ARTHSAATHI_USER` can override the selected sample user. Neither is a secret or an authorization boundary.

## Dependency and repository boundaries

`backend/requirements.txt` pins direct core dependencies, and `requirements.lock.txt` records the resolved base environment. LangGraph and PDF text extraction are included in that environment. `requirements-agents.txt`, `requirements-rag.txt`, `requirements-voice.txt`, `requirements-mcp.txt`, and `requirements-ocr.txt` describe optional groups with bounded version ranges. Installing all extras together is a separate compatibility exercise; the base test result is not proof of every optional combination.

The Docker image builds the frontend in a Node stage and copies its generated `dist` into a Python runtime stage. It runs as an unprivileged user and uses one Uvicorn worker. `.dockerignore` excludes runtime files and large local models. `.gitignore` keeps environment files, databases and sidecar files, uploads, caches, virtual environments, node_modules, build output, and model binaries out of a normal Git add.

The handover ZIP retains the supplied local Piper models for transfer, while Git/Docker omit them. Optional voice setup can restore supported default models on a new machine. Model redistribution and use follow the applicable model licenses; changing the project attribution does not change third-party rights.

The project repository is [YashShrivastava4/arth-saathi](https://github.com/YashShrivastava4/arth-saathi). Maintainer and contact details are listed in the root README. Commit source, tests, documentation, deployment configuration, and both dependency lockfiles; keep local databases, uploads, populated environment files, installed dependencies, and model weights out of new commits. GitHub Actions builds the frontend and runs Python tests after pushes and pull requests; confirm the actual workflow result on the repository.

## Verification and demo practice

### Useful checks

The delivered verification report records actual build/test results and any environment limitations. `tests/test_core.py` covers persistence, validation, expense writes, guards, OTP, seeded simulations, demo restrictions, and uploads. `tests/test_runtime.py` covers loan parsing, critic behavior, retrieval failure recovery, chunking, and voice cleanup. `tests/test_deployment.py` exercises the production API mount, built assets, legacy paths, error paths, and feature endpoints with isolated test state. Unit tests should use a temporary database, avoid cloud calls, and check behavior that matters: known EMI cases, invalid inputs, deterministic simulation, user lookup, safe document handling, demo restrictions, graph traces, and graceful optional-service failure.

`npm run build` checks that Vite can produce the frontend bundle. It does not prove that every browser interaction or microphone works. Backend tests that pass with optional services absent do not prove model quality or external-provider availability. A successful container build and a hosted URL are also separate checks. Docker image execution and a live hosted deployment require their own checks even when local tests and Linux dependency resolution succeed.

### Five minute demo sequence

1. Open the app and choose one of the sample personas. Explain that the data is synthetic.
2. Show monthly income/expense and the recorded savings jar. Add a small sample saving and refresh to show persistence within the current runtime.
3. Ask for a ₹50,000 EMI. Read the rate and tenure assumptions before discussing the result.
4. Open Safety Net, run the baseline, and toggle the sample loan or change the buffer. Explain the distribution assumptions and fixed seed.
5. Paste a suspicious OTP/KYC link message. Show the matched rules rather than presenting the score as a probability.
6. Show scheme reasons for the farmer and explain which real eligibility fields the demo does not collect.
7. Run the guaranteed-return example to show the direct risk warning. Explain that separate tests demonstrate refusal of untraceable rupee amounts; describe the narrow check accurately.
8. Show the family card and explain that it organizes recorded facts and suggested next steps.
9. If optional voice/retrieval services are configured and checked beforehand, demonstrate them. Otherwise demonstrate typing and explain the extension points.

### Troubleshooting

| Symptom | What to inspect |
| --- | --- |
| App appears but data requests fail | API health, `/api` routing, server logs, and whether a production bundle is served by the configured backend |
| Missing or stale persona | Stored browser selection, chosen user ID, and the runtime database path |
| No general document answer | Sample corpus contents, retrieval mode, index, embedder availability, and score threshold |
| Model never responds | Base URL includes the expected API prefix, model name, optional credentials, endpoint compatibility, and timeout |
| Speech input unavailable | Browser capability, HTTPS, microphone permission, model dependencies/cache, and server capacity |
| Speech output unavailable | Piper dependency, selected voice/config files, cache permissions, or browser fallback support |
| OCR gives no text | Selectable PDF text vs scan, image quality, Tesseract binary, language data, and optional Python packages |
| Data disappears after restart | Free-host ephemeral storage and configured data directory |
| Amount differs from expectation | Rupees vs paise, annual percent vs basis points, tenure, rounding, and example defaults |
| Git rejects a large file | Model binaries/runtime files accidentally included; follow the repository’s model download workflow |

## Interview questions and answers

### Why separate tools from the LLM

Arithmetic, saved values, and fixed predicates are easier to inspect and test as ordinary functions. A model can interpret and explain while the tool output remains explicit. This reduces one source of errors but does not make the whole system automatically correct: inputs, assumptions, and the text around numbers still need review.

### Why FastAPI

It supplies typed request validation, structured JSON responses, multipart uploads, automatic OpenAPI documentation, and a straightforward way to expose Python tools. The project’s calculations and optional model libraries are already in Python.

### Why SQLite

It provides a portable relational store without running a separate database server. That suits a local or single-instance interview demo. It becomes a constraint for multiple replicas, durable free hosting, complex migrations, and heavier concurrent writes.

### Why not put the simulation in SQL

The simulation is an algorithm with seeded random paths and repeated scenarios. Keeping it in one Python tool makes its assumptions and tests visible. SQL views handle simple summaries over recorded facts.

### What makes the simulation deterministic

The same pseudo-random seed and the same inputs produce the same sequence of simulated events. Scenario comparisons therefore share the random assumptions. This is repeatability, not a claim that future income is predictable.

### Is this a multi-agent system

It has seven specialist functions behind a router and a shared pipeline. Optional CrewAI agents rephrase specialist drafts. The implementation should be explained in those concrete terms instead of implying autonomous agents negotiate, train themselves, or independently plan long workflows.

### What does LangGraph add

It expresses named stages, state transitions, conditional refusal paths, and an execution trace. LangGraph is in the base requirements; its routing can run without a language model. The graph does not calculate EMI or validate official schemes.

### Does the critic eliminate hallucinations

No. It rejects literal rupee strings that do not appear in the provided allowlist and checks a small set of output patterns. It does not verify every number or factual statement. Its strength is that it is transparent and testable within that defined scope.

### How does RAG differ from fine tuning

RAG retrieves passages at request time from a separate corpus. It does not update the chat model’s weights. The application can change the corpus and rebuild its index without training a model. Good retrieval still depends on source quality, chunking, embeddings, and relevance checks.

### Why keep both SQLite and ChromaDB

SQLite stores exact financial and operational records and a compact recent summary. Chroma supports optional similarity search over documents and past notes. They serve different query patterns, and core calculations do not depend on Chroma being available.

### How is memory separated by user

Relational queries use a user ID, and vector recall adds a user-ID metadata filter. Those filters scope the data operation. Real authorization must independently verify that the authenticated caller can access that user; a browser-supplied ID is insufficient.

### How are model failures handled

Optional calls return an empty result or error state, and callers use supported templates or show an unavailable message. The user can continue with deterministic tools. This is graceful fallback, not equivalence to full model capability.

### Does free deployment support everything forever

No. The core demo is configured for a Render Free Docker web service without a paid API, subject to provider limits. Model weights, cold starts, CPU latency, optional external services, and durable storage have separate requirements. The delivery is deployment-ready source and configuration; hosting still requires the owner’s account and deployment action.

### How would real authentication be added

Choose an identity/session system, verify tokens on the server, derive the user identity from that session, and enforce ownership for every resource and administrative route. Replace the local OTP demo and avoid treating role dropdowns or local storage as permission checks.

### How would the project scale

First measure the actual workload. Likely steps include a durable server database, migrations, private object storage for documents, authenticated APIs, queued model work, request limits, and controlled model concurrency. Multiple replicas also need shared state and durable storage. These are future design changes rather than current implemented features.

### What is the biggest frontend tradeoff

The React wrapper preserves a large existing visual prototype and its global handlers, but manual DOM operations make state consistency and testing harder. Gradual migration to components is safer than claiming that the current code is already a conventional component architecture.

### What would you improve first

For a real-user release, start with authentication, authorization, and private data handling. For a stronger interview demo, improve structured loan-input collection for ambiguous questions, add dated transactions, review the scheme corpus, and measure the speech/retrieval path on the actual host. Explain the chosen order in terms of the intended audience.

## Honest project claims

Use concrete claims such as “the EMI tool uses Decimal,” “the simulator uses a fixed seed,” “the scam screen explains matched signals,” and “the default demo has no paid model requirement.” Explain which optional service is enabled when demonstrating it.

Avoid saying the project guarantees financial outcomes, verifies all numbers, detects every scam, determines official benefits, authenticates survivors, connects a live human, submits government forms, or integrates a transport that only appears in metadata. Do not claim awards, customer adoption, latency, accuracy, model training, or individual historical contributions unless they can be supported independently.

## Extension checklist

For a new financial tool, define its units and assumptions, implement a pure function, add meaningful boundary tests, register it in `TOOLS`, connect a specialist/skill if appropriate, expose a validated API, and render errors clearly. When adding model composition, pass traceable values and review the critic’s coverage for the output form.

For a new document corpus, verify provenance and usage rights, store accurate metadata, remove obsolete material, rebuild the chosen index, and test representative questions. For a new channel, implement the real transport and authentication before advertising it as connected. For a new deployment target, check port binding, build output, writable directories, HTTPS, storage lifetime, and actual optional-model resource needs.

### Importer regression checks

`tests/test_seed.py` checks protected demo IDs, duplicate/invalid input, exact paise conversion, optional dataset handling, idempotent imports, and the faithful SQLite schema reference. Imports validate records before replacing rows and use transactions for database writes. The CSV and JSON datasets are optional and are not required for normal startup.
