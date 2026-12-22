# TeamBoard — B2B Knowledge Base API

TeamBoard is a Django + Django REST Framework backend for a B2B Knowledge Base API service with JWT authentication, automatic API key generation via Django signals, atomic query logging, and an admin usage summary dashboard.

## Prerequisites

- Python 3.11+
- Docker & Docker Compose (for PostgreSQL)

## 1. Environment Setup

Create and activate a virtual environment, then install dependencies:

```bash
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
```

Copy `.env.example` to `.env` (or edit `.env` directly):

```bash
cp .env.example .env
```

Default `.env` values:

```env
SECRET_KEY=teamboard-dev-secret-key-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=teamboard_db
DB_USER=teamboard_user
DB_PASSWORD=teamboard_pass
DB_HOST=localhost
DB_PORT=5432
```

## 2. Database Setup (PostgreSQL via Docker)

Start the PostgreSQL container:

```bash
docker compose up -d
```

Verify the container is running:

```bash
docker ps
```

## 3. Apply Migrations

Run Django migrations to create all tables (`Company`, `KBEntry`, `QueryLog`, and Django auth tables):

```bash
python manage.py migrate
```

## 4. Seed Knowledge Base Entries

Populate the Knowledge Base with 12 initial Q&A entries across all categories (`api`, `database`, `cloud`, `framework`, `general`):

```bash
python manage.py seed_kb
```

## 5. Run the Development Server

```bash
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/api/`.

## 6. API Endpoints

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `POST` | `/api/auth/register/` | Public | Register a new company, auto-generate `api_key`, return JWT |
| `POST` | `/api/auth/login/` | Public | Authenticate with username/password, return JWT + `api_key` |
| `POST` | `/api/kb/query/` | JWT Required | Search `KBEntry` by keyword and atomically log `QueryLog` |
| `GET` | `/api/admin/usage-summary/` | JWT + Admin Role | Return `total_queries`, `active_companies`, and `top_search_terms` |

## 7. Running Tests

With PostgreSQL running:

```bash
python manage.py test
```

Without PostgreSQL (SQLite fallback for local test verification):

```powershell
$env:USE_SQLITE='1'; python manage.py test
```

## 8. Postman Collection

Import `TeamBoard.postman_collection.json` into Postman to run all API test scenarios.
