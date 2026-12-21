# ResolveAI

**Optional preview** · [Try resident registration](docs/resident-registration.md) in English or Urdu with a temporary PostgreSQL database. Guest complaints still work without an account.

**Municipal complaint tracking and service-request analysis**

ResolveAI explores two questions. Can a resident follow a complaint from submission through reopening? Can an analyst spot a record that needs review without changing the source data?

This independent portfolio project runs locally. The **Lahore demo** uses fictional reports. The **NYC 311 dashboard** uses a separate public dataset. No complaint reaches a government agency.

[Try the demo](docs/lahore-demo-guide.md) · [Review the architecture](docs/architecture.md) · [Explore the documentation](docs/README.md)

Choose **English** or **اردو** at the top of any page. Urdu uses a right-to-left layout. Switching keeps drafts and selections intact. [Language guide and browser checks](docs/interface-redesign.md#english-and-urdu)

## What you can try

| Role | Task | What to look for |
| --- | --- | --- |
| Resident | Report missed waste collection in a fictional Lahore area | Use the private tracking number to see status notes and team changes |
| Staff | Check [staff analytics](docs/demo-complaint-workflow.md#complaint-overview), assign a team and update progress | Reopen a resolved report and check that earlier decisions remain visible |
| Analyst | Explore January 2025 NYC pothole requests | Inspect a Pending request with a closure date and save a separate review note |

## Quick start

With Docker Desktop running, use `docker compose up -d --build frontend` from the project root. Open [ResolveAI](http://127.0.0.1:8000/). The [runbook](docs/runbook.md) covers Docker storage and the optional NYC extract.

### Run from source

The complaint demo runs without a dataset or an external AI service. From the repository root, use Python 3.11 and PowerShell on Windows.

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

1. Open [Submit a complaint](http://127.0.0.1:8000/demo/submit). Select **Waste not collected (Lahore demo)** and use fictional details.
2. Save the tracking number privately. Anyone with it can read the complaint.
3. Open the [staff workspace](http://127.0.0.1:8000/demo/staff) in a second tab. When running from source, read the local key from `data/state/demo-staff-key.txt` in private. Load the queue, select your report and assign **Waste Collection Demo Team** with a reason. Reselect the report and change its status to **In review** with a public note.
4. Return to [Track a complaint](http://127.0.0.1:8000/demo/track) and check both histories. Return to the staff tab and lock the workspace when finished.

Stop both processes with Ctrl+C in their respective terminals. For Docker, troubleshooting or the optional research dataset, see the [runbook](docs/runbook.md). Docker uses its own state and staff key.

## What the data shows

The [NYC 311 extraction](docs/january-extraction-guide.md) covered **3,693** Department of Transportation pothole requests created in January 2025. At retrieval, **3,665** were Closed and **28** were Pending. One Pending record also had a closure date. ResolveAI keeps it in the counts, flags it for review and excludes it from closed-request duration statistics.

The median recorded creation-to-closure interval was **22.85 hours**. Closure alone cannot confirm when a crew repaired a pothole. On a later test period, the overall training median produced a lower mean absolute error than weekday medians (11.03 vs. 11.45 hours). The [analysis specification](docs/prototype-specification.md) explains the split and limitations. No predictive model is deployed.

## Engineering decisions

- **Separate storage.** Next.js renders the interface on port 8000. FastAPI handles requests on port 8010. Two SQLite databases keep fictional complaints and research notes apart from the read-only NYC snapshot.
- **Safe staff updates.** Assignment and status changes share a version number. If two staff views disagree, the older update fails before it can overwrite newer work.
- **Human review.** Staff choose the team and status. A rule highlights the NYC date discrepancy. An optional n8n workflow reads the research queue without taking external action.

## Verification

With the virtual environment above and Node.js 22, run the same test suites as [CI](.github/workflows/checks.yml).

```powershell
Push-Location backend
../.venv/Scripts/python.exe -m unittest discover -s tests -v
Pop-Location
Push-Location frontend
npm test
npm run build
Pop-Location
```

The tests use synthetic fixtures. For an optional end-to-end check, activate the Python environment and run the following from the project root with Microsoft Edge installed.

```powershell
./.venv/Scripts/Activate.ps1
Set-Location frontend
$env:BROWSER_CHANNEL = "msedge"
npm run test:browser
```

Playwright starts its own services on ports 8190 and 8191 with temporary SQLite files and a generated test key. The browser checks cover desktop and mobile layouts, fictional submissions, Urdu tracking, assignments, staff updates, analytics, locking and the research page without a local snapshot. The [Lahore scenario results](docs/lahore-pilot-acceptance-results.md) also cover five browser journeys, including identical submissions and disputed resolutions. Stakeholder interviews and production acceptance remain open.

## Project map

| Location | Contents |
| --- | --- |
| [backend/](backend/) | API, complaint rules, analysis and reporting |
| [frontend/](frontend/) | Next.js pages, shadcn/ui components, Tailwind CSS and browser logic |
| [PostgreSQL development](postgres-dev/README.md) | Optional isolated database and connection checks. The app still uses SQLite |
| [scripts/](scripts/) | Bounded public-data queries and validation |
| [Backend tests](backend/tests/) and [frontend tests](frontend/tests/) | Python API and persistence tests, JavaScript interface checks |
| [workflows/](workflows/) | Optional n8n workflow, inactive by default |
| [docs/](docs/README.md) | Guides, research, decisions, requirements and test evidence |

## Scope and next steps

Residents can select [Problem still exists](docs/problem-still-exists-requirements.md) on a resolved Lahore waste report. Staff can reopen it or keep it resolved with an explanation. Urdu usability, local service rules and organizational demand still need validation. The [roadmap](docs/roadmap.md) explains what evidence would justify further automation or AI.

Keep raw data, review notes, staff keys and tracking numbers outside Git. Use fictional inputs only and keep the server on localhost. The project has no selected license yet.
