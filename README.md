<div align="center">

# 🎫 Support Ticket System

### *AI-Powered Ticket Classification & Management*

[![Django](https://img.shields.io/badge/Django-5.1-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/) [![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://reactjs.org/) [![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/) [![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docs.docker.com/compose/) [![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)


---

> **One command. Full stack. AI-powered.**
>
> Submit a ticket → AI reads the description → Category & priority auto-suggested → You review & submit.

[Features](#-features-at-a-glance) · [Tech Stack](#️-tech-stack) · [Quick Start](#-quick-start) · [LLM Integration](#-llm-integration--why-claude-haiku) · [API Reference](#-api-reference) · [Tests
](#-running-tests)

---

## ✨ Features at a Glance

| Feature                            | Description                                                                                   |
| ---------------------------------- | --------------------------------------------------------------------------------------------- |
| 🤖**AI Auto-Classification** | Claude Haiku reads ticket descriptions and suggests category + priority in real-time          |
| 📊**Live Dashboard**         | Aggregated stats — total tickets, open count, avg/day, priority & category breakdowns        |
| 🔍**Smart Filtering**        | Filter by category, priority, status — plus full-text search across titles & descriptions    |
| ⚡**Instant Updates**        | Change ticket status inline — no page reloads, stats auto-refresh                            |
| 🐳**One-Command Deploy**     | `docker-compose up --build`  - that's it. PostgreSQL, Django, React, Nginx — all wired up |
| 🛡️**Graceful Degradation** | No API key? LLM down? App works perfectly — just without AI suggestions                      |

---

## 🏗️ Tech Stack

```
┌──────────────────────────────────────────────────────────┐
│                    🌐 Nginx (port 3000)                  │
│            Serves React build + proxies /api/            │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  ┌─────────────────────┐   ┌──────────────────────────┐  │
│  │   ⚛️  React 18       │   │   🐍 Django 5.1 + DRF   │  │
│  │   Vite · Axios      │──▶│   Gunicorn (port 8000)   │  │
│  │   Components:       │   │   Endpoints:             │  │
│  │   • TicketForm      │   │   • POST /api/tickets/   │  │
│  │   • TicketList      │   │   • GET  /api/tickets/   │  │
│  │   • StatsDashboard  │   │   • PATCH /api/tickets/  │  │
│  │   • TicketFilters   │   │   • GET  /stats/         │  │
│  └─────────────────────┘   │   • POST /classify/      │  │
│                            └───────────┬──────────────┘  │
│                                        │                 │
│                            ┌───────────▼──────────────┐  │
│                            │  🐘 PostgreSQL 16        │  │
│                            │  DB-level aggregation    │  │
│                            └──────────────────────────┘  │
│                                        │                 │
│                            ┌───────────▼──────────────┐  │
│                            │  🧠 Anthropic Claude     │  │
│                            │  Haiku 3.5 (classify)    │  │
│                            └──────────────────────────┘  │
└──────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- **Docker** & **Docker Compose** installed ([Get Docker](https://docs.docker.com/get-docker/))
- **Anthropic API key** *(optional — app runs without it, just no AI magic)*

### 3 Steps to Launch

```bash
# 1️⃣ Clone & enter the project
cd support-ticket-system

# 2️⃣ Configure environment
cp .env.example .env
# Edit .env → add your Anthropic API key (or leave blank to skip AI features)

# 3️⃣ Launch everything
docker-compose up --build
```

### 🎉 You're Live!

| Service                | URL                                                                   |
| ---------------------- | --------------------------------------------------------------------- |
| **Frontend**     | [http://localhost:3000](http://localhost:3000)                           |
| **Backend API**  | [http://localhost:8000/api/tickets/](http://localhost:8000/api/tickets/) |
| **Django Admin** | [http://localhost:8000/admin/](http://localhost:8000/admin/)             |

### ⚙️ Environment Variables

| Variable              | Required | Default               | Description                                             |
| --------------------- | -------- | --------------------- | ------------------------------------------------------- |
| `POSTGRES_DB`       | Yes      | `tickets_db`        | PostgreSQL database name                                |
| `POSTGRES_USER`     | Yes      | `tickets_user`      | PostgreSQL username                                     |
| `POSTGRES_PASSWORD` | Yes      | `tickets_pass`      | PostgreSQL password                                     |
| `DJANGO_SECRET_KEY` | Yes      | *(in .env.example)* | Django cryptographic signing key                        |
| `ANTHROPIC_API_KEY` | No       | *(empty)*           | Anthropic API key — leave blank to disable AI features |
| `DATABASE_URL`      | Auto     | Built from PG vars    | `postgresql://` connection string                     |
| `DEBUG`             | No       | `0`                 | Set to `1` for Django debug mode                      |

---

## 🧠 LLM Integration — Why Claude Haiku?

I chose **Anthropic Claude 3.5 Haiku** for several reasons:

| Criterion               | Why Haiku Wins                                                    |
| ----------------------- | ----------------------------------------------------------------- |
| ⚡**Speed**       | Sub-second inference — the user sees suggestions*as they type* |
| 💰**Cost**        | ~$0.25/MTok input — classification is dirt cheap at scale        |
| 🎯**Accuracy**    | Excellent at structured JSON output with constrained choices      |
| 🔄**Reliability** | Python SDK has built-in retries with exponential backoff          |

### How It Works

```
User types description
        │
        ▼ (debounced 1.5s)
POST /api/tickets/classify/
        │
        ▼
┌───────────────────────────────────┐
│  System Prompt constrains output  │
│  to valid JSON with ONLY allowed  │
│  category + priority values       │
└───────────────┬───────────────────┘
                │
                ▼
  { "suggested_category": "technical",
    "suggested_priority": "high" }
                │
                ▼
  Dropdowns pre-filled ✨
  User can accept OR override
```

### Graceful Failure Handling

The classify service handles every failure mode:

- ❌ **No API key** → Returns `general` / `medium` defaults
- ❌ **API timeout** → Falls back silently, user sets values manually
- ❌ **Invalid JSON from LLM** → Catches parse error, returns defaults
- ❌ **LLM returns invalid values** → Validates against allowed choices, substitutes defaults
- ✅ **Ticket submission always works** — LLM is never a blocker

---

## 📐 Design Decisions

### 1. DB-Level Aggregation (Not Python Loops)

The `/api/tickets/stats/` endpoint uses Django ORM's `aggregate()` and `annotate()` with `Count`, `Min`, and `Q` objects. **Zero Python-level counting loops** — the database does all the heavy lifting.

```python
# Example: Single query for total, open count, and earliest ticket
Ticket.objects.aggregate(
    total_tickets=Count("id"),
    open_tickets=Count("id", filter=Q(status="open")),
    earliest_ticket=Min("created_at"),
)
```

### 2. Service Layer Pattern

LLM logic is isolated in `tickets/services.py` — views stay thin, and the entire Anthropic integration can be mocked in tests without touching the view layer.

### 3. Nginx Reverse Proxy

In Docker, Nginx serves the React build **and** proxies `/api/` to Django. Single origin = no CORS headaches.

### 4. Structured Logging

Per-module Python `logging` — `INFO` for request flow, `WARNING` for degraded LLM, `ERROR` for failures. All output goes to stdout for Docker log capture.

### 5. Docker Health Checks

PostgreSQL uses `pg_isready` health checks in both `docker-compose.yml` and `entrypoint.sh`. Django only starts after the DB is **actually accepting connections** — not just when the container is "up".

---

## 📡 API Reference

### Endpoints

| Method    | Endpoint                   | Description                                       | Status Code     |
| --------- | -------------------------- | ------------------------------------------------- | --------------- |
| `POST`  | `/api/tickets/`          | Create a new ticket                               | `201 Created` |
| `GET`   | `/api/tickets/`          | List tickets (filterable, searchable, paginated)  | `200 OK`      |
| `PATCH` | `/api/tickets/<id>/`     | Update ticket fields (status, category, priority) | `200 OK`      |
| `GET`   | `/api/tickets/stats/`    | Aggregated dashboard statistics                   | `200 OK`      |
| `POST`  | `/api/tickets/classify/` | AI-powered classification                         | `200 OK`      |

### Filter & Search Parameters

```
GET /api/tickets/?category=billing&priority=high&status=open&search=payment
```

All filters combine with AND logic. `search=` does a case-insensitive search across `title` and `description`.

### Stats Response Shape

```json
{
  "total_tickets": 124,
  "open_tickets": 67,
  "avg_tickets_per_day": 8.3,
  "priority_breakdown": {
    "low": 30, "medium": 52, "high": 31, "critical": 11
  },
  "category_breakdown": {
    "billing": 28, "technical": 55, "account": 22, "general": 19
  }
}
```

### Classify Request / Response

```bash
# Request
curl -X POST http://localhost:8000/api/tickets/classify/ \
  -H "Content-Type: application/json" \
  -d '{"description": "I was charged twice for my subscription"}'

# Response
{"suggested_category": "billing", "suggested_priority": "high"}
```

---

## 📁 Project Structure

```
support-ticket-system/
│
├── 🐳 docker-compose.yml          # Orchestrates all 3 services
├── 📋 .env.example                 # Environment template
├── 📖 README.md
│
├── backend/
│   ├── Dockerfile                  # Python 3.12-slim + gunicorn
│   ├── entrypoint.sh               # Wait-for-DB + migrate + collectstatic
│   ├── requirements.txt
│   ├── manage.py
│   ├── config/
│   │   ├── settings.py             # Env-driven config, structured logging
│   │   ├── urls.py                 # Root URL routing
│   │   └── wsgi.py
│   └── tickets/
│       ├── models.py               # Ticket model with TextChoices
│       ├── serializers.py          # DRF serializers + validation
│       ├── views.py                # ViewSet + stats + classify actions
│       ├── services.py             # 🧠 LLM integration (isolated)
│       ├── urls.py                 # DRF router
│       ├── admin.py                # Django admin registration
│       └── tests/
│           ├── test_models.py      # Model constraints & defaults
│           ├── test_views.py       # API endpoint integration tests
│           └── test_services.py    # LLM service with mocked Anthropic
│
└── frontend/
    ├── Dockerfile                  # Multi-stage: Node build → Nginx serve
    ├── nginx.conf                  # Static serving + API reverse proxy
    ├── package.json
    ├── vite.config.js
    ├── index.html
    └── src/
        ├── main.jsx                # React entry point
        ├── App.jsx                 # Root component + refresh orchestration
        ├── api/
        │   └── ticketService.js    # Axios instance + all API calls
        ├── components/
        │   ├── TicketForm.jsx      # Create ticket + LLM auto-fill
        │   ├── TicketList.jsx      # Table + inline status change
        │   ├── TicketFilters.jsx   # Search + filter dropdowns
        │   └── StatsDashboard.jsx  # Stats cards + breakdown bars
        └── styles/
            └── App.css             # Clean functional design
```

---

## 🧪 Running Tests

```bash
# Run backend tests inside the Docker container
docker-compose exec backend python manage.py test tickets -v 2
```

Tests cover:

- ✅ Model field constraints, defaults, and ordering
- ✅ All API endpoints (create, list, filter, search, patch, stats)
- ✅ LLM service with mocked Anthropic client (success, timeout, invalid JSON, invalid values)
- ✅ Input validation (blank title, short description, missing fields)

---

## 🛠️ Local Development (Without Docker)

<details>
<summary><strong>Click to expand</strong></summary>

#### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set environment variables (or use a .env file)
export DATABASE_URL=postgresql://user:pass@localhost:5432/tickets_db
export DJANGO_SECRET_KEY=your-secret-key
export ANTHROPIC_API_KEY=sk-ant-...   # optional

python manage.py migrate
python manage.py runserver
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173 (Vite proxies /api/ to localhost:8000)
```

</details>

---

## ❓ Troubleshooting

<details>
<summary><strong>Click to expand common issues</strong></summary>

| Problem                                | Solution                                                                               |
| -------------------------------------- | -------------------------------------------------------------------------------------- |
| Port 3000/8000 already in use          | Stop the conflicting process or change ports in `docker-compose.yml`                 |
| Database connection refused            | Ensure PostgreSQL container is healthy:`docker-compose ps`                           |
| `ANTHROPIC_API_KEY` not working      | Verify the key starts with `sk-ant-` and is set in `.env` (not `.env.example`)   |
| Frontend shows blank page              | Check browser console for errors; ensure backend is running and `/api/` is reachable |
| Migrations fail                        | Run `docker-compose exec backend python manage.py migrate --run-syncdb`              |
| Permission denied on `entrypoint.sh` | Run `chmod +x backend/entrypoint.sh` before building                                 |

</details>

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

<div align="center">

### ⭐ Star this repo if you found it useful!

Built with ❤️ by **Mahesh.G**

*Django · React · Claude AI · Docker*

</div>
