"""Auth routes - register / login / me."""
from __future__ import annotations

from fastapi import APIRouter, Request

from crescendo.adapters.inbound.http.dto import AuthResponse, AuthUser, LoginRequest, RegisterRequest

router = APIRouter()


@router.post("/register", response_model=AuthResponse, status_code=201)
async def register(payload: RegisterRequest, request: Request):
    c = request.app.state.container
    user, token = await c.register_use_case.execute(
        username=payload.username, email=payload.email, password=payload.password
    )
    return AuthResponse(user=_to_auth_user(user), token=token)


@router.post("/login", response_model=AuthResponse)
async def login(payload: LoginRequest, request: Request):
    c = request.app.state.container
    user, token = await c.login_use_case.execute(email=payload.email, password=payload.password)
    return AuthResponse(user=_to_auth_user(user), token=token)


@router.get("/me", response_model=AuthUser)
async def me(request: Request):
    user_id = request.state.user_id  # set by JWTAuthMiddleware
    c = request.app.state.container
    user = await c.user_store.get_by_id(user_id)
    return _to_auth_user(user)


def _to_auth_user(user) -> AuthUser:
    return AuthUser(id=user.id, username=user.username, email=user.email)
