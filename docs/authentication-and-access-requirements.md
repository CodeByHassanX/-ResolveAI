# ResolveAI authentication and role-based access

**Status** Reviewed draft · **Scope** Fictional complaint pilot · **Implementation** Not started. Product decisions remain open.

Authentication answers “Who is signed in?” Authorization answers “What may that person do with this complaint?” A role sets the permitted actions. Ownership and team membership determine which records those actions apply to.

## Current behavior and proposed change

Today, a [private tracking number](demo-complaint-workflow.md) gives its holder access to a report. Staff share a key and see the full queue. The [resident review workflow](problem-still-exists-requirements.md) also uses the tracking number. Neither credential identifies an individual operator.

Everything below is a proposal. These rules have not been validated with residents, staff or a government agency. They apply only to the complaint portal. The separate NYC research data, research notes and n8n workflow gain no new access through these roles.

## Example journey

A resident signs in, reports missed waste collection and receives a tracking number. The report starts unassigned. A member of the Waste Collection Demo Team sees a short summary in the unassigned queue and claims it for that team. The team can now read the details and post updates. The resident sees the resident-facing timeline. An administrator can manage the team and see workload totals without reading the complaint.

## Proposed permissions

Assume one role per account and one active team per staff member for the pilot. Staff without an active team cannot access intake, reports or analytics. Visitors can use the home page, language switcher, registration, sign-in and recovery screens. They cannot see or submit complaints under this proposal.

| Action | Resident | Staff | Administrator |
| --- | --- | --- | --- |
| Create a complaint | For own account | No | No |
| List and read full reports | Own reports only | Current team only | No |
| Read resident-visible history | Own reports only | Current team only | No |
| See unassigned reports | Own reports only | Limited intake summary | Counts only |
| Claim an unassigned report | No | For own team | No |
| Reassign or release a report | No | From own team, with reason | No |
| Change status with a resident-visible update | No | Current team, with explanation | No |
| Request review of a resolution | Own eligible report | No | No |
| Decide a pending resolution review | No | Current team, with explanation | No |
| View workload analytics | No | Own team only | All teams, aggregate counts |
| Invite staff or administrators, manage roles and teams, disable accounts | No | No | Yes, subject to safeguards |
| Review access and account audit events | No | No | Yes, restricted metadata |
| Rewrite or erase complaint history | No | No | No |

Resident-visible notes and reasons can be read by the reporting resident and authorized staff. There is no public complaint directory. Administrators manage access. They do not automatically inherit staff powers.

## Account and session requirements

| ID | Proposed rule |
| --- | --- |
| AUTH-01 | Allow self-registration only as a resident. Proposed sign-in uses verified email and password. Require no CNIC, exact address or phone number for registration. Use fictional identities and a private test inbox in the local demo. |
| AUTH-02 | A designated project owner creates the first administrator through a controlled setup step. Staff and subsequent administrators need a verified identity and an invitation bound to the intended address, role and applicable team. Invitations expire, can be revoked and work only once. Require a second sign-in factor for both staff and administrators before granting privileged access. Never accept a role chosen on a public form. |
| AUTH-03 | Limit repeated sign-in, registration and recovery attempts. Use generic failure or recovery messages that do not reveal registered addresses. Store only salted password hashes using a maintained authentication library. |
| AUTH-04 | Recovery uses a single-use, expiring link delivered to the verified address. A password reset invalidates prior sessions. Account recovery must not bypass a required second factor. Define a separate verified recovery process for lost factors before rollout. |
| AUTH-05 | Issue a fresh session at sign-in. Use HTTP-only cookies with appropriate same-site and secure transport settings, HTTPS outside loopback development, and protection against cross-site writes. Enforce idle and absolute expiry on the server. |
| AUTH-06 | Sign-out invalidates the current session and clears protected content, including when returning with Back. Disabling an account or changing its role or team invalidates existing sessions. On expiry, require sign-in again before any protected read or write. |
| AUTH-07 | Require fresh authentication for privileged invitations, role or team changes and account suspension. Block self-promotion, changes to an administrator’s own privileges and any action that would leave no active administrator, including simultaneous changes. Admins cannot view passwords, sign in as another user or assume ownership of their reports. |

## Complaint access and accountability

- **ACCESS-01 — Server enforcement.** FastAPI checks the active account, allowed action and record scope on every request. Deny unspecified access. Ignore client claims of ownership or team membership. Apply the same rules to lists, searches, filters, pagination totals, pending counts, charts and individual records. Hide unrelated controls in the interface.
- **ACCESS-02 — Ownership.** Set the owner from the signed-in account at creation. A tracking number helps locate a report within that account. It cannot grant access by itself. A resident can still find a report in **My complaints** after losing the number. Return the same unavailable response for missing and out-of-scope report IDs.
- **ACCESS-03 — Intake.** Show eligible staff only the category, fictional area, submission time, pending-review flag and an internal reference for unassigned items. Exclude tracking numbers, free text and resident details. Claiming requires a reason and assigns the item to the signed-in staff member’s team. If two staff members claim it at once, reject the later change and refresh the queue.
- **ACCESS-04 — Handoffs.** Recheck team access and record version when saving. After reassignment, reject further reads and writes from the former team. Clear stale details on the next refresh or denied request. Previously displayed information cannot be recalled. The receiving team inherits the existing timeline and pending review. Release returns the item to limited intake without cancelling a pending review. Only the current assigned team can decide a review. Unassigned items must be claimed first. Prevent removal of a team that still owns reports until they are transferred.
- **ACCESS-05 — History.** Preserve existing status transitions, assignment reasons and the [one-request-per-eligible-resolution rule](problem-still-exists-requirements.md). While a review is pending, block ordinary status changes. Reopening through the decision sets the status to **In review**. Keeping it resolved records the decision without adding a duplicate status event. Disabling an account preserves its past activity.
- **ACCESS-06 — Audit.** Record who did what, when, to which internal ID and with what outcome for sign-in events, denials, account changes, assignments, status changes and review decisions. Restrict the log to authorized administrators. Exclude passwords, tokens, staff keys, tracking numbers and complaint text. Keep internal actor identifiers and contact details out of resident timelines.
- **ACCESS-07 — Language and accessibility.** Provide English and right-to-left Urdu for account screens, errors, expiry notices and permission messages. Keep email addresses and tracking numbers readable left to right. Support keyboard navigation and mobile widths. Switching languages must preserve form state without writing passwords or session tokens to local storage or session storage.

### Queue and workload rules

These proposed rules replace the demo’s global staff totals only after migration.

- The staff queue combines the current team’s reports and limited unassigned summaries. **Pending review requests** counts pending items across that visible queue before filters. Combining it with **Unassigned only** returns just unclaimed pending items. Search must never match hidden fields.
- Staff workload charts count only reports currently assigned to their team. The queue can therefore show more items than the charts. Administrators see aggregate counts, including a separate unassigned total, without links to individual complaints.
- Do not transfer reports to inactive or unstaffed teams. If the last member is suspended, revoke access immediately, preserve the assignments and alert administrators using team-level counts. An administrator can restore coverage by assigning an eligible replacement without opening the reports.

## Transition from the current demo

Keep the current demo unchanged until a migration is approved. Preserve old tracking numbers and history. Never link old reports to a new account using a tracking number alone. Proposed default is to keep unowned legacy reports in an isolated demo archive, with no account access until an ownership process is approved. Retire shared-key access for account-protected routes at cutover. Do not leave the old tracking endpoint as an alternative way to read account-owned reports.

## Acceptance scenarios for future implementation

These are planned checks, not test results. Use temporary accounts and fictional reports.

| ID | Check | Expected result |
| --- | --- | --- |
| T1 | Register with a forged administrator role and call staff endpoints directly | No elevated permissions or queue data |
| T2 | Resident B enters resident A’s valid number or requests review using A’s record ID | No report details, existence confirmation or history change |
| T3 | Two teams claim the same report, then the winning team transfers it | One claim succeeds. The previous team cannot read or save from a stale tab. Counts reflect the transfer |
| T4 | The owner disputes an eligible Lahore resolution twice | One pending review. Only the currently assigned team can decide. Earlier history remains visible |
| T5 | An administrator opens a report directly, tries to change its status or disables the last administrator | Each action is denied and recorded |
| T6 | Sign out, press Back, reuse a reset link, or retry a request after account suspension | Protected content stays hidden and invalid credentials fail |
| T7 | Complete the workflow on desktop and mobile in English and Urdu | Same permissions, readable codes and accessible errors in both languages |
| T8 | Try a legacy tracking number and the old shared key against account-protected records | Neither grants access. Historic records remain intact |
| T9 | Release a report with a pending review and combine both filters | The summary shows the pending flag without the explanation. No team can decide until it claims the report. The request survives the handoff |
| T10 | Change a staff member’s team while they have a report open | The prior session stops working. After sign-in, reports and charts from the old team are unavailable |
| T11 | Try to reuse a privileged invitation, change its role or skip the second factor | No privileged access is granted |
| T12 | Suspend the last member of a team with assigned complaints | Sessions are revoked, assignments remain and administrators can restore coverage without seeing complaint text |
| T13 | Search intake for a term found only in a hidden description | Results, totals and page counts reveal no match from that field |
| T14 | The owner loses their number and a different resident knows it | The owner finds the report in **My complaints**. The other resident cannot read it or claim ownership |

## Decisions needed before implementation

1. **Resident access.** Require an account for new reports, or keep a guest route for people without email? Validate the choice with prospective users and agree on a legacy-record policy.
2. **Team responsibility.** Can all staff see limited intake and claim reports, or should a designated dispatcher route them? Confirm who handles disputed transfers and unstaffed teams.
3. **Administration.** Confirm who approves privileged invitations, whether staff can hold multiple roles and whether administrators ever need exceptional case access.
4. **Security and privacy.** Agree on recovery channels, second-factor options, timeout values, attempt limits, audit retention and deletion procedures before handling real identities.

## Design references

These sources inform the proposed safeguards. The role boundaries and pilot decisions are project proposals.

- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) covers least privilege and per-request checks.
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) covers sign-in, additional factors and error handling.
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) covers session renewal, expiry and invalidation.
- [OWASP Forgot Password Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html) covers recovery messages and reset links.
