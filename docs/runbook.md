# Local setup and operations

## Start the complaint demo

Use Python 3.11 and PowerShell on Windows from the repository root. The demo and automated tests run without NYC records. Install dependencies once, then start the server.

```powershell
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r backend/requirements-dev.txt
./.venv/Scripts/python.exe -m uvicorn resolveai.app:create_app --factory --app-dir backend --host 127.0.0.1 --port 8010
```

Leave the API running. Open a second PowerShell window at the repository root with Node.js 22 installed.

```powershell
Set-Location frontend
npm ci
npm run dev
```

Open the [home page](http://127.0.0.1:8000/) and follow the [Lahore demo](lahore-demo-guide.md). Press Ctrl+C in both terminals to stop. Use either Docker or the two local processes. Both setups need ports 8000 and 8010.

| Symptom | Check |
| --- | --- |
| Page cannot be reached | Check Next.js on port 8000 and [FastAPI health](http://127.0.0.1:8010/health) on port 8010 |
| [Health check](http://127.0.0.1:8000/health) reports `data_loaded: false` | The demo still works. Load the optional snapshot for research |
| A key fails or a complaint appears missing | Docker and native Python have separate local stores. Use the same instance for submission, tracking and staff access |
| Staff update conflicts | Reload the record and review the most recent changes before saving again |

## Enable NYC research

On a fresh checkout, follow the [January extraction guide](january-extraction-guide.md) with PowerShell 7.5+ before starting the server or creating the Docker bind mount. The extractor stops if its destination already exists. Docker can create that directory even when it has no records. If that happens, stop the container and inspect the directory, including hidden files. Rename it only if it is empty, then run the extraction. Preserve any existing records and provenance together.

Run the report from the repository root using the virtual environment created above.

```powershell
Push-Location backend
../.venv/Scripts/python.exe -m resolveai.report
Pop-Location
```

Start or restart the server to load the snapshot. Open the [research dashboard](http://127.0.0.1:8000/research). The research dashboard shows the snapshot date, status counts, daily counts, record filters and a human-review section. Select Needs interpretation to inspect the status/date exception. A human review saves a note in data/state/reviews.sqlite3 and sends nothing to NYC. Do not enter personal information. The per-process review token resets when the app restarts.

## Data and analysis

- data/extracts/nyc311_dot_pothole_2025_01/records.json: source snapshot.
- provenance.json in that folder: query, retrieval evidence, count and checksum.
- artifacts/analysis.json: regenerated descriptive report and exploratory baseline results.
- data/state/reviews.sqlite3: local review events, created on first use.
- `RESOLVEAI_DATA_DIR` overrides the web server input folder only. The report command always reads the default extract directory listed above.

Keep the original snapshot intact when investigating a flag. A checksum mismatch stops startup. With no snapshot, the complaint demo remains available and `/health` returns `data_loaded: false`. Snapshot queries return HTTP 503. Previously saved research notes remain readable.

## Research API

See the [OpenAPI schema](http://127.0.0.1:8000/openapi.json) for request and response formats.

| Request | Purpose |
| --- | --- |
| `GET /api/summary` | Inspect counts, flags and recorded intervals |
| `GET /api/records?status=Pending&limit=50&offset=0` | Browse a filtered page of records |
| `GET /api/workflow/review-queue` | List flagged request IDs and reasons for review |
| `GET /api/reviews` | Read up to 100 recent local annotations |
| `POST /api/reviews` | Save a decision and reason for a flagged record using the local session token |

Saving a review leaves the source and its flags unchanged. The queue continues to show flagged records even after review. The [complaint workflow](demo-complaint-workflow.md) uses separate endpoints and storage.

## Docker and optional n8n

Docker Engine must be running. The frontend service starts the API service named `resolveai` automatically. The existing `review_state` volume stores Docker complaints, staff key and research notes. Stop with `docker compose stop frontend resolveai`. Avoid removing volumes if you want to retain records. Build from the official Python image approach documented by [FastAPI](https://fastapi.tiangolo.com/deployment/docker/). Build context excludes data, models, artifacts and credentials. Compose binds published ports to the local machine only; request JSON is mounted read-only and review state uses a separate Docker volume.

```powershell
docker compose up --build -d frontend

# Optional research workflow only
docker compose --profile automation up -d
```

For the optional editor, open http://127.0.0.1:5678 and complete n8n's local owner setup yourself. Import [the workflow](../workflows/nyc311-review-queue.json) once per fresh volume using the editor or the CLI below. It is unpublished by default. Run it manually first. Its HTTP Request node reads the local API over the Compose network; the daily trigger only runs after intentionally publishing/enabling the workflow. Missing-data/API failures fail the node; it does not continue to an external action. Inspect workflow execution output, then review flagged records in ResolveAI. Do not add notifications or agency integrations without a validated approval process.

This workflow removes repeated manual queue-query work; it does not validate that a real agency needs it. It reads the loaded snapshot and does not refresh NYC data. No emails, Slack posts, credentials or real agency actions are configured. Native n8n installations would need the URL changed to http://127.0.0.1:8000/api/workflow/review-queue. [HTTP Request node documentation](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/).

The compose image tag was selected from the [official n8n installation page](https://docs.n8n.io/hosting/installation/docker/) reviewed during implementation. n8n 3.6.5 successfully imported this workflow and executed it once through its CLI against the running app container. The workflow remains unpublished and no schedule is active. The unused Python task runner warned that Python was unavailable inside the n8n image; the HTTP-only workflow succeeded without it. n8n has its own license and owner setup. Diagnostics, templates and version notifications are disabled in Compose. Secure cookies are disabled solely for this localhost HTTP setup. Do not expose it publicly with these settings. Pin container digests and review dependencies before a release.

The one-off CLI verification commands were:

```powershell
docker compose --profile automation run --rm --no-deps n8n import:workflow --input=/workflows/nyc311-review-queue.json
docker compose --profile automation run --rm --no-deps n8n execute --id=ResolveAIReviewQueue
```

These use the local n8n volume and Compose network and do not publish a schedule. The app passed container HTTP checks, runs as UID 10001, and its source-data mount is read-only. Stop containers with docker compose --profile automation down. This retains named volumes. Removing the volumes can delete demo complaints, the generated staff key, research notes and n8n state.

## Monitoring and recovery

Check /health for process/data-loaded status, the snapshot retrieval date for freshness, and records/flags/eligible counts after deliberate dataset changes. Raw logs must not include notes or complaint content. Uvicorn access logs can include request paths and query strings. Keep private information out of search queries. No telemetry service is configured.

With the server stopped, back up the snapshot with provenance and both SQLite databases. Keep credentials separate and restrict access to backups. Restore to separate directories, verify checksums, run tests and compare aggregate counts before replacing the working copy. This is a documented local procedure, not a tested disaster-recovery exercise. Production identity, TLS, rate limits, body limits, dependency scanning, audit retention and user acceptance are not complete.

---

[Documentation index](README.md) · [Project overview](../README.md)
