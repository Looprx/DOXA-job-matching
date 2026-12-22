# Optional local container

The default [setup](../../README.md) uses a Python virtual environment and npm. Use Docker only if you already have Docker Engine or Docker Desktop in Linux container mode with Compose v2. The initial image build downloads two base images and dependencies. Running the finished app requires neither a database nor an external model.

## Start and check

From the repository root in PowerShell or a Linux shell, run the following commands. Compose waits for the image health check.

```sh
docker compose --profile demo config --quiet
docker compose --profile demo up --build --wait --wait-timeout 120
docker compose --profile demo ps
```

**Windows PowerShell**

```powershell
Invoke-RestMethod http://127.0.0.1:8766/health
```

**Linux**

```bash
curl -fsS http://127.0.0.1:8766/health
```

Expect a status of `ok`. Open [the app](http://127.0.0.1:8766/), choose **Try sample**, then **Compare skills**. Expect 2 of 4 requirements and 50% coverage. Confirm Git and check for 3 of 4 and 75%. The [API docs](http://127.0.0.1:8766/docs) load their assets locally.

## Stop or troubleshoot

```sh
docker compose --profile demo logs --tail 30 demo
docker compose --profile demo down
```

If port 8766 is occupied, change only the host port in [docker-compose.yml](../../docker-compose.yml) and repeat the startup commands with the new address. Keep the loopback binding. If dependencies move, rebuild with `docker compose --profile demo build --pull` and rerun the checks. To recover a previous build, use the last working source and lockfiles in a separate folder, stop the current demo and start that copy. No database migration or volume restore is involved in this profile.

If a managed network inspects HTTPS, the Docker build environment may need its own trusted CA bundle even when npm and pip work on your laptop. In that case mount the approved bundle as a temporary BuildKit secret in the two install steps. Point `NODE_EXTRA_CA_CERTS` and `PIP_CERT` at the corresponding mount. Keep TLS verification enabled and never copy a private certificate into the repository or image.

## How the image works

The [Dockerfile](../../infrastructure/docker/api.Dockerfile) builds TypeScript and React in a Node stage. The final Python stage serves the generated files and API from one origin. The API is installed in editable mode to preserve the relative path to `frontend/dist`. Its source remains read-only at runtime. The image runs under UID 10001. Docker requests `/health` inside the container on port 8765 while Compose publishes only 127.0.0.1:8766.

The demo profile requests one CPU, 512 MiB RAM, a 64-process limit and a 16 MiB temporary filesystem. The initial build can use more resources. There are no persistent volumes. Clearing the form discards the displayed input and report. Keep project source and lockfiles as your reproducible backup. See [file import limits](uploads.md) before using a résumé.
