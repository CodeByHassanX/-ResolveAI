# Delivery and learning tracker

**Stage** Local prototype · **Next step** Design email verification and sign-in before linking complaints to accounts

## Resident registration preview

Development reached `0001_accounts_and_teams`. The separate [registration preview](resident-registration.md) exercises `0002_resident_signup` on temporary PostgreSQL. Signup creates unverified residents only. Tests covered simultaneous duplicate requests, salted password hashes, restricted access, rollback and guest use during a signup outage. Existing SQLite complaints remain separate.

Pending work includes persistent signup activation, email verification, login, session management and complaint ownership. Earlier milestones below describe the state at each review.

## Milestones

| Work | Outcome | Evidence |
| --- | --- | --- |
| Repository setup | Initialized main, configured the [official remote](https://github.com/CodeByHassanX/-ResolveAI), checked ignore rules and published the first commit `d0b1235` | [Decision log](decision-log.md) |
| Domain research | Selected NYC 311 and documented counterevidence. No primary interviews | [Problem notes](problem-validation-notes.md) and [interview plan](stakeholder-interview-plan.md) |
| Data feasibility | Mapped API fields, checked 20 records and reconciled 31 daily totals for 3,693 January requests | [Sample results](sample-inspection-results.md) and [extraction](january-extraction-guide.md) |
| Research application | Built the dashboard, local review log and median comparison. Verified Docker and one manual n8n execution | [Research specification](prototype-specification.md) and [runbook](runbook.md) |
| Complaint demo | Verified submission, tracking, staff updates, team changes, filtering and persistent history | [Walkthrough results](prototype-test-results.md) |
| Responsive interface | Tested separate resident screens and the staff dashboard on desktop and narrow screens | [Interface review](interface-redesign.md) |
| Lahore pilot | Tested a complete report, unclear location, repeated reports, category mismatch and staff reopening | [Scenario evidence](lahore-pilot-acceptance-results.md) |
| Resident review request | Verified both decisions, retries, reopening, history and concurrent writes. Review added checks for private codes, delayed saves and failed queue refreshes | [Requirements and results](problem-still-exists-requirements.md) |
| English and Urdu | Tested switching during entry, both review outcomes and RTL layouts on desktop and a 320-pixel viewport. 34 Python and 20 JavaScript tests passed | [Language checks](interface-redesign.md#english-and-urdu) |
| Staff analytics | Verified global counts, a seven-day UTC trend, open team workload, filtering and locking. Desktop English and 320-pixel Urdu browser checks used isolated fixtures. Review added protection against outdated responses and clarified Urdu date headings. 36 Python and 25 JavaScript tests passed | [Metric definitions](demo-complaint-workflow.md#complaint-overview) |
| Application structure | Separated Next.js pages and FastAPI endpoints with independent builds and tests. Passed 37 backend checks and 25 frontend checks. The isolated Edge workflow covers submission, Urdu tracking and staff locking | [Architecture](architecture.md#service-boundary) |
| Next.js visual redesign | Added shared navigation, a Lahore illustration, Tailwind CSS and shadcn/ui buttons and cards. Tested the English and Urdu workflows at 1440 and 375 pixels in Edge | [Browser checks](interface-redesign.md#responsive-workflow-tests) |
| Authentication and permissions | Reviewed guest and registered reporting rules. Clarified account changes, guest privacy on shared devices and staff access. Documented 24 planned acceptance scenarios. Implementation and testing remain pending | [Access requirements](authentication-and-access-requirements.md) |
| PostgreSQL design | Reviewed 15 proposed portal tables and the SQLite archive mapping. Clarified event ordering, pending reviews and rollback. Approval and migration testing remain pending | [Database design](database-design.md) |
| SQLite inventory and backup | Rechecked both backups against the manifest and restored each in memory. At capture, Docker had two complaints in review, one unassigned and no pending disputes. Native complaint store empty. No migration performed | [Inventory and verification](sqlite-backup-inventory.md) |
| PostgreSQL development | Reviewed the isolated Docker setup. Credential recovery safeguards, isolation, SQLAlchemy, Psycopg and Alembic checks passed after restart. Zero application tables or revisions. Both SQLite reports remained trackable | [Development setup](../postgres-dev/README.md) |
| Account and team models | Eleven PostgreSQL integration tests passed with temporary tables. No permanent user tables or Alembic revisions. SQLite remains separate | [Model checks](../postgres-dev/README.md#test-the-account-and-team-models) |
| PostgreSQL permissions | Verified separate migrator, app and developer logins. Denied thirteen unauthorized app operations. Checked credential isolation and startup safeguards. No migration or permanent test tables | [Permission checks](../postgres-dev/README.md#database-permissions) |
| Table and column permissions | Reviewed proposed grants and protected fields for four tables. Seven API scenarios remain planned | [Permission proposal](database-permissions.md) |
| Disposable PostgreSQL tests | DB-01 through DB-05 passed on PostgreSQL 17.12. Verified container removal. No migration or persistent table grants | [Results](database-permissions.md#disposable-test-results) and [rerun instructions](../postgres-dev/README.md#test-the-four-proposed-tables) |

## Inactive team permissions

All 12 [workflow scenarios](inactive-team-permissions.md#acceptance-scenarios) passed on disposable PostgreSQL 17.12, including both orders of a concurrent handoff and deactivation. Review added checks for claim history, invalid requests and outdated complaint versions. These [isolated results](inactive-team-permissions.md#test-results-and-limits) are separate from the earlier migration checks. Authenticated API and browser acceptance remain pending.

## First migration review

On 21 December 2026 both [private SQLite backups](sqlite-backup-inventory.md#recovery-rehearsal-on-21-december-2026) restored in memory and matched the current sources. The [PostgreSQL preflight](first-migration-plan.md#development-readiness-and-checks) confirmed an empty target and the expected pending revision. The read-only checker accepted the correct first revision and rejected six incorrect states in a disposable rehearsal. The subsequent development upgrade reached `0001_accounts_and_teams`. Signup remains isolated in the preview.

The [first migration plan](first-migration-plan.md) covers table order, role seeds, grants and a disposable rollback rehearsal. Revision `0001_accounts_and_teams` passed all 19 tests covering readiness, fresh upgrade and rollback in disposable PostgreSQL only. It seeds three roles and no teams. The pilot allows backend visibility of inactive team names for administration and history.

## Open work

- Plan session revocation, new membership grants, invitation cancellation and audit reason codes in the authenticated application. Repeat IT-01 through IT-12 through FastAPI and the English and Urdu interface.
- Confirm [proposed grants](database-permissions.md#initial-grants-for-resolveai_app) and profile fields. Obtain approval before any persistent application. Define how to verify the acting user before enabling protected operations. API scenarios depend on future authentication and endpoints.
- Preserve the [assignment history gaps](sqlite-backup-inventory.md#complaint-inventory) in rehearsal data. Repeat the backup and restore check after writes are paused.
- Agree on the [migration and continuity plan](database-design.md#sqlite-migration-strategy) for open complaints and pending reviews. Obtain approval before implementation and rehearse migration and rollback with fictional records before cutover.
- Resolve the [open access decisions](authentication-and-access-requirements.md#decisions-needed-before-implementation) before implementation. Check that users understand guest codes cannot be recovered, set lookup limits and agree on access to older complaints.
- Observe local readers using both sides of the dispute workflow. Record how each person would interpret a declined request.
- Check the existing demo with local readers before finalizing Urdu labels and layout.
- Validate stakeholder demand, service ownership and data permissions before considering real-world use. See the [roadmap](roadmap.md).

## Learning evidence

The implementation and documentation were developed with AI assistance. Technical checks demonstrate software behavior. Individual understanding requires a separate explanation or exercise.

| Concept | Status | Evidence | Next practice |
| --- | --- | --- | --- |
| Local Git versus GitHub remote | Basic understanding demonstrated | Learner correctly explained that offline commits are local and appear on GitHub only after a successful push | Explain whether adding origin uploads files |
| Working tree, staging and commits | Not assessed | No learner response yet | Inspect git status and explain each state |
| Branches and main | Not assessed | No learner response yet | Explain why main was explicitly selected |
| Ignore rules and secrets | Not assessed | No learner response yet | Explain why ignored files may still be tracked |
| Validated requirements versus hypotheses | Not assessed | No learner response yet | Identify one unvalidated README claim |

No weak concepts have been identified yet. Local Git versus GitHub has been assessed at a basic level; remaining concepts await responses. Generated documentation is not evidence of learner mastery.

## Evaluation record

| Phase | Attempt | Score / 100 | Evidence | Improvements | Review status |
| --- | --- | --- | --- | --- | --- |
| 1 | Initial | Pending (85 points awarded; 15 unassessed) | Setup/push 20/20; README 30/30; structure/ignore rules 15/15; tracking 20/20 | Learner explanation worth 15 points pending | Technical review passed; learning review pending |

Cumulative score: not available. Once reviewed, report the arithmetic mean of the latest reviewed score for each completed phase. Unreviewed phases do not count as zero.

Phase 1 rubric: Git setup and remote push 20; README clarity and honest scope 30; structure and ignore rules 15; tracking records 20; learner explanation 15. Target: 80/100 with required files, reviewed publication, and any credential exposure resolved. Initial publication is complete; Phase 1 remains pending the learner review.

## Revision notes

- Git records local history; GitHub hosts a remote repository.
- Adding a remote saves an address; it does not upload files.
- Staging selects content for the next commit; a commit records that snapshot locally.
- Push transfers local commits to a remote branch.
- Ignore rules do not remove files already tracked by Git.
- A candidate feature needs stakeholder evidence before becoming an approved requirement.

## Next learning exercise

Explain what happens if two staff members open the same report and one changes the team before the other saves a status. Use the [architecture guide](architecture.md) to identify which update succeeds and how to recover.

---

[Documentation index](README.md) · [Project overview](../README.md)
