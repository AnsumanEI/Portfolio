# Portfolio

A compiled collection of my backend and systems work — C++ services and data structures,
and a containerised Python API.

Nothing here is new code. Every project was pulled out of my own learning repository,
[**Learning-Directory**](https://github.com/AnsumanEI/Learning-Directory), where it was
originally written as part of a structured backend/systems track (`08_repeat/phase1-backend`,
organised week by week). This folder regroups that work by subject instead of by week, so it
can be read as a portfolio rather than as a learning log. Each project keeps its original
README with build instructions, protocol notes and design reasoning.

All of it is my own personal work. No employer or client code is included.

---

## Where each folder came from

Source paths are relative to the root of `Learning-Directory`.

| Here | Taken from | Files |
|---|---|---|
| `cpp/multithreaded-tcp-server` | `08_repeat/phase1-backend/week3/tcp-server` | full folder |
| `cpp/key-value-store` | `08_repeat/phase1-backend/week1/kv-store` | full folder |
| `cpp/task-scheduler` | `08_repeat/phase1-backend/week8` | `task_scheduler.cpp`, `readme.md` |
| `cpp/graph-pathfinder` | `08_repeat/phase1-backend/week9` | `main.cpp`, `readme.md` |
| `cpp/binary-search-tree` | `08_repeat/phase1-backend/week7/cpp-bst` | full folder |
| `cpp/libcurl-rest-client` | `08_repeat/phase1-backend/week2/libcurl-client` | full folder |
| `backend/fastapi-devices-service` | `08_repeat/phase1-backend/week11/fastapi-devices-service` | full folder |
| `infra/` | `08_repeat/phase1-backend/week13` | `deployment.yaml`, `pod.yaml` |
| `README.md`, `.gitignore` | written for this folder | — |

**Changed during the move:** compiled binaries committed in the original folders
(`server`, `main`, `client`) were deleted, and a `.gitignore` was added so build
artefacts, `.env` files and `__pycache__` stay out. Source files are otherwise unmodified.
`.env.example` is kept; no real `.env` existed in the source.

---

## C++

| Project | What it is | Key ideas |
|---|---|---|
| [`cpp/multithreaded-tcp-server`](cpp/multithreaded-tcp-server) | Thread-per-client TCP server on raw POSIX sockets, speaking a `SET`/`GET` key-value protocol with echo fallback | `std::thread`, `std::mutex` + `lock_guard` over a shared map, detached accept loop, Dockerised with an automated netcat client |
| [`cpp/key-value-store`](cpp/key-value-store) | In-memory key-value store with file persistence on exit and reload on startup | `std::map`, stdin command loop, file I/O, no external dependencies |
| [`cpp/task-scheduler`](cpp/task-scheduler) | Priority-based task scheduler comparing two strategies on the same workload | Max-heap (`priority_queue`) vs FIFO queue, cooldown handling, weighted throughput measured for both |
| [`cpp/graph-pathfinder`](cpp/graph-pathfinder) | CLI pathfinder over a weighted undirected graph | BFS, DFS and Dijkstra run side by side on one input, with path and distance per algorithm |
| [`cpp/binary-search-tree`](cpp/binary-search-tree) | BST implementation split across header and translation unit | Interface/implementation separation, recursive insert, search and traversal |
| [`cpp/libcurl-rest-client`](cpp/libcurl-rest-client) | C++ HTTP client consuming REST endpoints | libcurl, `nlohmann/json` parsing, error handling across the language boundary |

## Backend

**[`backend/fastapi-devices-service`](backend/fastapi-devices-service)** — a five-service
containerised device management API, and the capstone of the backend track.

- FastAPI REST layer with JWT auth (bcrypt hashing), full CRUD, pagination and status filtering
- PostgreSQL for persistence, SQLAlchemy models, Alembic migrations
- Redis lazy-load cache with TTL on reads
- Celery workers over RabbitMQ warming the cache asynchronously on create, keeping writes off the read path
- Redis-backed SlowAPI rate limiting (10 reads/min, 5 writes/min per client)
- Healthcheck gating on startup, rotating JSON log driver, CORS and request-logging middleware,
  global exception handler

Copy `.env.example` to `.env` and fill it in before running `docker compose up --build`.

## Infrastructure

[`infra/`](infra) — Kubernetes Deployment and Pod manifests.

---

## Building the C++ projects

Each folder has its own instructions. The general pattern:

```bash
g++ -std=c++17 <file>.cpp -o <name> -lpthread   # -lpthread only where threads are used
./<name>
```

The TCP server and the libcurl client also ship Docker setups — see their READMEs.
