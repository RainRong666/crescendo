"""JWT auth middleware - replaces the shared API Key.

Public paths (no token): root, health, docs, /auth/register, /auth/login.
Everything else under /api/v1/* requires a valid Bearer JWT; on success the
user id is stored in request.state.user_id for routes to read.
"""
from __future__ import annotations

import jwt
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

_PUBLIC_PATHS = {"/", "/health", "/docs", "/openapi.json", "/redoc"}
_PUBLIC_API_PATHS = {"/api/v1/auth/register", "/api/v1/auth/login"}


class JWTAuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, *, secret: str, algorithm: str) -> None:
        super().__init__(app)
        self._secret = secret
        self._algorithm = algorithm

    async def dispatch(self, request, call_next):
        path = request.url.path
        if path in _PUBLIC_PATHS or not path.startswith("/api/v1"):
            return await call_next(request)
        if path in _PUBLIC_API_PATHS or request.method == "OPTIONS":
            return await call_next(request)

        auth = request.headers.get("authorization", "")
        if not auth.startswith("Bearer "):
            return JSONResponse(status_code=401, content={"detail": "Missing or invalid Authorization header"})
        token = auth[len("Bearer "):]
        try:
            payload = jwt.decode(token, self._secret, algorithms=[self._algorithm])
            request.state.user_id = payload["sub"]
            project_id_header = request.headers.get("x-project-id")
            if project_id_header:
                request.state.project_id_header = project_id_header
        except jwt.PyJWTError:
            return JSONResponse(status_code=401, content={"detail": "Invalid or expired token"})
        return await call_next(request)
