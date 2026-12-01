# ArthSaathi deployment guide

Maintainer: Yash Shrivastava. This guide deploys the interview demo with shared fictional profiles. No paid API is needed for the supported deterministic features.

## Deployment design

One Docker web service serves the Vite production build and FastAPI. Browser requests use `/api`; FastAPI's original paths also remain available for local compatibility. SQLite initializes sample data on startup. The container runs as a non-root user and uses one worker. Configuration is provided through environment variables.

The image installs the pinned **core** lockfile. CrewAI, Chroma, local speech models, OCR, and MCP are optional local extensions. Browser speech is used if supported. Existing voice weights, uploads, databases, `.env` files, development dependencies at runtime, and Git history are excluded from the Docker image.

## Render Free

The current Render documentation offers a free web service suitable for demos. It sleeps after 15 minutes without inbound traffic and can take roughly a minute to wake. Its filesystem is ephemeral: database changes are lost after restart, redeploy, or idle shutdown. There are 750 free instance hours per workspace per calendar month, shared across free web services, plus bandwidth and build limits. Additional usage can cause suspension or billing depending on the account's billing setup. Use the Free instance plan and inspect the account's usage settings. See [Render Free](https://render.com/docs/free) and [Blueprint specification](https://render.com/docs/blueprint-spec).

Do not add a Render free Postgres database as a persistence workaround: it expires after 30 days, and this code currently uses SQLite. A durable hosted version requires a separate storage design and validation. No durable or always-on claim is made for this configuration.

Hugging Face Docker Spaces are not the recommended zero-cost route: the [current Spaces documentation](https://huggingface.co/docs/hub/main/en/spaces-overview) requires a paid plan to create compute Spaces, even though CPU Basic has no hourly compute charge.

## Create the service

1. Complete the build and test checks in the [README](../README.md), push the project files to the intended GitHub repository, and confirm the GitHub Actions workflow passes.
2. Sign in to Render with Yash's account and connect only the intended repository.
3. Choose **New → Blueprint**, select the repository and `main` branch, and review the included `render.yaml`.
4. Confirm there is exactly one web service, its runtime is Docker, and its instance plan is **Free**. Do not select a paid instance, disk, database, or custom-domain purchase.
5. Confirm `APP_MODE=demo`. Leave LLM keys unset. The template disables LangChain/LangSmith tracing.
6. Create the Blueprint and wait for the image build and startup logs. Render provides the service port through `PORT`; `run.py` binds `0.0.0.0` on that port.
7. Open the supplied HTTPS service URL, then `/api/health`. Expect `ok: true`, `app_mode: "demo"`, `documents_enabled: false`, and `auth_mode: "sample-profiles"`. `llm_on` and `voice_on` are normally false in the base deployment.
8. Check the UI, profile switching, EMI, savings, scam checking, and risk simulation. Confirm signup and upload controls are absent.
9. Save the actual URL in the handover checklist and GitHub repository's About field. Use the HTTPS URL for browser microphone support.

### Manual service creation

If Blueprint import is unavailable, choose **New → Web Service**, connect the repository, select Docker, use the root `Dockerfile`, choose **Free**, set health check `/api/health`, and set `APP_MODE=demo`. Keep both tracing variables false. No separate build/start command is necessary with the Dockerfile.

## Reproduce the container locally

With Docker installed and running, from the project root:

```sh
docker build -t arthsaathi-demo .
docker run --rm -p 8000:8000 arthsaathi-demo
```

Open http://127.0.0.1:8000. The image defaults to demo mode. Stopping the container discards its data. If port 8000 is occupied, map a different host port, for example `-p 8001:8000`.

A named Docker volume can preserve sample data for local container practice:

```sh
docker run --rm -p 8000:8000 --mount type=volume,src=arthsaathi-data,dst=/app/data arthsaathi-demo
```

Docker creates a named volume owned for the container's use; verify write permissions on your platform if using a host bind mount instead. Local volumes do not provide persistence on Render Free.

## Configuration reference

| Variable | Default in local code | Hosted image |
| --- | --- | --- |
| `APP_MODE` | `local` | `demo`; keep it this way publicly |
| `PORT` | `8000` in run.py | Host-provided `PORT` overrides image default |
| `DATABASE_PATH` | `backend/arthsaathi.db` | `/app/data/arthsaathi.db` |
| `UPLOAD_DIR` | `backend/uploads` | `/app/data/uploads`; endpoints disabled in demo |
| `CHROMA_DIR` | `backend/chroma_db` | `/app/data/chroma_db`; optional package absent |
| `STATIC_DIR` | Repository `dist` | `/app/dist` |
| `CORS_ORIGINS` | Local Vite origins | Same-origin browser calls need no additional origins |
| `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY` | Empty | Leave unset for free deterministic demo |
| `LLM_TIMEOUT` | `30` seconds | Optional model calls only |
| `CONTEXT_LLM_SUMMARY` | Off | Leave off unless enabling an LLM |
| `LANGCHAIN_TRACING_V2`, `LANGSMITH_TRACING` | Controlled by external library env | `false` in image/template |

For local optional voice, embeddings, or OCR, use `backend/.env.example` and the knowledge base. Host-provided values override the `.env` file. Never commit a populated `.env` or place model keys in frontend code.

## Common problems

| Symptom | Check |
| --- | --- |
| Render loading page after inactivity | Wait for the free service to wake; do not add keep-alive automation |
| Build fails on Node version | The Dockerfile uses Node 22; locally use Node 22.12+ or 24 |
| Missing frontend build or root 503 | Run `npm ci` and `npm run build`, restart Python; on Render redeploy the Docker image |
| Browser API calls return 404 | Deploy with `backend/run.py` or `serve:app`, not just `main:app` |
| Health check fails | Inspect logs for install/import errors, port binding, and writable database directory |
| Sign-in modal appears online | Check `APP_MODE=demo`, remove any override to `local`, redeploy, then reload |
| Savings disappear | Expected on ephemeral hosting; sample profiles are reseeded after reset |
| Voice unavailable | Use a browser/device with speech support and microphone permission; type if unsupported |
| No citations or semantic recall | Optional RAG is not enabled in the free image; see RUNBOOK_GGUF.md |
| Public service shows real details | Remove the data source and redeploy in demo mode; never upload private data to this demo |

## Completion boundary

The package contains deployable source and configuration. A live deployment is complete only after Yash connects his repository, creates the service, and verifies its actual URL and logs. See [VERIFICATION.md](VERIFICATION.md) for checks already performed and checks that require a hosting account.
