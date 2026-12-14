# Docker infrastructure assets

Docker resources are split between the deployable units and this shared folder:

| Asset | Location | Purpose |
| --- | --- | --- |
| Backend image | `backend/Dockerfile` | FastAPI runtime, honours Railway `$PORT` |
| Frontend dev/prod image | `frontend/Dockerfile` | Vite dev target + nginx production target |
| nginx config | `frontend/nginx.conf` | SPA fallback and `/api` reverse proxy |
| Compose stack | `docker-compose.yml` | Mongo, Redis, API, worker profile, web |

## Compose topology

```
host :5173  -> frontend (Vite dev server) -> browser calls API :8000
host :8000  -> backend (FastAPI) -> mongo:27017 / redis:6379
host :27017 -> mongo (persistent volume mongo_data)
host :6379  -> redis (persistent volume redis_data)
```

Only the frontend calls the API from the browser, so `VITE_API_BASE_URL` must be a
host-reachable URL (`http://localhost:8000/api/v1` by default).

## Commands

```bash
docker compose up --build              # mongo, redis, backend, frontend
docker compose --profile workers up -d # optional Celery worker
docker compose ps
docker compose logs -f backend
docker compose down                    # keep volumes
docker compose down -v                 # delete local data
```

## Notes

- MongoDB is unauthenticated **for local development only**. Railway/managed
  MongoDB supplies a connection string with credentials via `MONGODB_URL`.
- Redis persistence uses AOF; the volume survives container recreation.
- The frontend production target (`docker build --target production frontend`)
  serves the SPA and proxies `/api` to `http://backend:8000`; adjust
  `proxy_pass` when the backend is not a Compose service.
