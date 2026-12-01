# Development setup

Use Python 3.12 and Node.js 22.12+ in the 22 release line, or Node.js 24. Run commands from the project root, where `package.json` and `backend/` are located.

## Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.lock.txt
npm.cmd ci
npm.cmd run build
$env:APP_MODE = "demo"
.\.venv\Scripts\python.exe backend\run.py
```

Calling the environment's Python directly avoids a dependency on PowerShell activation. Environment variables set with `$env:` apply to the current terminal session.

## macOS and Linux

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.lock.txt
npm ci
npm run build
APP_MODE=demo .venv/bin/python backend/run.py
```

## Open the app

- Dashboard: http://127.0.0.1:8000
- Health: http://127.0.0.1:8000/api/health
- Interactive API documentation: http://127.0.0.1:8000/api/docs

Keep the server terminal open; use Ctrl+C to stop it. Startup creates the SQLite database and four fictional profiles. No manual SQL import, model download, API key, or `.env` file is required for the core demo.

Demo-mode health reports `app_mode: "demo"`, `documents_enabled: false`, and `auth_mode: "sample-profiles"`. Backend LLM and speech services normally report false unless separately configured.

## Frontend development

For backend reload during development, start this from the project root on Windows:

```powershell
$env:APP_MODE = "demo"
.\.venv\Scripts\python.exe -m uvicorn serve:app --app-dir backend --reload --host 127.0.0.1 --port 8000
```

Open another terminal in the project root and run:

```powershell
npm.cmd run dev
```

Open http://127.0.0.1:5173. Vite proxies `/api` to the backend on port 8000. On macOS/Linux, use `APP_MODE=demo .venv/bin/python -m uvicorn serve:app --app-dir backend --reload --host 127.0.0.1 --port 8000` and `npm run dev`.

Use one backend process at a time on port 8000. When running through `backend/run.py`, rebuild the frontend after source changes so it serves the updated `dist` output. Vite's development server updates the frontend during editing.

## Local document and OTP experiments

For fictional document and local OTP experiments, stop the backend, set `$env:APP_MODE = "local"`, and start it again. The displayed OTP is a demonstration flow without email/SMS delivery or real account authentication.

Use fictional identifiers and documents. Return to `$env:APP_MODE = "demo"` and restart for the shared sample-profile experience. See [feature setup](FULL_FUNCTIONAL.md) for optional dependencies.

For additional configuration, create `backend/.env` from `backend/.env.example` only if that file does not already exist. Preserve existing local values; environment variables supplied by the terminal or host take precedence. Keep populated environment files outside Git.

## Checks

After installing dependencies, run from the project root on Windows:

```powershell
npm.cmd run build
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pip check
```

The frontend build must exist before deployment tests run. On macOS/Linux, substitute `npm` and `.venv/bin/python` for the Windows commands.

For a browser smoke check, confirm health, switch a sample profile, calculate an explicit-rate loan, run Safety Net, and save a sample Gullak entry. Optional microphone, model, retrieval, and OCR integrations require their own checks when enabled. See the [verification report](VERIFICATION.md) for the recorded checks and their scope.

## Further reading

- [Project overview](../README.md)
- [Architecture, APIs, and calculations](KNOWLEDGE_BASE.md)
- [Core and optional feature setup](FULL_FUNCTIONAL.md)
- [Embedding and retrieval setup](../RUNBOOK_GGUF.md)
- [Deployment](DEPLOYMENT.md)
