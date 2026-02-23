<div align="center">

# 🎫 Support Ticket System

### AI-Powered Ticket Classification and Management

[![Django](https://img.shields.io/badge/Django-5.1-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/) [![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://reactjs.org/) [![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/) [![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docs.docker.com/compose/) [![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)

One command. Full stack. AI-assisted.

Submit a ticket → AI reads the description → Category and priority auto-suggested → You review and submit.

</div>

---

## 🚀 Overview

A production-ready full stack Support Ticket System built with:

* Django REST Framework backend
* React frontend
* PostgreSQL database
* Docker Compose orchestration
* Anthropic Claude Haiku for AI classification

The system automatically suggests ticket category and priority using an LLM, while ensuring the app works perfectly even if AI is unavailable.

---

## ✨ Key Features

### 🤖 AI Auto-Classification

Claude Haiku analyzes ticket descriptions and suggests category and priority in real time.

### 📊 Live Dashboard

View total tickets, open tickets, average tickets per day, and breakdown by priority and category.

### 🔎 Smart Filtering and Search

Filter by category, priority, and status.
Full-text search across title and description.

### ⚡ Instant Status Updates

Change ticket status inline without refreshing the page.

### 🐳 One Command Deployment

Run everything with:

```bash
docker-compose up --build
```

### 🛡 Graceful Degradation

If the API key is missing or the LLM fails, ticket submission still works normally.

---

## 🏗 Architecture

Frontend served via Nginx
React communicates with Django REST API
Django connects to PostgreSQL
AI classification handled via Anthropic Claude Haiku

Flow:

User submits description
Request sent to classify endpoint
Claude returns structured JSON suggestion
Dropdown fields auto-filled
User can accept or override

---

## 🧠 LLM Integration

Anthropic Claude 3.5 Haiku was selected because:

* Very fast inference
* Cost efficient for large scale classification
* Reliable structured JSON output
* Built-in SDK retry handling

Failure handling includes:

* No API key → default category and priority returned
* Timeout → silent fallback
* Invalid JSON → safe default
* Invalid value → validated and replaced

AI is never a blocker to ticket creation.

---

## 🚀 Quick Start

### Prerequisites

* Docker
* Docker Compose
* Anthropic API key optional

### Setup

```bash
cd support-ticket-system

cp .env.example .env
# Add your Anthropic API key if needed

docker-compose up --build
```

---

## 🌐 Access the Application

Frontend
[http://localhost:3000](http://localhost:3000)

Backend API
[http://localhost:8000/api/tickets/](http://localhost:8000/api/tickets/)

Django Admin
[http://localhost:8000/admin/](http://localhost:8000/admin/)

---

## ⚙️ Environment Variables

POSTGRES_DB
POSTGRES_USER
POSTGRES_PASSWORD
DJANGO_SECRET_KEY
ANTHROPIC_API_KEY optional
DATABASE_URL auto-generated
DEBUG set to 1 for development

---

## 📡 API Endpoints

POST /api/tickets/
Create ticket

GET /api/tickets/
List tickets with filtering and search

PATCH /api/tickets/<id>/
Update ticket

GET /api/tickets/stats/
Get dashboard statistics

POST /api/tickets/classify/
AI classification

Example classify request:

```bash
curl -X POST http://localhost:8000/api/tickets/classify/ \
-H "Content-Type: application/json" \
-d '{"description":"I was charged twice"}'
```

Example response:

```json
{
  "suggested_category": "billing",
  "suggested_priority": "high"
}
```

---

## 📊 Stats Response Example

```json
{
  "total_tickets": 124,
  "open_tickets": 67,
  "avg_tickets_per_day": 8.3,
  "priority_breakdown": {
    "low": 30,
    "medium": 52,
    "high": 31,
    "critical": 11
  },
  "category_breakdown": {
    "billing": 28,
    "technical": 55,
    "account": 22,
    "general": 19
  }
}
```

---

## 🧪 Running Tests

```bash
docker-compose exec backend python manage.py test tickets -v 2
```

Covers:

* Model validations
* API endpoints
* Filtering and search
* Stats aggregation
* LLM service with mocked client
* Failure scenarios

---

## 🛠 Local Development Without Docker

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py runserver
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

---

## 📌 Design Highlights

* Database level aggregation using Django ORM
* Service layer pattern for LLM isolation
* Nginx reverse proxy to avoid CORS issues
* Structured logging
* Docker health checks for PostgreSQL

---

## 📄 License

MIT License

---

<div align="center">

⭐ Star this repository if you found it useful

Built with 🤞❤️

</div>
