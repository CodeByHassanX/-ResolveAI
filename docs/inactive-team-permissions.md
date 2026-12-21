# Inactive team permissions

**Isolated pilot · 21 December 2026 · 12 workflow tests passed**

An inactive team cannot receive complaints or give staff access to them. Keep its record so past assignments still make sense. These rules apply to the proposed account-based portal. The SQLite demo is unchanged.

## Example

The fictional Lahore Waste Collection Demo Team is closing temporarily. One resolved report still belongs to it, and the resident has asked for another review. Staff transfer the report to an active team with eligible staff. The tracking number, resolution and pending review follow the report. Only the receiving team can decide the review. Once the old team has no assignments left, an administrator can deactivate it.

## Who can see and do what

| Actor | Proposed permission |
| --- | --- |
| Guest or resident | Continue to track an authorized report and request an eligible review. No team directory or assignment controls. Preserve the existing resident-visible timeline without exposing internal notes or staff identities. |
| Staff | Work only through a current membership in an active team. Show only active teams with eligible staff as transfer destinations. Historical team references may remain on reports the viewer is authorized to see. |
| Administrator | List active and inactive teams, inspect assignment counts and membership history, and change team availability after fresh authentication. Administrative access alone never grants complaint details or authority to transfer reports. |
| FastAPI backend | Retain read access to `teams.id`, `teams.name` and `teams.active` for both states. Filter each response on the server. The shared app login has no direct permission to change team status. |

The [first revision](first-migration-plan.md) permits these column reads across all teams. It does not enforce the following user actions. Hiding a dropdown option alone cannot prevent a request made with a saved team ID.

## Changing availability

1. **Check assignments.** Count every complaint whose current `assigned_team_id` matches the team, including resolved reports and pending reviews. Past assignments alone do not count. Block deactivation if any remain. Show the administrator a count without exposing report details.
2. **Transfer work first.** Authorized staff on the current team transfer each report with a reason to an active, staffed destination. Preserve ownership, status, tracking, history and pending reviews. Never silently release, close or delete reports to empty a queue. If no destination is available, keep the team active.
3. **Handle missing coverage separately.** If the last eligible member is suspended, keep existing assignments, block incoming transfers and alert administrators. Restore eligible staffing before arranging transfers. An eligible member is verified, enabled, has the staff role and holds a current membership.
4. **Deactivate safely.** Require a freshly authenticated administrator and a reason. Recheck the assignment count when saving. Coordinate deactivation with claims, transfers and membership changes so no request can assign work to an inactive team. Reject stale requests and refresh the affected screen.
5. **Revoke access immediately.** Invalidate affected sessions. Reject staff reads, writes, intake, analytics and review decisions through that team, including requests from already open screens. Clear stale details on refresh or denial. Block new memberships and invitations to the inactive team, and revoke outstanding invitations. Reactivation must never restore them.
6. **Reactivate deliberately.** Require the same administrator checks and a reason. Reuse the same team ID. Never restore old sessions or reclaim transferred reports. An active team without eligible staff remains unavailable for assignments.
7. **Keep an audit trail.** Record the actor, team ID, action, time, outcome and reason code for each change. Log rejected attempts with a failure reason. Restrict this history to authorized administrators. Exclude complaint text, personal details and credentials.

**Pilot decision.** End current memberships when deactivating a team and preserve each historical row. After reactivation, require a new administrator grant or a fresh authorized invitation before work resumes. This prevents an old assignment from silently restoring access. Never reopen an ended membership. The isolated audit record stores a controlled reason code. Include it in the future [database design](database-design.md) before enabling this workflow in the application.

## Acceptance scenarios

**IT-01 through IT-12 passed at the workflow level.** The interface and authenticated API expectations below remain pending. Use fictional teams A and B, separate staff accounts, a verified administrator and a resident. Start each case independently. For every denial, confirm no unauthorized state change or disclosure. Exercise both the interface and direct API requests where applicable.

| ID | Given and when | Expected result |
| --- | --- | --- |
| IT-01 | A is inactive and B is active with eligible staff. Compare admin, staff and resident views. | Admin sees both states. Only B is an eligible destination. Residents and guests see no directory. |
| IT-02 | A non-admin, an admin with expired authentication or an admin without a reason tries either status change. | Reject each attempt. Preserve the team state and record the denial. |
| IT-03 | A has one current assignment. Attempt deactivation separately for an open report, a resolved report and a report with a pending review. | Each attempt is blocked. The administrator sees a count of one and no complaint details. |
| IT-04 | Staff transfer A's last report with a pending review to B. Its owner tracks it again. | The same tracking reference, status and timeline remain. B alone can decide the pending review. A's historical assignment remains visible to authorized viewers. |
| IT-05 | A has only past assignments. An authorized admin deactivates it with a reason. | Keep A's ID and history. Mark it inactive, end open memberships under the proposed policy and record one successful audit event. |
| IT-06 | A former member uses an old session to fetch intake, queue, counts, charts or case details, or submit a status or review decision. | Deny every request through A. Clear stale details. No complaint or review changes. |
| IT-07 | Submit A's inactive ID directly in a transfer, claim, membership grant or invitation. Try accepting an earlier invitation to A. | Reject every request. No assignment, grant or new invitation is created. |
| IT-08 | A's last eligible member is suspended while reports remain assigned. | Revoke the member's access. A stays active with its assignments. Block incoming transfers and alert administrators using counts only. |
| IT-09 | A has work and B has no eligible staff. Attempt a transfer to B followed by deactivation of A. | Both operations fail. Restore coverage before retrying. No report is silently unassigned. |
| IT-10 | Race a transfer to A against deactivation of empty A. Test both save orders. | If the transfer wins, deactivation fails. If deactivation wins, the transfer fails. An inactive team never holds the incoming report. |
| IT-11 | An admin reactivates A with a reason, then grants a new membership to eligible staff. | Same team ID, no restored sessions or returned work. A becomes eligible only after staffing. The new membership has its own history. |
| IT-12 | Review successful, rejected and retried availability changes as an admin, then as staff. | Admin sees the actor, team, action, time, outcome and reason. No duplicate successful transition, sensitive content or staff access to the audit log. |

These cases extend [API-04 and API-05](database-permissions.md#security-test-scenarios) and the [handoff rules](authentication-and-access-requirements.md#complaint-access-and-accountability). The earlier database tests covered grants and constraints separately.

## Test results and limits

On 21 December 2026 all 12 [workflow tests](../postgres-dev/team_lab/scenarios.py) passed against disposable PostgreSQL 17.12. Both orders of IT-10 used two database connections. The test verified that the second operation waited for the first to commit. The incoming assignment either blocked closure or failed because the destination was inactive. The server was removed after testing.

The review added checks for malformed team availability requests, missing claim reasons, assignment history and outdated complaint versions. Claims and transfers must record a reason. Staff must refresh before submitting a claim, status update or review decision against an older version.

To repeat the checks from the project root with Docker Desktop running, use Python 3.11 and the following commands.

```powershell
docker compose -f postgres-dev/compose.yaml build tools
python -B postgres-dev/test_inactive_teams.py
```

The [runner](../postgres-dev/test_inactive_teams.py) creates a separate server and builds the model tables from metadata. It runs no Alembic upgrade. The [workflow](../postgres-dev/team_lab/workflow.py) uses the disposable schema owner, fictional session IDs and simplified records for complaints, invitations, audit history and freshness of authentication. A single transaction lock serializes the exercise. This does not establish production throughput or runtime database permissions.

The active SQLite application still uses the shared staff key. No new web endpoints or screens are enabled. Before rollout, verify real authentication and authorization, private guest tracking, notification delivery, session expiry, stale screen clearing, and English and Urdu views through the API and browsers. The prototype represents a coverage alert as a team count and staffing flag. Its review action checks who can decide, without implementing the full decision timeline.
