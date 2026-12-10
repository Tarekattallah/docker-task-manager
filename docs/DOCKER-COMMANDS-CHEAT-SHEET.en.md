# Docker — Detailed command reference in English

[النسخة العربية](DOCKER-COMMANDS-CHEAT-SHEET.md) · [README](../README.md)

A study and hands-on reference reconstructed from TaskFlow's original conversation,
project stages, and current code. It covers environment setup, manual-container labs,
Compose, security, publishing, and GitHub, explaining commands, flags, and expected results.
Supplementary inspection/new-host commands are identified in context. Inclusion does
not mean that every command is required now or every optional check has passed.

## How to use this reference

- The default shell is Ubuntu/WSL Bash; PowerShell, psql, and Redis CLI contexts are identified.
- **Current deployment:** Docker Hub images tagged `1.0.1`, using both Compose files.
- **Source mode:** the base file builds local `4.0` images; this is a deliberate alternative.
- **Lab history:** names such as `nginx-background`, `taskflow-custom`, and `1.0/2.0/3.0` tags document earlier stages.
- Do not execute the whole reference in sequence against the live app. Failure/removal drills and file setup have real effects.
- Workspace: `/home/altarek/projects/docker-task-manager`; run project commands from its root.

| Service | Container port | Current host access |
| --- | --- | --- |
| Frontend/Nginx | 8080 | http://localhost:8080 |
| Backend/Gunicorn | 5000 | Via Nginx only |
| PostgreSQL | 5432 | Not published |
| Redis | 6379 | Not published |

## Contents

- [01 — Windows, WSL, and Docker setup](#environment)
- [02 — Workspace and files](#workspace)
- [03 — Verify the engine, images, and containers](#verify)
- [04 — Container lifecycle](#lifecycle)
- [05 — Logs, inspection, exec, and file copies](#inspect)
- [06 — Nginx and bind mounts](#binds)
- [07 — Image builds, Dockerfiles, and versions](#images)
- [08 — Networking, DNS, and isolation](#networks)
- [09 — Manual Flask/PostgreSQL/Redis runs: lab history](#manual)
- [10 — Storage, psql, and backups](#storage)
- [11 — Redis and cache checks](#redis)
- [12 — Compose: current deployment and maintenance](#compose)
- [13 — Source Compose and historical transition commands](#source)
- [14 — REST API commands and curl options](#api)
- [15 — Runtime security and HTTP headers](#security)
- [16 — Resources, image sizes, and vulnerability checks](#resources)
- [17 — Failure drills and automated verification](#failures)
- [18 — Docker Hub: login, tags, push, and verification](#registry)
- [19 — Deploy 1.0.1 from the registry and upgrade](#deploy)
- [20 — Git, GitHub, and publishing changes](#git)
- [21 — Removal and cleanup: effects reference](#cleanup)
- [22 — Flag and shell syntax reference](#flags)

## Short path for the current deployment

With the existing correct .env and volume, or after new-host setup in sections 02 and 10:

```bash
cd ~/projects/docker-task-manager
docker compose -f compose.yaml -f compose.release.yaml config --quiet
docker compose -f compose.yaml -f compose.release.yaml pull frontend backend
docker compose -f compose.yaml -f compose.release.yaml up -d --no-build --wait --wait-timeout 240
docker compose -f compose.yaml -f compose.release.yaml ps
curl -fsS http://localhost:8080/health
```

See sections 12 and 19 for command/flag explanations. Retain your data and back up before an upgrade.

<a id="environment"></a>

## 01 — Windows, WSL, and Docker setup

Run this section in Windows PowerShell, outside containers. Installation and conversion commands are conditional; the current environment is already configured.

| Command | Explanation and expected result |
| --- | --- |
| `wsl --status` | Shows default WSL configuration, kernel information, and distribution settings. |
| `wsl --version` | Shows WSL component versions, independently of Ubuntu and Docker versions. |
| `wsl -l -v` | Lists distributions, running state, and the VERSION column; Ubuntu should use WSL 2. |
| `wsl --install -d Ubuntu` | Installs WSL and Ubuntu if absent; run in Administrator PowerShell and restart if requested. |
| `wsl --update` | Updates WSL components when needed, following Microsoft installation guidance. |
| `wsl --set-default-version 2` | Makes WSL 2 the default for future installations; does not convert an existing distribution. |
| `wsl --set-version Ubuntu 2` | Converts an existing Ubuntu distribution to WSL 2 when needed; allow conversion to finish. |
| `wsl -d Ubuntu` | Opens Ubuntu. Subsequent commands run there unless another shell is explicitly specified. |

Install and start Docker Desktop from Docker's official site. Enable Use WSL 2 based engine if shown, then Settings → Resources → WSL Integration → Ubuntu.

Do not also install a separate Docker Engine inside the same Docker Desktop WSL setup. Use VS Code with the WSL extension and open the project from Ubuntu.

Setup references: [Microsoft WSL](https://learn.microsoft.com/en-us/windows/wsl/install) and [Docker Desktop WSL](https://docs.docker.com/desktop/features/wsl/).

<a id="workspace"></a>

## 02 — Workspace and files

Run in Ubuntu. Scaffolding commands record the initial setup; do not recreate or overwrite your existing project.

| Command | Explanation and expected result |
| --- | --- |
| `pwd` | Prints the current directory; the original workspace is /home/altarek/projects/docker-task-manager. |
| `mkdir -p ~/projects` | Creates the projects directory; -p creates parents and tolerates an existing directory. |
| `cd ~/projects` | Changes to the projects directory under your Ubuntu home. |
| `mkdir docker-task-manager` | Creates the project folder for a new workspace; reports if it already exists. |
| `cd ~/projects/docker-task-manager` | Enters the project root used by Compose, Docker build contexts, and Git. |
| `code .` | Opens the current folder in VS Code using WSL integration when configured. |
| `explorer.exe .` | Opens the current Ubuntu directory in Windows File Explorer. |
| `ls` | Lists ordinary file names in the current directory. |
| `ls -la` | Lists hidden files such as .env, including permissions and ownership, without printing contents. |
| `ls -l` | Lists ordinary files with permissions, owners, and sizes. |
| `mkdir -p frontend backend nginx docs screenshots` | Creates the original training directories; the final Nginx config lives in frontend/default.conf. |
| `touch frontend/index.html frontend/style.css frontend/app.js` | Creates missing frontend files; touch does not populate application code. |
| `touch README.md .gitignore .env.example` | Creates missing project overview, Git ignore rules, and environment example files. |
| `touch backend/app.py backend/requirements.txt backend/Dockerfile backend/.dockerignore` | Creates the initial backend files while authoring the application; does not build or run anything. |
| `touch frontend/Dockerfile frontend/.dockerignore` | Creates the initial frontend image definition and build-context ignore file. |
| `touch backend/database.py backend/init.sql backend/cache.py compose.yaml compose.release.yaml` | Records database, cache, and Compose files introduced during the project; current files already contain code. |
| `mv nginx/default.conf frontend/default.conf` | Historical move into the frontend build context; do not repeat it when the source no longer exists. |
| `cp .env.example .env` | First setup only: copies the example into the local environment file. Repeating it overwrites existing settings. |
| `chmod 600 .env` | Limits .env read/write permissions to its owner on Linux; does not change an existing database password. |
| `git check-ignore .env backups/` | Checks Git ignores for secrets and backups; printed paths are ignored. |
| `touch compose.release.yaml` | Initial creation of the release file; today's populated overlay must be retained. |
| `touch compose.yaml` | Initial base-file creation; touch does not populate service definitions. |
| `touch nginx/default.conf` | Historical path before moving config to frontend/default.conf; do not recreate stale config now. |
| `touch backend/init.sql` | Creates the schema-initialization file during the DB stage; does not execute SQL. |
| `touch backend/cache.py` | Creates the cache module during the Redis stage; does not start Redis. |
| `touch backend/requirements.txt` | Creates the dependency-list file; pip installs its content during image building. |
| `touch backend/Dockerfile` | Creates the backend image recipe; docker build reads it later. |
| `touch backend/.dockerignore` | Creates the backend build-context exclusion file. |
| `touch frontend/.dockerignore` | Creates the frontend build-context exclusion file. |

Original documentation scaffolding. Bash brace expansion generates eighteen names; touch creates missing files or changes timestamps, never populating content. Current guides are already written.

```bash
mkdir -p docs screenshots
touch docs/{00-environment-setup,01-docker-fundamentals,02-nginx-bind-mounts,03-dockerfile-images,04-docker-networking,05-backend-containerization,06-docker-storage-postgresql,07-redis-caching,08-docker-compose,09-nginx-reverse-proxy,10-docker-registry,11-docker-optimization,12-security,13-troubleshooting,14-interview-questions,15-api-documentation,16-deployment-guide,DOCKER-COMMANDS-CHEAT-SHEET}.md
```

Windows path: `\\wsl.localhost\Ubuntu\home\altarek\projects\docker-task-manager`.

The docs were created and then populated. See the [README](../README.md) index; creating a file with touch does not write its content.

<a id="verify"></a>

## 03 — Verify the engine, images, and containers

An image is a template; a container is a process created from it. Pulling an image does not start a container.

| Command | Explanation and expected result |
| --- | --- |
| `docker --version` | Checks the CLI version only; it does not prove the Docker daemon is running. |
| `docker version` | Shows Client and Server; connection errors or a missing Server section point to daemon/WSL integration problems. |
| `docker compose version` | Checks the Compose plugin; this project uses docker compose rather than legacy docker-compose. |
| `git --version` | Checks Git availability for cloning and publishing changes. |
| `python3 --version` | Checks host Python 3 for scripts/smoke-test.py; the API itself runs inside its Python image. |
| `docker run hello-world` | Pulls if needed and runs a short verification container; an exited container remaining afterward is normal. |
| `docker run --rm hello-world` | Runs the verification and automatically removes its container on exit; keeps the image. |
| `docker pull nginx:alpine` | Downloads or updates the local nginx:alpine tag. |
| `docker pull alpine:latest` | Downloads Alpine for experiments; latest is a mutable tag, not a fixed release guarantee. |
| `docker images` | Lists local images, tags, and sizes; used to compare training versions. |
| `docker image ls` | Equivalent image listing under the image command group. |
| `docker ps` | Lists running containers, not images. |
| `docker ps -a` | Includes stopped/exited containers, useful after hello-world or a failed startup. |

<a id="lifecycle"></a>

## 04 — Container lifecycle

These are pre-Compose lab names. task-manager-web uses port 8080, now occupied by the app; do not run both on that host port.

| Command | Explanation and expected result |
| --- | --- |
| `docker create --name task-manager-web -p 127.0.0.1:8080:80 nginx:alpine` | Creates a stopped container. --name assigns its name; -p maps host loopback port 8080 to container port 80. |
| `docker start task-manager-web` | Starts the existing container without replacing its image or configuration. |
| `docker run --name nginx-foreground -p 127.0.0.1:8081:80 nginx:alpine` | Creates a foreground lab container; the terminal stays attached and Ctrl+C can stop it. |
| `docker run -d --name nginx-background -p 127.0.0.1:8082:80 nginx:alpine` | Creates background Nginx on host port 8082; -d detaches the terminal. |
| `docker run -d --name nginx-conflict -p 127.0.0.1:8082:80 nginx:alpine` | Port-conflict demonstration: fails if 8082 is occupied and may leave a Created container. |
| `docker stop nginx-background` | Requests a graceful stop, retaining the container and configuration. |
| `docker start nginx-background` | Starts the same stopped container again. |
| `docker restart nginx-background` | Restarts the container; does not apply a changed Dockerfile or replace its image. |
| `docker pause nginx-background` | Temporarily freezes container processes; a lab operation, not a routine live-app step. |
| `docker unpause nginx-background` | Resumes processes after pause. |
| `docker run -it --name ubuntu-lab ubuntu bash` | Creates an interactive Ubuntu Bash session; -i keeps stdin open and -t allocates a TTY. |
| `docker attach ubuntu-lab` | Attaches to the existing main process, rather than starting a new shell as exec does. |
| `exit` | Exits the container shell; ending the main Bash stops that container, while exiting an exec shell ends only that session. |

General form: `docker run [OPTIONS] IMAGE [COMMAND] [ARG...]`; arguments after IMAGE override the default command.

Ctrl+P then Ctrl+Q can detach an attach-compatible interactive session without stopping it. Ctrl+C while following logs ends the log follower.

<a id="inspect"></a>

## 05 — Logs, inspection, exec, and file copies

Manual-container commands use names such as nginx-background; the current app uses Compose service names frontend, backend, postgres, and redis.

| Command | Explanation and expected result |
| --- | --- |
| `docker logs nginx-background` | Shows container stdout/stderr, not every log file inside its filesystem. |
| `docker logs -f nginx-background` | Follows new output; -f means follow. |
| `docker logs --tail 10 --timestamps -f nginx-background` | Starts with the last ten lines, includes timestamps, and follows new output. |
| `docker logs --tail 5 taskflow-frontend` | Historical last-five-lines check for the manual frontend container, not the current Compose service. |
| `docker inspect nginx-background` | Shows complete metadata, including networks, mounts, config, and state; full output may expose environment secrets. |
| `docker inspect --format '{{.State.Status}}' nginx-background` | Uses a Go template to print only the container state. |
| `docker inspect --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' nginx-background` | Prints container network IP addresses; prefer service DNS over hardcoded IPs. |
| `docker port nginx-background` | Shows published host/container port mappings. |
| `docker exec -it nginx-background sh` | Starts a new interactive shell in a running container; cannot start a stopped one. |
| `whoami` | Inside a shell, prints the current user; host and container users can differ. |
| `cat /etc/os-release` | Shows the Linux distribution of the current environment, which may differ from the host. |
| `cd /usr/share/nginx/html` | Inside Nginx, enters the static document root. |
| `cat index.html` | Displays the page file from the current directory. |
| `echo '<h1>Hello Tarek! My First Docker Website</h1>' > index.html` | Historical edit inside the lab Nginx container; > overwrites the file. It changes the writable container layer, not the image. |
| `docker exec nginx-background cat /usr/share/nginx/html/index.html` | Reads an in-container file without opening an interactive shell. |
| `docker cp nginx-background:/usr/share/nginx/html/index.html ./nginx-backup.html` | Copies a file from the container to the host; container:path is the source. |
| `docker cp practice.html nginx-background:/usr/share/nginx/html/index.html` | Copies the host practice file over the lab page; not suitable for the current read-only frontend. |
| `docker diff nginx-background` | Shows container-layer changes: A added, C changed, D deleted; unrelated to Git diffs. |
| `docker top nginx-background` | Lists running container processes, rather than resource usage. |
| `docker stats` | Continuously shows CPU, memory, network, and block I/O metrics. |
| `docker stats --no-stream nginx-background` | Takes a single resource snapshot for the selected container. |

<a id="binds"></a>

## 06 — Nginx and bind mounts

The original nginx:alpine lab listened on container port 80. The final unprivileged image listens on 8080; keep the port mappings distinct.

| Command | Explanation and expected result |
| --- | --- |
| `curl -I http://localhost:3000` | Checks the lab page headers; -I sends HEAD without downloading the body. |
| `docker exec taskflow-custom wget -qO- http://taskflow-backend:5000/health` | Historical frontend-to-backend check on the shared lab network; -q quiets progress and -O- writes the body to stdout. |
| `curl -I http://localhost:3001` | Checks HTTP for the old custom-image lab on 3001; the current app uses 8080. |

Original bind-mount lab: $(pwd)/frontend is the host source, the other path is in the container, and :ro makes the mount read-only. Host edits appear without rebuilding. This serves static files without the current reverse-proxy config.

```bash
docker run -d \
  --name taskflow-frontend \
  -p 127.0.0.1:3000:80 \
  -v "$(pwd)/frontend:/usr/share/nginx/html:ro" \
  nginx:alpine
```

A bind mount maps a host path; COPY embeds files into an image; a named volume provides independently managed storage.

Writable-layer edits disappear with container removal. Host-mounted files remain on the host. Changes to files embedded with COPY require rebuilding to distribute them.

<a id="images"></a>

## 07 — Image builds, Dockerfiles, and versions

Tags 1.0, 2.0, 3.0, and 4.0 were local training versions. Published 1.0.1 is a separate release; rebuilding an old tag today does not restore old source code.

| Command | Explanation and expected result |
| --- | --- |
| `docker build -t taskflow-frontend:1.0 ./frontend` | Builds using frontend as the context; -t assigns the image name/tag and COPY reads from that context. |
| `docker build -t taskflow-frontend:2.0 ./frontend` | Historical rebuild after the page changed; unchanged layers may be reused from cache. |
| `docker build -t taskflow-backend:1.0 ./backend` | Initial backend-build command; running it today builds current source, not the historical implementation. |
| `docker build -t taskflow-backend:2.0 ./backend` | Historical PostgreSQL-stage tag; the image definition comes from backend/Dockerfile. |
| `docker build -t taskflow-backend:3.0 ./backend` | Historical Redis-stage tag; a newly built image does not automatically replace a running container. |
| `docker history taskflow-frontend:1.0` | Lists the historical frontend image layers, build instructions, and sizes. |
| `docker history taskflow-backend:3.0` | Inspects backend layers from the earlier optimization comparison. |
| `docker history taskflow-backend:4.0` | Inspects the current source-build tag; multi-stage alone does not guarantee a smaller image. |
| `docker image inspect altarek0attallah/taskflow-backend:1.0.1 --format '{{.Id}}'` | Prints the local image identifier. OCI indexes may include attestations; index and config digests are distinct. |
| `docker image inspect altarek0attallah/taskflow-backend:1.0.1 --format '{{json .RepoDigests}}'` | Shows digest-qualified repository references after pull/push; used to verify the published release. |
| `docker image inspect taskflow-frontend:4.0 --format '{{.Config.User}}'` | Reads the image's configured runtime user; does not by itself validate all container security settings. |

Historical frontend image run without a bind mount. Files were embedded, so host edits did not change the container. Port 80 applies to that old lab image; today's frontend uses 8080.

```bash
docker run -d \
  --name taskflow-custom \
  -p 127.0.0.1:3001:80 \
  taskflow-frontend:1.0
```

Historical replacement: stop the old container, remove it, then run the new tag. Removing a container discards its writable-layer edits; do not apply this casually to data containers.

```bash
docker stop taskflow-custom
docker rm taskflow-custom
docker run -d --name taskflow-custom -p 127.0.0.1:3001:80 taskflow-frontend:2.0
```

FROM selects a base; WORKDIR sets a directory; COPY copies context files; RUN executes at build time; ENV sets defaults; USER selects a user; EXPOSE documents a port; CMD defines startup.

.dockerignore excludes secrets/unneeded files from build contexts. EXPOSE does not publish ports; -p or Compose ports does.

CACHED means a build step was reused. Changing requirements.txt invalidates dependency installation; changing only app.py may preserve that cache.

<a id="networks"></a>

## 08 — Networking, DNS, and isolation

taskflow-network belonged to the manual lab. Current Compose networks are taskflow_frontend-network and taskflow_data-network; the latter is internal.

| Command | Explanation and expected result |
| --- | --- |
| `docker network ls` | Lists default bridge/host/none networks and custom networks. |
| `docker network create taskflow-network` | Creates the custom bridge network used for manual-container DNS experiments. |
| `docker network inspect taskflow-network` | Shows lab network settings and attached containers. |
| `docker network connect taskflow-network taskflow-custom` | Connects the existing lab container to the network without recreating it. |
| `docker network disconnect bridge taskflow-custom` | Disconnects the default bridge after the lab container joins the custom network. |
| `docker run --rm -it --network taskflow-network alpine sh` | Opens a temporary Alpine shell on the lab network; --rm removes it on exit. |
| `ping -c 4 taskflow-custom` | Inside networked Alpine, tests DNS/ICMP four times; it is not an HTTP health check. |
| `wget -qO- http://taskflow-custom:80` | Reads lab HTML using container port 80, not the host's published port 3001. |
| `docker run --rm alpine ping -c 2 taskflow-custom` | Expected DNS failure because the temporary container is not on the custom lab network. |
| `docker run --rm --network taskflow-network alpine ping -c 2 taskflow-custom` | Repeats the check on the correct network; succeeds if the lab target exists and runs. |
| `docker run --rm --network none alpine ip addr` | Lists interfaces with no external network attachment, normally just loopback. |
| `docker network inspect taskflow_frontend-network` | Inspects the current Nginx/Flask network. |
| `docker network inspect taskflow_data-network` | Inspects the current internal data network and its isolation setting. |
| `docker compose exec backend python -c "import socket; print(socket.gethostbyname('postgres'))"` | Current DNS check: backend resolves the postgres service to its Docker network IP. |
| `docker compose exec frontend wget -qO- http://backend:5000/health` | Tests internal frontend-to-backend HTTP through the service name. |
| `docker compose exec frontend nc -z -w 3 postgres 5432` | Historical isolation probe expected to fail; frontend is not on the data network, and nc must exist in the image. |
| `docker network rm taskflow-network` | Removes the old manual lab network when unused, not current Compose networks. |

Container localhost refers to itself. Use backend:5000, postgres:5432, and redis:6379 internally; use localhost:8080 in the browser.

Backend joins both networks; frontend has no direct PostgreSQL/Redis connection. Network names change with the Compose project name.

The app does not use host networking. Avoid storing a container IP because recreation can change it.

<a id="manual"></a>

## 09 — Manual Flask/PostgreSQL/Redis runs: lab history

These commands document the pre-Compose stages, not the current deployment. Never run another database against the active PostgreSQL volume; only one DB process may write to it.

| Command | Explanation and expected result |
| --- | --- |
| `docker logs taskflow-backend` | Historical manual backend startup logs; use Compose service logs now. |
| `docker exec taskflow-postgres pg_isready -U taskflow_user -d taskflow` | Checks manual PostgreSQL readiness; -U selects the user and -d the database. |
| `docker exec -it taskflow-postgres psql -U taskflow_user -d taskflow` | Opens an interactive SQL client in the historical database container. |
| `docker exec -i taskflow-postgres psql -U taskflow_user -d taskflow -v ON_ERROR_STOP=1 < backend/init.sql` | Historical manual schema import: -i passes stdin, < reads the SQL file, and ON_ERROR_STOP stops on SQL errors. |
| `docker exec taskflow-postgres psql -U taskflow_user -d taskflow -c "SELECT * FROM tasks;"` | Shows lab records directly; output may contain private task titles. |
| `docker exec -it taskflow-redis redis-cli` | Opens the lab Redis CLI; do not use FLUSHALL against unrelated data. |
| `docker exec taskflow-redis redis-cli GET taskflow:tasks` | Reads the historical cached task-list value. |
| `docker exec taskflow-redis redis-cli TTL taskflow:tasks` | Shows remaining seconds; -2 means missing, -1 means no expiry. |
| `docker stop taskflow-backend` | Stops the old manual backend before replacing its tag; distinct from Compose service stop. |
| `docker restart taskflow-backend` | Historical restart demonstrating loss of the first in-memory backend's data; current persistence uses PostgreSQL. |
| `docker stop taskflow-postgres` | Stops the old manual DB for its recreation lab, not an automatic live-app maintenance step. |
| `docker logs taskflow-postgres` | Historical manual PostgreSQL startup/initialization logs before Compose. |

Runs the original in-memory backend. -e passes one variable, and port 5000 was locally published for testing. That old stage does not represent current PostgreSQL requirements.

```bash
docker run -d \
  --name taskflow-backend \
  --network taskflow-network \
  -p 127.0.0.1:5000:5000 \
  -e APP_ENV=development \
  taskflow-backend:1.0
```

Historical DB run: --env-file injects variables and -v attaches a named volume at the PostgreSQL 16 data path. Never run this alongside Compose on the same volume. Compose now mounts init.sql for empty-volume initialization.

```bash
docker run -d \
  --name taskflow-postgres \
  --network taskflow-network \
  --env-file .env \
  -v taskflow-postgres-data:/var/lib/postgresql/data \
  postgres:16-alpine
```

PostgreSQL-stage run, later changed to tag 3.0 for Redis. The historical .env included DB_HOST=taskflow-postgres and REDIS_HOST=taskflow-redis. Today's .env example is for Compose and does not supply all variables needed by this manual command.

```bash
docker run -d \
  --name taskflow-backend \
  --network taskflow-network \
  --env-file .env \
  -p 127.0.0.1:5000:5000 \
  taskflow-backend:2.0
```

Lab Redis: 128MiB container limit and 64MB Redis data budget, with allkeys-lru eviction. --save "" and --appendonly no disable snapshots/AOF. PostgreSQL remains the durable source of truth.

```bash
docker run -d \
  --name taskflow-redis \
  --network taskflow-network \
  --memory=128m \
  redis:7-alpine \
  redis-server --maxmemory 64mb \
  --maxmemory-policy allkeys-lru \
  --save "" --appendonly no
```

Exact Redis-stage run variant: the 2.0 setup with the 3.0 tag and cache code of that stage. Requires historical environment variables; not a replacement for the current Compose deployment.

```bash
docker run -d \
  --name taskflow-backend \
  --network taskflow-network \
  --env-file .env \
  -p 127.0.0.1:5000:5000 \
  taskflow-backend:3.0
```

The old direct API used localhost:5000/health and /api/tasks. Now use port 8080 because backend port 5000 is not host-published.

The persistence lab stopped/removed the manual PostgreSQL container, then recreated it with the same named volume. That interrupts service; perform only in the lab and retain the volume.

<a id="storage"></a>

## 10 — Storage, psql, and backups

The current external volume is taskflow-postgres-data. Compose down retains it; keep its name when upgrading application images.

| Command | Explanation and expected result |
| --- | --- |
| `docker volume create taskflow-postgres-data` | Creates the named volume if absent; does not empty an existing volume or create SQL tables. |
| `docker volume ls` | Lists volumes on the active Docker daemon. |
| `docker volume inspect taskflow-postgres-data` | Shows volume metadata and the daemon-side mountpoint, not necessarily a directly usable Windows path. |
| `docker compose exec postgres sh -c 'pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB" -h 127.0.0.1'` | Checks current PostgreSQL TCP readiness using in-container variables without putting a password in the command. |
| `docker compose exec postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'` | Opens interactive psql with configured container credentials; exit with \q. |
| `\dt` | Inside psql only: lists tables; not a Bash command. |
| `SELECT COUNT(*) FROM tasks;` | Inside psql: counts tasks without displaying titles. |
| `SELECT id, title, completed FROM tasks ORDER BY id;` | Inside psql: inspects records; protect output containing personal task data. |
| `\q` | Inside psql: exits the client without stopping PostgreSQL. |
| `mkdir -p backups` | Creates the local backup directory excluded from Git. |
| `umask 077` | Restricts permissions of new files in the current shell, used before creating a private backup. |

Logical SQL backup: -T disables the TTY and > writes a host file. Create backups and set umask 077 first; choose a new filename to avoid overwriting an older backup. Check exit status and file size; backups may contain sensitive data.

```bash
docker compose -f compose.yaml -f compose.release.yaml exec -T postgres \
  sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB"' \
  > backups/taskflow-before-upgrade.sql
```

Restore reference only: streams host SQL through stdin. Target a new database or an intended recovery environment, not the active app DB; SQL may create/write objects or conflict with existing data.

```bash
docker compose exec -T postgres \
  sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' \
  < backups/taskflow-before-upgrade.sql
```

backend/init.sql automatically runs only when initializing an empty data directory. Editing POSTGRES_PASSWORD in .env does not change an existing database user's password.

External means Compose does not manage the volume lifecycle; it is not protection against volume rm or volume prune -a when no container references it.

Upgrade verification compared SHA-256 fingerprints of task rows before/after testing instead of printing user records.

<a id="redis"></a>

## 11 — Redis and cache checks

The cache holds only the task list, not authoritative data. CACHE_TTL defaults to 60 seconds; single-task GET bypasses the cache.

| Command | Explanation and expected result |
| --- | --- |
| `docker compose exec redis redis-cli PING` | Tests Redis connectivity; expect PONG. |
| `docker compose exec redis redis-cli GET taskflow:tasks` | Displays cached task-list JSON, which may include personal information. |
| `docker compose exec redis redis-cli TTL taskflow:tasks` | Reads remaining TTL in seconds; -2 means absent and -1 means no expiry. |
| `docker compose exec redis redis-cli INFO memory` | Shows Redis memory metrics, not total Docker Desktop memory usage. |
| `docker compose exec redis redis-cli` | Opens interactive Redis CLI for PING, GET taskflow:tasks, TTL taskflow:tasks, then exit. |
| `curl -i http://localhost:8080/api/tasks` | Shows body and headers, including X-Cache HIT/MISS. |
| `curl -sD - http://localhost:8080/api/tasks -o /dev/null` | Displays headers: -s hides progress, -D - writes headers to stdout, and -o /dev/null discards the body. |

Repeat the list request; even the first request can be HIT if already cached. A successful mutation invalidates the cache, usually producing MISS then HIT.

Redis maxmemory=64mb differs from the container's 128m memory limit. Current fallback keeps DB CRUD working during cache outages, with possible stale reads until TTL in some concurrency/recovery cases.

<a id="compose"></a>

## 12 — Compose: current deployment and maintenance

Use both Compose files for the current registry deployment, avoiding accidental replacement with local 4.0 images. Define this Bash-session helper first; dc is not a standalone executable.

Defines a Bash function; "$@" forwards arguments unchanged. File order applies the release overlay after the base. Define it again in each new terminal before using dc.

```bash
dc() { docker compose -f compose.yaml -f compose.release.yaml "$@"; }
```

| Command | Explanation and expected result |
| --- | --- |
| `dc config --quiet` | Validates merged release configuration without printing secret-bearing full configuration. |
| `dc config --images` | Lists selected images: frontend/backend 1.0.1 plus official database/cache images. |
| `dc pull frontend backend` | Pulls app images from the registry; does not build source or replace running containers by itself. |
| `dc up -d --no-build --wait --wait-timeout 240` | Creates/updates services from images in the background, waiting up to 240 seconds for running/healthy status; no preliminary down is required. |
| `dc ps` | Lists current services, images, ports, and health. |
| `dc images` | Lists images used by the project's containers. |
| `dc logs --tail 20` | Shows the last twenty log lines for each service. |
| `dc logs --no-color --tail 80 backend` | Reads recent backend diagnostics without terminal color; review before sharing. |
| `dc logs -f backend` | Follows backend logs only; Ctrl+C ends following, not the service. |
| `dc exec backend sh` | Opens a shell in the running backend; exit closes only the session. |
| `dc exec -T backend id` | Runs without allocating a TTY, suitable for scripts/output redirection. |
| `dc restart backend` | Restarts the existing container; does not apply image/environment changes from Compose files. |
| `dc stop` | Stops services while retaining containers, networks, and data. |
| `dc start` | Starts existing stopped containers; use up when containers do not exist. |
| `dc down` | Stops/removes project containers and networks, retaining the external DB volume and tasks. |
| `dc down --volumes` | Reference only: additionally removes Compose-managed and attached anonymous volumes, but not external volumes; not a routine upgrade step. |

Without the helper, use the full form, e.g. `docker compose -f compose.yaml -f compose.release.yaml ps`, replacing ps as needed.

Keep the existing .env and volume name when switching image tags. backend/init.sql must remain available even for registry deployments.

The release overlay removes build using !reset; this guide requires Compose 2.24.4 or newer. restart: unless-stopped does not restart a container solely because it is unhealthy.

depends_on with service_healthy orders startup; it does not continuously restart consumers on every later dependency outage.

<a id="source"></a>

## 13 — Source Compose and historical transition commands

These up commands build/run source and may replace registry containers with local 4.0 images. They are learning references, not required steps after deploying 1.0.1.

| Command | Explanation and expected result |
| --- | --- |
| `docker compose config --quiet` | Validates base Compose configuration and variables without printing secrets. |
| `docker compose build` | Builds frontend/backend Dockerfiles without starting containers. |
| `docker compose up -d --build` | Original source startup: -d detaches and --build builds before starting. |
| `docker compose up -d --build --wait` | Source startup with health waiting; uses local 4.0 image tags. |
| `docker compose up -d` | Starts/creates using the base file; may build a missing image, but does not force a rebuild. |
| `docker compose up -d --wait` | Starts base configuration and waits; not a registry deployment unless the release file is included. |
| `docker compose ps` | Original status command; read-only and does not recreate services. |
| `docker compose logs --tail 20` | Original recent-log command for all project services. |
| `docker compose logs -f backend` | Original backend log-follow command. |
| `docker compose exec backend sh` | Original shell command, operating on the currently running backend. |
| `docker compose exec postgres psql -U taskflow_user -d taskflow` | Interactive SQL using training defaults; use the variable-based storage command when names differ. |
| `docker compose exec frontend nginx -t` | Validates Nginx syntax; does not load changed host files embedded in an image. |
| `docker compose stats --no-stream` | One snapshot of project service resources. |
| `docker compose restart backend` | Restarts backend without rebuilding or recreating. |
| `docker compose stop` | Stops existing services and retains containers. |
| `docker compose start` | Starts retained stopped containers. |
| `docker compose down` | Removes containers/networks while retaining the current external database volume. |
| `docker stop taskflow-frontend taskflow-custom taskflow-backend taskflow-postgres taskflow-redis` | Historical transition stopped manual containers; those names may no longer exist and differ from Compose container names. |
| `docker stop task-manager-web` | Stopped the old Nginx lab to release host port 8080. |

<a id="api"></a>

## 14 — REST API commands and curl options

Current host port is 8080; port 5000 belonged to earlier training. These examples mutate data: use only your own test task and never delete a guessed ID.

| Command | Explanation and expected result |
| --- | --- |
| `curl http://localhost:8080/health` | Prints DB/cache/environment health; plain curl does not automatically fail the shell on HTTP 503. |
| `curl -fsS http://localhost:8080/health` | -f fails on HTTP >=400, -s hides progress, and -S retains errors; suitable for automation. |
| `curl -i http://localhost:8080/health` | Shows HTTP status, headers, and body to distinguish 200 from 503. |
| `curl -I http://localhost:8080` | HEAD request for frontend response/content and security headers. |
| `curl http://localhost:8080/api/tasks` | Returns tasks ordered by ID; filtering and statistics are browser-side. |
| `curl http://localhost:8080/api/tasks/ID` | Replace ID with the returned numeric identifier; literal ID is not a valid task identifier. |
| `curl http://localhost:5000/health` | Historical direct-backend health request on 5000, not expected with the current Compose deployment. |
| `curl http://localhost:5000/api/tasks` | Historical task-list request before the Nginx reverse proxy. |
| `curl -i http://localhost:5000/api/tasks` | Historical manual Redis-stage request including status, cache headers, and body. |
| `curl -X POST http://localhost:5000/api/tasks -H "Content-Type: application/json" -d '{"title":"Learn PostgreSQL with Docker"}'` | Original PostgreSQL-stage create request; -X/-H/-d are explained above. Current host access uses 8080. |
| `curl -X POST http://localhost:5000/api/tasks -H "Content-Type: application/json" -d '{"title":"Learn Backend Containerization"}'` | Original first-backend create request, requiring the historical container publishing 5000. |
| `curl -X PUT http://localhost:5000/api/tasks/5 -H "Content-Type: application/json" -d '{"title":"Complete Backend Containerization"}'` | Historical reference only: 5 was an example. Never update it unless it is your own lab task; current examples use TASK_ID. |
| `curl -X PATCH http://localhost:5000/api/tasks/5/toggle` | Historical toggle probe for lab ID 5, not a safe assumption about current records. |
| `curl -i -X DELETE http://localhost:5000/api/tasks/5` | Historical delete reference; it mutates data if the target exists. Use your own known test ID rather than copying 5. |
| `curl -X POST http://localhost:5000/api/tasks -H "Content-Type: application/json" -d '{"title":"Test Persistence"}'` | Historical persistence probe before/after restart; the first in-memory backend lost process data while PostgreSQL retained tasks. |

Creates a task. -X selects POST, -H declares JSON, and -d sends the body. Expect 201 with id/title/completed. Save that returned ID rather than assuming 1 or 5.

```bash
curl -i -X POST http://localhost:8080/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Learn Docker"}'
```

Set TASK_ID to your own created task ID, replacing 123. PUT updates only title, not completed; expect 200 or 404 if absent.

```bash
TASK_ID=123
curl -i -X PUT "http://localhost:8080/api/tasks/$TASK_ID" \
  -H "Content-Type: application/json" \
  -d '{"title":"Complete Docker practice"}'
```

Uses the previously assigned TASK_ID; toggles completed in either direction without requiring a JSON body.

```bash
curl -i -X PATCH "http://localhost:8080/api/tasks/$TASK_ID/toggle"
```

Deletes only your known test task; expect 204 with no body. Repeating the delete returns 404.

```bash
curl -i -X DELETE "http://localhost:8080/api/tasks/$TASK_ID"
```

Validation probe: whitespace-only title returns 400 without creating a task. Trimmed titles must contain 1–200 characters.

```bash
curl -i -X POST http://localhost:8080/api/tasks \
  -H "Content-Type: application/json" -d '{"title":"   "}'
```

The original chat used the same methods on localhost:5000, including example ID=5. Never use 5 unless it is your own test task.

HTTP meanings: 200 read/update, 201 created, 204 deleted, 400 invalid input, 404 missing, 413 above Nginx's 1MB body limit, 503 database unavailable.

Redis outage produces HTTP 200 with status=degraded; PostgreSQL outage returns 503. Authentication and pagination are not implemented.

<a id="security"></a>

## 15 — Runtime security and HTTP headers

Read checks apply to the current app. The touch probes modify temporary files and are documented as lab experiments.

| Command | Explanation and expected result |
| --- | --- |
| `docker compose exec backend whoami` | Shows the expected backend user name, appuser. |
| `docker compose exec backend id` | Shows expected UID/GID 10001, confirming a non-root API process. |
| `docker compose exec frontend id` | Shows the expected Nginx UID 101. |
| `docker compose exec backend touch /app/security-test.txt` | Historical write probe expected to fail due to read-only filesystem or permissions; this expected failure is not an app fault. |
| `docker compose exec backend touch /tmp/security-test.txt` | Expected to succeed because /tmp is writable tmpfs; the file is ephemeral. |
| `docker compose exec backend rm -f /tmp/security-test.txt` | Removes only that specific temporary test file. |
| `docker inspect taskflow-backend-1 --format '{{.HostConfig.ReadonlyRootfs}}'` | Checks the current container's read-only rootfs; adjust the name if the Compose project name changes. |
| `docker inspect taskflow-backend-1 --format '{{json .HostConfig.CapDrop}}'` | Expects ALL among dropped Linux capabilities for backend. |
| `docker inspect taskflow-backend-1 --format '{{json .HostConfig.SecurityOpt}}'` | Checks for no-new-privileges:true. |
| `curl -sD - http://localhost:8080/ -o /dev/null` | Inspects frontend headers such as nosniff, DENY, and CSP. |
| `curl -sD - http://localhost:8080/api/tasks -o /dev/null` | Also checks API security/cache headers; Nginx add_header in a location can affect header inheritance. |
| `docker run --rm -e APP_NAME='Task Manager' -e APP_ENV=development alpine printenv APP_NAME APP_ENV` | Demonstrates -e with nonsecret values and prints only the two intended variables. |
| `docker run --rm --env-file .env alpine printenv APP_ENV` | Demonstrates --env-file while printing only APP_ENV rather than the database password. |

Historical forms `docker run --rm -e APP_NAME="Task Manager" -e APP_ENV=development alpine printenv` and `docker run --rm --env-file .env alpine printenv` print the whole environment. The second can expose secrets; never use that output in screenshots.

Current settings include read_only, tmpfs, cap_drop ALL, no-new-privileges, resource/PID limits, an internal network, and loopback publishing.

This is not a comprehensive audit: authentication, HTTPS, and rate limiting are absent. Container hardening does not add those app features.

<a id="resources"></a>

## 16 — Resources, image sizes, and vulnerability checks

Earlier observations: frontend decreased from 102MB to 91.1MB; backend increased from 211MB to 228MB. These are historical local measurements, not size guarantees or load tests.

| Command | Explanation and expected result |
| --- | --- |
| `docker system df` | Summarizes image/container/volume/build-cache disk usage without deleting anything. |
| `docker system df -v` | Shows detailed disk usage; -v means verbose here, not volume or version. |
| `docker stats --no-stream nginx-limited` | One snapshot for the limited-container lab, not total host/Desktop memory usage. |
| `docker compose stats --no-stream` | Measures current project resource usage at one moment, not load capacity. |
| `docker scout version` | Checks whether Docker Scout is available; it may be an optional plugin. |
| `docker scout quickview taskflow-backend:4.0` | Summarizes the local source image if Scout is available. |
| `docker scout cves taskflow-backend:4.0` | Checks known CVEs in the local backend image; may require sign-in/network access. |
| `docker scout cves taskflow-frontend:4.0` | Checks the frontend image; documenting the command is not a claim of a completed successful audit. |
| `docker scout cves altarek0attallah/taskflow-backend:1.0.1` | Equivalent scan targeting the published version instead of the training image. |

Resource-limits lab: --memory sets container memory; --cpus gives a half-CPU quota. Port 8083 avoids the app's 8080; ensure it is free.

```bash
docker run -d \
  --name nginx-limited \
  --memory=128m \
  --cpus=0.5 \
  -p 127.0.0.1:8083:80 \
  nginx:alpine
```

Project limits: frontend 128m/0.5 CPU; backend 256m/1 CPU; PostgreSQL 512m/1 CPU; Redis 128m/0.5 CPU, plus per-service PID limits.

Multi-stage separates dependency preparation from runtime but does not guarantee smaller images. Pinned Python dependencies do not make mutable base-image tags immutable.

<a id="failures"></a>

## 17 — Failure drills and automated verification

Run these stop drills only on a separate lab deployment; they deliberately interrupt services. They are not required on live user data after every update.

| Command | Explanation and expected result |
| --- | --- |
| `docker compose stop redis` | Cache drill: stops Redis; expect database CRUD to continue and health to become degraded. |
| `curl http://localhost:8080/health` | During Redis outage expect HTTP 200 with redis=unavailable; inspect the body as well as status. |
| `curl http://localhost:8080/api/tasks` | Checks database fallback during the cache outage. |
| `docker compose start redis` | Starts retained Redis again; allow health to recover. |
| `docker compose stop postgres` | Database drill; interrupts backend storage access until restarted. |
| `curl -i http://localhost:8080/health` | Expect 503 while PostgreSQL is unavailable; a cached task-list response alone can conceal DB failure. |
| `docker compose start postgres` | Restarts PostgreSQL on the same volume rather than creating replacement empty storage. |
| `docker compose stop backend` | Proxy drill: stops API; expect 502/504 for API paths while static files may remain available. |
| `docker compose start backend` | Restarts the API after the drill; recheck health. |
| `python3 scripts/smoke-test.py` | Tests CRUD, input/404 behavior, cache, static files, and headers; creates/removes its own task. Prefer an isolated deployment without concurrent mutations. |
| `BASE_URL=http://127.0.0.1:18081 python3 scripts/smoke-test.py` | Targets another deployment using an environment variable scoped to this command. |

Supplementary repeatable isolated setup: export selects a separate host port and volume, and -p selects another Compose project. Change all three; -p alone does not isolate a fixed-name external volume. Do not reuse another active database's volume.

```bash
export HOST_PORT=18081
export POSTGRES_VOLUME_NAME=taskflow-lab-data
docker volume create "$POSTGRES_VOLUME_NAME"
docker compose -p taskflow-lab -f compose.yaml -f compose.release.yaml up -d --no-build --wait --wait-timeout 240
```

Clean only the intended disposable lab: down removes its managed resources, volume rm explicitly deletes its DB data, and unset restores environment-file defaults in this shell. Never substitute the production volume name.

```bash
docker compose -p taskflow-lab -f compose.yaml -f compose.release.yaml down --volumes
docker volume rm taskflow-lab-data
unset HOST_PORT POSTGRES_VOLUME_NAME
```

For drills on the lab, retain the same -p and both -f arguments everywhere and set the correct BASE_URL; unqualified commands above address the default project.

GitHub Actions creates disposable storage, builds, waits for health, runs smoke tests, and cleans up. It does not publish images or need a Docker Hub token.

Completed checks covered Redis fallback, PostgreSQL outage 503, and recovery/persistence. They do not establish Scout scan results, load performance, or multi-architecture support.

<a id="registry"></a>

## 18 — Docker Hub: login, tags, push, and verification

The namespace is altarek0attallah. Version 1.0.1 is already published. The 1.0.2 examples describe a future chosen release, not an existing publication.

| Command | Explanation and expected result |
| --- | --- |
| `docker login` | Authenticates for Docker Hub using the displayed sign-in flow. Never commit access tokens or embed them in documentation. |
| `docker tag taskflow-frontend:4.0 altarek0attallah/taskflow-frontend:1.0.2` | Adds a registry name/tag to the chosen local image without building or uploading; ensure it is the tested image. |
| `docker tag taskflow-backend:4.0 altarek0attallah/taskflow-backend:1.0.2` | Tags the backend image; tagging does not change architecture. |
| `docker push altarek0attallah/taskflow-frontend:1.0.2` | Actually publishes the prepared frontend tag after authentication; only run for an intended new release. |
| `docker push altarek0attallah/taskflow-backend:1.0.2` | Publishes the backend tag; the pair is not one atomic transaction, so verify both. |
| `bash scripts/release.sh build altarek0attallah 1.0.2` | Preferred build path: builds both images directly with registry tags, without pushing; validates namespace/tag inputs. |
| `bash scripts/release.sh push altarek0attallah 1.0.2` | Pushes both existing local image tags; this mode does not build them. |
| `docker pull altarek0attallah/taskflow-frontend:1.0.1` | Pulls the published frontend to the host without replacing a running container. |
| `docker pull altarek0attallah/taskflow-backend:1.0.1` | Pulls the matching published backend tag. |
| `docker image ls --filter reference='altarek0attallah/taskflow-*:1.0.1'` | Filters local listings to the selected release; the wildcard does not publish anything. |
| `docker manifest inspect altarek0attallah/taskflow-backend:1.0.1` | Supplementary registry-manifest inspection for platforms; does not build a multi-platform image. |

The actual publication used `bash scripts/release.sh push altarek0attallah 1.0.1` after building/testing both images. Do not overwrite that tag with changed source.

Current images target linux/amd64. PostgreSQL/Redis are official images and are not republished. .env and volume data are not uploaded by docker push.

Publishing 1.0.1 did not update latest; the script does not do that automatically. Use an explicit tag, optionally pinning a digest.

Verify both registry tags and compare RepoDigests with published digests rather than relying on local tag names alone.

[Frontend tags](https://hub.docker.com/r/altarek0attallah/taskflow-frontend/tags) — [Backend tags](https://hub.docker.com/r/altarek0attallah/taskflow-backend/tags).

<a id="deploy"></a>

## 19 — Deploy 1.0.1 from the registry and upgrade

This is the current deployment path. Existing installs retain .env, credentials, and the volume. On a new host, copy .env.example once, set a strong password, then create the volume.

| Command | Explanation and expected result |
| --- | --- |
| `docker compose -f compose.yaml -f compose.release.yaml config --quiet` | Validates merged configuration; keep base then release file order. |
| `docker compose -f compose.yaml -f compose.release.yaml config --images` | Checks selected image tags before deployment without printing credentials. |
| `docker compose -f compose.yaml -f compose.release.yaml pull frontend backend` | Pulls only the two app images; does not update official data-service tags in this command. |
| `docker compose -f compose.yaml -f compose.release.yaml up -d --no-build --wait --wait-timeout 240` | Applies changes, recreates affected services, and waits for health while retaining the external volume. |
| `docker compose -f compose.yaml -f compose.release.yaml ps` | Verify both app images use 1.0.1 and all four services are healthy. |
| `docker compose -f compose.yaml -f compose.release.yaml images` | Checks the actual images associated with project containers after upgrading. |
| `docker compose -f compose.yaml -f compose.release.yaml up -d --no-build --pull never --wait` | Runs already-local images without pulling, used before publication; alone it cannot prove a tag is available on Hub. |
| `docker inspect taskflow-backend-1 --format '{{.Config.Image}}'` | Checks the backend container's configured image reference, not merely a local image tag. |
| `docker inspect taskflow-backend-1 --format '{{.RestartCount}}'` | Checks for repeated automatic restarts even when a container appears running. |
| `docker compose -f compose.yaml -f compose.release.yaml pull` | Historical all-service pull, including mutable PostgreSQL/Redis tags; use pull frontend backend for an app-only upgrade. |

These lines belong in .env; retain its other settings. .env.example and compose.release.yaml now also default to 1.0.1.

```dotenv
DOCKERHUB_USERNAME=altarek0attallah
IMAGE_TAG=1.0.1
```

Back up before upgrading. After startup check /health, UI, and data, then run the smoke test where appropriate; it removes only its own created task.

Do not use down -v or volume rm during upgrades. Do not delete PostgreSQL or rerun initialization. Avoid plain base-file up afterward unless intentionally switching to source builds.

Rollback requires an available old tag, setting IMAGE_TAG accordingly, then pulling/starting with both files. Review schema compatibility; the 1.0.1 upgrade did not change the database schema.

<a id="git"></a>

## 20 — Git, GitHub, and publishing changes

These commands publish source/docs, not Docker images. The current remote is already configured; do not add origin again.

| Command | Explanation and expected result |
| --- | --- |
| `git init` | Initializes a local repository; does not create a GitHub repository. |
| `git init -b main` | Initializes a new repository with main, used during local preparation. |
| `git branch -M main` | Renames the current branch to main; -M permits forced renaming, so do not use casually on established branch layouts. |
| `git config user.name Tarekattallah` | Sets repository-local commit author name; this is not GitHub authentication. |
| `git config user.email 114825429+Tarekattallah@users.noreply.github.com` | Sets this account's public noreply commit address instead of exposing a personal email. |
| `git status --short` | Summarizes modified/untracked/staged files before staging or committing. |
| `git status --short --branch` | Also shows branch/upstream relationship and ahead/behind state. |
| `git diff` | Shows unstaged tracked-file changes; does not show untracked file content automatically. |
| `git diff --check` | Checks unstaged changes for whitespace issues. |
| `git add README.md docs/` | Stages intended documentation changes without committing or pushing. |
| `git add .env.example compose.release.yaml README.md docs/10-docker-registry.md docs/16-deployment-guide.md` | Exact release-settings staging command used for 1.0.1; explicit paths keep scope reviewable. |
| `git add frontend/ .gitignore README.md .env.example` | Historical staging command for the frontend and base project files. |
| `git diff --cached` | Shows exactly the staged content to be committed. |
| `git diff --cached --check` | Checks whitespace in staged content. |
| `git diff --cached --stat` | Summarizes file and line counts for the prospective commit. |
| `git commit -m "docs: expand Docker command guides in Arabic and English"` | Creates a local snapshot with a descriptive message; does not upload. |
| `git remote add origin https://github.com/Tarekattallah/docker-task-manager.git` | One-time remote setup; do not run if origin already exists. |
| `git remote -v` | Displays fetch/push URLs; verify they target the intended repository. |
| `git fetch origin main` | Fetches main history and updates origin/main without merging into working files. |
| `git merge-base --is-ancestor origin/main HEAD` | Automated ancestry check: exit 0 means origin/main is an ancestor of local HEAD, allowing a normal history fast-forward. |
| `git push -u origin main` | Pushes commits and sets origin/main as the branch upstream. |
| `git push origin main` | Pushes normally to main without forcing, after initial setup. |
| `git log -1 --oneline` | Shows the latest commit in compact form. |
| `git log -1 --format='%H %s'` | Prints the full commit SHA and subject for matching GitHub Actions runs. |
| `git ls-remote origin refs/heads/main` | Reads remote main's SHA without changing the local branch. |
| `git clone https://github.com/Tarekattallah/docker-task-manager.git` | Clones source/history into a new directory; do not run inside the existing project. |
| `git pull --ff-only` | Fetches and integrates only a fast-forward; may refuse divergent history or conflicting changes. Check working state first. |
| `git check-ignore .env practice.html nginx-backup.html backups/taskflow.sql` | Checks exclusion of secrets, practice files, and backups; .env.example is intended to contain no machine secrets. |
| `git commit -m "feat: build frontend and deploy with nginx bind mount"` | Frontend-stage commit message proposed in the original chat; committing was deferred. This is not a claim that this exact message exists in current history. |

Machine-specific WSL workaround used with Tarekattallah already stored in Windows Git Credential Manager. -c applies only to this process; the empty helper resets inherited helpers before invoking GCM through WSL. Requires that exact Git for Windows path; not for native Linux. It does not print a token.

```bash
git -c credential.helper= \
  -c 'credential.helper=!"/mnt/c/Program Files/Git/mingw64/bin/git-credential-manager.exe"' \
  -c credential.https://github.com.username=Tarekattallah \
  push origin main
```

In Windows PowerShell with Git for Windows/GCM, lists stored GitHub account names. A git config author name does not grant push permission; authenticate as a repository writer.

```powershell
git credential-manager github list
```

Create an empty repository via [New repository](https://github.com/new). For an existing local project, do not prepopulate README/.gitignore/license during creation.

On non-fast-forward rejection, fetch and inspect history/differences; do not automatically use force-push or reset --hard.

Automation used `GIT_TERMINAL_PROMPT=0` and `GCM_INTERACTIVE=Never` to fail instead of waiting for login. Do not set these when interactive authentication is needed.

Check Actions on GitHub: head SHA must match the pushed commit and conclusion must be completed/success, not merely a queued workflow.

[Repository](https://github.com/Tarekattallah/docker-task-manager) — [Actions](https://github.com/Tarekattallah/docker-task-manager/actions) — [GitHub push reference](https://docs.github.com/en/get-started/using-git/pushing-commits-to-a-remote-repository).

<a id="cleanup"></a>

## 21 — Removal and cleanup: effects reference

These commands were discussed in training, not prescribed for startup/upgrades. Confirm scope first: prune operates on the whole Docker daemon and can affect other projects. They are not executed by this documentation update.

| Command | Explanation and expected result |
| --- | --- |
| `docker run -d --name cleanup-test nginx:alpine` | Creates a disposable cleanup lab container without publishing ports. |
| `docker rm cleanup-test` | Removes a stopped lab container; normally refuses a running container without force. |
| `docker stop cleanup-test` | Stops the lab container before normal removal. |
| `docker rm -f cleanup-test` | Force-removes the lab container even if running, discarding its writable layer. |
| `docker rm nginx-conflict` | Removes the Created/Stopped container left by the port-conflict lab. |
| `docker rm taskflow-backend` | Historical manual-backend replacement after stopping; not the current Compose container name. |
| `docker rm taskflow-postgres` | Historical manual DB persistence test after stop; the named volume survives unless independently removed. |
| `docker rmi IMAGE` | Generic form: replace IMAGE with the intended image; rmi removes image references, not containers, and may refuse in-use images. |
| `docker image rm IMAGE` | Equivalent rmi form under the image command group. |
| `docker rmi alpine:latest` | Removes the local Alpine tag when eligible; normal in-use checks may reject the operation. |
| `docker images --filter dangling=true` | Read-only listing of dangling images before considering cleanup. |
| `docker container prune` | Removes eligible stopped containers across the daemon, not just this project. |
| `docker image prune` | Removes eligible dangling images, unlike image prune -a. |
| `docker image prune -a` | Also removes images unused by any container, potentially including other projects' needed images. |
| `docker network prune` | Removes eligible unused networks across the daemon. |
| `docker volume prune` | In current CLI behavior, removes unreferenced anonymous volumes, not named volumes by default. |
| `docker volume prune -a` | Includes unused named volumes; can delete an external DB volume after down, because external protects only the Compose lifecycle. |
| `docker builder prune` | Removes eligible build cache, making future builds slower or network-dependent. |
| `docker system prune` | Combines stopped-container, unused-network, dangling-image, and build-cache cleanup; volumes are excluded by default. |
| `docker system prune -a --volumes` | Broad cleanup: adds all unused images and eligible anonymous volumes. Not scoped to TaskFlow; named-volume handling differs from volume prune -a. |
| `docker volume rm VOLUME_NAME` | Explicit deletion of an unused volume's data with no automatic undo; only target a confirmed disposable lab, never the active app database volume. |

Do not add -f just to suppress deletion prompts or use pruning as a generic fix for connection/password problems.

Compose down -v retains the project's external volume, but that does not justify other deletion commands against it.

Current-scope references: [system prune](https://docs.docker.com/reference/cli/docker/system/prune/) and [volume prune](https://docs.docker.com/reference/cli/docker/volume/prune/).

<a id="flags"></a>

## 22 — Flag and shell syntax reference

Flags depend on command context: -v means volume in run but verbose in system df; -d means detach for containers but database in psql.

| Command | Explanation and expected result |
| --- | --- |
| `--name NAME` | Assigns a run/create container name, distinct from a Compose service name. |
| `-d / --detach` | Background execution in run/up, unrelated to data durability. |
| `-p 127.0.0.1:8080:8080` | In run: host IP, host port, container port. Compose -p NAME instead selects a project name. |
| `-v SOURCE:TARGET:ro` | In run: mounts a host path/volume; ro is read-only for that mount, not the entire root filesystem. |
| `-e KEY=value / --env-file FILE` | Injects container environment settings; avoid dumping secret-bearing environments. |
| `--network NAME` | Selects a run container network without publishing host ports. |
| `-i / -t / -T` | -i keeps stdin and -t allocates a TTY for run/exec; Compose exec normally allocates one and -T disables it for scripts. |
| `--rm` | With run, removes the container on exit, not its image or named volumes. |
| `-t IMAGE:TAG` | With build, sets image/tag; it does not mean TTY as with exec. |
| `-f FILE` | Compose: selects files; logs: follows; curl: fails on HTTP errors; removal commands may use it for force. |
| `--build / --no-build` | With up: request or forbid building. Pulling and building are separate operations. |
| `--wait / --wait-timeout 240` | With up: waits for running/healthy according to service checks, with a seconds-based limit; not a complete functional test. |
| `--pull never` | With up, forbids image pulls; useful for local verification but not proof of registry availability. |
| `--tail N / --timestamps / --no-stream` | Respectively selects recent log lines, adds log timestamps, or takes a single stats snapshot. |
| `$PWD / $(pwd) / ~/` | Current shell directory, pwd command substitution, and the user's home; not automatically container paths. |
| `\` | At a Bash line end, continues the command; do not place whitespace after it. |
| `> FILE / < FILE` | Redirects stdout to an overwritten file or reads stdin from a file; >> appends instead. |
| `\|` | Pipes stdout to the next command's stdin; use exit checks/pipefail when all stages must succeed. |
| `$${POSTGRES_USER}` | In Compose YAML, $$ escapes the dollar so the container shell expands the variable rather than Compose. |
| `${IMAGE_TAG:-1.0.1}` | Compose variable/default expansion when unset/empty; ${VAR:?message} rejects unset or empty values. |

Use single quotes around JSON in Bash so internal double quotes remain intact. Bash examples cannot necessarily be pasted unchanged into PowerShell.

ID, IMAGE, and VOLUME_NAME are placeholders, not real targets. Substitute only the intended resource before writing or deleting.

## Quick troubleshooting

| Symptom | Check first | Meaning |
| --- | --- | --- |
| Docker Server unavailable | docker version and WSL integration | CLI exists, but daemon is unavailable/disconnected |
| Port already allocated | docker ps and docker port | An older lab may own the host port |
| Image pull denied | Namespace, tag, and docker login | Wrong name/permission, not a reason to delete DB data |
| Password authentication failed | Original DB credentials and logs | Editing .env does not rotate existing DB credentials |
| Missing tasks table | Volume state and init.sql | Initialization does not rerun automatically on existing data |
| Nginx 502/504 | Backend logs, DNS, and /health | Backend unavailable or proxy timeout |
| Persistent cache MISS | /health and Redis TTL | Connection failure or expired/missing key |
| Backend startup failure | PostgreSQL health/logs | First initialization can be slow; start_period is now 90s |
| CRLF errors in Bash | .gitattributes and LF endings | Do not treat PowerShell examples as Bash |
| Push rejected | Git account, remote, and history | Commit identity does not establish authentication |

## References and verification scope

Commands come from the project journey, with ports, service names, and storage behavior
corrected to match current files. Completed project checks covered builds, CRUD, caching,
basic runtime security, and persistence locally; CI covered builds, API/cache behavior, and headers. This reference update does
not execute every installation/removal command or optional scan.

- [WSL installation](https://learn.microsoft.com/en-us/windows/wsl/install)
- [Docker Desktop WSL](https://docs.docker.com/desktop/features/wsl/)
- [Compose up](https://docs.docker.com/reference/cli/docker/compose/up/)
- [Compose down](https://docs.docker.com/reference/cli/docker/compose/down/)
- [Compose merge and !reset](https://docs.docker.com/reference/compose-file/merge/)
- [Docker CLI reference](https://docs.docker.com/reference/cli/docker/)
- [GitHub push](https://docs.github.com/en/get-started/using-git/pushing-commits-to-a-remote-repository)
