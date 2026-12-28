# Credit Rating Data Mart

A full-stack **Slowly Changing Dimension (SCD Type-2)** Credit Rating Data Mart and analytics platform built with **FastAPI**, **SQLAlchemy (async)**, **SQLite/aiosqlite**, **Pandas**, and **React + Vite + Tailwind CSS + Recharts**.

It ingests multi-vendor rating feeds (**Moody's**, **S&P**, **Fitch**), preserves full effective-dated rating lifecycles, normalizes agency codes onto a unified 22-tier credit quality scale, detects cross-agency rating divergence anomalies, and exports multi-sheet Excel reports.

---

## Architecture & Project Structure

```text
credit-rating-datamart/
├── .github/workflows/ci.yml   # GitHub Actions CI (ruff, pytest, eslint, vite build)
├── backend/
│   ├── app/
│   │   ├── api/               # FastAPI dependency injection & versioned route handlers
│   │   ├── core/              # Pydantic settings & structured logging
│   │   ├── db/                # Async SQLAlchemy engine & session lifecycle
│   │   ├── etl/               # Chronological CSV ingestion & idempotent SCD Type-2 engine
│   │   ├── models/            # Star schema ORM models (Dim & Fact tables)
│   │   ├── schemas/           # Pydantic v2 response models
│   │   ├── services/          # Analytics, divergence scoring, audit log & Excel generation
│   │   └── main.py            # App factory with automatic DB initialization & startup seeding
│   ├── data/raw/              # Agency CSV feeds (moodys.csv, sp.csv, fitch.csv)
│   ├── scripts/               # Synthetic data & anomaly generator (simulate_data.py)
│   ├── tests/                 # Async pytest unit & API integration tests
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── requirements.txt
│   └── requirements-dev.txt
├── frontend/
│   ├── src/
│   │   ├── components/        # Modular dashboard, SCD history, analytics & audit views
│   │   ├── services/          # Axios API client (uses Vite /api proxy or VITE_API_BASE_URL)
│   │   ├── utils/             # Rating rank colors, chart series builder & formatters
│   │   └── App.jsx
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   └── vite.config.js
├── docker-compose.yml
├── Makefile
├── run_app.bat                # Windows quick launcher
├── run_app.sh                 # macOS / Linux quick launcher
└── .env.example
```

---

## Star Schema Data Model

- **`dim_vendor`**: Rating agencies (`S&P`, `Moody's`, `Fitch`) with unique surrogate and business keys.
- **`dim_security`**: Tracked securities with exchange codes and SCD Type-2 validity windows (`valid_from`, `valid_to`, `is_current`).
- **`dim_rating_type`**: Rating horizon dimension (`Long Term`, `Short Term`).
- **`rating_master`**: Normalized `(vendor_code, rating_code) -> rating_rank` mapping (`1 = AAA/Aaa` through `22 = D/C`) enabling cross-agency comparison.
- **`fact_credit_rating`**: Effective-dated SCD Type-2 fact table (`rating_start_date`, `rating_end_date`, `previous_rating_code`, `loaded_at`).

---

## Quick Start (Local Development)

### 1. Backend Setup

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```

On startup, FastAPI automatically initializes the SQLite database (`backend/data/credit_rating_dm.db`), seeds `rating_master`, and ingests raw CSV feeds if the fact table is empty.

- Interactive Swagger UI: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/api/health`

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

- Dashboard UI: `http://localhost:5173`

### One-Command Launchers

- **Windows**: `run_app.bat`
- **macOS / Linux**: `./run_app.sh`
- **Docker Compose**: `docker compose up --build`

---

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/health` | API and database health check |
| `GET` | `/api/stats` | Portfolio KPIs, average divergence, and anomaly counts |
| `GET` | `/api/analytics` | Agency coverage, tier distribution, and divergent watchlist |
| `GET` | `/api/securities` | Securities with current ratings and spread (`?search=`) |
| `GET` | `/api/securities/{id}/history` | Full SCD Type-2 rating history for a security |
| `POST` | `/api/etl/sync` | Idempotent chronological ingestion from `data/raw/*.csv` |
| `GET` | `/api/export` | Download multi-sheet `.xlsx` workbook (Current + SCD2 History) |
| `GET` | `/api/logs` | Recent ETL & rating transition audit stream |

---

## Testing & Code Quality

```bash
# Backend lint & async test suite
cd backend
ruff check app tests
pytest -v

# Frontend lint & production build
cd frontend
npm run lint
npm run build
```

To regenerate synthetic sample feeds with forced cross-agency divergence anomalies:

```bash
cd backend
python -m scripts.simulate_data
```

---

## License

[MIT](LICENSE)
