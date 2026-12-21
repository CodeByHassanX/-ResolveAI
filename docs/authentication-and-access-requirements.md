# ResolveAI authentication and role-based access

**Status** Reviewed draft · **Scope** Fictional complaint pilot · **Implementation** [Resident signup](resident-registration.md) is available in an isolated preview. Verification, login and complaint ownership remain proposed.

Authentication answers “Who is signed in?” Authorization answers “What may that person do with this complaint?” Account roles, ownership and team membership determine access. A guest instead uses a private code for one complaint.

## Current behavior and proposed change

Today, a [private tracking number](demo-complaint-workflow.md) gives its holder access to a report. Staff share a key and see the full queue. The [resident review workflow](problem-still-exists-requirements.md) also uses the tracking number. Neither credential identifies an individual operator.

The project owner has selected both guest and registered reporting for the pilot. The detailed rules below are proposals. These rules have not been validated with residents, staff or a government agency. They apply only to the complaint portal. The separate NYC research data, research notes and n8n workflow gain no new access through these roles.

## Two ways to report

When signed out, offer **Continue as guest** and **Sign in or register** in English and Urdu. Both paths accept the same fictional complaint details, start unassigned and follow the same team, status and review rules. The choice affects how the resident returns to the report.

- **Guest example.** A resident reports missed collection without an account. They save the private code and enter it on **Track a complaint** to see updates for that report.
- **Registered example.** A signed-in resident reports missed collection. The report appears in **My complaints**. Even if they lose the tracking number, they can sign in again to find it.

In either case, eligible staff can claim the report for their team. A team assignment changes who works on a complaint. It never changes how the resident accesses it. Administrators can see workload counts without reading the report.

## Proposed permissions

Guest access is a way to submit and track a complaint, not a role stored on an account. Assume one role per account and one active team per staff member. Staff without an active team cannot access intake, reports or analytics. Staff and administrators must sign in individually for privileged actions.

| Action | Guest | Registered resident | Staff | Administrator |
| --- | --- | --- | --- | --- |
| Create a complaint | Without an account | For own account | No | No |
| List complaints | No | Own account only | Team queue and limited intake | No |
| Read a report and resident-visible history | One report per valid private code | Own account only | Current team only | No |
| See unassigned reports | With matching code | Own reports only | Limited intake summary | Counts only |
| Claim an unassigned report | No | No | For own team | No |
| Reassign or release a report | No | No | From own team, with reason | No |
| Change status with a resident-visible update | No | No | Current team, with explanation | No |
| Request review of a resolution | Eligible report with matching code | Own eligible report | No | No |
| Decide a pending resolution review | No | No | Current team, with explanation | No |
| View workload analytics | No | No | Own team only | All teams, aggregate counts |
| Invite staff or administrators, manage roles and teams, disable accounts | No | No | No | Yes, subject to safeguards |
| Review access and account audit events | No | No | No | Yes, restricted metadata |
| Rewrite or erase complaint history | No | No | No | No |

There is no public complaint directory. Administrators manage access without inheriting staff powers.

## Resident access rules

| ID | Proposed rule |
| --- | --- |
| RES-01 | A guest needs no email, phone number, CNIC or password. Issue a unique, unpredictable private tracking code after submission. Explain that anyone with the code can read that report and request an eligible review. Ask the guest to save it privately. |
| RES-02 | A guest code grants access only to its matching guest report and resident-visible timeline. Check it again for every protected guest action. Never expose other reports, account details, internal notes or staff controls. |
| RES-03 | A lost guest code has no recovery route in this pilot. Do not disclose it or locate reports for a guest using a name, address or description. Explain this limitation before submission. |
| RES-04 | A signed-in resident submits to their own account. Show the destination before submission. To submit as a guest, sign out first. If a session expires, require the original account to sign in again and confirm submission. Never silently switch to guest submission. If a different account signs in, clear the previous draft and require a new report. |
| RES-05 | Registering later does not attach guest reports to an account. A guest code cannot transfer ownership or unlock a registered report. A registered tracking number is a reference only. If a signed-in resident needs to look up a guest report, direct them to sign out and use the guest path. Never merge the two histories. |
| RES-06 | Both paths support **Problem still exists** for eligible Lahore waste reports. Require either the matching guest code or the signed-in owner, as appropriate. Allow one request per resolution across retries. Only the currently assigned team can decide it. |
| RES-07 | Limit repeated submissions and code guesses. Keep private codes out of URLs, logs, analytics and persistent browser storage. Offer **Clear** on the receipt and tracking screens. Clear the code, report, timeline and unsent review text. Ignore late responses after clearing or starting another lookup. Returning with Back must not restore cleared content. Clearing the screen does not delete a complaint, cancel a saved request or invalidate the code. |

### What each identifier permits

| Identifier | Purpose | Limit |
| --- | --- | --- |
| Private guest code | Lets its holder track one guest report and request an eligible review | Show it on the guest receipt. Never return it in staff queues, case details, admin views or audit logs |
| Registered tracking number | Helps the signed-in owner locate an account report | The number alone grants no access |
| Internal case reference | Lets authorized staff identify either kind of complaint | Never use it as a guest code or proof of account ownership |

Staff use the internal reference for case actions. Earlier workflow documents describe the shared-key demo. For the proposed account system, use the access rules here while retaining the existing eligibility, history and retry rules.

## Account and session requirements

| ID | Proposed rule |
| --- | --- |
| AUTH-01 | Registration is optional for residents. Self-registration creates only a resident account. Proposed sign-in uses verified email and password. Require no CNIC, exact address or phone number for registration. Use fictional identities and a private test inbox in the local demo. |
| AUTH-02 | A designated project owner creates the first administrator through a controlled setup step. Staff and subsequent administrators need a verified identity and an invitation bound to the intended address, role and applicable team. Invitations expire, can be revoked and work only once. Require a second sign-in factor for both staff and administrators before granting privileged access. Never accept a role chosen on a public form. |
| AUTH-03 | Limit repeated sign-in, registration and recovery attempts. Use generic failure or recovery messages that do not reveal registered addresses. Store only salted password hashes using a maintained authentication library. |
| AUTH-04 | Recovery uses a single-use, expiring link delivered to the verified address. A password reset invalidates prior sessions. Account recovery must not bypass a required second factor. Define a separate verified recovery process for lost factors before rollout. |
| AUTH-05 | Issue a fresh session at sign-in. Use HTTP-only cookies with appropriate same-site and secure transport settings, HTTPS outside loopback development, and protection against cross-site writes. Enforce idle and absolute expiry on the server. |
| AUTH-06 | Sign-out invalidates the current session and clears protected content, including when returning with Back. Disabling an account or changing its role or team invalidates existing sessions. On expiry, require sign-in again before any account-protected read or write. |
| AUTH-07 | Require fresh authentication for privileged invitations, role or team changes and account suspension. Block self-promotion, changes to an administrator’s own privileges and any action that would leave no active administrator, including simultaneous changes. Admins cannot view passwords, sign in as another user or assume ownership of their reports. |

## Complaint access and accountability

- **ACCESS-01 — Server enforcement.** FastAPI checks the access path, allowed action and record scope on every request. Require account permissions for account and staff actions. Accept a guest code only for a matching guest lookup or eligible guest review request. Never fall back to another access path after a denial. Deny unspecified access. Ignore client claims of ownership or team membership. Apply the same rules to lists, searches, filters, pagination totals, pending counts, charts and individual records. Hide unrelated controls in the interface.
- **ACCESS-02 — Ownership.** Store each new report as either guest or account-owned. Derive the owner from the signed-in session for account reports. Guest reports have no account owner. Return the same unavailable response for unknown codes, mismatched codes and out-of-scope reports.
- **ACCESS-03 — Intake.** Show eligible staff only the category, fictional area, submission time, pending-review flag and an internal reference for unassigned items. Exclude guest codes, tracking numbers, free text and resident details. Claiming requires a reason and assigns the item to the signed-in staff member’s team. If two staff members claim it at once, reject the later change and refresh the queue.
- **ACCESS-04 — Handoffs.** Recheck team access and record version when saving. After reassignment, reject further reads and writes from the former team. Clear stale details on the next refresh or denied request. Previously displayed information cannot be recalled. The receiving team inherits the existing timeline and pending review. Release returns the item to limited intake without cancelling a pending review. Only the current assigned team can decide a review. Unassigned items must be claimed first. Prevent removal of a team that still owns reports until they are transferred.
- **ACCESS-05 — History.** Preserve existing status transitions, assignment reasons and the [one-request-per-eligible-resolution rule](problem-still-exists-requirements.md). While a review is pending, block ordinary status changes. Reopening through the decision sets the status to **In review**. Keeping it resolved records the decision without adding a duplicate status event. Disabling an account preserves its past activity.
- **ACCESS-06 — Audit.** Record who did what, when, to which internal ID and with what outcome for sign-in events, denials, account changes, assignments, status changes and review decisions. For guest activity, record the actor as guest without inferring a verified identity. Restrict the log to authorized administrators. Exclude passwords, tokens, staff keys, guest codes, tracking numbers and complaint text. Keep internal actor identifiers and contact details out of resident timelines.
- **ACCESS-07 — Language and accessibility.** Provide English and right-to-left Urdu for guest and account screens, errors, expiry notices and permission messages. Keep guest codes, email addresses and tracking numbers readable left to right. Support keyboard navigation and mobile widths. Switching languages must preserve form state without writing private codes, passwords or session tokens to local storage or session storage.

### Queue and workload rules

These proposed rules replace the demo’s global staff totals only after migration.

- The staff queue combines the current team’s reports and limited unassigned summaries. **Pending review requests** counts pending items across that visible queue before filters. Combining it with **Unassigned only** returns just unclaimed pending items. Search must never match hidden fields.
- Staff workload charts count only reports currently assigned to their team. The queue can therefore show more items than the charts. Administrators see aggregate counts, including a separate unassigned total, without links to individual complaints.
- Do not transfer reports to inactive or unstaffed teams. If the last member is suspended, revoke access immediately, preserve the assignments and alert administrators using team-level counts. An administrator can restore coverage by assigning an eligible replacement without opening the reports.

## Transition from the current demo

Keep the current demo unchanged until a migration is approved. Preserve old tracking numbers and history. Treat pre-migration reports as legacy records, separate from both new paths. Do not automatically convert them to guest reports. Never link old reports to a new account using a tracking number alone. Proposed default is to keep unowned legacy reports in an isolated demo archive, outside both new lookup paths until a legacy access policy is approved. Retire shared-key access for account-protected routes at cutover. Do not allow legacy tracking or review routes to bypass the new access checks for either kind of report.

## Acceptance scenarios for future implementation

These are planned checks, not test results. Use temporary accounts and fictional reports.

| ID | Check | Expected result |
| --- | --- | --- |
| T1 | Register with a forged administrator role and call staff endpoints directly | No elevated permissions or queue data |
| T2 | Resident B enters registered resident A’s valid number or requests review using A’s record ID | No report details, existence confirmation or history change |
| T3 | Two teams claim the same report, then the winning team transfers it | One claim succeeds. The previous team cannot read or save from a stale tab. Counts reflect the transfer |
| T4 | The owner disputes an eligible Lahore resolution twice | One pending review. Only the currently assigned team can decide. Earlier history remains visible |
| T5 | An administrator opens a report directly, tries to change its status or disables the last administrator | Each action is denied and recorded |
| T6 | Sign out, press Back, reuse a reset link, or retry a request after account suspension | Protected content stays hidden and invalid credentials fail |
| T7 | Complete the workflow on desktop and mobile in English and Urdu | Same permissions, readable codes and accessible errors in both languages |
| T8 | Try legacy credentials and routes against both guest and account reports | No access or changes. Historic records remain intact |
| T9 | Release a report with a pending review and combine both filters | The summary shows the pending flag without the explanation. No team can decide until it claims the report. The request survives the handoff |
| T10 | Change a staff member’s team while they have a report open | The prior session stops working. After sign-in, reports and charts from the old team are unavailable |
| T11 | Try to reuse a privileged invitation, change its role or skip the second factor | No privileged access is granted |
| T12 | Suspend the last member of a team with assigned complaints | Sessions are revoked, assignments remain and administrators can restore coverage without seeing complaint text |
| T13 | Search intake for a term found only in a hidden description | Results, totals and page counts reveal no match from that field |
| T14 | A registered owner loses their number and a different resident knows it | The owner finds the report in **My complaints**. The other resident cannot read it or claim ownership |
| T15 | Submit two reports as a guest without providing contact details | Two distinct private codes. Each opens only its matching report. Neither lists other complaints |
| T16 | Lose a guest code, register later and check **My complaints** | No recovery by personal details or automatic linking. The new account has no guest history |
| T17 | Use a registered report number on the guest screen or pair a guest code with a different report ID | No details, existence confirmation or changes |
| T18 | Retry an eligible guest review and try to decide it as the guest | Only one pending request. Status remains resolved until authorized staff decide |
| T19 | Let the account session expire during submission | No guest record is created. The original account must sign in and confirm before saving |
| T20 | Switch languages and clear a guest lookup on a shared phone | Codes stay readable left to right. Clearing removes the input and result. No private code appears in URLs or browser storage |
| T21 | Sign in as a different resident after a submission session expires | The new user cannot see or submit the previous draft. No complaint is created automatically |
| T22 | Clear a guest lookup while it is loading, then wait for the response and press Back | No code, report or review draft returns. A fresh lookup with the saved code still works |
| T23 | Assign a guest report to a team and inspect the staff view and audit event | Staff can act using the internal reference. Neither view exposes the guest code. The reference alone fails on the guest screen |
| T24 | Sign in after a guest submission and try to open it through **My complaints** | No guest report appears. After signing out, the original guest code still opens only that report |

## Decisions needed before implementation

1. **Guest safeguards.** Both reporting paths are in scope. Confirm the lost-code warning with prospective users, agree on limits for repeated submissions and lookups, and decide how older reports should remain accessible.
2. **Team responsibility.** Can all staff see limited intake and claim reports, or should a designated dispatcher route them? Confirm who handles disputed transfers and unstaffed teams.
3. **Administration.** Confirm who approves privileged invitations, whether staff can hold multiple roles and whether administrators ever need exceptional case access.
4. **Security and privacy.** Agree on recovery channels, second-factor options, timeout values, attempt limits, audit retention and deletion procedures before handling real identities.

## Design references

These sources inform the proposed safeguards. The role boundaries and pilot decisions are project proposals.

- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) covers least privilege and per-request checks.
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) covers sign-in, additional factors and error handling.
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) covers session renewal, expiry and invalidation.
- [OWASP Forgot Password Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html) covers recovery messages and reset links.
