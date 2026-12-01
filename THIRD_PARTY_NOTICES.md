# Third party dependencies and assets

Project maintainer: Yash Shrivastava. The project name and maintainer metadata do not change the authorship or licensing of external libraries, models, or data.

## Libraries

React, Vite, the React plugin, FastAPI, Uvicorn, HTTPX, Pydantic, LangGraph, pdfplumber, python-dotenv, and their transitive dependencies retain their own licenses. Exact core versions are recorded in package-lock.json and backend/requirements.lock.txt. Installed package distributions include their license information. Optional CrewAI, Chroma, faster-whisper, Piper, MCP, and OCR dependencies are listed in separate requirements files and retain their respective terms.

## Voice assets

The handover ZIP retains these original Piper voice weights and matching JSON metadata unchanged:

- en_US-amy-medium
- en_US-lessac-low
- hi_IN-pratham-medium
- hi_IN-priyamvada-medium

Git and Docker ignore the weights and metadata. The optional setup script obtains the default English and Hindi voices from the [Piper voice repository](https://huggingface.co/rhasspy/piper-voices/tree/v1.0.0). Model-specific license terms are not established by the supplied JSON configuration; consult the relevant upstream model card before publishing or further redistributing voice weights. No new license is assigned to those models by this project.

## Documents and fonts

The two small bundled PDFs are illustrative text samples. Their filenames are topic labels and do not establish official SEBI/NCFE authorship or current guidance. Replace them with appropriately sourced documents before presenting retrieval as grounded in official publications.

The frontend requests Fraunces and Plus Jakarta Sans through Google Fonts. Browser access to that service depends on network availability; CSS includes fallback fonts. Emoji rendering depends on the operating system.

## Project license

No project-wide open-source license was present in the supplied source, and none has been selected for this handover. Select one deliberately before granting public reuse rights. External dependencies and assets remain subject to their own terms.
