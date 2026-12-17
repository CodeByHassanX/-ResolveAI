# ResolveAI prototype: try the complete journey

## Goal

First demonstrate a general complaint workflow on this computer. Adapt it for a selected Pakistani city after the prototype walkthrough and local process research. The demonstration teams are fictional; no authority receives these complaints.

The existing prototype already supports submission, a private tracking number, staff status updates, team assignment, an Unassigned filter and separate status/assignment histories. No additional AI is required to demonstrate this journey.

## Open it

Open [the complaint prototype](http://127.0.0.1:8000/demo). If it is stopped, run this from the project folder with Docker Desktop running:

```powershell
docker compose up -d --build resolveai
```

The separate [research dashboard](http://127.0.0.1:8000/research) displays genuine NYC data. Use the complaint prototype for the exercise below; fictional complaints never enter that dataset.

## Ten-minute walkthrough

1. Open **Submit a complaint** and act as a resident. Submit title **Fictional pothole near demo park**, category **Pothole**, description **This is a fictional prototype complaint about a pothole near a fictional park entrance.** and location **Fictional demo park**.
2. Save the tracking number privately. Open **Track a complaint**, paste the number and select **Check status**. Expect **Submitted** and **Unassigned**.
3. Open **Staff workspace** and act as staff. Retrieve the local Docker staff key with the command below, paste it into **Local demo staff key** and select **Load staff queue**. Do not share or save the key in project files.
4. Enable **Unassigned only**. Select your fictional complaint, choose **Road Maintenance**, enter **Fictional assignment for prototype walkthrough.** and save. Expect the complaint to leave the Unassigned queue.
5. Clear the filter and reselect the complaint. Change its status to **In review** with a fictional public note. Save, then reselect before each subsequent update to **In progress** and **Resolved**.
6. Open **Track a complaint** and act as the resident again. Check the same tracking number. Expect **Resolved**, the current team, the assignment reason and the status history.
7. Select **Lock workspace** when finished. The queue and editing forms should clear.

```powershell
docker compose exec -T resolveai cat /app/data/state/demo-staff-key.txt
```

For a native Python run, use that instance's ignored `data/state/demo-staff-key.txt` instead. Staff reasons are visible to anyone holding the tracking number. Use fictional details only.

## Prototype acceptance checklist

Mark these after actually performing the walkthrough; they are not pre-approved user acceptance results.

- [ ] A fictional complaint can be submitted and tracked.
- [ ] Staff can assign it and the Unassigned filter updates.
- [ ] Staff can move it through the allowed statuses.
- [ ] Tracking shows the saved team and both histories.
- [ ] Locking clears the staff workspace.
- [ ] The labels and steps are understandable to the project owner.

Automated verification at the latest code review: 18 Python tests and 6 Node browser-state tests passed. The assistant also completed an isolated browser walkthrough; see [test results](prototype-test-results.md). This is technical evidence, not a substitute for the owner's walkthrough.

## After the walkthrough

Record confusing screens or missing steps first. Then choose one Pakistani city and service, verify its responsible organization and existing workflow, and plan Urdu/location support using that evidence. Genuine Pakistani data access and any official integration remain unvalidated. Public deployment, real personal information and advanced AI require further design and evaluation.

Keep demo storage and staff keys outside Git. Git commits and pushes follow separate owner instructions; this walkthrough establishes no government integration.
