# Lichtium

[![CI](https://github.com/pitercoding/lichtium/actions/workflows/ci.yml/badge.svg)](https://github.com/pitercoding/lichtium/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Live demo](https://img.shields.io/badge/Live%20demo-Vercel-000000?logo=vercel&logoColor=white)](https://lichtium.vercel.app)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063?logo=pydantic&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?logo=sqlalchemy&logoColor=white)
![Alembic](https://img.shields.io/badge/Alembic-6BA81E)
![Uvicorn](https://img.shields.io/badge/Uvicorn-2F6F73)
![Beautiful Soup](https://img.shields.io/badge/Beautiful%20Soup-4B5563)
![OpenAI](https://img.shields.io/badge/OpenAI-412991)
![Next.js](https://img.shields.io/badge/Next.js-000000?logo=nextdotjs&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)
![ESLint](https://img.shields.io/badge/ESLint-4B32C3?logo=eslint&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-0A9EDC?logo=pytest&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)
![Swagger](https://img.shields.io/badge/Swagger-85EA2D?logo=swagger&logoColor=black)
![Neon](https://img.shields.io/badge/Neon-00E599?logo=neon&logoColor=black)
![Render](https://img.shields.io/badge/Render-46E3B7?logo=render&logoColor=black)
![Vercel](https://img.shields.io/badge/Vercel-000000?logo=vercel&logoColor=white)

Technology news summarized by AI. A Python pipeline collects articles from an RSS feed, and the OpenAI API writes an English headline, a summary, three key points and a category for each one. A FastAPI service exposes them and a Next.js site lets you browse, search and filter.

**Live demo:** [lichtium.vercel.app](https://lichtium.vercel.app) | **API docs:** [lichtium.onrender.com/docs](https://lichtium.onrender.com/docs)

The API runs on a free plan that sleeps when idle, so the first request after a while can take about a minute.

## Screenshots

![Home page with the latest article featured above a grid of cards](docs/images/home.png)

![Article page with the AI summary, key points and a link to the source](docs/images/article.png)

<p align="center">
  <img src="docs/images/mobile.png" alt="Home page on a mobile screen" width="300">
</p>

The source, [Tecnoblog](https://tecnoblog.net), publishes in Portuguese. The full article text is used only as input for the analysis: neither the API nor the site republishes it, and every article links to the original.

## Features

- RSS ingestion with duplicate detection by URL
- Article text extraction from the source page
- Structured AI output validated with Pydantic: exactly three key points and a fixed set of categories (AI, Programming, Technology, Business, Science, Security)
- Failed steps are retried on the next pipeline run
- Read-only REST API with search, category filter and pagination
- Responsive Next.js site with server-side rendering, sitemap and Open Graph metadata

## Architecture

```mermaid
flowchart LR
    feed[Tecnoblog RSS and pages] --> pipeline[Python pipeline]
    pipeline <--> openai[OpenAI API]
    pipeline --> db[(PostgreSQL or SQLite)]
    db --> api[FastAPI]
    api --> web[Next.js]
    web --> user[Browser]
```

| Part | Location | Role |
| --- | --- | --- |
| Scraper | `backend/scraper` | Reads the feed, keeps news URLs and extracts the article text |
| AI | `backend/ai` | Builds the prompt, calls OpenAI and validates the answer |
| Pipeline | `backend/pipeline` | Runs ingestion, extraction and analysis |
| API | `backend/api.py` | Serves analyzed articles |
| Database | `backend/database.py`, `alembic/` | SQLAlchemy model and migrations |
| Frontend | `frontend/` | Next.js App Router site |

The pipeline writes to the database and the API only reads from it. The API has no OpenAI dependency at runtime and needs no API key, so visitors cannot generate costs.

## Project structure

```text
lichtium/
├── .github/                    # CI workflow, Dependabot and PR template
├── alembic/                    # Database migrations
├── backend/
│   ├── ai/
│   │   ├── client.py           # OpenAI calls and response schemas
│   │   ├── prepare.py          # Content truncation and prompt
│   │   ├── reprocess.py        # Script: analysis only
│   │   └── translate_titles.py # Script: translate older headlines
│   ├── pipeline/
│   │   └── run.py              # Ingestion, extraction and analysis
│   ├── scraper/
│   │   └── rss.py              # Feed parsing and article extraction
│   ├── api.py                  # FastAPI application
│   ├── database.py             # Engine and queries
│   ├── models.py               # SQLAlchemy model
│   ├── schemas.py              # API response schemas
│   └── Dockerfile
├── docs/images/                # README screenshots
├── frontend/
│   ├── public/                 # Static assets
│   ├── src/
│   │   ├── app/                # Pages, metadata, sitemap and styles
│   │   ├── components/         # Header, cards, search, pagination, icons
│   │   ├── lib/                # Site settings, dates and list filters
│   │   ├── services/           # API client
│   │   └── types/              # TypeScript types
│   └── Dockerfile
├── tests/                      # Backend tests
├── alembic.ini
├── compose.yaml                # Local Docker stack
├── pyproject.toml              # pytest settings
├── requirements.txt            # Production dependencies
└── requirements-dev.txt        # Adds test dependencies
```

## Running with Docker

Requires Docker with Compose. This stack is for local development only.

```bash
git clone https://github.com/pitercoding/lichtium.git
cd lichtium
cp .env.example .env   # add OPENAI_API_KEY if you will run the pipeline
docker compose up -d --build
```

| Service | Address |
| --- | --- |
| Site | http://localhost:3000 |
| API documentation | http://localhost:8000/docs |
| PostgreSQL | localhost:5433 (database, user and password: `lichtium`) |

The database starts empty. To collect and analyze news:

```bash
docker compose exec backend python -m pipeline.run
```

The site caches API responses for one hour. To see new articles immediately, recreate the frontend with `docker compose up -d --force-recreate frontend`.

Use `docker compose up -d postgres` to start only the database, `docker compose down` to stop (data is kept), and `down -v` to also delete the data. There is no hot reload: rebuild with `--build` after changing code.

## Running natively

Requires Python 3.14, Node.js 22 and an [OpenAI API key](https://platform.openai.com/api-keys) for the pipeline. Without `DATABASE_URL` the backend uses a local SQLite file, `data/news.db`.

```bash
python -m venv .venv
source .venv/Scripts/activate        # Git Bash on Windows; use .venv/bin/activate on macOS or Linux
pip install -r requirements-dev.txt
cp .env.example .env                 # add OPENAI_API_KEY
alembic upgrade head
python backend/pipeline/run.py
uvicorn api:app --app-dir backend --reload
```

In a second terminal:

```bash
cd frontend
cp .env.example .env.local
npm ci
npm run dev
```

> The pipeline makes one paid OpenAI request for each article that still needs analysis.

Two related scripts:

- `python backend/ai/reprocess.py` runs only the analysis, over articles that have text but no analysis.
- `python backend/ai/translate_titles.py --limit 3` translates headlines of articles analyzed before titles were translated.

## Environment variables

| Variable | Where | Description |
| --- | --- | --- |
| `OPENAI_API_KEY` | `.env` | Required by the pipeline and AI scripts. Do not set it in the hosting. |
| `OPENAI_MODEL` | `.env` | Optional. Defaults to `gpt-6-luna`. |
| `DATABASE_URL` | `.env` or hosting | Optional locally. PostgreSQL connection string in production. |
| `API_URL` | `frontend/.env.local` or hosting | API address, used only by the Next.js server. |
| `SITE_URL` | `frontend/.env.local` or hosting | Public site address. On Vercel it defaults to the production domain. |

With Docker, `DB_PORT`, `BACKEND_PORT` and `FRONTEND_PORT` change the ports published on your machine.

## API

| Endpoint | Description |
| --- | --- |
| `GET /articles` | Analyzed articles, newest first. Parameters: `category`, `search` (titles and summary), `limit` (1 to 100, default 20), `offset` |
| `GET /articles/{article_id}` | One analyzed article; `404` otherwise |
| `GET /categories` | Categories in use |
| `GET /health` | Service status |

An article:

```json
{
  "id": 150,
  "title": "Headline in English",
  "original_title": "Headline as published",
  "url": "https://tecnoblog.net/noticias/...",
  "published_at": "2026-09-18T12:00:00Z",
  "ai_summary": "...",
  "key_points": ["...", "...", "..."],
  "category": "Security"
}
```

`GET /articles` wraps them as `{"items": [...], "total": 0, "limit": 20, "offset": 0}`.

## Tests and CI

```bash
python -m pytest
```

The tests use a temporary SQLite database and mock HTTP and OpenAI calls, so they need neither network access nor an API key. GitHub Actions runs them on every pull request, checks the migrations on PostgreSQL, and lints, builds and type-checks the frontend.

## Deployment

| Part | Service | Settings |
| --- | --- | --- |
| Database | Neon | Create a project and copy its connection string |
| API | Render (web service) | Build `pip install -r requirements.txt`; start `uvicorn api:app --app-dir backend --host 0.0.0.0 --port $PORT`; variable `DATABASE_URL`; health check `/health` |
| Site | Vercel | Root directory `frontend`; variable `API_URL` |

The pipeline is not scheduled. To apply migrations and update the production news from your machine:

```bash
read -rs DATABASE_URL && export DATABASE_URL   # paste the connection string; it is not echoed
alembic upgrade head
python backend/pipeline/run.py
unset DATABASE_URL
```

## Limitations

- A single source. The extractor and URL filter depend on Tecnoblog's page layout.
- AI headlines, summaries and categories can contain mistakes.
- Articles whose text cannot be extracted are retried on every run.
- Search is a substring match, not full-text search.
- No scheduled ingestion and no frontend tests.

## License

This project is licensed under the **[MIT LICENSE](LICENSE)**.

## Author

**Piter Gomes** — Computer Science Student & Full-Stack Developer

[Email](mailto:piterg.bio@gmail.com) | [LinkedIn](https://www.linkedin.com/in/piter-gomes-4a39281a1/) | [GitHub](https://github.com/pitercoding) | [Portfolio](https://portfolio-pitergomes.vercel.app/)