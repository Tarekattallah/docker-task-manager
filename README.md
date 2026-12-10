# TaskFlow — Dockerized Task Management System

TaskFlow is a local task manager and a practical Docker learning project.
It combines a static frontend, a Flask API, PostgreSQL storage, and Redis caching.

## Features

- Create, edit, complete, filter, and delete tasks.
- PostgreSQL persistence in an external Docker volume.
- Redis cache-aside with TTL and graceful fallback during cache outages.
- Nginx serves the UI and proxies the API on one origin.
- Health checks, resource limits, non-root application users, and isolated networks.
- Integration smoke tests and a GitHub Actions build/test workflow.

## Architecture

```mermaid
flowchart TD
    Browser["Browser · localhost:8080"] --> Nginx
    subgraph frontend["Frontend network"]
        Nginx["Nginx · 8080"] --> Backend["Flask + Gunicorn · 5000"]
    end
    subgraph data["Internal data network"]
        PostgreSQL["PostgreSQL · 5432"]
        Redis["Redis · 6379"]
    end
    Backend --> PostgreSQL
    Backend --> Redis
    PostgreSQL --> Volume[("External persistent volume")]
```

Only Nginx publishes a host port, bound to `127.0.0.1`.
The backend joins both networks; PostgreSQL and Redis join only the internal network.

| Component | Technology |
| --- | --- |
| Frontend | HTML, CSS, JavaScript, Nginx unprivileged |
| API | Python 3.12, Flask, Gunicorn |
| Database | PostgreSQL 16 |
| Cache | Redis 7 |
| Orchestration | Docker Compose |
| Development | Ubuntu, WSL 2, VS Code |

## Run from source

Requires Docker Engine/Desktop, Compose 2.24.4 or newer, and Git.
Python 3 is needed only for the smoke-test script.

Clone the repository and enter its directory:

```bash
git clone https://github.com/Tarekattallah/docker-task-manager.git
cd docker-task-manager
```

Then run from its root in Ubuntu/Linux:

```bash
cp .env.example .env
# Set POSTGRES_PASSWORD in .env before the first startup.
docker volume create taskflow-postgres-data
docker compose config --quiet
docker compose up -d --build --wait
```

Open [TaskFlow](http://localhost:8080).

```bash
docker compose ps
curl -fsS http://localhost:8080/health
python3 scripts/smoke-test.py
```

The smoke test creates and removes its own temporary task. Run against an isolated
deployment for stable cache assertions. Set `BASE_URL` when using another port.

Keep an existing `.env` when upgrading. Database credentials are initialized on
the first use of an empty volume; changing `.env` does not change an existing DB password.

## Run published images

Version `1.0.1` was verified on Docker Hub on December 10, 2026:
[frontend](https://hub.docker.com/r/altarek0attallah/taskflow-frontend/tags) and
[backend](https://hub.docker.com/r/altarek0attallah/taskflow-backend/tags).

Prepare `.env` and the volume as above. Set `DOCKERHUB_USERNAME` and `IMAGE_TAG`,
then run:

```bash
docker compose -f compose.yaml -f compose.release.yaml config --images
docker compose -f compose.yaml -f compose.release.yaml pull
docker compose -f compose.yaml -f compose.release.yaml up -d --no-build --wait
```

The release overlay removes local build contexts with `!reset`.
Keep `backend/init.sql` beside the Compose files; PostgreSQL mounts it during
first initialization. Registry deployment uses the same persistent volume.

## Build a future release

Version `1.0.1` is already published. For a future change, use a new version, for example:

```bash
bash scripts/release.sh build altarek0attallah 1.0.2
# After verification and docker login, this command publishes both app images:
bash scripts/release.sh push altarek0attallah 1.0.2
```

Update the deployment's `IMAGE_TAG` only after publishing that version.
The script builds for the local machine architecture and does not update `latest`.
PostgreSQL and Redis use official images and are not republished.

## Configuration

| Variable | Default/example | Purpose |
| --- | --- | --- |
| APP_ENV | development | Health response environment label |
| POSTGRES_DB | taskflow | Database name |
| POSTGRES_USER | taskflow_user | Database user |
| POSTGRES_PASSWORD | replace before startup | Database password |
| CACHE_TTL | 60 | Task-list cache lifetime in seconds |
| DOCKERHUB_USERNAME | altarek0attallah | Registry namespace |
| IMAGE_TAG | 1.0.1 | Published app version |
| HOST_PORT | 8080 | Loopback HTTP port |
| POSTGRES_VOLUME_NAME | taskflow-postgres-data | External database volume |

To isolate a second deployment, change the Compose project name (`-p`), host
port, and volume name together.

## REST API

| Method | Endpoint | Result |
| --- | --- | --- |
| GET | /health | Database and cache status |
| GET | /api/tasks | Task list; X-Cache HIT or MISS |
| GET | /api/tasks/:id | One task |
| POST | /api/tasks | Create with JSON title |
| PUT | /api/tasks/:id | Update title |
| PATCH | /api/tasks/:id/toggle | Toggle completed |
| DELETE | /api/tasks/:id | Delete; HTTP 204 |

Titles must contain 1–200 characters after trimming. Invalid input returns 400,
missing tasks return 404, and database failures return 503.
Redis failure returns a degraded health response with HTTP 200 while DB operations continue.
Filtering and statistics run in the browser. See the [API guide](docs/15-api-documentation.md).

## Stop and back up

```bash
docker compose down
```

The external PostgreSQL volume survives container removal. Do not delete it to
resolve connection errors. See [storage and backups](docs/06-docker-storage-postgresql.md).

## Security and limits

Application containers run without root, with read-only filesystems, temporary
scratch space, dropped capabilities, and no-new-privileges. Nginx adds security
headers; SQL uses parameters; the UI inserts task titles as text.

This is a local educational application. It has no authentication, per-user
authorization, HTTPS, or rate limiting. Add these before exposing it publicly.
Cache invalidation is simple and may serve stale data under concurrent operations
or cache outages until TTL. No load benchmark, multi-architecture validation, or
comprehensive vulnerability audit is claimed.

## Measurements from development

| Image | Earlier | Optimized configuration |
| --- | ---: | ---: |
| Frontend | 102 MB | 91.1 MB |
| Backend | 211 MB | 228 MB |

The backend grew despite the multi-stage build. These are historical local image
measurements, not reproducible size guarantees or performance benchmarks.

## Documentation

Practical notes in Arabic, with detailed command references in Arabic and English:

- [Environment setup](docs/00-environment-setup.md)
- [Docker fundamentals](docs/01-docker-fundamentals.md)
- [Nginx and bind mounts](docs/02-nginx-bind-mounts.md)
- [Dockerfiles and images](docs/03-dockerfile-images.md)
- [Networking](docs/04-docker-networking.md)
- [Backend containerization](docs/05-backend-containerization.md)
- [PostgreSQL, storage, and backups](docs/06-docker-storage-postgresql.md)
- [Redis caching](docs/07-redis-caching.md)
- [Compose](docs/08-docker-compose.md)
- [Reverse proxy](docs/09-nginx-reverse-proxy.md)
- [Docker Hub](docs/10-docker-registry.md)
- [Image optimization](docs/11-docker-optimization.md)
- [Security](docs/12-security.md)
- [Troubleshooting](docs/13-troubleshooting.md)
- [Interview questions](docs/14-interview-questions.md)
- [API reference](docs/15-api-documentation.md)
- [Deployment and GitHub checklist](docs/16-deployment-guide.md)
- [Detailed Docker command reference — العربية](docs/DOCKER-COMMANDS-CHEAT-SHEET.md)
- [Detailed Docker command reference — English](docs/DOCKER-COMMANDS-CHEAT-SHEET.en.md)

## Repository readiness

See the [local release readiness report](docs/RELEASE-READINESS.md) for checks and remaining publication steps.

CI builds the source and exercises the API/frontend on a disposable database.
It runs on pushes and pull requests and does not publish images.
Release 1.0.1 images are published on Docker Hub. The initial GitHub Actions build and integration tests passed.
Portfolio screenshots are optional and have not been added; see [capture suggestions](screenshots/README.md).
No source license has been selected yet.

**Author:** Altarek Attallah
