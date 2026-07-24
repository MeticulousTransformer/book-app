# Book App

Creative writing and worldbuilding app with:

- FastAPI + SQLAlchemy + SQLite backend
- React + Vite + Tailwind frontend
- Hierarchy: World -> Book -> Main Section -> Subsection -> Entry
- World entities: Character, Place, Event, Faction, Item, Tag, ImageAsset

## 1. Project structure

```text
backend/
  app/
    api/         # Routers + dependency wiring
    core/        # Config, DB engine/session, storage helpers
    models/      # SQLAlchemy models
    schemas/     # Pydantic request/response models
    services/    # Business logic layer
    scripts/     # Local setup scripts (init_db, seed_data)
    main.py      # FastAPI app entrypoint
frontend/
  src/
    app/         # Router + providers
    components/  # Reusable UI
    features/    # Feature-level UI + hooks
    lib/api/     # API client modules
    pages/       # Route pages
```

## 2. Prerequisites

- Python 3.12 or 3.13 (recommended)
- Node.js 18+ and npm

Notes:

- The pinned backend dependencies in this project are validated on Python 3.12/3.13.
- Python 3.14 may fail on `pydantic-core` build with current pins.

## 3. Backend setup (exact steps)

Run from repository root:

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Initialize database tables:

```powershell
python -m app.scripts.init_db
```

Seed sample data (idempotent):

```powershell
python -m app.scripts.seed_data
```

If you want a clean reseed:

```powershell
python -m app.scripts.seed_data --reset
```

Start backend server:

```powershell
uvicorn app.main:app --reload
```

Backend URLs:

- API base: `http://127.0.0.1:8000/api/v1`
- Health: `http://127.0.0.1:8000/api/v1/health/`
- Local uploads (dev): `http://127.0.0.1:8000/uploads/...`

## 4. Frontend setup (exact steps)

Open a second terminal from repository root:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Frontend URL:

- `http://127.0.0.1:5173` (or `http://localhost:5173`)

The frontend uses `VITE_API_BASE_URL` from `frontend/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

## 5. Database initialization and seed data details

`python -m app.scripts.init_db`:

- Loads SQLAlchemy models
- Creates all tables (`create_all`) against `DATABASE_URL`

`python -m app.scripts.seed_data`:

- Creates one sample world: `Aetherfall`
- Creates one sample book: `The Ember Archive`
- Creates:
  - 2 main sections
  - 3 subsections
  - 4 entries
  - 3 characters
  - 3 places
  - 2 events
- Creates entry-to-entity links (characters/places/events) for demo navigation
- If `Aetherfall` already exists, seed is skipped safely

`python -m app.scripts.seed_data --reset`:

- Drops all tables
- Recreates schema
- Re-seeds from scratch

## 6. Architecture summary

Backend architecture:

- Router layer (`app/api/routers/*`): thin HTTP endpoints
- Service layer (`app/services/*`): validation, business rules, relation handling
- Schema layer (`app/schemas/*`): request/response contracts
- Model layer (`app/models/*`): persistence structure and relations
- Core layer (`app/core/*`): settings, DB session/engine, file storage helpers

Frontend architecture:

- Route pages (`src/pages/*`) compose feature modules
- Feature modules (`src/features/*`) own local view logic and state
- Shared UI (`src/components/*`) stays reusable and mostly stateless
- API modules (`src/lib/api/*`) keep HTTP access centralized

Why this stays maintainable:

- Route handlers stay thin
- Business logic is testable in services/hooks
- Consistent naming between models, schemas, routes, and API client methods

## 7. Known limitations (v1)

- No authentication/authorization yet
- No Alembic migrations yet (schema uses `create_all`)
- SQLite only (single-file DB, limited write concurrency)
- Search ranking is intentionally simple (not relevance-scored)
- No background workers for heavy tasks (e.g., image processing)
- No comprehensive automated test suite yet

## 8. Future upgrade path

### PostgreSQL migration path

1. Add Alembic and generate initial migration from current schema.
2. Switch `DATABASE_URL` in backend `.env` to PostgreSQL, for example:
   `postgresql+psycopg://user:password@localhost:5432/book_app`
3. Run migrations in each environment instead of `create_all`.
4. Add DB indexes for high-traffic filters/search fields.
5. Add backup strategy and environment-specific DB configs.

### Authentication/authorization path

1. Add `users` table (email, password hash, role, timestamps).
2. Implement JWT auth endpoints (login/refresh/logout).
3. Attach ownership/permissions to worlds and nested resources.
4. Enforce auth + permission checks in dependencies/services.
5. Add role-based controls (`reader`, `writer`, `admin`) and audit logging.

## 9. Quick sanity checks

After backend + frontend are running:

1. Open `http://127.0.0.1:8000/api/v1/health/` and confirm `status: "ok"`.
2. Open `http://127.0.0.1:5173`.
3. Go to Search page and query `Aetherfall`, `Lyra`, or `Cinder`.
4. Open an entry editor and confirm linked character/place/event data appears in the relation panel.

## 10. Troubleshooting

If `pip install -r requirements.txt` fails on `pydantic-core` with Python 3.14:

1. Remove the broken virtual environment.
2. Recreate it with Python 3.12.
3. Reinstall requirements.

```powershell
cd backend
deactivate
Remove-Item -Recurse -Force .venv
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
