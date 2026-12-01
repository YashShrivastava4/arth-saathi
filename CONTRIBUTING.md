# Working on ArthSaathi

Maintainer: Yash Shrivastava. Start with the README and knowledge base.

Use Python 3.12 and Node 22.12+ or 24. Install the pinned core lockfile and run `npm ci`. Keep model keys in the backend environment. Use fictional profiles and documents while developing; never commit uploads, databases, populated environment files, or model caches.

Keep money in integer paise and annual rates in basis points. Update validation and the relevant docs when changing a request contract. Preserve the deterministic no-key path and the distinction between working features and UI previews.

Before a pull request:

```sh
npm run build
python -m unittest discover -s tests -v
python -m pip check
```

For frontend changes, also check the affected screens in a browser. Update package-lock.json for Node dependency changes and requirements.lock.txt for core Python dependency changes after resolving them in a clean Python 3.12 environment. Optional dependency groups are separate from the hosted core lockfile. Review dependency audit output after updates.

Describe the concrete behavior change and relevant verification in the pull request. Include changed environment variables and deployment steps if applicable.
