# MoodTale API — Backend

REST API for **MoodTale**, a mood-based interactive storytelling application.  
Users authenticate, create chats, pick moods, and receive AI-generated story segments powered by **Groq (Llama 3.1)**.

Built with **Python 3**, **FastAPI**, **SQLAlchemy**, and **SQLite**.

This repository contains **only the backend**. The desktop client lives in the separate `moodtale-desktop` project.

---

## Table of Contents

1. [What This API Does](#what-this-api-does)
2. [Technologies Used](#technologies-used)
3. [Project Structure](#project-structure)
4. [Architecture](#architecture)
5. [Database Models](#database-models)
6. [API Endpoints](#api-endpoints)
7. [Authentication](#authentication)
8. [AI & Prompt System](#ai--prompt-system)
9. [Error Handling](#error-handling)
10. [Environment Variables](#environment-variables)
11. [Prerequisites](#prerequisites)
12. [Setup](#setup)
13. [How to Run](#how-to-run)
14. [Testing with Swagger / curl](#testing-with-swagger--curl)
15. [Connect the Desktop Client](#connect-the-desktop-client)
16. [Troubleshooting](#troubleshooting)
17. [Assignment / Report Notes](#assignment--report-notes)

---

## What This API Does

| Feature | Description |
|---------|-------------|
| **User registration & login** | Sign up with username/email/password; JWT bearer tokens |
| **Mood catalog** | List predefined moods (happy, sad, romantic, dark, etc.) |
| **Chat management** | Create, list, view, and delete story chats per user |
| **Story generation** | AI writes opening story segment based on mood + optional user seed text |
| **Story continuation** | User sends messages; AI continues the narrative with context |
| **Mood switching** | Client can send updated mood on start/send; API detects mood shifts |
| **Mood emojis** | Responses enriched with mood-specific emojis for visual feedback |
| **Reader name** | Username from DB is passed into prompts so stories use the reader's name |

---

## Technologies Used

| Category | Technology | Purpose |
|----------|------------|---------|
| Language | Python 3.10+ | Application logic |
| Web framework | FastAPI 0.136 | REST API, validation, OpenAPI docs |
| ASGI server | Uvicorn 0.49 | Development & production server |
| ORM | SQLAlchemy 2.0 | Database models & queries |
| Database | SQLite | Local file DB (`moodtale.db`) |
| Validation | Pydantic v2 | Request/response schemas |
| Auth | python-jose + passlib/bcrypt | JWT tokens & password hashing |
| AI | Groq SDK | Llama 3.1 8B story generation |
| Config | python-dotenv | Load `.env` at startup |
| Prompts | PyYAML | Modular YAML prompt files |

### Key dependencies (`requirements.txt`)

```
fastapi, uvicorn, sqlalchemy, pydantic, python-jose, passlib, bcrypt,
groq, python-dotenv, pyyaml
```

---

## Project Structure

```
moodtale-api/
├── main.py                 # App entry — FastAPI, CORS, routers, DB init
├── requirements.txt        # Python dependencies
├── .env                    # Secrets (not committed — create locally)
├── moodtale.db             # SQLite database (generated at runtime)
│
├── routers/                # HTTP routes (like controllers)
│   ├── __init__.py         # Combines all routers into api_router
│   ├── auth.py             # /auth — signup, login, me
│   ├── chats.py            # /chats — CRUD + story start/continue
│   ├── moods.py            # /moods — list available moods
│   └── health.py           # /, /health — status checks
│
├── services/               # Business logic
│   ├── auth_service.py     # User creation & login
│   ├── user_service.py     # User lookup helpers
│   ├── chat_service.py     # Chat CRUD, story orchestration
│   ├── chat_ai.py          # Groq calls (start + continue)
│   ├── groq_client.py      # Groq error handling wrapper
│   └── prompt_loader.py    # YAML prompts, mood profiles, emoji enricher
│
├── models/                 # SQLAlchemy ORM models
│   ├── user.py
│   ├── chat.py
│   └── message.py
│
├── schemas/                # Pydantic request/response models
│   ├── auth.py
│   ├── chat.py
│   ├── health.py
│   └── common.py
│
├── core/                   # Shared utilities
│   ├── security.py         # JWT, password hash, get_current_user
│   └── exceptions.py       # Unified JSON error responses
│
├── db/
│   └── database.py         # Engine, session, get_db dependency
│
└── prompts/                # AI prompt configuration
    ├── runtime/            # Lean prompts used at API runtime (Groq token limits)
    │   ├── core.yaml       # Main system rules + emoji rules
    │   └── mood_profiles.yaml
    ├── moods/              # Full mood profiles (20 moods + _default)
    ├── modules/            # Extended craft modules (13 files)
    └── story_prompt.yaml   # Master compiled prompt reference
```

---

## Architecture

```
Client (Desktop / Swagger)
        │
        ▼
┌───────────────────┐
│   FastAPI App     │  main.py — CORS, exception handlers
│   routers/        │  auth, chats, moods, health
└─────────┬─────────┘
          │
    ┌─────┴─────┐
    ▼           ▼
┌─────────┐  ┌──────────────┐
│ services│  │ core/security│  JWT + password
└────┬────┘  └──────────────┘
     │
     ├──► SQLAlchemy ──► SQLite (users, chats, messages)
     │
     └──► Groq API ──► Llama 3.1 8B (story text)
              ▲
              └── prompt_loader (YAML moods + rules + emojis)
```

**Layered design:**

| Layer | Folder | Responsibility |
|-------|--------|----------------|
| Routes | `routers/` | HTTP mapping, auth dependency injection |
| Services | `services/` | Business rules, AI orchestration |
| Models | `models/` | Database tables |
| Schemas | `schemas/` | Input validation & API contracts |
| Core | `core/` | Security, global error format |

---

## Database Models

### `users`

| Column | Type | Notes |
|--------|------|-------|
| id | Integer | Primary key |
| username | String | Unique |
| email | String | Unique |
| password | String | bcrypt hash |

### `chats`

| Column | Type | Notes |
|--------|------|-------|
| id | Integer | Primary key |
| user_email | String | Owner (from JWT) |
| title | String | e.g. `"Happy Story"` |
| mood | String | Current mood (can update) |
| created_at | DateTime | UTC |

### `messages`

| Column | Type | Notes |
|--------|------|-------|
| id | Integer | Primary key |
| chat_id | Integer | Foreign key → chats |
| role | String | `"user"` or `"ai"` |
| content | Text | Message body |
| created_at | DateTime | UTC |

Tables are created automatically on startup via `Base.metadata.create_all()`.

---

## API Endpoints

Base URL: `http://127.0.0.1:8000`

Interactive docs: **http://127.0.0.1:8000/docs**

### Health

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/` | No | API name, version, doc links |
| GET | `/health` | No | Health check |

### Auth (`/auth`)

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/auth/signup` | No | Register new user |
| POST | `/auth/login` | No | Login → JWT token |
| GET | `/auth/me` | Yes | Current user profile |

### Moods (`/moods`)

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/moods` | No | List all available moods |

### Chats (`/chats`)

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/chats` | Yes | List user's chats |
| POST | `/chats` | Yes | Create chat `{ "mood": "happy" }` |
| GET | `/chats/{id}` | Yes | Chat detail + message history |
| DELETE | `/chats/{id}` | Yes | Delete chat and messages |
| POST | `/chats/{id}/start` | Yes | Generate opening story |
| POST | `/chats/{id}/messages` | Yes | Continue story |

### Example: start story

```json
POST /chats/1/start
Authorization: Bearer <token>

{
  "text": "A rainy evening in Lahore",
  "mood": "nostalgic"
}
```

### Example: continue story

```json
POST /chats/1/messages
Authorization: Bearer <token>

{
  "text": "She opens the old letter",
  "mood": "mysterious"
}
```

### Success response shape

Most endpoints return:

```json
{ "success": true, ... }
```

### Error response shape

```json
{
  "success": false,
  "error": {
    "code": "unauthorized",
    "message": "Invalid email or password"
  }
}
```

---

## Authentication

1. **Signup** — password hashed with bcrypt via passlib  
2. **Login** — returns JWT (`access_token`) with 60-minute expiry  
3. **Protected routes** — require header:

```
Authorization: Bearer <access_token>
```

4. **`get_current_user`** dependency decodes JWT and returns user email (`sub` claim)  
5. **Chat ownership** — services verify `chat.user_email == current_user` (403 if not)

---

## AI & Prompt System

### Flow

1. `chat_service.start_story()` or `continue_story()` loads chat history from DB  
2. `chat_ai.generate_story_start()` or `generate_story_continue()` builds prompts  
3. `prompt_loader.build_system_prompt()` loads runtime rules + mood profile  
4. Groq API called with model **`llama-3.1-8b-instant`**  
5. `enrich_story_emojis()` post-processes response for mood-specific emojis  

### Prompt files

| Path | Used at runtime? | Purpose |
|------|------------------|---------|
| `prompts/runtime/core.yaml` | Yes | Story rules, emoji rules, mood shift rules |
| `prompts/runtime/mood_profiles.yaml` | Yes | Compact mood essence + emoji palette |
| `prompts/moods/*.yaml` | Optional (full mode) | Detailed mood profiles |
| `prompts/modules/*.yaml` | Optional (full mode) | Narrative craft modules |
| `prompts/story_prompt.yaml` | Reference | Master compiled prompt |

### Mood features

- **20 built-in moods** — happy, sad, romantic, flirty, dark, adventurous, etc.  
- **Custom moods** — any string accepted; uses `_default` profile  
- **Mood aliases** — e.g. `"love"` → `"romantic"`, `"funny"` → `"humorous"`  
- **Mood shift detection** — when mood changes between requests, prompt instructs AI to pivot tone and emojis  
- **Username in stories** — reader's username passed as protagonist name  

### Groq error handling (`groq_client.py`)

| Groq error | API response |
|------------|--------------|
| 413 / 429 | 429 — rate limit / too large |
| Other API errors | 502 — generation failed |
| Connection error | 503 — AI unavailable |

---

## Error Handling

Custom handlers in `core/exceptions.py` ensure consistent JSON:

| HTTP code | Error code | When |
|-----------|------------|------|
| 401 | unauthorized | Missing/invalid token, bad login |
| 403 | forbidden | Chat not owned by user |
| 404 | not_found | Chat does not exist |
| 409 | conflict | Duplicate email/username |
| 422 | validation_error | Invalid request body |
| 429 | rate_limit | Groq token/rate limit |
| 502 | upstream_error | Groq failure |
| 503 | service_unavailable | Groq unreachable |

---

## Environment Variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your-long-random-secret-key-here
GROQ_API_KEY=your-groq-api-key-here
CORS_ORIGINS=*
```

| Variable | Required | Description |
|----------|----------|-------------|
| `SECRET_KEY` | **Yes** | JWT signing key (any long random string) |
| `GROQ_API_KEY` | **Yes** | API key from [Groq Console](https://console.groq.com/) |
| `CORS_ORIGINS` | No | Comma-separated origins; default `*` |

**Important:** `load_dotenv()` runs in `main.py` **before** other imports so `SECRET_KEY` is available when `core/security.py` loads.

Never commit `.env` to git (listed in `.gitignore`).

---

## Prerequisites

| Requirement | Version |
|-------------|---------|
| Python | 3.10+ (3.12 recommended) |
| pip | Latest |
| Groq account | Free tier works for development |

Verify:

```bash
python3 --version
```

---

## Setup

### Linux / macOS

```bash
cd moodtale-api

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

Create `.env` (see [Environment Variables](#environment-variables)).

### Windows

```cmd
cd moodtale-api

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
```

Create `.env` with `SECRET_KEY` and `GROQ_API_KEY`.

---

## How to Run

```bash
cd moodtale-api
source venv/bin/activate          # Linux/macOS
# venv\Scripts\activate           # Windows

uvicorn main:app --reload
```

Server starts at: **http://127.0.0.1:8000**

| URL | Purpose |
|-----|---------|
| http://127.0.0.1:8000/docs | Swagger UI (test all endpoints) |
| http://127.0.0.1:8000/redoc | ReDoc documentation |
| http://127.0.0.1:8000/health | Quick health check |

Stop server: `Ctrl+C`

---

## Testing with Swagger / curl

### Health check

```bash
curl http://127.0.0.1:8000/health
```

Expected:

```json
{"status":"ok","service":"moodtale-api","version":"1.0.0"}
```

### Signup

```bash
curl -X POST http://127.0.0.1:8000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"username":"Ali","email":"ali@example.com","password":"secret123"}'
```

### Login

```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"ali@example.com","password":"secret123"}'
```

Copy `access_token` from the response.

### Create chat & start story

```bash
TOKEN="your-access-token-here"

curl -X POST http://127.0.0.1:8000/chats \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"mood":"happy"}'

curl -X POST http://127.0.0.1:8000/chats/1/start \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"text":"A sunny morning adventure","mood":"happy"}'
```

---

## Connect the Desktop Client

1. Start this API (`uvicorn main:app --reload`)  
2. Start `moodtale-desktop` (`dotnet run`)  
3. Set API URL to `http://127.0.0.1:8000` in desktop `.env` or login screen  

If the desktop app runs on another machine, set `CORS_ORIGINS=*` and use your LAN IP:

```
http://192.168.x.x:8000
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `SECRET_KEY not set` | Add `SECRET_KEY=...` to `.env`; restart server |
| Story returns 502/503 | Check `GROQ_API_KEY` in `.env`; verify Groq account |
| 429 rate limit | Shorten message or wait; Groq free tier has limits |
| 401 on `/chats` | Login again; send `Authorization: Bearer <token>` |
| 403 on chat | Chat belongs to another user |
| 404 on chat | Wrong chat ID or deleted chat |
| bcrypt warning in terminal | Harmless with bcrypt 4.x + passlib; login still works |
| CORS error from browser | Set `CORS_ORIGINS=*` or your frontend origin |
| DB locked (SQLite) | Only one write at a time; fine for local dev |

---

## Assignment / Report Notes

**Design patterns used:**

| Pattern | Where |
|---------|-------|
| **Router / Controller** | `routers/` — separate files per domain |
| **Service layer** | `services/` — business logic separated from HTTP |
| **Dependency injection** | FastAPI `Depends(get_db)`, `Depends(get_current_user)` |
| **Repository-style ORM** | SQLAlchemy models + session queries |
| **Schema validation** | Pydantic models in `schemas/` |
| **Modular prompts** | YAML files loaded by `prompt_loader.py` |

**Available moods (API):**

`adventurous`, `angry`, `anxious`, `bored`, `calm`, `confused`, `dark`, `dreamy`, `flirty`, `grateful`, `happy`, `hopeful`, `humorous`, `jealous`, `lonely`, `motivated`, `mysterious`, `nostalgic`, `romantic`, `sad`

Custom mood strings are also accepted.

---

## Backend Status

| Check | Status |
|-------|--------|
| Auth (signup/login/JWT) | Complete |
| Chat CRUD + ownership | Complete |
| AI story start/continue | Complete |
| Mood list + mood shift | Complete |
| Emoji enrichment | Complete |
| Swagger docs | Complete |
| Structured error responses | Complete |
| CORS enabled | Complete |
| SQLite persistence | Complete |

**Backend is complete and ready for demo / submission.**
