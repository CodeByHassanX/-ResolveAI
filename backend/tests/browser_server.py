"""Isolated API for the Next.js browser test. Never use the regular demo database."""
import os
import tempfile
from pathlib import Path

import uvicorn

if __name__ == "__main__":
    from resolveai.app import create_app

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        api = create_app(root / "empty", root / "reviews.sqlite3",
                         staff_key=os.environ["RESOLVEAI_DEMO_STAFF_KEY"])
        uvicorn.run(api, host="127.0.0.1", port=8191)
