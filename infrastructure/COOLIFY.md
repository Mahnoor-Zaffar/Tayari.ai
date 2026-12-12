# Deploying Tayari AI with Coolify

Coolify runs the whole stack — Next.js, FastAPI, Postgres — as Docker
containers on a VPS you control. This is the simplest self-hosted path: one
server, one deployment, WebSockets and background work included.

Files used:

| File | Purpose |
| --- | --- |
| `infrastructure/docker-compose.coolify.yml` | Compose stack (no proxy; Coolify provides TLS/routing) |
| `apps/api/Dockerfile` | API image, includes embedded Redis |
| `apps/web/Dockerfile` | Web image; `NEXT_PUBLIC_*` baked at build time |
| `infrastructure/.env.example` | Reference values for every variable |

### Validate the file locally

`docker compose config` fails until the required variables are set — that is
intentional (`:?`). Use the example values for a syntax check:

```bash
cd infrastructure
docker compose --env-file .env.example -f docker-compose.coolify.yml config
```

---

## 1. Server

- Ubuntu/Debian VPS, **2–4 GB RAM** (Coolify itself uses ~1–1.5 GB; the app
  needs room for Postgres and AI-heavy requests).
- Open ports **22, 80, 443**.
- Install Coolify following the official guide:
  <https://coolify.io/docs/installation>

Then open the Coolify dashboard and create a **Project** + **Environment**.

## 2. Create the resource

1. **+ New** → **Public Repository** (or your Git app) → select the repo.
2. **Build strategy: Docker Compose**.
3. Set:
   - **Base Directory:** `infrastructure`
   - **Docker Compose Location:** `docker-compose.coolify.yml`
4. Save and reload the configuration. Coolify parses four services:
   `db`, `migrate`, `api`, `web` (`migrate` is a one-shot container).

> Do not also deploy `infrastructure/docker-compose.prod.yml`: it bundles its
> own Traefik, which conflicts with Coolify's proxy on ports 80/443.

## 3. Environment variables

Coolify creates an editable variable for every `${VAR}` in the compose file.
Fill these in **Environment Variables**:

### Required

| Variable | Value |
| --- | --- |
| `POSTGRES_USER` | e.g. `tayari` |
| `POSTGRES_PASSWORD` | strong password (letters/digits only — it is embedded in a URL) |
| `POSTGRES_DB` | `tayari` |
| `JWT_SECRET_KEY` | long random string, stable across deploys |
| `CORS_ORIGINS` | JSON list, e.g. `["https://app.example.com"]` |
| `FRONTEND_URL` | `https://app.example.com` |
| `PUBLIC_API_URL` | `https://api.example.com` |
| `NEXT_PUBLIC_API_URL` | `https://api.example.com/api/v1` (build arg) |

Generate the JWT key with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

### Optional

- `OPENAI_API_KEY`, `DEEPGRAM_API_KEY`, `RESEND_API_KEY`, `SENTRY_DSN`,
  `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`
- `SUPABASE_URL` / `SUPABASE_SERVICE_KEY` (social login)
- `STORAGE_ENDPOINT` / `STORAGE_ACCESS_KEY` / `STORAGE_SECRET_KEY` /
  `STORAGE_BUCKET` / `STORAGE_REGION` (S3/MinIO uploads; leave blank to use the
  `uploads` volume)
- `NEXT_PUBLIC_SUPABASE_URL` / `NEXT_PUBLIC_SUPABASE_ANON_KEY` if social login
  is enabled (also build args)
- `AI_MAX_TOKENS_PER_INTERVIEW` (default `10000`),
  `AI_COST_CAP_DOLLARS` (default `0.30`)
- Feature flags: `NEXT_PUBLIC_FF_*` (default `1`)

**`NEXT_PUBLIC_*` values are build args, not runtime env.** Changing one
requires a rebuild/redeploy of `web`, not just a restart.

## 4. Domains

In the resource's **Domains** tab, add one domain per HTTP service. Always
include the container's internal port:

| Service | Domain value |
| --- | --- |
| `api` | `https://api.example.com:8000` |
| `web` | `https://app.example.com:3000` |

Coolify generates the proxy labels and certificates. No `ports:` entries are
needed (and publishing ports bypasses the proxy).

## 5. Deploy

Select **Deploy**. On each deployment Coolify runs:

1. `migrate` → `uv run alembic upgrade head` (exits when done)
2. `api` → starts once `migrate` succeeds and `db` is healthy
3. `web` → starts once `api` is healthy

## 6. Smoke test

```bash
curl -fsS https://api.example.com/health
```

Then in the browser:

1. Open `https://app.example.com` and register/login.
2. Create an interview and reach the session screen.
3. Upload a resume or job description, then start the interview and confirm
   the WebSocket connects (a live question appears).

## Operational constraints

- **Run exactly one `api` container.** Sessions (`SessionManager`), rate
  limits, and embedded Redis are process-local. Scaling `api` to 2+ replicas
  breaks WebSocket routing and silently multiplies rate limits. Postgres and
  the AI evaluation worker live inside that same container.
- **Restarting `api` drops live interviews.** State is snapshotted to
  Postgres, but not reloaded on boot. Deploy between interviews.
- **Uploads need the volume.** With `STORAGE_ENDPOINT` empty, files live in
  `/app/uploads` (the `uploads` named volume). Without it they vanish on
  redeploy.
- **Migrations run automatically** via the `migrate` service. If it fails,
  `api` will not start; fix the migration, then redeploy.
- **One database writer.** The stack assumes a single Postgres instance; use
  Coolify backups or `pg_dump` (below) before upgrades.

## Backups

```bash
# From the Coolify terminal or the server:
docker exec -t <db-container> pg_dump -U tayari -d tayari -Fc > tayari-$(date +%F).dump
```

Also back up the `uploads` volume (or move uploads to S3 and back up only
Postgres).

## Updating

Push to the tracked branch and redeploy. Migrations run before the API
restarts. If a release changes `NEXT_PUBLIC_*` values, Coolify rebuilds `web`
with the new build args automatically.

## Troubleshooting

| Symptom | Likely cause |
| --- | --- |
| `No Available Server` / 502 | Domain missing the internal port, or wrong service selected |
| Browser calls fail with CORS | `CORS_ORIGINS` does not contain the exact web origin |
| Web calls `localhost:8000` | `NEXT_PUBLIC_API_URL` was not set before the `web` build; rebuild |
| `api` unhealthy after deploy | `migrate` failed — check its logs |
| Uploads disappear after redeploy | `uploads` volume not mounted (check the container) |
| Login works, then 401s | JWT key changed between deploys — keep `JWT_SECRET_KEY` stable |
| WebSocket disconnects immediately | More than one `api` replica, or the domain points at the wrong port |
