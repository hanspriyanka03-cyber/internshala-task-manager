# Scalability Notes — Task Manager

## Current Architecture

Single-server deployment with Docker Compose:
- 1 FastAPI instance
- 1 PostgreSQL instance
- 1 Redis instance
- 1 Nginx instance

This handles ~500 concurrent users comfortably.

---

## Scaling Strategies

### 1. Horizontal Scaling (Backend)
FastAPI is **stateless** — JWT auth means any instance can handle any request.

```yaml
# docker-compose scale
docker compose up --scale backend=4
```

Add a load balancer (Nginx or AWS ALB) to distribute across instances.

### 2. Database Scaling
- **Read replicas** — route GET requests to replicas, writes to primary
- **Connection pooling** — PgBouncer to manage thousands of DB connections
- **Indexing** — add indexes on `tasks.user_id`, `tasks.status`, `users.email`

```sql
CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_status ON tasks(status);
```

### 3. Redis Caching (Already Implemented)
- Currently caches task lists (30s TTL) and admin stats (60s TTL)
- Extend to cache user sessions, rate-limit counters
- Use Redis Cluster for high availability

### 4. API Versioning (Already Implemented)
`/api/v1/` prefix — can introduce `/api/v2/` without breaking existing clients.

### 5. Microservices (Future)
Split into independent services:
- `auth-service` — registration, login, token validation
- `task-service` — CRUD operations
- `notification-service` — email/push alerts
- Communicate via message queue (RabbitMQ / Kafka)

### 6. CDN & Static Assets
- Serve React frontend via CloudFront or Cloudflare
- Reduces server load for static files

### 7. Queue-Based Processing
For heavy operations (bulk imports, email notifications):
- Use Celery + Redis as task queue
- Process asynchronously, return job ID immediately

### 8. Monitoring
- **Prometheus + Grafana** — metrics dashboard
- **Sentry** — error tracking
- **ELK Stack** — centralized log aggregation

---

## Deployment Targets

| Platform | Approach |
|----------|----------|
| AWS | ECS Fargate (containers) + RDS PostgreSQL + ElastiCache Redis |
| GCP | Cloud Run (backend) + Cloud SQL + Memorystore |
| Self-hosted | Docker Compose on VPS (current) |
