# tiny-service

A tiny Flask web service, packaged in Docker so anyone can run it with one command.

## Endpoints

| Path | What it returns |
|---|---|
| `/` | A small HTML banner page |
| `/health` | `{"status": "ok"}` |
| `/time` | The current UTC time as JSON |

## Requirements

- Docker with Docker Compose
- `make` (optional). Without it, use `docker compose up --build -d` instead of `make up`.

## Start it

```
make up
```

The service runs at http://localhost:8000.

## Check that it is healthy

```
curl localhost:8000/health
docker compose ps
```

You should see `{"status":"ok"}`, and `docker compose ps` should show `healthy`.

## Stop it

```
make down
```

## Run the tests (optional)

```
make test
```

This needs Python 3 with `venv`. It creates a `.venv` folder and runs 3 tests with pytest.

## Crash recovery

`docker-compose.yml` sets `restart: unless-stopped`, so Docker restarts the container if its main process exits.

To try it, crash the app from inside the container:

```
docker exec tiny python -c "import os, signal; os.kill(1, signal.SIGTERM)"
docker ps -a --filter name=tiny
docker inspect tiny --format '{{.RestartCount}}'
```

After a few seconds the container shows `Up` and `healthy`, and the restart count is `1`.

Note: `docker kill` and `docker stop` do not trigger a restart, because Docker treats them as a manual stop.

## Design notes

- The image uses `python:3.12-slim`, runs as a non-root user, and has a `.dockerignore` to keep builds small.
- Gunicorn uses the `gthread` worker (2 workers, 4 threads each). With the default worker, a browser holding an idle connection caused worker timeouts in the logs.
- The Docker `healthcheck` calls `/health` every 10 seconds. It only marks the container `unhealthy`. The `restart` policy is what brings back a crashed container.

## What I would change

The healthcheck cannot restart a container that is running but unhealthy. With more time I would run this on Kubernetes, where a liveness probe restarts it, and add an alert on repeated health check failures.