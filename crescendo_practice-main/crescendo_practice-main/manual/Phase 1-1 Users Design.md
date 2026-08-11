# Phase 1-1 · Users Feature — Design Notes

> Ticket: Phase 1, step 1 (register / login / auth foundation)
> Scope: Users only. Projects appear in 1-1..1-7 but are not designed here; only the FK direction is noted so the `users` table doesn't need to be reworked later.
> Deliverable: design notes, no code.

---

## 1. Current state (do not rebuild these)

### Backend
- **3 tables only**: `attack_jobs`, `model_runs`, `turns` ([orm.py](file:///d:/code/crescendo_practice-main/crescendo_practice-main/backend/src/crescendo/adapters/outbound/job_repository/orm.py)). No `users`, no `projects`, no owner column on any table.
- **Auth = one shared API key**: [`APIKeyMiddleware`](file:///d:/code/crescendo_practice-main/crescendo_practice-main/backend/src/crescendo/adapters/inbound/http/middleware.py) checks `X-API-Key` on `/api/v1/*` when `API_KEY` is set. Public paths: `_PUBLIC_PATHS = {"/", "/health", "/docs", "/openapi.json", "/redoc"}`.
- **Container is a singleton** built once in [lifespan](file:///d:/code/crescendo_practice-main/crescendo_practice-main/backend/src/crescendo/bootstrap/api.py#L28-L43); routes grab it via `request.app.state.container`.
- **Use cases** (`SubmitAttackUseCase` etc.) are wired once in `Container.__init__` and hold their port dependencies in `__init__`. They are **not per-request**.
- **Repository signatures** all key off `job_id` only — no `user_id` / `project_id` anywhere. This is the surface that 1-6 will later rewrite.
- **No auth deps** in [pyproject.toml](file:///d:/code/crescendo_practice-main/crescendo_practice-main/backend/pyproject.toml#L10-L22): no `passlib`, no `bcrypt`, no `argon2`, no `pyjwt`, no `python-jose`. Must be added.
- **Alembic** is async ([env.py](file:///d:/code/crescendo_practice-main/crescendo_practice-main/backend/alembic/env.py)), `target_metadata = Base.metadata`. One existing migration `0001_initial`.

### Frontend (important — already has a mock auth shell)
- [`api/auth.ts`](file:///d:/code/crescendo_practice-main/crescendo_practice-main/frontend/src/api/auth.ts) is a **localStorage mock**: stores passwords in **plaintext**, token is `btoa("${user.id}:${Date.now()}")`. Not secure — but the **wire contract is already fixed** and the backend must match it.
- **Wire contract** (must not break):
  ```ts
  AuthUser      { id: string; username: string; email: string }
  AuthResponse  { user: AuthUser; token: string }
  RegisterRequest { username; email; password }
  LoginRequest    { email; password }
  ```
- [`useAuthStore`](file:///d:/code/crescendo_practice-main/crescendo_practice-main/frontend/src/features/auth/useAuthStore.ts) persists `{user, token}` to `localStorage["crescendo_auth"]`.
- [`App.tsx`](file:///d:/code/crescendo_practice-main/crescendo_practice-main/frontend/src/App.tsx) has `ProtectedRoute`; unauthenticated → redirect `/login`.
- [`http.ts`](file:///d:/code/crescendo_practice-main/crescendo_practice-main/frontend/src/api/http.ts#L14-L23) still attaches `X-API-Key`, **no `Authorization: Bearer` interceptor yet**. This is the frontend change 1-8 will make.

### Implication for this design
We are **not designing in a vacuum** — the backend must emit the JSON shape the frontend already expects. The frontend's *storage* of credentials is wrong but its *contract* is right.

---

## 2. Goals & non-goals

**Goals (this ticket)**
1. `users` table + migration (upgrade + downgrade).
2. Register + login endpoints returning `AuthResponse`.
3. Passwords never stored plaintext.
4. JWT issue + verify; expired / tampered / forged → 401.
5. Replace `APIKeyMiddleware` with JWT-based identity extraction.

**Non-goals (deferred to later Phase 1 tickets)**
- `projects` table (1-1 also covers it, but designed separately).
- Adding `project_id` to `attack_jobs` (1-5).
- Repository-level filtering by `project_id` (1-6).
- Project CRUD routes (1-7).
- Frontend changes (1-8) — but the contract here must be compatible with them.

---

## 3. Data model — `users` table

```text
users
  id            UUID, primary key           (postgres native uuid; gen_random_uuid() default)
  email         VARCHAR(255), UNIQUE, NOT NULL
  username      VARCHAR(64),  NOT NULL
  password_hash VARCHAR(255), NOT NULL      -- bcrypt hash, never selected into DTOs
  created_at    TIMESTAMPTZ,  NOT NULL, default now()
  updated_at    TIMESTAMPTZ,  NOT NULL, default now()
```

### Field decisions
- **`id` UUID (string at the ORM layer)** — matches existing `attack_jobs.id` (String(64)) and the frontend's `AuthUser.id: string`. Don't use auto-increment: predictable IDs leak row count and make enumeration easier.
- **`email` unique** — login is email-based. Add a unique index, not just a unique constraint, so lookups are index-backed.
- **`username`** — display name only, **not unique** in this round (the requirement doc says "user and project only", no org/team; uniqueness adds UX pain for no security gain here). If later needed, add a unique constraint in a follow-up migration.
- **`password_hash` VARCHAR(255)** — bcrypt hashes are ~60 chars; 255 leaves room for future algorithm switch (argon2 hashes are longer). Field name explicitly says `_hash`, never `password` — defense-in-depth against anyone copy-pasting a "password" field into a DTO.
- **`created_at` / `updated_at`** — match the timestamp convention in [orm.py:43](file:///d:/code/crescendo_practice-main/crescendo_practice-main/backend/src/crescendo/adapters/outbound/job_repository/orm.py#L43) (`DateTime(timezone=True)`, `now_utc` default). Use `TIMESTAMPTZ`, never naive `TIMESTAMP`.

### Future-proofing for `projects`
The `projects` table (designed in the sibling ticket) will carry `user_id UUID FK → users(id)`. Direction is **projects → users** (the requirement's "isolation primary key is `project_id`, not user id" rule still holds at the resource layer; the FK is just ownership). No back-reference or `relationship()` on `users` — keeps the user aggregate thin and avoids lazy-load surprises.

### Migration plan
- New revision `0002_users`, `down_revision = "0001_initial"`.
- `upgrade()`: `op.create_table("users", ...)` + `op.create_index("uq_users_email", "users", ["email"], unique=True)`.
- `downgrade()`: drop index, drop table. Clean both directions.
- No data backfill needed (no existing users).

---

## 4. Password handling

### Choice: **bcrypt** (via `passlib[bcrypt]`)
- argon2-cffi is technically stronger but adds a native dep; bcrypt is universally available, well-audited, and sufficient at this scale.
- `passlib.CryptContext` gives us a single migration seam if we later switch algorithms — `schemes=["bcrypt", "argon2"]` with `deprecated="auto"` lets old hashes verify under the old scheme and re-hash under the new one on next login.

### Rules
- **Never log** `password` or `password_hash`. Add both to a module-level `_REDACTED_FIELDS` set used by the logging filter (Phase 2 will formalize this; for now, just don't `repr()` user rows).
- **Never return `password_hash` in any DTO.** `AuthUser` DTO explicitly lists `id, username, email` — no `password_hash` field, so pydantic will drop it even if we accidentally pass the ORM row through.
- **Hash on register**, never on login (login verifies against existing hash).
- Password length: min 8, max 72 (bcrypt's hard limit is 72 bytes; longer input is silently truncated by bcrypt which is a footgun — enforce at the DTO layer).
- Email uniqueness check **and** insert must be atomic against concurrent registrations — rely on the unique index and catch `IntegrityError` → 409.

### Verification
- `passlib` `verify(password, hash)` is constant-time.
- On login success, optionally re-hash if the hash is using a deprecated scheme (no-op for now since we only have bcrypt).

---

## 5. JWT design

### Choice: **HS256 JWT** via `PyJWT`
- HS256 (symmetric) — one server-side secret, simple to operate, no key rotation machinery needed for v1.
- RS256 (asymmetric) is overkill: we have no external service that needs to verify our tokens without the secret.
- `PyJWT` over `python-jose`: smaller surface, fewer deps, actively maintained.

### Token shape (payload)
```text
{
  "sub": "<user uuid>",        // subject = user id; matches AuthUser.id
  "email": "<user email>",     // convenience; never used for authz decisions
  "iat": <issued_at unix>,     // issued at
  "exp": <exp unix>            // expiry
}
```
- **`sub` is the only authorization-bearing claim.** `email` is for display/logging only; if a user changes email we issue a new token rather than trusting the old one's email.
- **No `role` / `scope` claim** in this round — Phase 1 has exactly one role (logged-in user). Adding `scope` now would be speculative.
- **No `iss` / `aud`** — single service, single audience. Add when we have multiple services.

### Lifetimes
- **Access token: 30 minutes.** Short enough to limit blast radius of a leaked token; long enough that a user doesn't get logged out mid-task.
- **No refresh token in this round.** Refresh tokens add revocation machinery (a denylist or version counter) we don't need yet. Re-login on expiry is acceptable for v1. **Revisit when 1-8 lands** — if the UX is bad, add refresh then.

### Settings (new fields in [`Settings`](file:///d:/code/crescendo_practice-main/crescendo_practice-main/backend/src/crescendo/bootstrap/config.py#L20-L57))
```text
JWT_SECRET: str           # required, fail-fast if empty (add to _validate_required)
JWT_ALGORITHM: str = "HS256"
JWT_EXPIRE_MINUTES: int = 30
```
- `JWT_SECRET` is **required** — empty secret = `HS256` of empty string, anyone can forge tokens. Add to the `missing` list in [`_validate_required`](file:///d:/code/crescendo_practice-main/crescendo_practice-main/backend/src/crescendo/bootstrap/config.py#L76-L91).
- Generate suggestion in `.env.example`: `openssl rand -hex 32`.
- **Never commit a real `JWT_SECRET`** to git. `.env` is gitignored (verify this).

### Verification rules (acceptance criteria for 1-3)
| Tamper | Expected |
|---|---|
| Expired token (`exp` in the past) | 401 |
| Signature tampered (last byte flipped) | 401 |
| Forged token signed with wrong secret | 401 |
| Token with no `sub` | 401 |
| Well-formed token, user no longer exists in DB | 401 (not 404 — don't leak existence) |
| Well-formed token, user exists | request.state.user_id set; route proceeds |

---

## 6. API design

All under prefix `/api/v1/auth`.

| Method | Path | Auth | Body | Response | Errors |
|---|---|---|---|---|---|
| POST | `/auth/register` | public | `RegisterRequest` | `201 AuthResponse` | 409 email taken; 422 weak password |
| POST | `/auth/login` | public | `LoginRequest` | `200 AuthResponse` | 401 bad credentials |
| GET | `/auth/me` | **required** | — | `200 AuthUser` | 401 |

### Request / response DTOs (pydantic)
```python
class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=64)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=72)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=72)

class AuthUser(BaseModel):
    id: str
    username: str
    email: str

class AuthResponse(BaseModel):
    user: AuthUser
    token: str
```
- **`AuthResponse` matches the frontend's existing `AuthResponse`** ([auth.ts:18-21](file:///d:/code/crescendo_practice-main/crescendo_practice-main/frontend/src/api/auth.ts#L18-L21)) — the frontend mock can be deleted and replaced with real HTTP calls without touching `useAuthStore`.
- **Use `pydantic.EmailStr`** for validation (requires `email-validator` dep — add to pyproject).
- **Login returns 401, not 403 or 404** — same information-leak principle as 1-9: "wrong password" and "no such email" must be indistinguishable. Use a generic `"Invalid email or password"` message.

### Error responses
- 401 / 409 / 422 all return `{"detail": "..."}` — matches the global exception handler convention in [errors.py](file:///d:/code/crescendo_practice-main/crescendo_practice-main/backend/src/crescendo/bootstrap/errors.py).
- Add `EmailAlreadyRegisteredError` and `InvalidCredentialsError` as typed exceptions, register handlers in `register_exception_handlers` (same pattern as `JobNotFoundError`).

---

## 7. Public vs protected routes

### Public (no token)
- `/`, `/health`, `/docs`, `/openapi.json`, `/redoc` (existing)
- `/api/v1/auth/register`, `/api/v1/auth/login` (new)
- `OPTIONS` on any path (CORS preflight — existing behavior in [`APIKeyMiddleware.dispatch`](file:///d:/code/crescendo_practice-main/crescendo_practice-main/backend/src/crescendo/adapters/inbound/http/middleware.py#L24-L25))

### Protected (token required)
- Everything else under `/api/v1/*` except the two auth endpoints above.

### Implementation
Replace `APIKeyMiddleware` with `JWTAuthMiddleware` (same `_PUBLIC_PATHS` set + the two new auth paths). On a non-public `/api/v1/*` request:
1. Read `Authorization: Bearer <token>` header.
2. Missing header / wrong scheme → 401.
3. `jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])` — any `JWTError` → 401.
4. Look up `sub` in DB; if missing → 401.
5. Set `request.state.user_id = sub`; call next.

**Why middleware (not a per-route `Depends`)**: the existing code uses middleware for auth ([middleware.py](file:///d:/code/crescendo_practice-main/crescendo_practice-main/backend/src/crescendo/adapters/inbound/http/middleware.py)), and replacing it 1-for-1 keeps the blast radius small. A `Depends(get_current_user)` is more "FastAPI-idiomatic" but would require touching every route file — defer to a later cleanup.

**Optional FastAPI dependency for routes that need the user object**:
```python
def get_current_user_id(request: Request) -> str:
    user_id = getattr(request.state, "user_id", None)
    if user_id is None:
        raise HTTPException(401)
    return user_id
```
Routes that need `user_id` declare it as a parameter; routes that don't (e.g. `/models`) ignore it. This is the seam 1-6 will use to push `project_id` into repository signatures.

---

## 8. Module / file layout (hexagonal architecture)

```text
src/crescendo/
  domain/models/
    user.py                  # User dataclass (id, email, username) — no password_hash here
  application/
    ports/outbound.py        # add UserRepositoryPort (save, get_by_email, get_by_id)
    auth/
      hash.py                # PasswordHasher port + BcryptPasswordHasher adapter
      jwt_service.py         # JwtService port + PyJwtService adapter
      register.py            # RegisterUseCase
      login.py               # LoginUseCase
  adapters/outbound/
    user_repository/
      orm.py                 # UserRow (or extend existing orm.py — see decision below)
      postgres_user_store.py # PostgresUserStore implementing UserRepositoryPort
  adapters/inbound/http/
    routers/auth.py          # /auth/register, /auth/login, /auth/me
    middleware.py            # JWTAuthMiddleware (replaces APIKeyMiddleware)
  bootstrap/
    config.py                # + JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRE_MINUTES
    container.py             # wire UserRepo, PasswordHasher, JwtService, use cases
```

### Decision: extend existing `orm.py` vs new file
**Extend [`orm.py`](file:///d:/code/crescendo_practice-main/crescendo_practice-main/backend/src/crescendo/adapters/outbound/job_repository/orm.py)** — `Base` lives there, and Alembic's `target_metadata = Base.metadata` ([env.py:18](file:///d:/code/crescendo_practice-main/crescendo_practice-main/backend/alembic/env.py#L18)) auto-detects new tables. Adding `UserRow` to a new file would require importing it into `orm.py` (or env.py) anyway. Keep one ORM module. (We can rename the file later if it grows unwieldy — not now.)

### Decision: separate `user_repository/` vs in `job_repository/`
**New `adapters/outbound/user_repository/` directory.** `job_repository/` is about attack jobs; mixing user rows in there muddies the bounded context. Same `Base` metadata, just a different adapter folder.

---

## 9. Container wiring ([container.py](file:///drescendo_practice-main/crescendo_practice-main/backend/src/crescendo/bootstrap/container.py))

Add to `Container.__init__`:
```text
self.user_store = PostgresUserStore(settings.DATABASE_URL)   # shares engine config pattern with PostgresJobStore
self.password_hasher = BcryptPasswordHasher()
self.jwt_service = PyJwtService(
    secret=settings.JWT_SECRET,
    algorithm=settings.JWT_ALGORITHM,
    expire_minutes=settings.JWT_EXPIRE_MINUTES,
)
self.register_use_case = RegisterUseCase(
    user_repo=self.user_store,
    hasher=self.password_hasher,
    jwt=self.jwt_service,
)
self.login_use_case = LoginUseCase(
    user_repo=self.user_store,
    hasher=self.password_hasher,
    jwt=self.jwt_service,
)
```

- **Share the engine?** For now, `PostgresUserStore` creates its own `AsyncEngine` like `PostgresJobStore` does. Pool size is small (5+5); two engines is fine. If we later see pool exhaustion, refactor to a shared engine — not now.
- **Startup/shutdown**: `user_store` has no schema to create beyond what Alembic handles; `ping` is covered by `PostgresJobStore.ping` in `/health`. No new lifecycle hooks needed.

---

## 10. Security decisions & trade-offs

| Decision | Choice | Why | Trade-off |
|---|---|---|---|
| Hash algorithm | bcrypt | Mature, low-dep, sufficient | argon2 stronger vs GPU; revisit if threat model grows |
| JWT algorithm | HS256 | Single service, simple | Can't delegate verification; fine for v1 |
| Token storage (frontend) | localStorage (existing) | Already there; works with SPA | XSS exfiltration risk — mitigate with CSP later, not this ticket |
| Token in header vs cookie | `Authorization: Bearer` | SPA standard; no CSRF | Requires frontend interceptor (1-8) |
| Refresh token | **No** (this round) | Adds revocation complexity | Users re-login every 30min; revisit if UX complaints |
| Login error message | Generic "Invalid email or password" | No user enumeration | Worse UX for "wrong email" typo — acceptable |
| `/auth/me` on deleted user | 401, not 404 | No existence leak | — |
| `username` unique? | **No** | Avoids UX pain; not security-bearing | Add unique later if needed |
| Password max length | 72 (bcrypt limit) | Avoid silent truncation | Long passphrase users must shorten — rare |

### What we explicitly do **not** do
- No email verification flow (Phase 1 scope: register + login + auth).
- No password reset flow (same).
- No rate limiting on `/auth/login` (this is a real gap — **flag for Phase 3 security audit**, don't ship to prod without it).
- No token revocation / denylist (no refresh tokens → access tokens die on expiry; acceptable for 30min).

---

## 11. Dependencies to add to [pyproject.toml](file:///d:/code/crescendo_practice-main/crescendo_practice-main/backend/pyproject.toml#L10-L22)

```text
passlib[bcrypt]>=1.7.4
PyJWT>=2.8.0
email-validator>=2.1.0      # required by pydantic EmailStr
```
- `passlib[bcrypt]` pulls `bcrypt` native lib (wheels available on Windows/Linux/macOS).
- `PyJWT` is pure-python, no native deps.
- `email-validator` is the dep `pydantic.EmailStr` needs at runtime.

---

## 12. .env.example additions

```env
# --- Auth (Phase 1) ---
# Generate with: openssl rand -hex 32
JWT_SECRET=
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=30
```
- `JWT_SECRET` left blank in `.env.example`; real value only in local `.env` (gitignored). `Settings._validate_required` rejects blank.

---

## 13. What changes in [errors.py](file:///d:/code/crescendo_practice-main/crescendo_practice-main/backend/src/crescendo/bootstrap/errors.py)

Add two typed exceptions + handlers, same pattern as `JobNotFoundError`:
```text
EmailAlreadyRegisteredError → 409 {"detail": "Email already registered"}
InvalidCredentialsError     → 401 {"detail": "Invalid email or password"}
```
Keep the generic `Exception → 500` handler as the catch-all. **Do not** remove it — it's the last line of defense.

---

## 14. Acceptance checklist (maps to ticket)

- [ ] `users` table migration upgrades and downgrades cleanly.
- [ ] Register persists a row; DB shows a bcrypt hash, no plaintext.
- [ ] Duplicate email registration → 409.
- [ ] Login with correct credentials → 200 + `{user, token}`.
- [ ] Login with wrong password → 401 with generic message.
- [ ] `GET /auth/me` with valid token → 200; with expired/tampered/forged token → 401.
- [ ] Old `APIKeyMiddleware` code is deleted; `_PUBLIC_PATHS` still includes `/health`, `/docs`, etc.
- [ ] `/api/v1/models` (no auth) still works — wait, it's under `/api/v1/*` so it **becomes protected**. Confirm with team: is `/models` public or protected? **Default: protected** (only logged-in users should see the model list).
- [ ] Frontend mock `api/auth.ts` can be deleted and replaced with real HTTP calls against `/auth/register` + `/auth/login` without changing `useAuthStore`'s contract.

---

## 15. Open questions (need answers before implementation)

1. **Is `/api/v1/models` public or protected?** Currently under `/api/v1/*` so it becomes protected by default. Is that intended? (My recommendation: protected — no reason for anonymous users to see the target list.)
2. **`username` uniqueness** — confirm OK to leave non-unique for v1?
3. **Token lifetime** — 30 min acceptable, or do we want longer (e.g. 2h) for demo-friendliness?
4. **Should `/auth/register` rate-limit** now or defer to Phase 3? (My rec: defer, but note it as a known gap.)
5. **Email validation strictness** — `EmailStr` rejects valid-but-unusual addresses (e.g. `user+tag@domain`); acceptable?

---

## 16. What the next person can start implementing without guessing

1. Add the 3 deps to `pyproject.toml`; `pip install -e ".[dev]"`.
2. Add `UserRow` to `orm.py`; write migration `0002_users`.
3. Add `JWT_SECRET` etc. to `Settings` + `.env.example`; extend `_validate_required`.
4. Create `domain/models/user.py`, `UserRepositoryPort`, `PostgresUserStore`.
5. Create `BcryptPasswordHasher`, `PyJwtService` adapters.
6. Create `RegisterUseCase`, `LoginUseCase`.
7. Create `routers/auth.py` with the 3 endpoints + DTOs.
8. Replace `APIKeyMiddleware` with `JWTAuthMiddleware`; update `_PUBLIC_PATHS`.
9. Wire everything in `Container.__init__`.
10. Write tests (1-9 will add the cross-user authz tests; for 1-1, at minimum: register → login → /me round-trip, and the 3 token-tamper cases).

The auth model is **bcrypt password hashes + HS256 JWT in `Authorization: Bearer` header, 30-min expiry, no refresh token, identity = `sub` claim = user UUID**. No one implementing this needs to re-derive those choices.
