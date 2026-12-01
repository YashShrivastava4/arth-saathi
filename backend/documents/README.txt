ArthSaathi sample retrieval documents
Project owner: Yash Shrivastava

The two small included PDFs are sample educational material for exercising the
retrieval pipeline. Their SEBI/NCFE-style filenames are source labels, not proof
that they are official publications. Review and replace them with properly
attributed documents before using real regulatory or financial content.

The optional indexer reads selectable PDF text, TXT, and Markdown recursively.
It skips README files and does not OCR image-only PDFs.

From the repository root, with optional retrieval dependencies installed and the
configured embedding server running:

    python backend/rag.py build

See RUNBOOK_GGUF.md and docs/KNOWLEDGE_BASE.md for setup and limitations.
Do not place uploaded personal documents in this source corpus.
