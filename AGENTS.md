# AGENTS: fundacion-sangre-verde

This is a Django 6.1.2 project. Read on to avoid common pitfalls.

## ⚙️ Quickstart

**Activate the virtual environment:**

```powershell
.\entorno_fsv\Scripts\activate
```

**Start the dev server:**

```powershell
python manage.py runserver
```

The `manage.py` sets `DJANGO_SETTINGS_MODULE=config.settings.local` by default.

## 🗄️ Database

- **Local dev**: `config/settings/local.py` reads `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT` from `.env`.
- When `.env` is absent, `config/settings/base.py` uses `db.sqlite3` (default).
- **Never commit `.env`** — it's in `.gitignore`. Use `.env.example` as a template.
- Docker dev stack: `docker-compose up -db` then `docker-compose up web`.

**Migrations:**

```powershell
python manage.py makemigrations
python manage.py migrate
```

All app migrations live under `applications/*/migrations/`.

## 📦 App structure (monorepo-style)

Each app owns its directory under `applications/`:

| App | Owner/Notes |
|---|---|
| `core` | Base app, empty models |
| `usuarios` | `AreaAtencion`, `Rol`, `Usuario` models — manages auth & roles |
| `solicitudes` | Requests (currently stub views/models) |
| `voluntarios` | Volunteers (stub) |
| `donaciones` | Donations (stub) |
| `permutas` | Permutations/exchanges (stub) |

**Never assume an app has models/views — check `applications/*/models.py` first.**

## 🧪 Testing

- All `applications/*/tests.py` files are currently stubs (`# Create your tests here`).
- No test runner config (no pytest/tox/Makefile). To run whatever tests exist:

```powershell
python -m django test
```

- Integration tests may require PostgreSQL + `.env` loaded.

## 🎨 Django Jazzmin admin

- The admin is customized via `config/settings/base.py`'s `JAZZMIN_SETTINGS`.
- Apps are auto-registered if their `admin.py` registers models.
- Currently registered: `AreaAtencion`, `Rol`, `Usuario` (in `usuarios/admin.py`).
- Other apps have stub `admin.py` files — uncomment/register as needed.

## 📁 What's gitignored & why

```
entorno_fsv/     # venv — never commit
__pycache__/
*.pyc
.env             # local DB keys — never commit
db.sqlite3       # local dev only
staticfiles/     # collected static files
```

## ⚠️ Common gotchas

- **`DJANGO_SETTINGS_MODULE`**: `manage.py` hardcodes `config.settings.local`. If you run `django-admin` directly, you'll need to pass `--settings=config.settings.local` or set the env var.
- **Static files**: `collectstatic` outputs to `staticfiles/`. In Docker, `volumes: .:/app` keeps this dev-friendly; in production, run `python manage.py collectstatic --clear`.
- **OpenAI key**: `OPENAI_API_KEY` is read from `.env` but only used if/when OpenAI code is wired in. Not required for basic Django runtime.
- **`db.sqlite3`**: Used only when `.env` is absent. Switch to `.env` + PostgreSQL for local dev matching Docker/production.

## 📚 Referenced sources

- `.env.example` — template for environment variables
- `docker-compose.yml` — dev services (db + web)
- `Dockerfile` — production image build
- `config/settings/*.py` — Django settings hierarchy