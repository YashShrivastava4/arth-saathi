# Core and optional feature setup

Project owner: Yash Shrivastava.

The default setup runs the supported financial demo without an API key or a locally hosted AI model. “Functional” means the feature’s real implementation is available; a static simulation screen is not proof that a government submission, verification, or bank transfer took place.

## Core installation

Follow [the development setup guide](SETUP.md). Install `backend/requirements.lock.txt`, run `npm ci`, and build the frontend. LangGraph is part of the base backend; deterministic routing and tool replies need no LLM.

The base app includes structured EMI calculation, cash-flow simulation, savings records, asset projections, sample scheme rules, heuristic scam scoring, chat templates, SQL views, and the dashboard. Public `APP_MODE=demo` uses shared sample profiles and disables local signup and document endpoints. `APP_MODE=local` preserves local demo OTP and document experiments.

## Optional dependency groups

Install only the group you need, after the core requirements:

| Capability | Command from project root | Additional requirements |
| --- | --- | --- |
| CrewAI phrasing | `python -m pip install -r backend/requirements-agents.txt` | A configured compatible chat model |
| Semantic retrieval and memory | `python -m pip install -r backend/requirements-rag.txt` | Running embedding endpoint and built index |
| Local speech models | `python -m pip install -r backend/requirements-voice.txt` | Whisper model cache, Piper ONNX/config files, adequate CPU/RAM |
| MCP server | `python -m pip install -r backend/requirements-mcp.txt` | An explicitly connected MCP client |
| OCR | `python -m pip install -r backend/requirements-ocr.txt` | Tesseract executable and language data |

Optional groups use bounded version ranges and have not been locked or fully exercised as a combined model stack. Use a separate environment for experiments if dependency resolution changes the base installation.

## Chat model

Copy `backend/.env.example` to `backend/.env` and fill the actual `LLM_BASE_URL`, `LLM_MODEL`, and optional key. The model endpoint must support `/chat/completions`. No provider-specific account is assumed. Provider usage may have its own cost; leave these empty for the free deterministic demo.

The optional model can route unmatched questions, phrase drafts, translate some replies, and summarize context if enabled. It does not replace the EMI formula, simulation, or scheme/scam rule engines. The critic checks a limited set of rupee strings; it does not guarantee all factual or numerical correctness.

## Retrieval

Follow [the retrieval runbook](../RUNBOOK_GGUF.md). Review the sample corpus, run your embedder, then use `python backend/rag.py build`. Without that setup, semantic search and vector memory return empty results. SQLite summaries still exist independently.

## Voice

The standard hosted version can use browser speech APIs where the browser supports them. Browser support and Hindi voices vary, and browser-vendor speech recognition may use network processing.

For local server speech, install the voice dependency group. The supplied ZIP retains the original ONNX files under `backend/voices`, but Git and Docker ignore model binaries. Select voice stems with `PIPER_EN_VOICE` and `PIPER_HI_VOICE`. Whisper weights download on first transcription unless already cached. Model availability and first-use download are separate from API health. The runtime uses faster-whisper and Piper, not Sarvam or Bhashini.

The optional `backend/voice-check.py` can help inspect local setup. Review its model paths and dependencies before using it. Test a real recording and read-aloud response before an interview.

## OCR and documents

Use local mode and sample files. Text PDFs work through `pdfplumber`; scanned PDFs and images need Tesseract plus the OCR group. Upload and audio limits are 10 MiB. Field extraction is heuristic and does not verify identity or reliably reconcile a bank statement. The free public deployment disables this workspace.

## MCP

After installing its group:

```bash
python backend/mcp_server.py
```

This starts a separate process for an MCP client. The normal web deployment does not automatically expose an authenticated MCP endpoint. The wrappers reuse the same calculations and rules as the app.

## Verification

Use [the verification report](VERIFICATION.md) for what was actually checked. Run backend tests and `npm run build` after changing configuration. Heavy model inference, OCR quality, external providers, and browser microphone support require their own environment-specific checks.
