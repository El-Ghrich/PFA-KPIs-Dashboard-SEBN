# Deploy to Vercel (single project, Vercel Services)

The app is configured as **one Vercel project** with two [Vercel Services](https://vercel.com/docs/services) defined in the root `vercel.json`:

| Service | Root | Framework | Routing |
| --- | --- | --- | --- |
| `frontend` | `Frontend/` | `vite` | Everything else (`/(.*)`) + SPA fallback to `/index.html` |
| `backend` | `Backend/` | `fastapi` (`app.main:app`) | `/api/:path*` and `/health` |

Because rewrites preserve the original path, `/api/v1/...` from the browser reaches FastAPI at `/api/v1/...` (matching `API_V1_STR=/api/v1`), with no CORS or separate backend domain needed.

## One-time setup

1. Import the GitHub repository into Vercel with **Root Directory = repository root** (leave it as `.`) and **Framework Preset = Vercel Services** (or let Vercel detect it from the root `vercel.json`).
   - Do **not** set the Root Directory to `Frontend/` — Vercel needs the root `vercel.json` to see both services.
2. Enable automatic Git deployments (Vercel does this by default on import): every push to the production branch deploys Production, and every PR / push to another branch creates a Preview deployment with both services.
3. Add a Postgres database (e.g. Vercel Storage Postgres or Neon) and set these **Project Environment Variables** (for Production and Preview as needed):

   | Variable | Required | Notes |
   | --- | --- | --- |
   | `DATABASE_URL` (or `NEON_DATABASE_URL`) | Yes | Postgres connection string; `postgres://` and `postgresql://` are converted to `postgresql+asyncpg://` automatically. |
   | `JWT_SECRET_KEY` | Yes | Strong random secret (e.g. `openssl rand -hex 32`). Never commit it. |
   | `ENVIRONMENT` | No | Defaults to `production` when `VERCEL` is set, so you usually don't need to set it. Set explicitly to `production` if you want to be sure. |
   | `PROJECT_NAME`, `VERSION`, `API_V1_STR`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `REFRESH_TOKEN_EXPIRE_DAYS` | No | Sensible defaults are built into `Backend/app/core/config.py`. |

   `VITE_API_BASE_URL` does **not** need to be set on Vercel: `Frontend/src/api/client.ts` defaults to the same-origin `/api/v1`.

   The backend runs on Python **3.12** (`Backend/.python-version`, `Backend/pyproject.toml`), required by Vercel's Python runtime.

4. Apply the database schema once to each database you use (Vercel Functions do not run migrations at startup):

   ```bash
   cd Backend
   ENVIRONMENT=production DATABASE_URL="<your-postgres-url>" JWT_SECRET_KEY="<your-secret>" uv run alembic upgrade head
   ```

## Verify

- `GET /health` → `{"status":"ok","project":"HCM-S CIM3 KPI Dashboard"}`
- `GET /api/v1/openapi.json` → FastAPI OpenAPI schema
- Any frontend route (e.g. `/dashboard`) → loads the Vite SPA

## Local check

Run both services with the same routing using the Vercel CLI from the repository root:

```bash
vercel dev
```

For plain local development, `Frontend/.env` uses `/api/v1` and `Frontend/vite.config.ts` proxies `/api/` to `http://localhost:8000`, so the existing Docker/uv dev workflow still works unchanged.
