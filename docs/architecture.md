# System architecture

Next.js serves the interface on port 8000. A separate FastAPI process on port 8010 owns the two workflows. Each has its own records, permissions and purpose. The complaint demo works when the NYC extract is absent.

```mermaid
flowchart LR
  R[Resident] --> F[Next.js pages]
  S[Staff with local key] --> F
  F --> D[FastAPI demo endpoints]
  D <--> C[(Demo complaints and history)]
  P[NYC 311 public API] --> X[PowerShell extraction]
  X --> J[JSON snapshot and provenance]
  J --> A[Research API]
  J --> B[Python report]
  A <--> N[(Research annotations)]
  A --> W[Next.js research dashboard]
  W -->|Review note| A
  A -->|Read queue| Q[Optional n8n workflow]
```

## Service boundary

- [Pages](../frontend/pages/) define URLs. [Shared components](../frontend/components/) render navigation, language controls and staff analytics. [Browser scripts](../frontend/lib/) attach after hydration and keep existing interactive behavior. The staff page locks on `pagehide` so browser navigation clears the key, queue and analytics before a cached page can be restored.
- [Next.js rewrites](../frontend/next.config.js) forward `/api/*`, `/health` and `/openapi.json` on the same browser origin. The build uses `API_ORIGIN`, which defaults to `http://127.0.0.1:8010`. Compose builds with `http://resolveai:8000` for internal networking. Rebuild after changing the destination.
- Uvicorn calls `create_app` at startup. Importing the module for tests leaves the local snapshot and demo database untouched.
- Only the backend has access to the database volume and read-only snapshot. The Compose service name `resolveai` remains stable for n8n.

## Follow a complaint

1. The [submission screen](../frontend/pages/demo/submit.jsx) sends fictional details to the [demo API](../backend/resolveai/demo.py). The server sets the Lahore area for the waste category and generates a random tracking number.
2. The resident uses the number to read one complaint. The [staff workspace](../frontend/pages/demo/staff.jsx) requires a separate key to view the queue and edit records.
3. An assignment or status change carries the version the staff member saw. SQLite saves the change and its history together. The server rejects a stale update with HTTP 409. Reload the complaint and review the latest changes before trying again.
4. Tracking shows the current team and status alongside two histories. Reopening appends a reason and preserves the earlier resolution and assignment.

```mermaid
stateDiagram-v2
  [*] --> Submitted
  Submitted --> Review
  state "In review" as Review
  state "In progress" as Progress
  Review --> Progress
  Review --> Resolved
  Progress --> Review
  Progress --> Resolved
  Resolved --> Review
```

Team assignment is independent of these transitions. Only staff can change status. A [resident review request](problem-still-exists-requirements.md) stays pending until staff decide. Reopening also records the decision in the same transaction.

## Follow a research record

The [extractor](../scripts/extract-nyc311-january.ps1) checks counts before and after retrieval. The [analysis module](../backend/resolveai/core.py) validates the saved snapshot and calculates summaries. The [API](../backend/resolveai/app.py) serves search results and accepts local annotations. The [report command](../backend/resolveai/report.py) writes generated analysis outside Git.

| Local asset | Purpose | Write boundary |
| --- | --- | --- |
| `data/extracts/nyc311_dot_pothole_2025_01/` | Public records and provenance | Extractor creates the snapshot. The application reads it |
| `data/state/reviews.sqlite3` | Analyst decisions and explanations | Research review API |
| `data/state/demo-complaints.sqlite3` | Fictional complaints, status events and assignments | Demo API |
| `data/state/demo-staff-key.txt` | Default local staff credential | Generated for the local instance. Keep private |

## Limits

A tracking number grants access to its complaint. A shared staff key cannot identify individual operators. Anyone who can read local storage may access sensitive values. Keep the demo on localhost and use fictional inputs. See the [runbook](runbook.md) for storage and recovery and the [research specification](prototype-specification.md) for metric definitions.

---

[Documentation index](README.md) · [Project overview](../README.md)
