# AXIOME — development environment

AXIOME is a planned 2D social strategy game: one player and three AI characters
face challenges across ten floors. This scaffold supplies development tools only.
There are no API endpoints, React components, database tables, migrations, or game
rules. Vite serves a static environment placeholder.

## Requirements and setup

Verified on Ubuntu 25.10 with Python **3.13.7**, Node.js **22.23.2**, npm **10.9.8**,
Docker Engine **29.10.0**, and Docker Compose **5.4.0**. Python 3.13 with `venv`
and Node 22.22.2+ within major 22 are required by the pinned environment.

If Python cannot create a virtual environment, run these commands yourself:

```bash
sudo apt update
sudo apt install python3-venv
```

From the repository root (all commands below assume that directory):

```bash
test -f .env || cp .env.example .env
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install --require-hashes -r backend/requirements.lock
npm --prefix frontend ci
docker compose up -d --wait
```

Dependencies are installed locally in `backend/.venv` and `frontend/node_modules`.
PostgreSQL 17 is pinned by image digest, with a persistent named volume. It binds
to **127.0.0.1:5433**, avoiding the existing local database on port 5432.
The `.env.example` credentials are disposable local development values.
`LLM_PROVIDER=mock` records the intended setup; no provider or API key is needed.

## Run and check

```bash
# Database health and an interactive SQL prompt
docker compose ps
docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
# Inside psql: SELECT version();  (exit with \q)

# Backend dependency and tool checks; there is no backend application to serve yet
backend/.venv/bin/python -m pip check
backend/.venv/bin/uvicorn --version
backend/.venv/bin/alembic --version
backend/.venv/bin/pytest --version
backend/.venv/bin/ruff --version

# Frontend checks
npm --prefix frontend run lint
npm --prefix frontend run build
npm --prefix frontend test

# Start Vite; open http://127.0.0.1:5173
npm --prefix frontend run dev
```

Vitest currently reports **no tests**, permitted for this empty scaffold. Running
pytest without `--version` also collects no tests (exit code 5). These are tool
checks, not application test results. Vitest defaults to Node; add a browser/DOM
test environment when UI tests are introduced.

Stop Vite with **Ctrl+C**. Stop PostgreSQL with `docker compose stop`;
`docker compose up -d --wait` starts it again. Data remains in the named volume.
If port 5433 is occupied, change `DB_PORT` in `.env` and recreate the service with
`docker compose up -d --wait`. PostgreSQL credentials initialize a fresh volume;
editing them later does not change users/passwords in an existing database.

## Feature ownership

Each feature has matching empty folders under `backend/src/axiome/features/`
and `frontend/src/features/`, retained in Git with `.gitkeep` files:

| Owner | Folder | Full-stack responsibility |
|---|---|---|
| 1 | `game_lifecycle` | Game lifecycle and saving |
| 2 | `map_movement` | Map and movement |
| 3 | `dialogue_relationships` | Dialogue and relationships |
| 4 | `ai_memory` | AI characters and memory |
| 5 | `challenges_floors` | Challenges and floors |

Shared backend folders: `backend/src/axiome/shared/{engine,database,contracts}`.
Shared frontend folders: `frontend/src/shared/{api,contracts,game}`.
Both projects also have empty `tests/` folders. Feature owners can place their
API, UI, persistence, and tests inside their own feature as development begins.

The original requirements are in `docs/`; proposed architecture and reference
data shapes are in `AXIOME-docs/`, particularly `AXIOME-docs/contracts/`.
Those files and `design/` remain unchanged. Pending rules remain pending.

## Dependency versions

Exact direct versions are in `backend/pyproject.toml` and `frontend/package.json`;
transitive dependencies are locked in `backend/requirements.lock` (with hashes)
and `frontend/package-lock.json`. TypeScript **6.0.3** is pinned because the current
TypeScript ESLint plugin supports versions below 6.1. React, Vite, Phaser, and
the other tools use stable releases compatible with these pins.

After an intentional Python dependency edit, regenerate the lock from `backend/`:

```bash
cd backend
.venv/bin/pip-compile --extra dev --generate-hashes --allow-unsafe --strip-extras \
  --output-file requirements.lock pyproject.toml
```

For frontend updates, edit exact versions and run `npm install` in `frontend/`
to update its lock. Use `npm ci` for normal setup. Keep dependency changes separate
from feature work to reduce conflicts.
