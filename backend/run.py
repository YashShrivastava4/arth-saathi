"""Production entry point; one worker keeps the SQLite demo simple."""
import os
import uvicorn
import config  # noqa: F401

if __name__ == "__main__":
    uvicorn.run("serve:app", host="0.0.0.0", port=int(os.getenv("PORT", "8000")), workers=1)
