# General complaint walkthrough

Allow ten minutes to try both roles. This exercise uses a fictional pothole. For missed waste collection, use the [Lahore walkthrough](lahore-demo-guide.md). Neither workflow contacts a municipal authority.

## Open it

Open [the complaint prototype](http://127.0.0.1:8000/demo). For a first-time setup, see the [runbook](runbook.md). If you plan to use NYC research, extract the snapshot before starting Docker. To launch the demo with Docker Desktop running, use the project folder.

```powershell
docker compose up -d --build resolveai
```

The separate [research dashboard](http://127.0.0.1:8000/research) displays genuine NYC data once the [optional extract](runbook.md) is installed. Use the complaint prototype for the exercise below; fictional complaints never enter that dataset.

## Ten-minute walkthrough

1. Open **Submit a complaint** and act as a resident. Submit title **Fictional pothole near demo park**, category **Pothole**, description **This is a fictional prototype complaint about a pothole near a fictional park entrance.** and location **Fictional demo park**.
2. Save the tracking number privately. Open **Track a complaint**, paste the number and select **Check status**. Expect **Submitted** and **Unassigned**.
3. Open **Staff workspace** in a separate tab and act as staff. Retrieve the local Docker staff key with the command below, paste it into **Local demo staff key** and select **Load staff queue**. Do not share or save the key in project files.
4. Enable **Unassigned only**. Select your fictional complaint, choose **Road Maintenance**, enter **Fictional assignment for prototype walkthrough.** and save. Expect the complaint to leave the Unassigned queue.
5. Clear the filter and reselect the complaint. Change its status to **In review** with a fictional public note. Save, then reselect before each subsequent update to **In progress** and **Resolved**.
6. Return to the tracking tab and act as the resident again. Check the same tracking number. Expect **Resolved**, the current team, the assignment reason and the status history.
7. Return to the staff tab and select **Lock workspace** when finished. The queue and editing forms should clear.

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

## Review the result

Compare your observations with the [original technical walkthrough](prototype-test-results.md). Record any confusing labels, steps that required help and unexpected changes to either history. The [Lahore scenarios](lahore-pilot-acceptance-results.md) extend this exercise to unclear locations, repeated submissions, category mismatches and reopening.

---

[Documentation index](README.md) · [Project overview](../README.md)
