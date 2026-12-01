# ArthSaathi verification report

Maintainer: Yash Shrivastava. Checked on **20 November 2026**. This report describes the supplied source package and distinguishes local checks from account-dependent deployment work.

## Completed checks

| Check | Result |
| --- | --- |
| Core install | Exact Python lockfile installed successfully in a clean Python 3.12 virtual environment |
| Dependency consistency | `python -m pip check`: no broken requirements |
| Frontend clean install | `npm ci` completed from the updated package-lock.json |
| Production build | `npm run build` passed with React 19.3.1, Vite 8.3.8, and React plugin 6.3.0 |
| Python regression suite | **34 tests passed** across core, optional-runtime logic, deployment routing, and importers |
| Python advisory check | pip-audit checked the 53-package core lockfile and returned no known vulnerabilities |
| Frontend advisory check | npm audit returned zero reported vulnerabilities for the resolved dependency tree |
| Linux dependency availability | pip resolved the complete core lockfile and downloaded CPython 3.12/Linux x86-64 compatible binary wheels; no source build was needed in that resolution |
| Production-style local process | `backend/run.py` served the built UI and API with `APP_MODE=demo`, one process, and an isolated temporary SQLite path |
| Browser smoke test | Profile switching, saved sample income/expense figures, explicit loan calculations, Hindi loan response, Safety Net, scam signals, and savings persistence across refresh were exercised |
| Browser console | No error/warning entries in the final sampled browser session |
| Git staging | Temporary index staging respected .gitignore; source/config/docs/tests and .env.example included, model weights and generated/private files excluded |
| Attribution scan | No old owner-name matches in package-bound file content or names; PDF text and metadata also checked |
| Personal data cleanup | Original personal document upload excluded; no database, populated environment file, uploaded document, installed dependency tree, or model index packaged |
| Optional voice assets | Four original ONNX/configuration pairs retained; hashes are distinct and metadata matches the file names |
| Documentation | Internal local file links and Markdown fences checked; source-based feature limitations included |
| Archive | ZIP integrity and packaged-file manifest checked before delivery |

Advisory results describe the tools' known findings at check time; optional dependency groups were not part of the core advisory result.

## Regression coverage

- **Core:** database/view initialization, sample seeding, unknown-profile errors, EMI input validation and rounding, exact-paise expense logging, negation/plan handling, savings validation, guard-before-write behavior, request-local simulation RNG, OTP replacement and single-use behavior, demo restrictions, upload limits, and unique stored names.
- **Runtime:** amount/rate/term parsing and defaults, invalid loan terms, safe guaranteed-return warnings, decimal rupee critic checks, distress wording without live handoff claims, invalid chunk settings, preservation of the existing index when embeddings fail, missing-collection retry behavior, and temporary-audio cleanup.
- **Deployment:** root HTML and referenced JS/CSS assets, `/api` and legacy API paths, Swagger, missing-build and unknown-route errors, feature GET routes, all seven direct agents, English/Hindi chat, Hindi explicit-rate loan translation, calculation/scam/savings routes, demo auth/doc restrictions, and mocked optional voice responses.
- **Importers/schema:** exact paise conversion, protected sample IDs, duplicate/invalid input rejection before writes, missing optional JSON handling, idempotent imports, and SQLite reference schema equivalence including all ten tables and seven views.

## Representative browser results

An explicit ₹1,00,000 loan at 10% annually over 24 months returned approximately ₹4,614 monthly EMI and ₹10,747 total interest in the displayed whole-rupee format. The API retains paise values; the display is rounded. The same supplied rate and term were preserved in the Hindi reply.

Switching from Kisan to Rajesh changed the monthly figures to ₹28,000 income and ₹24,000 expense. Adding ₹100 changed Rajesh's savings ledger from ₹1,500 to ₹1,600; refreshing preserved ₹1,600 in the same running local database. These test records are outside the delivered ZIP.

A fictional OTP/prize/link message produced a high signal score and warning. This demonstrates the rule path, not validated fraud accuracy. Safety Net returned real simulation output and its two-candidate comparison, with correct median/histogram labels.

## Checks requiring Yash's environment or accounts

- **Actual Docker build and boot:** Docker was not available on the checking machine. The equivalent built-frontend process, dependency resolution, Linux wheel availability, route mounting, and startup behavior were checked; they do not substitute for a container run.
- **Render deployment:** no account was connected and no service was launched. Yash must create the Free service and verify its actual URL, build logs, health, and browser behavior using the handover checklist.
- **GitHub push and hosted CI:** no remote repository, credentials, or commit identity was invented. Local staging was checked; Yash must push from his account and confirm the Actions run.
- **Microphone and audio output:** browser speech API support, device permissions, actual microphone capture, available Hindi voices, and vendor speech services depend on the target browser/device and were not fully verified with live audio.
- **Heavy optional services:** real Whisper/Piper inference, a live Chroma/embedding index, a configured LLM/CrewAI endpoint, OCR with Tesseract, and a running MCP client session were not exercised. Unit checks use controlled substitutes for these optional services.
- **Durability and security for real users:** outside the agreed interview demo. Free Render storage is ephemeral; local OTP, UI roles, and user ID parameters are not production authentication or authorization.

## Reproduce the core checks

With the Python virtual environment active, from the project root:

```sh
python -m pip install -r backend/requirements.lock.txt
npm ci
npm run build
python -m unittest discover -s tests -v
python -m pip check
npm audit
```

For advisory rechecks, install pip-audit in a separate tools environment and audit `backend/requirements.lock.txt` so the application's lockfile is not contaminated with tooling dependencies.

Use the [README](../README.md) and [development setup](SETUP.md) for installation and checks, and [DEPLOYMENT.md](DEPLOYMENT.md) for hosting limits and configuration.
