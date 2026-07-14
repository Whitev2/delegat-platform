# Delegat — B2B Foreign-Trade Marketplace (Backend)

> A production FastAPI backend powering a B2B marketplace where importers post foreign-trade applications and vetted managers, logistics providers, banks and customs brokers compete with offers — with real-time chat, an offers/orders engine, and document exchange built in.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.95-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14+-4169E1?logo=postgresql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-1.4-D71F00?logo=sqlalchemy&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-7-DC382D?logo=redis&logoColor=white)
![Centrifugo](https://img.shields.io/badge/Centrifugo-realtime-2C7BE5)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![AWS CDK](https://img.shields.io/badge/AWS-CDK-232F3E?logo=amazonaws&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Overview

Cross-border trade is slow because it is fragmented: an importer has to separately
find a logistics partner, a customs broker, a bank for currency operations, and a
supplier — then coordinate all of them over scattered email threads and messengers.

**Delegat** collapses that workflow into a single marketplace:

- **Clients** publish trade applications (search, logistics, customs, or
  cost-calculation requests) describing what they need moved and cleared.
- **Managers and providers** (firms, banks, brokers) see relevant applications and
  submit competitive **offers**.
- Accepted offers become **orders** with a shared workspace: a threaded **chat**,
  structured **document exchange** (contracts, transportation requests, customs
  clearance, completion certificates), and status tracking.
- Everyone stays in sync through **real-time notifications** and presence over
  WebSockets.

The backend also enriches company and bank data automatically (INN/BIC lookups via
DaData), stores documents in S3, and runs transactional email for onboarding and
password flows.

---

## Architecture

```mermaid
flowchart LR
    subgraph Clients
        WEB["Web / Mobile clients"]
    end

    WEB -->|REST + JWT| API
    WEB <-->|WebSocket| CENT["Centrifugo\n(real-time pub/sub)"]

    subgraph Backend
        API["FastAPI app\nauth · orders · offers · chats\nfirms · banks · reviews · targets"]
        WORKER["Socket / background workers\n(Socket.IO namespace, notifications)"]
    end

    API --> PG[("PostgreSQL\nSQLAlchemy + Alembic")]
    API --> REDIS[("Redis\ncache + fan-out")]
    API -->|publish events| CENT
    CENT -->|token refresh / auth proxy| API
    API -->|gRPC / HTTP connectors| DADATA["DaData\ncompany & bank lookup"]
    API -->|presigned upload / download| S3[("AWS S3\ndocuments & media")]
    API -->|transactional email| SMTP["SMTP\n(verify · reset · notifications)"]
    WORKER --- REDIS

    subgraph AWS["Infrastructure as Code (AWS CDK)"]
        VPC["Network / VPC"] --- RDS["RDS Postgres"]
        VPC --- ECS["App + Centrifugo services"]
        VPC --- BUCKET["S3 + CloudFront"]
    end
```

**How the pieces fit together**

- **FastAPI** serves the REST API and mounts a **Socket.IO** ASGI app for live events.
- **PostgreSQL** (async via `asyncpg` + SQLAlchemy) is the system of record; schema is
  versioned with **Alembic**.
- **Redis** backs response caching (`fastapi-cache2`) and real-time fan-out.
- **Centrifugo** handles scalable WebSocket delivery (chat messages, presence,
  notifications). The API publishes to channels and acts as its auth/token-refresh proxy.
- **Connectors** integrate external services (DaData enrichment, Centrifugo API client,
  SMTP mail).
- **S3** stores exchanged trade documents and user media.
- **AWS CDK** (`deployment/`) provisions the whole stack — network, RDS, app services,
  Centrifugo, and an S3 + CloudFront static bucket.

---

## Tech stack

| Layer            | Technology                                                        |
| ---------------- | ----------------------------------------------------------------- |
| Language         | Python 3.11                                                       |
| Web framework    | FastAPI, Starlette, Uvicorn / Gunicorn                            |
| Data / ORM       | PostgreSQL, SQLAlchemy 1.4 (async), asyncpg, Alembic              |
| Cache            | Redis, fastapi-cache2                                             |
| Real-time        | Centrifugo, python-socketio                                       |
| Auth             | JWT (python-jose), passlib password hashing, Fernet tokens        |
| Storage          | AWS S3 (aioboto3 / boto3)                                         |
| Email            | fastapi-mail (SMTP)                                               |
| Integrations     | DaData (INN/BIC company & bank data)                             |
| Documents        | python-docx (template generation), Pillow (image processing)      |
| Infrastructure   | Docker, docker-compose, AWS CDK                                   |
| Tooling          | Loguru, pytest                                                    |

---

## Key features

- **Authentication & authorization** — JWT access/refresh tokens, role-based access
  (clients, managers, providers, admin), email verification and password-reset flows.
- **Firms & banks** — company profiles with automatic enrichment from DaData by INN/BIC.
- **Orders engine** — multiple application types (search, delivery, customs,
  cost-calculation) with lifecycle and status tracking.
- **Offers engine** — competitive bidding by managers/providers against open applications.
- **Real-time chat** — per-order threaded messaging with unread counts and presence,
  delivered over Centrifugo.
- **Document exchange** — structured trade documents (contracts, transportation requests,
  customs clearance, completion certificates) generated from `.docx` templates and stored in S3.
- **Notifications** — event-driven email + real-time notifications to the relevant parties.
- **Reviews** — ratings and reviews for firms and users.
- **Targets** — newsletters and analytics endpoints for marketing/ops.

---

## Project structure

```
delegat-platform/
├── app/
│   ├── main.py               # FastAPI app factory, router wiring, CORS, socket mount
│   ├── config.py             # Pydantic settings (all secrets read from env)
│   ├── health.py             # Liveness endpoint
│   ├── auth/                 # JWT, login/refresh, email verify & password reset
│   ├── users/                # User accounts, profiles, avatars
│   ├── firms/                # Company profiles (DaData-enriched)
│   ├── banks/                # Bank entities (BIC lookup)
│   ├── orders/               # Trade applications + lifecycle
│   │   └── files/            # Order document models, upload/download, generation
│   ├── offers/               # Competitive offers against applications
│   ├── chats/                # Per-order chats
│   │   └── chat_messages/    # Messages, unread/read tracking
│   ├── reviews/              # Firm & user reviews
│   ├── notifications/        # Email + real-time notification dispatch
│   ├── targets/              # Newsletters & analytics
│   ├── document_templates/   # .docx template rendering utilities
│   ├── centrifugo/           # Centrifugo token/subscription endpoints
│   ├── connectors/           # External integrations (Centrifugo, DaData, SMTP)
│   ├── database/             # Postgres, Redis and S3 clients
│   ├── sockets/              # Socket.IO server, namespaces, auth, workers
│   ├── utils/                # Security, helpers, image/path managers, events
│   ├── www_templates/        # HTML email templates
│   └── tests/                # pytest suite (API + service)
├── centrifugo_app/
│   └── config.json           # Centrifugo channels/namespaces (secrets via env)
├── migrations/               # Alembic environment + versioned migrations
├── deployment/               # AWS CDK stacks (network, RDS, app, Centrifugo, S3/CDN)
├── api.dockerfile            # API image (multi-stage build)
├── socket.dockerfile         # Centrifugo image + project config
├── docker-compose.yml        # Local stack: api + redis + centrifugo
├── alembic.ini
├── Makefile
└── .env.example              # Every required env var, with placeholders
```

---

## Getting started

### Prerequisites

- Docker & Docker Compose (recommended), **or** Python 3.11 + a local PostgreSQL & Redis.

### 1. Configure environment

```bash
cp .env.example .env
# edit .env and fill in real values (DB URL, JWT secrets, S3, SMTP, DaData, Centrifugo)
```

Generate strong secrets:

```bash
# JWT secrets
python -c "import secrets; print(secrets.token_hex(32))"
# Fernet keys (reset-password / verify-email tokens)
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### 2. Run with Docker Compose

```bash
docker-compose up --build
```

This starts the API (`http://localhost:8080`), Redis (`cache`), and Centrifugo
(`http://localhost:8000`). Interactive API docs are served at
`http://localhost:8080/docs`.

### 3. Database migrations (Alembic)

```bash
# apply the latest schema
make upgrade                 # -> alembic upgrade head

# create a new migration after model changes
make migrate                 # -> alembic revision --autogenerate -m "<version>"
```

### 4. Run locally (without Docker)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r app/requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```

### Useful Make targets

| Target          | Description                                    |
| --------------- | ---------------------------------------------- |
| `make upgrade`  | Apply migrations (`alembic upgrade head`)      |
| `make migrate`  | Autogenerate a new migration                   |
| `make deploy`   | Deploy the AWS CDK stack (`cdk deploy`)        |
| `make destroy`  | Tear down the AWS CDK stack                    |
| `make sso`      | AWS SSO login for the configured profile       |

---

## Status / scope

This repository is **extracted from a real production project** and published as a
portfolio reference. To make it public safely:

- All real credentials (AWS keys, RDS/Postgres passwords, JWT & Fernet secrets, SMTP
  and DaData tokens, Centrifugo keys) have been **removed** and replaced with
  environment-variable reads and placeholders. See [`.env.example`](.env.example).
- Environment-specific infrastructure identifiers (AWS account ID, hosted-zone ID, CDK
  context cache) have been stripped.
- The upstream Centrifugo binary and its vendored source are **not** committed; the repo
  ships only the project's Centrifugo configuration and runs the official image.

It is shared to demonstrate architecture and code style — domain modules, async data
access, real-time design, integrations, and infrastructure-as-code — rather than as a
turnkey deployable service.

## License

[MIT](LICENSE) © 2023–2026 Maksim Slashchev
