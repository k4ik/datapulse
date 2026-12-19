# DataPulse

**A data ingestion and processing platform built with Python.**

DataPulse is a backend project designed around a common data engineering workflow: collecting information from external sources, transforming and validating incoming data, and persisting the results for further use.

It provides an API for managing data sources and collection operations, alongside processing pipelines for structured datasets and automated web data acquisition.

The project explores how these components fit together in a maintainable backend architecture.

## The Data Pipeline

DataPulse is organized around the lifecycle of incoming data:

```text
 External Sources
       |
       v
  Data Acquisition
  HTTP APIs / Web Scraping
       |
       v
  Data Processing
  Parsing / Validation / Normalization
       |
       v
  Data Persistence
  PostgreSQL / SQLAlchemy
       |
       v
  Collection History
  Execution Results / Error Tracking
```

Collection operations can also run automatically through a scheduled execution system.

## Core Capabilities

### 1. Source Management

Data sources are managed through a REST API.

Authenticated users can register and maintain their own sources, keeping source configuration and ownership separate between accounts.

Implemented operations include:
- Create and list sources.
- Retrieve an individual source.
- Update source configuration.
- Delete sources.
- Enforce authenticated ownership.

### 2. Data Acquisition

DataPulse currently explores two acquisition approaches.

**External API integration**

An HTTPX-based client consumes external REST APIs and handles JSON responses asynchronously.

**Web scraping**

An asynchronous scraper collects book information from [Books to Scrape](https://books.toscrape.com/), extracting titles, prices, ratings, and product URLs across multiple pages.

The scraper includes:
- Asynchronous HTTP requests.
- HTML parsing with BeautifulSoup.
- Pagination handling.
- Request timeouts.
- Retry handling for temporary network and server failures.

### 3. Data Processing

Incoming datasets are parsed and validated before persistence.

The processing pipeline supports:
- CSV and Excel (`.xlsx`) imports.
- Field validation and normalization.
- Rejection of invalid records with row-level error information.
- Duplicate detection during database insertion.
- CSV and Excel exports.

This separates data ingestion from the rules used to determine whether a record is suitable for storage.

### 4. Persistence and Collection History

PostgreSQL stores application data through SQLAlchemy ORM models.

Alembic manages schema evolution.

Collection runs are recorded with:
- Execution status.
- Number of records scraped.
- Number of records saved.
- Number of records skipped.
- Error information.
- Start and completion timestamps.

This makes collection operations traceable instead of treating scraping as an isolated script.

### 5. Automated Collection

APScheduler integrates recurring data acquisition into the application lifecycle.

The current implementation schedules book collection every 24 hours.

Execution includes:
- A single concurrent instance per scheduled job.
- Coalescing of missed executions.
- Collection history persistence.
- Success and failure logging.

### 6. Reliability and Observability

The acquisition workflow includes mechanisms to handle temporary failures and make execution easier to inspect.

- Exponential backoff for retryable HTTP failures.
- Configurable retry attempts.
- Console and rotating file logging.
- Error tracebacks for failed scheduled collections.
- Collection execution history.

## Architecture

The application separates HTTP handling, business logic, data access, and processing responsibilities.

```text
app/
├── core/
│   ├── config.py
│   ├── dependencies.py
│   ├── jwt.py
│   ├── logger.py
│   ├── retry.py
│   ├── scheduler.py
│   └── security.py
│
├── database/
│   ├── base.py
│   └── session.py
│
├── models/       # SQLAlchemy entities
├── schemas/      # Pydantic validation and serialization
├── routers/      # HTTP endpoints
├── services/     # Business logic and persistence workflows
├── processors/   # CSV/Excel import, validation, and export
└── scrapers/     # External web data acquisition

clients/          # External API clients
migrations/       # Alembic database migrations
tests/            # Automated test suite
docs/             # Design documentation
```

A typical scraping operation follows this path:

```text
POST /scraping/books
        |
        v
  Scraping Router
        |
        v
  Scraping Service
        |
        +----> Create Collection Run
        |
        v
  Book Scraper
        |
        v
  Validate / Extract Data
        |
        v
  Persistence Service
        |
        +----> Save New Books
        |
        v
  Complete Collection Run
        |
        v
  Return Collection Statistics
```

The same scraping service is used by both manual API requests and scheduled execution, keeping collection behavior centralized.

## Technology Stack

| Area | Technologies |
|---|---|
| Language | Python 3.12 |
| API | FastAPI, Pydantic |
| HTTP acquisition | HTTPX |
| Web scraping | BeautifulSoup |
| Data processing | Python CSV, openpyxl |
| Database | PostgreSQL, SQLAlchemy |
| Schema migrations | Alembic |
| Scheduling | APScheduler |
| Authentication | JWT, Argon2 |
| Testing | pytest, pytest-asyncio, pytest-cov |
| ASGI server | Uvicorn |

## API

The API exposes application health, authentication, source management, and collection operations.

Interactive documentation is generated automatically by FastAPI.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API welcome information |
| GET | `/about` | Application description |
| GET | `/version` | API version |
| GET | `/health/` | Health check |
| POST | `/auth/register` | Create an account |
| POST | `/auth/login` | Obtain an access token |
| GET | `/auth/me` | Retrieve the authenticated user |
| POST | `/sources/` | Create a data source |
| GET | `/sources/` | List owned sources |
| GET | `/sources/{source_id}` | Retrieve a source |
| PATCH | `/sources/{source_id}` | Update a source |
| DELETE | `/sources/{source_id}` | Delete a source |
| POST | `/scraping/books` | Execute book collection |
| GET | `/scraping/runs` | List collection history |

Source and scraping operations require JWT authentication.

**Interactive API documentation:**

- Swagger UI: `/docs`
- ReDoc: `/redoc`
- OpenAPI schema: `/openapi.json`

The `/records` routes are currently preliminary placeholders; record persistence and a complete records API are not yet implemented. CSV/Excel processing is available internally rather than through public upload endpoints.

## Getting Started

### Requirements

- Python 3.12+
- PostgreSQL
- Git

### Installation

Clone the repository:

```bash
git clone https://github.com/k4ik/datapulse.git
cd datapulse
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Environment Configuration

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql+psycopg://postgres:password@localhost:5432/datapulse

SECRET_KEY=your-secure-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Use your own PostgreSQL credentials and a securely generated secret key. Never commit `.env` files or expose their contents.

### Database Setup

Apply migrations:

```bash
alembic upgrade head
```

### Run the Application

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

## Testing

The project includes unit, integration, asynchronous, and mocked tests.

Run the complete suite:

```bash
python -m pytest -v
```

Run with coverage:

```bash
python -m pytest --cov=app --cov-report=term-missing
```

Generate an HTML coverage report:

```bash
python -m pytest --cov=app --cov-report=html
```

The current suite covers authentication, authorization, source management, database services, data processing, scraping, retry behavior, scheduling, and collection workflows.

## Current Project Status

DataPulse is a learning and portfolio project focused on practical backend engineering and data acquisition.

The core ingestion workflow, source management, authentication, persistence, scheduled collection, and automated testing are implemented.

Potential next steps include:
- Persistent storage and retrieval for collected records.
- More configurable ingestion connectors.
- Public import and export endpoints.
- Background worker separation for multi-process deployments.
- Production deployment and operational monitoring.
