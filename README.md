# Reliable HTTP Service

A small Flask HTTP service that exposes a service information endpoint and a health endpoint. It can run directly with Python or in a Docker container using Gunicorn and Docker Compose.

## Architecture

```text
HTTP client ──> web service (Gunicorn) ──> Flask routes
                         ▲
                         └── Docker health check requests /health
```

The Flask application defines both routes. When containerized, Gunicorn serves the Flask WSGI application. Compose runs one `web` container and periodically checks its `/health` endpoint.

## Technology stack

- Python 3.13
- Flask
- Gunicorn (container runtime)
- pytest (automated tests)
- Docker and Docker Compose (container runtime)

Dependencies are listed in `requirements.txt` and are currently not version-pinned.

## Project structure

```text
.
├── app/
│   ├── __init__.py
│   └── main.py
├── tests/
│   └── test_app.py
├── .dockerignore
├── Dockerfile
├── compose.yaml
├── README.md
└── requirements.txt
```

## Prerequisites

For local development, install Python 3.13 or later. For container use, install Docker with Docker Compose v2 and ensure the Docker engine is running.

## Installation and startup

### Run with Python

From the repository root, create and activate a virtual environment, then install dependencies.

PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m app.main
```

On macOS or Linux, use:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m app.main
```

The direct Python startup uses Flask's development server, binds to `0.0.0.0`, and listens on port `5000` by default. Set the `PORT` environment variable to change this port for direct startup. Press `Ctrl+C` to stop it.

### Run with Docker Compose

From the repository root:

```sh
docker compose up -d --build
```

Compose builds the local Dockerfile and publishes container port `5000` at host port `5000`. If that host port is already in use, stop or reconfigure the process/container occupying it before starting this service. The container runs Gunicorn as a non-root user.

## Health-check verification

The root endpoint returns service information:

```sh
curl http://localhost:5000/
```

Expected JSON:

```json
{"message":"Reliable HTTP Service","status":"running"}
```

Check application health with:

```sh
curl http://localhost:5000/health
```

Expected JSON:

```json
{"status":"healthy"}
```

In PowerShell, use `curl.exe` if `curl` resolves to the PowerShell web-request alias. The Compose health check calls `/health` from inside the container every 30 seconds, with a 3-second timeout, 3 retries, and a 10-second start period. Check its current status with:

```sh
docker inspect reliable-http-service-web-1 --format "{{.State.Health.Status}}"
```

## Automated testing

Install the dependencies as shown above, then run:

```sh
python -m pytest -v
```

The tests use Flask's in-process `test_client`; they do not require a running server or Docker. They check the status code and JSON response for both endpoints. The four tests passed in the project virtual environment when this README was written.

## Container logs and shutdown

View the `web` service logs:

```sh
docker compose logs web
```

Follow logs as they arrive:

```sh
docker compose logs -f web
```

Stop and remove the Compose container and its default network:

```sh
docker compose down
```

## Automatic restart behavior

The Compose service uses `restart: unless-stopped`. Docker restarts the container if its main process exits, unless the service was explicitly stopped. A container marked `unhealthy` is still running; this restart policy does not restart it solely because its health check failed. The health check reports status for monitoring and visibility.

## Known limitations

- The health endpoint reports that the Flask application responds; it does not check external dependencies or deeper application readiness.
- The service has no authentication, TLS termination, persistent storage, or application-specific metrics.
- `PORT` configures only direct Python startup. The container's Gunicorn command and Compose port mapping are fixed to port `5000`.
- Dependency versions are not pinned, so future builds may install different releases.
- The current container logs include a Gunicorn control-server permission error for `/.gunicorn`; the container nevertheless passed its health check and served the tested endpoints. This message should be investigated before relying on Gunicorn's control-server functionality.

## One improvement with more time

I would pin and regularly update the dependency versions, then add a CI workflow that installs the pinned set, runs pytest, and builds the Docker image on each change.
