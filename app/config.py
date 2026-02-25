"""Application configuration and environment-based settings.

Loads .env and defines PROJECT_ROOT for stable paths. Resolves SQLite URIs
so that relative paths (e.g. sqlite:///sales.db) are interpreted relative to
the project root, ensuring the same DB files are used regardless of cwd.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Project root (parent of app/) so DB paths are stable regardless of cwd
PROJECT_ROOT = Path(__file__).resolve().parent.parent

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SALES_DB_URI = os.getenv("SALES_DB_URI")
HR_DB_URI = os.getenv("HR_DB_URI")
FINANCE_DB_URI = os.getenv("FINANCE_DB_URI")


def _resolve_sqlite_uri(uri: str | None, default_filename: str) -> str:
    """Resolve a SQLite URI to an absolute path under the project root.

    Relative URIs like sqlite:///sales.db are converted to
    sqlite:///<PROJECT_ROOT>/sales.db so the same file is used no matter
    where the process is started. Non-SQLite URIs are returned unchanged.

    Args:
        uri: Environment value (e.g. "sqlite:///sales.db" or None).
        default_filename: Filename to use when uri is None or empty (e.g. "sales.db").

    Returns:
        A SQLite URI string with an absolute path, or the original uri for non-SQLite.
    """
    if not uri:
        return "sqlite:///" + (PROJECT_ROOT / default_filename).as_posix()
    uri = uri.strip()
    if not uri.lower().startswith("sqlite:///"):
        return uri
    path_part = uri[10:].lstrip("/")  # after "sqlite:///"
    if not path_part:
        path_part = default_filename
    # If path is not absolute, resolve under project root
    if not Path(path_part).is_absolute():
        path_part = str(PROJECT_ROOT / path_part)
    else:
        path_part = str(Path(path_part).resolve())
    return "sqlite:///" + path_part.replace("\\", "/")


if SALES_DB_URI:
    SALES_DB_URI = _resolve_sqlite_uri(SALES_DB_URI, "sales.db")
if HR_DB_URI:
    HR_DB_URI = _resolve_sqlite_uri(HR_DB_URI, "hr.db")
if FINANCE_DB_URI:
    FINANCE_DB_URI = _resolve_sqlite_uri(FINANCE_DB_URI, "finance.db")