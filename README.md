# MoodTale API

REST API for **MoodTale** — a mood-based interactive storytelling app. Users sign up, pick a mood, and receive AI-generated story segments powered by **Groq (Llama 3.1 8B)**.

Built with **Python 3.12**, **FastAPI**, **SQLAlchemy**, and **SQLite**.  
This repo is the **backend only**; the desktop client lives in the separate `moodtale-desktop` project.

---

## Live API (Production)

Deployed on Hugging Face Spaces (Docker):

| Resource | URL |
|----------|-----|
| **API base** | https://aliashrafabbasi-moodtale-story-api.hf.space |
| **Swagger UI** | https://aliashrafabbasi-moodtale-story-api.hf.space/docs |
| **Health check** | https://aliashrafabbasi-moodtale-story-api.hf.space/health |
| **Space page** | https://huggingface.co/spaces/aliashrafabbasi/moodtale-story-api |

```bash
curl https://aliashrafabbasi-moodtale-story-api.hf.space/health
# {"status":"ok","service":"moodtale-api","version":"1.0.0"}
```

---

## Table of Contents

1. [Features](#features)
2. [Tech Stack](#tech-stack)
3. [Project Structure](#project-structure)
4. [Architecture](#architecture)
5. [Database Models](#database-models)
6. [API Endpoints](#api-endpoints)
7. [Authentication](#authentication)
8. [AI & Prompt System](#ai--prompt-system)
9. [Error Handling](#error-handling)
10. [Environment Variables](#environment-variables)
11. [Local Setup](#local-setup)
12. [Run Locally](#run-locally)
13. [Docker](#docker)
14. [Hugging Face Deployment](#hugging-face-deployment)
15. [Testing (Swagger / curl)](#testing-swagger--curl)
16. [Desktop Client](#desktop-client)
17. [Troubleshooting](#troubleshooting)

---

## Features

| Feature | Description |
|---------|-------------|
| **Auth** | Signup, login, JWT bearer tokens (60 min expiry) |
| **Moods** | 20 built-in moods + custom mood strings |
| **Chats** | Create, list, view, delete story chats per user |
| **Story start** | AI writes an opening segment from mood + optional seed text |
| **Story continue** | User sends messages; AI continues with full chat context |
| **Mood switching** | Detects mood changes mid-chat and pivots tone + emojis |
| **Emoji enrichment** | Post-processes responses with mood-specific emojis |
| **Reader name** | Username from DB is woven into stories as the protagonist |
| **Multi-language** | Matches the user's language (English, Roman Urdu/Hindi, etc.) |
| **Roman script** | Non-English stories use Latin letters only — never Arabic/Devanagari script unless the user writes in that script |

---

## Tech Stack

| Category | Technology | Purpose |
|----------|------------|---------|
| Language | Python 3.12 | Application logic |
| Framework | FastAPI 0.136 | REST API, validation, OpenAPI |
| Server | Uvicorn 0.49 | ASGI (dev + production) |
| ORM | SQLAlchemy 2.0 | Models & queries |
| Database | SQLite | File-based persistence |
| Validation | Pydantic v2 | Request/response schemas |
| Auth | python-jose + passlib/bcrypt | JWT + password hashing |
| AI | Groq SDK | `llama-3.1-8b-instant` story generation |
| Config | python-dotenv | Environment variables |
| Prompts | PyYAML | Modular mood & craft prompts |
| Container | Docker | Hugging Face Spaces deployment |

---

## Project Structure

```
moodtale-api/
├── main.py                 # FastAPI app — CORS, routers, DB init
├── requirements.txt        # Python dependencies
├── Dockerfile              # Hugging Face / Docker image
├── .dockerignore
├── .env                    # Local secrets (not committed)
│
├── routers/                # HTTP routes
│   ├── auth.py             # /auth — signup, login, me
│   ├── chats.py            # /chats — CRUD + story start/continue
│   ├── moods.py            # /moods — mood catalog
│   └── health.py           # /, /health
│
├── services/               # Business logic
│   ├── auth_service.py
│   ├── user_service.py
│   ├── chat_service.py     # Chat CRUD, story orchestration
│   ├── chat_ai.py          # Groq calls (start + continue)
│   ├── groq_client.py      # Groq error wrapper
│   └── prompt_loader.py    # YAML prompts, mood profiles, emoji enricher
│
├── models/                 # SQLAlchemy ORM
│   ├── user.py
│   ├── chat.py
│   └── message.py
│
├── schemas/                # Pydantic models
│   ├── auth.py
│   ├── chat.py
│   ├── health.py
│   └── common.py
│
├── core/
│   ├── security.py         # JWT, bcrypt, get_current_user
│   ├── exceptions.py       # Unified JSON error responses
│   └── config.py
│
├── db/
│   └── database.py         # Engine, session, get_db
│
└── prompts/
    ├── runtime/            # Lean prompts used at runtime
    │   ├── core.yaml       # System rules, language, emojis, mood shifts
    │   └── mood_profiles.yaml
    ├── moods/              # Full profiles (20 moods + _default)
    ├── modules/            # Extended craft modules (13 files)
    └── story_prompt.yaml   # Master compiled reference
```

---

## Architecture

```
Client (Desktop / Swagger / curl)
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
     └──► Groq API ──► Llama 3.1 8B
              ▲
              └── prompt_loader (YAML moods + rules + emojis)
```

| Layer | Folder | Role |
|-------|--------|------|
| Routes | `routers/` | HTTP mapping, auth injection |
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
| mood | String | Current mood |
| created_at | DateTime | UTC |

### `messages`

| Column | Type | Notes |
|--------|------|-------|
| id | Integer | Primary key |
| chat_id | Integer | FK → chats |
| role | String | `"user"` or `"ai"` |
| content | Text | Message body |
| created_at | DateTime | UTC |

Tables are created on startup via `Base.metadata.create_all()`.

---

## API Endpoints

**Local:** `http://127.0.0.1:8000`  
**Production:** `https://aliashrafabbasi-moodtale-story-api.hf.space`

Interactive docs: append `/docs` to either base URL.

### Health

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/` | No | API name, version, doc links |
| GET | `/health` | No | Health check |

### Auth — `/auth`

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/auth/signup` | No | Register |
| POST | `/auth/login` | No | Login → JWT |
| GET | `/auth/me` | Yes | Current user |

### Moods — `/moods`

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/moods` | No | List all moods |

### Chats — `/chats`

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/chats` | Yes | List user's chats |
| POST | `/chats` | Yes | Create `{ "mood": "happy" }` |
| GET | `/chats/{id}` | Yes | Chat + message history |
| DELETE | `/chats/{id}` | Yes | Delete chat |
| POST | `/chats/{id}/start` | Yes | Generate opening story |
| POST | `/chats/{id}/messages` | Yes | Continue story |

### Request examples

**Start story**

```json
POST /chats/1/start
Authorization: Bearer <token>

{
  "text": "A rainy evening in Lahore",
  "mood": "nostalgic"
}
```

**Continue story**

```json
POST /chats/1/messages
Authorization: Bearer <token>

{
  "text": "She opens the old letter",
  "mood": "mysterious"
}
```

**Success**

```json
{ "success": true, ... }
```

**Error**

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

1. **Signup** — password hashed with bcrypt (passlib)  
2. **Login** — returns JWT (`access_token`), 60-minute expiry  
3. **Protected routes** — header required:

   ```
   Authorization: Bearer <access_token>
   ```

4. **`get_current_user`** decodes JWT; `sub` claim = user email  
5. **Chat ownership** — only the owner can access a chat (403 otherwise)

---

## AI & Prompt System

### Generation flow

1. `chat_service` loads chat history from DB  
2. `chat_ai` builds system + user prompts via `prompt_loader`  
3. Groq called with **`llama-3.1-8b-instant`** (temp 0.85, max 800 tokens)  
4. `enrich_story_emojis()` adds mood-specific emojis to the response  

### Prompt files

| Path | Runtime | Purpose |
|------|---------|---------|
| `prompts/runtime/core.yaml` | Yes | Story rules, language, emojis, mood shifts |
| `prompts/runtime/mood_profiles.yaml` | Yes | Compact mood essence + emoji palette |
| `prompts/moods/*.yaml` | Optional | Detailed mood profiles |
| `prompts/modules/*.yaml` | Optional | Narrative craft modules |
| `prompts/story_prompt.yaml` | Reference | Master compiled prompt |

### Mood system

- **20 built-in moods** — happy, sad, romantic, flirty, dark, adventurous, and more  
- **Custom moods** — any string accepted; falls back to `_default` profile  
- **Aliases** — e.g. `"love"` → `"romantic"`, `"funny"` → `"humorous"`  
- **Mood shift** — when mood changes between requests, the AI pivots tone and emojis  
- **Username** — reader's username used as protagonist name in stories  

### Language rules

- Default: **English** when the user writes in English  
- User writes **Roman Urdu/Hindi** → story in Roman Urdu/Hindi (Latin script)  
- User mixes languages → AI mirrors the mix naturally  
- **Never** switches to Arabic, Urdu Nastaliq, or Devanagari script unless the user writes in that script  

### Groq errors

| Groq status | API response |
|-------------|--------------|
| 413 / 429 | 429 — rate limit / payload too large |
| Other API errors | 502 — generation failed |
| Connection error | 503 — AI unavailable |

---

## Error Handling

Unified JSON via `core/exceptions.py`:

| HTTP | Code | When |
|------|------|------|
| 401 | unauthorized | Bad/missing token, failed login |
| 403 | forbidden | Chat not owned by user |
| 404 | not_found | Chat not found |
| 409 | conflict | Duplicate email/username |
| 422 | validation_error | Invalid request body |
| 429 | rate_limit | Groq limit |
| 502 | upstream_error | Groq failure |
| 503 | service_unavailable | Groq unreachable |

---

## Environment Variables

Create `.env` in the project root for local development:

```env
SECRET_KEY=your-long-random-secret-key
GROQ_API_KEY=your-groq-api-key
CORS_ORIGINS=*
DATABASE_URL=sqlite:///./moodtale.db
```

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `SECRET_KEY` | **Yes** | — | JWT signing key |
| `GROQ_API_KEY` | **Yes** | — | [Groq Console](https://console.groq.com/) API key |
| `CORS_ORIGINS` | No | `*` | Comma-separated allowed origins |
| `DATABASE_URL` | No | `sqlite:///./moodtale.db` | SQLAlchemy DB URL |
| `PORT` | No | `7860` (Docker) | Uvicorn port inside container |

Never commit `.env` — it is listed in `.gitignore`.

---

## Local Setup

**Requirements:** Python 3.10+ (3.12 recommended), pip, Groq account

```bash
cd moodtale-api
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create `.env` with at least `SECRET_KEY` and `GROQ_API_KEY`.

---

## Run Locally

```bash
source venv/bin/activate
uvicorn main:app --reload
```

| URL | Purpose |
|-----|---------|
| http://127.0.0.1:8000/docs | Swagger UI |
| http://127.0.0.1:8000/redoc | ReDoc |
| http://127.0.0.1:8000/health | Health check |

Stop: `Ctrl+C`

---

## Docker

```bash
docker build -t moodtale-api .
docker run --rm -p 7860:7860 \
  -e SECRET_KEY=your-secret-key \
  -e GROQ_API_KEY=your-groq-key \
  -e CORS_ORIGINS=* \
  moodtale-api
```

Open http://127.0.0.1:7860/docs

Inside the container, SQLite lives at `/data/moodtale.db` (set via `DATABASE_URL`).

---

## Hugging Face Deployment

Production Space: **[aliashrafabbasi/moodtale-story-api](https://huggingface.co/spaces/aliashrafabbasi/moodtale-story-api)**

The Space repo (`moodtale-story-api`) contains a copy of this backend plus a Docker README frontmatter block:

```yaml
---
sdk: docker
app_port: 7860
---
```

### Deploy / update

```bash
cd moodtale-story-api
git add .
git commit -m "Update API"
git push
```

### Required Space secrets

Set under **Settings → Repository secrets**:

| Secret | Description |
|--------|-------------|
| `SECRET_KEY` | JWT signing key |
| `GROQ_API_KEY` | Groq API key |
| `CORS_ORIGINS` | Optional — use `*` for open access |

### Production URLs

```
https://aliashrafabbasi-moodtale-story-api.hf.space
https://aliashrafabbasi-moodtale-story-api.hf.space/docs
```

> **Note:** On free Spaces, SQLite data may reset when the container restarts. For persistence, use a Space with persistent disk or point `DATABASE_URL` at an external database.

---

## Testing (Swagger / curl)

Replace the base URL with production if testing the live API.

### Health

```bash
curl http://127.0.0.1:8000/health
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

### Create chat & start story

```bash
TOKEN="paste-access-token-here"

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

## Desktop Client

Point `moodtale-desktop` at the API:

| Environment | `MOODTALE_API_URL` |
|-------------|-------------------|
| Local dev | `http://127.0.0.1:8000` |
| Production | `https://aliashrafabbasi-moodtale-story-api.hf.space` |

```bash
# Local
cd moodtale-desktop && dotnet run

# Production (.env or shell)
export MOODTALE_API_URL=https://aliashrafabbasi-moodtale-story-api.hf.space
dotnet run
```

If the desktop runs on another machine on the same network, set `CORS_ORIGINS=*` and use your LAN IP for local dev.

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `SECRET_KEY not set` | Add to `.env` or HF Secrets; restart |
| 502 / 503 on story | Check `GROQ_API_KEY`; verify Groq account |
| 429 rate limit | Shorten message or wait (Groq free tier limits) |
| 401 on `/chats` | Re-login; send `Authorization: Bearer <token>` |
| 403 on chat | Chat belongs to another user |
| 404 on chat | Wrong ID or deleted chat |
| CORS error | Set `CORS_ORIGINS=*` or your client origin |
| bcrypt warning | Harmless with bcrypt 4.x + passlib |
| HF Space build fail | Check Logs tab; confirm `app_port: 7860` in Space README |
| HF data lost on restart | Expected on free tier — use persistent disk or external DB |

---

## Available Moods

`adventurous`, `angry`, `anxious`, `bored`, `calm`, `confused`, `dark`, `dreamy`, `flirty`, `grateful`, `happy`, `hopeful`, `humorous`, `jealous`, `lonely`, `motivated`, `mysterious`, `nostalgic`, `romantic`, `sad`

Custom mood strings are also accepted.

---

## License

MIT
