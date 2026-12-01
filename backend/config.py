"""Shared environment loading for CLI tools and the web app."""

from pathlib import Path

from dotenv import load_dotenv

# Host-provided variables take precedence. python-dotenv preserves quoted '#'
# characters in keys/URLs, unlike the previous hand-written parser.
load_dotenv(Path(__file__).with_name(".env"), override=False)
