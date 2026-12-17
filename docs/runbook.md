# Run ResolveAI locally

## Simple start

Use Python 3.11+ and PowerShell from the repository root. Keep the genuine extract in its ignored data directory. On a new checkout, follow the extraction guide first; no genuine records are committed.

```powershell
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements-dev.txt
./.venv/Scripts/python.exe -m unittest discover -s tests -v
./.venv/Scripts/python.exe -m resolveai.report
./.venv/Scripts/python.exe -m uvicorn resolveai.app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Ctrl+C stops the server. If using the already configured Python environment, omit the venv creation/install steps and use python directly. Dependency installation requires network access; it was not needed to run the prototype in the existing environment.

Open http://127.0.0.1:8000/research for the genuine NYC dashboard; the root URL now opens the complaint-service home page. The research dashboard shows the snapshot date, status counts, daily counts, record filters and a human-review section. Select Needs interpretation to inspect the status/date exception. A human review saves a note in data/state/reviews.sqlite3 and sends nothing to NYC. Do not enter personal information. The per-process review token resets when the app restarts.

## Data and analysis

- data/extracts/nyc311_dot_pothole_2025_01/records.json: source snapshot.
- provenance.json in that folder: query, retrieval evidence, count and checksum.
- artifacts/analysis.json: regenerated descriptive report and exploratory baseline results.
- data/state/reviews.sqlite3: local review events, created on first use.
- RESOLVEAI_DATA_DIR: optional environment override for the input folder.

Never silently modify a snapshot to fix a flag. Investigate and document changes, preserve the original, and generate new provenance for a new version. A checksum mismatch stops startup; an absent snapshot permits the page/health route but data APIs return 503. /health reports data_loaded as well as process status.

## API

Research endpoints: GET /api/summary; GET /api/records?status=Pending&limit=50&offset=0; GET /api/workflow/review-queue; GET /api/reviews; GET /openapi.json. POST /api/reviews saves research notes using the local session token. The separate [demo complaint workflow](demo-complaint-workflow.md) adds submission/tracking and staff status endpoints under /api/demo, with a separate database and staff key. No endpoint edits genuine source records or sends external messages. This is not production multi-user authorization.

## Optional containers and n8n

Docker Engine must be running. Build from the official Python image approach documented by [FastAPI](https://fastapi.tiangolo.com/deployment/docker/). Build context excludes data, models, artifacts and credentials. Compose binds published ports to the local machine only; request JSON is mounted read-only and review state uses a separate Docker volume.

```powershell
docker compose up --build -d resolveai
docker compose --profile automation up -d
```

For the optional editor, open http://127.0.0.1:5678 and complete n8n's local owner setup yourself. On a fresh volume import workflows/nyc311-review-queue.json; the implementation volume already contains that workflow from CLI verification. It is unpublished by default. Run it manually first. Its HTTP Request node reads the local API over the Compose network; the daily trigger only runs after intentionally publishing/enabling the workflow. Missing-data/API failures fail the node; it does not continue to an external action. Inspect workflow execution output, then review flagged records in ResolveAI. Do not add notifications or agency integrations without a validated approval process.

This workflow removes repeated manual queue-query work; it does not validate that a real agency needs it. It reads the loaded snapshot and does not refresh NYC data. No emails, Slack posts, credentials or real agency actions are configured. Native n8n installations would need the URL changed to http://127.0.0.1:8000/api/workflow/review-queue. [HTTP Request node documentation](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/).

The compose image tag was selected from the [official n8n installation page](https://docs.n8n.io/hosting/installation/docker/) reviewed during implementation. n8n 3.6.5 successfully imported this workflow and executed it once through its CLI against the running app container. The workflow remains unpublished and no schedule is active. The unused Python task runner warned that Python was unavailable inside the n8n image; the HTTP-only workflow succeeded without it. n8n has its own license and owner setup. Diagnostics, templates and version notifications are disabled in Compose. Secure cookies are disabled solely for this localhost HTTP setup. Do not expose it publicly with these settings. Pin container digests and review dependencies before a release.

The one-off CLI verification commands were:

```powershell
docker compose --profile automation run --rm --no-deps n8n import:workflow --input=/workflows/nyc311-review-queue.json
docker compose --profile automation run --rm --no-deps n8n execute --id=ResolveAIReviewQueue
```

These use the local n8n volume and Compose network and do not publish a schedule. At handover, only the ResolveAI container is running; CLI n8n containers have exited. The app passed container HTTP checks, runs as UID 10001, and its source-data mount is read-only. Stop containers with docker compose --profile automation down. This retains named volumes. Do not remove volumes unless intentionally deleting local review/n8n state.

## Monitoring and recovery

Check /health for process/data-loaded status, the snapshot retrieval date for freshness, and records/flags/eligible counts after deliberate dataset changes. Raw logs must not include notes or complaint content. The current service logs request paths and status codes only through Uvicorn; avoid placing private information in search queries. No telemetry service is configured.

Back up the snapshot with provenance and the review SQLite database while the server is stopped. Restore to separate directories, verify checksums, run tests and compare aggregate counts before replacing the working copy. This is a documented local procedure, not a tested disaster-recovery exercise. Production identity, TLS, rate limits, body limits, dependency scanning, audit retention and user acceptance are not complete.
