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
- Minikube and kubectl (optional, only for the Kubernetes section)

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

For alerts and troubleshooting steps, see [RUNBOOK.md](RUNBOOK.md).

## Running on Kubernetes (Minikube)

```
make down
minikube start
docker compose build
minikube image load tiny-service:latest
kubectl apply -f k8s/
minikube service tiny-service --url
```

The Deployment runs 2 replicas with:
- a **readiness probe**, which keeps a pod out of traffic until `/health` passes
- a **liveness probe**, which restarts a container that is running but stuck

### Update with no dropped requests

The rolling update uses `maxUnavailable: 0` and `maxSurge: 1`, so a new pod starts before an old one is removed. A `preStop` sleep of 5 seconds gives the Service time to stop sending traffic to a pod before it shuts down.

To test it, send 600 requests to `/health` while running `kubectl rollout restart deployment/tiny-service`:

```
URL=http://$(minikube ip):$(kubectl get svc tiny-service -o jsonpath='{.spec.ports[0].nodePort}')
for i in $(seq 1 600); do curl -s -o /dev/null -w "%{http_code}\n" --max-time 2 $URL/health; sleep 0.1; done | sort | uniq -c
```

Without the `preStop` sleep, 1 of 600 requests failed. With it, all 600 returned 200 in two separate runs.

## Design notes

- The image uses `python:3.12-slim`, runs as a non-root user, and has a `.dockerignore` to keep builds small.
- Gunicorn uses the `gthread` worker (2 workers, 4 threads each). With the default worker, a browser holding an idle connection caused worker timeouts in the logs.
- The Docker `healthcheck` calls `/health` every 10 seconds. It only marks the container `unhealthy`. The `restart` policy is what brings back a crashed container.

## What I would change

The alerts in the runbook are only written down. With more time I would run Prometheus and Alertmanager so the health check alert really fires, and add a CI pipeline that runs the tests and builds the image on every push.