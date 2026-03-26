# Design Document — Task Manager API

## 1. System Overview

A multi-tier web application consisting of:
- **React SPA** — user interface served via Nginx
- **FastAPI Backend** — stateless REST API server
- **PostgreSQL** — primary persistent data store
- **Redis** — in-memory cache layer

```
[Browser] → [Nginx :80] → [FastAPI :3001] → [PostgreSQL :5432]
                                          ↘ [Redis :6379]
```

---

## 2. Database Schema

### Users Table

| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PRIMARY KEY, default uuid4 |
| username | VARCHAR(50) | UNIQUE, NOT NULL |
| email | VARCHAR(100) | UNIQUE, NOT NULL |
| password_hash | VARCHAR | NOT NULL |
| role | ENUM(user, admin) | NOT NULL, DEFAULT user |
| created_at | TIMESTAMP | DEFAULT now() |
| updated_at | TIMESTAMP | DEFAULT now(), ON UPDATE now() |

### Tasks Table

| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PRIMARY KEY, default uuid4 |
| title | VARCHAR(200) | NOT NULL |
| description | TEXT | NULLABLE |
| status | ENUM(pending, in-progress, completed) | NOT NULL, DEFAULT pending |
| priority | ENUM(low, medium, high) | NOT NULL, DEFAULT medium |
| user_id | UUID | FOREIGN KEY → users.id ON DELETE CASCADE |
| created_at | TIMESTAMP | DEFAULT now() |
| updated_at | TIMESTAMP | DEFAULT now(), ON UPDATE now() |

### Entity Relationship

```
users (1) ──── (many) tasks
  id ◄─────────── user_id
```

---

## 3. API Design

### Versioning
All endpoints are prefixed with `/api/v1/` to allow non-breaking future versions.

### Authentication Flow

```
1. Client sends POST /api/v1/auth/login { email, password }
2. Server verifies password with bcrypt
3. Server returns JWT token (HS256, 7-day expiry)
4. Client stores token in localStorage
5. Client sends Authorization: Bearer <token> on every request
6. Server validates token on each protected route via HTTPBearer dependency
```

### Role-Based Access Control

```
Public:      /auth/register, /auth/login
Authenticated: /auth/me, /tasks (CRUD)
Admin only:  /admin/users, /admin/stats
```

- Regular users can only read/write their own tasks
- Admins can read/write all tasks and manage users

### Request/Response Format

All responses follow a consistent envelope:
```json
{
  "success": true,
  "message": "optional message",
  "data": { ... },
  "cached": true   // present only on cache hits
}
```

Errors:
```json
{
  "detail": "Error message"
}
```

### HTTP Status Codes
| Code | Usage |
|------|-------|
| 200 | Success |
| 201 | Resource created |
| 400 | Validation error |
| 401 | Missing or invalid token |
| 403 | Authenticated but insufficient role |
| 404 | Resource not found |
| 409 | Conflict (duplicate email/username) |
| 429 | Rate limit exceeded |
| 500 | Internal server error |

---

## 4. Caching Strategy

| Cache Key | TTL | Invalidated On |
|-----------|-----|----------------|
| `tasks:{userId}:{queryParams}` | 30s | Task create/update/delete |
| `task:{taskId}` | 30s | Task update/delete |
| `admin:stats` | 60s | Any task or user change |
| `admin:users:{page}:{limit}` | 60s | User delete |

Cache-aside pattern: check Redis → miss → query DB → store in Redis → return.

---

## 5. Request Flow

### Create Task
```
POST /api/v1/tasks
  → HTTPBearer extracts JWT
  → decode_token() validates signature + expiry
  → DB query: User by id
  → Pydantic validates request body
  → INSERT into tasks
  → Redis: delete tasks:{userId}:* pattern
  → Redis: delete admin:stats
  → Return 201 + task JSON
```

### Get Tasks (cached)
```
GET /api/v1/tasks?status=pending&page=1
  → JWT validated
  → Build cache key from userId + query params
  → Redis GET → HIT → return immediately (cached:true)
              → MISS → DB query → Redis SET 30s → return
```

---

## 6. Security

| Measure | Implementation |
|---------|---------------|
| Password hashing | bcrypt, 12 rounds (passlib) |
| JWT signing | HS256, configurable expiry |
| Rate limiting | 100 req / 15 min per IP (slowapi) |
| CORS | Restricted to configured origin |
| Input validation | Pydantic field validators on all inputs |
| SQL injection | Prevented by SQLAlchemy ORM (parameterized queries) |
| Secrets | .env excluded from git via .gitignore |

---

## 7. Logging

Two log files written by Loguru:

- `logs/combined.log` — all requests, info, debug events
- `logs/error.log` — errors only

Log format:
```
2026-03-26 15:17:46 | INFO | POST /api/v1/auth/login → 200 (290.35ms)
2026-03-26 15:17:56 | INFO | Task created: 2b96526e by 17150db4
```

Rotation: 10MB per file, 30-day retention.
