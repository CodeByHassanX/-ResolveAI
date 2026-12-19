"""Permit only the local application and the same-origin API client."""
import os

from fastapi import HTTPException, Request


def check_origin(request: Request):
    origin = request.headers.get('origin')
    if not origin:
        return
    # Next.js rewrites the destination Host but preserves the browser Origin.
    port = int(os.getenv('RESOLVEAI_FRONTEND_PORT', '8000'))
    allowed = {
        f'{request.url.scheme}://{request.headers.get("host")}',
        f'http://127.0.0.1:{port}',
        f'http://localhost:{port}',
    }
    if origin not in allowed:
        raise HTTPException(403, 'Cross-origin changes are forbidden.')
