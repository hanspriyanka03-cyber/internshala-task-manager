# Task Manager — Full Stack Application

A production-ready REST API with JWT authentication, role-based access control, Redis caching, structured logging, and Docker deployment. Built with **Python (FastAPI)** backend and **React.js** frontend.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.12, FastAPI, Uvicorn |
| Database | PostgreSQL 14, SQLAlchemy ORM |
| Cache | Redis 7 |
| Auth | JWT (python-jose), bcrypt (passlib) |
| Validation | Pydantic v2 |
| Logging | Loguru |
| Frontend | React 18, Vite, React Router v6, Axios |
| Deployment | Docker, Docker Compose, Nginx |

---

## Quick Start (Local)

### Prerequisites
- Python 3.12+
- Node.js 18+
- PostgreSQL 14
- Redis 7

### Backend
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env       # fill in your values
python3 run.py             # http://localhost:3001
```

API Docs (Swagger): http://localhost:3001/api-docs

### Frontend
```bash
cd frontend
npm install
npm run dev                # http://localhost:5173
```

---

## Docker Deployment

```bash
docker compose up --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost |
| Backend API | http://localhost:3001 |
| Swagger Docs | http://localhost:3001/api-docs |

---

## API Endpoints

### Authentication
| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| POST | /api/v1/auth/register | Public | Register new user |
| POST | /api/v1/auth/login | Public | Login, returns JWT |
| GET | /api/v1/auth/me | Authenticated | Get current user |

### Tasks
| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | /api/v1/tasks | Authenticated | List tasks (paginated, filterable) |
| POST | /api/v1/tasks | Authenticated | Create task |
| GET | /api/v1/tasks/:id | Authenticated | Get task by ID |
| PUT | /api/v1/tasks/:id | Authenticated | Update task |
| DELETE | /api/v1/tasks/:id | Authenticated | Delete task |

### Admin
| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | /api/v1/admin/users | Admin only | List all users |
| DELETE | /api/v1/admin/users/:id | Admin only | Delete a user |
| GET | /api/v1/admin/stats | Admin only | Platform statistics |

---

## Environment Variables

```env
PORT=3001
JWT_SECRET=<generate with: python3 -c "import secrets; print(secrets.token_hex(32))">
JWT_EXPIRES_IN=7
DB_HOST=localhost
DB_PORT=5432
DB_NAME=taskmanager_db
DB_USER=postgres
DB_PASSWORD=<your_password>
REDIS_HOST=localhost
REDIS_PORT=6379
CORS_ORIGIN=http://localhost:5173
```

---

## Project Structure

```
internshala/
├── backend/
│   ├── app/
│   │   ├── config.py          # Settings (pydantic-settings)
│   │   ├── database.py        # SQLAlchemy engine + session
│   │   ├── main.py            # FastAPI app, middleware, startup
│   │   ├── models/            # ORM models (User, Task)
│   │   ├── schemas/           # Pydantic request/response schemas
│   │   ├── routers/v1/        # Versioned route handlers
│   │   ├── dependencies/      # Auth dependencies (JWT guard)
│   │   └── utils/             # Security, cache, logger
│   ├── logs/                  # combined.log, error.log
│   ├── requirements.txt
│   ├── Dockerfile
│   └── run.py
├── frontend/
│   ├── src/
│   │   ├── api/               # Axios instances
│   │   ├── context/           # Auth context (JWT state)
│   │   ├── components/        # Navbar, TaskCard, TaskModal
│   │   └── pages/             # Login, Register, Dashboard, AdminPanel
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml
└── README.md
```
