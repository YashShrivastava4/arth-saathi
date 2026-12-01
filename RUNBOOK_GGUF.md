# Optional embedding and retrieval setup

Project owner: Yash Shrivastava.

This setup adds semantic document retrieval and optional vector conversation memory. Core chat tools, the savings jar, scheme rules, and simulations work without it. It is intended for a machine with enough resources; the standard free Docker deployment omits these optional dependencies.

## Components

`backend/rag.py` uses ChromaDB and a separately running OpenAI-compatible embeddings endpoint. The expected model is `nomic-embed-text-v1.5`. A llama.cpp server with an appropriate GGUF embedding model is one way to provide that endpoint. An embedding model is separate from a chat model: configuring `LLM_BASE_URL` does not start or configure the embedder.

Obtain the server and model from their official distributions, follow the matching server/model instructions, and confirm their license and hardware requirements. The project does not bundle a llama.cpp executable, embedding GGUF, or automated server installer.

## Install the Python retrieval dependency

From the project directory, with the virtual environment active:

```bash
python -m pip install -r backend/requirements-rag.txt
```

Copy `backend/.env.example` to `backend/.env` if it does not exist. Set:

```dotenv
LLAMACPP_EMBED_URL=http://127.0.0.1:8080/v1/embeddings
LLAMACPP_EMBED_MODEL=nomic-embed-text-v1.5
```

The application adds `search_document:` and `search_query:` prefixes itself. Avoid adding those prefixes twice in an adapter.

## Confirm the embedding endpoint

With your embedding server running, send an OpenAI-style request:

```bash
curl http://127.0.0.1:8080/v1/embeddings \
  -H 'Content-Type: application/json' \
  -d '{"model":"nomic-embed-text-v1.5","input":["search_query: emergency savings"]}'
```

The response must contain a `data` list with an `embedding` vector for each input. A connection failure means the endpoint must be fixed before rebuilding the index.

## Review the corpus

Two small sample PDFs are included in `backend/documents`. They are testing material, not downloaded official SEBI/NCFE publications. For real educational content, use documents you have reviewed and can attribute accurately. Source labels are derived from filenames; a filename does not verify authorship or official status.

Selectable PDF text is supported. The indexer also reads TXT/Markdown recursively and excludes README files. Scanned PDFs are skipped when no text can be extracted; the RAG indexer does not run OCR.

## Build and search

```bash
python backend/rag.py build
python backend/rag.py
```

Keep the embedder running for indexing and semantic search. The build replaces the `regdocs` collection, so use a fresh successful build after changing the corpus or embedding model. The default persistent directory is `backend/chroma_db`; `CHROMA_DIR` can override it.

The indexer uses 800-character chunks with 150-character overlap, skips pieces shorter than 40 characters, and saves source/file/page metadata. Retrieval returns a transformed distance score, not a calibrated confidence value. Conversation summaries use a separate `user_memory` collection filtered by user ID.

If ChromaDB, the index, or the endpoint is unavailable, retrieval returns an empty list. The app remains usable, but it does not then have semantic citations. Restart the application after rebuilding if an old collection handle is cached.

## Optional chat model

An independent chat endpoint can be configured in `backend/.env`:

```dotenv
LLM_BASE_URL=http://127.0.0.1:8081/v1
LLM_MODEL=your-actual-model-name
LLM_API_KEY=
```

Use the model name and URL your server actually exposes. The client appends `/chat/completions`. CrewAI phrasing additionally requires `backend/requirements-agents.txt`. No cloud key or chat model is required for the base demo.
