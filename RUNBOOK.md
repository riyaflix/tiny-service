# Runbook: tiny-service

## Alert

**Alert when `/health` fails for more than 1 minute.**

Why: a failing health check is what users feel. The service is down or stuck, whatever the cause. Alerting on symptoms like this catches problems I did not think of, and CPU or memory alerts would not.

**Second alert:** restart count rises by more than 3 in 10 minutes. This means a crash loop, where the container keeps coming back but keeps failing.

## When the alert fires (Docker Compose)

1. Check the state:
   ```
   docker compose ps
   ```
   Look for `unhealthy`, `Restarting`, or no container.

2. Read the recent logs:
   ```
   docker compose logs --tail 50
   ```

3. Check how often it restarted:
   ```
   docker inspect tiny --format '{{.RestartCount}}'
   ```

4. Check the health check result:
   ```
   docker inspect tiny --format '{{json .State.Health}}'
   ```

## Common causes and fixes (Docker Compose)

| Symptom | Likely cause | Fix |
|---|---|---|
| No container running | It was stopped by hand | `make up` |
| `unhealthy` but running | App is stuck | `docker compose restart` |
| Restart count keeps rising | Crash on startup (see logs) | Fix the error, then `make up` |
| Port 8000 already in use | Another process uses it | `ss -ltnp \| grep 8000`, stop it, `make up` |

## If running on Kubernetes (Minikube)

1. Check the pods:
   ```
   kubectl get pods
   ```
   Look for `CrashLoopBackOff`, `ImagePullBackOff` or `0/1 Ready`.

2. Read the logs and events:
   ```
   kubectl logs deployment/tiny-service --tail=50
   kubectl describe pod -l app=tiny-service
   ```

3. Check the restart count (the `RESTARTS` column in `kubectl get pods`). A number that keeps rising means the liveness probe is failing or the app is crashing.

4. Roll back a bad update:
   ```
   kubectl rollout undo deployment/tiny-service
   ```

| Symptom | Likely cause | Fix |
|---|---|---|
| `ImagePullBackOff` | Image not loaded into Minikube | `minikube image load tiny-service:latest` |
| `0/1 Ready` | Readiness probe failing | Check `/health` in the logs |
| `CrashLoopBackOff` | App crashes on start | Read `kubectl logs`, fix, redeploy |

## After the fix

1. `curl localhost:8000/health` returns `{"status":"ok"}` (Docker Compose), or the same through `minikube service tiny-service --url` (Kubernetes).
2. `docker compose ps` shows `healthy`, or `kubectl get pods` shows `1/1 Running` for every pod.
3. Note what caused it and how you fixed it.