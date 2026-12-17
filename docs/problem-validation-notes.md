# NYC 311 problem hypothesis and counterevidence

Review date: 2026-12-16. Method: secondary research of official NYC documentation. Domain selection is approved by the project owner; unmet needs and implementation requirements are not validated. This review excluded interviews, direct observation, live requests and data profiling.

Follow-up: the project owner confirmed no stakeholder access. See [official oversight and workflow findings](official-oversight-and-workflow-findings.md) for audit evidence, agency responses and an official account of existing staff tools. These findings narrow the research direction without validating a current agency-specific problem.

## Sources and review limitations

- **S1 — [Service Request Status](https://portal.311.nyc.gov/article/?kanumber=KA-01066):** the official search-indexed article extract was reviewed earlier in this session. A fresh full-page retrieval failed during this review. A direct-read fallback did not execute because automatic permission approval timed out. Claims attributed to S1 below rely on that earlier extract, not a fresh retrieval.
- **S2 — [Resolution Satisfaction](https://www.nyc.gov/site/311reporting/311-reports/resolution-satisfaction.page):** page text retrieved and reviewed during this task. The embedded dashboard and its About tab were not inspected; no dashboard values or survey response rates are claimed.
- **S3 — [Service Requests](https://portal.311.nyc.gov/article/?kanumber=KA-03116):** article text retrieved and reviewed during this task. The tool returned a read-only page representation; live account and lookup functionality were not tested.

Published descriptions establish documented capabilities, not measured reliability, usability or performance. Retrieval difficulties in this research environment are not evidence that NYC services are unavailable to users.

## Evidence table

| Question | Published fact and source | What remains unknown |
| --- | --- | --- |
| How can a requester check progress? | S1 describes Service Request Lookup for most requests, with exceptions and alternate agency systems. S3 describes email/text updates and subscriptions. | Actual user success, accessibility, update usefulness and freshness for the eventual request type; internal staff queue capabilities. |
| How is satisfaction assessed after closure? | S2 describes surveys about agency handling after closure, with results shared with agencies and published in a dashboard. S3 says offers use supplied contact information; anonymous requests do not receive offers. | Participation, nonresponse bias, question wording, representativeness and whether survey records can be linked to the selected public extract. |
| Can agency staff identify requests needing review efficiently? | **Not established.** These resident-facing and reporting pages do not measure internal queue-review effectiveness. | Staff tools, decision rules, review time, missed cases, workflow ownership and actionable information gaps. |
| Does closed mean the reported condition was fixed? | S3 explicitly contemplates a closed request whose issue remains unresolved and advises refiling. | Agency-specific closure reasons, satisfactory outcomes and whether the public fields distinguish these cases. |
| Can one age threshold define lateness? | S3 describes response expectations associated with request types and links SLA information. | Applicable commitments, event meanings, exceptions and whether available timestamps can measure them. No universal threshold is justified. |

## Facts versus interpretations and assumptions

**Documented facts:** status communication, response-expectation information and satisfaction reporting already exist as described above. We must compare any proposed capability with existing services.

**Research interpretation:** requester-facing status lookup and management satisfaction reporting answer different questions from internal queue review. This distinction helps define what to investigate; it does not prove a tooling gap.

**Unvalidated assumptions:** a particular agency has inadequate queue visibility; missing visibility affects decisions; request age helps prioritize review; published data contains the needed signals; a separate tool would provide enough benefit to justify extra work. None is a confirmed requirement.

## Revised hypothesis — unvalidated

Within a receiving agency that is yet to be selected, supervisors may have difficulty identifying a specific class of open service requests that need human review using their existing tools and documented rules. If such a gap is demonstrated, a transparent, read-only review queue may improve identification accuracy or review time compared with the current process. Neither the gap nor the proposed benefit is established, and request age alone will not define urgency, lateness or priority.

## Disconfirming evidence

Reject or narrow the visibility-gap hypothesis if observed workflows and recent case walkthroughs show that current tools already surface the relevant requests accurately and promptly. If staff can identify requests but cannot act because of capacity or other dependencies, do not claim that a visibility tool addresses those delays. Reject or revise the proposed tool if a later comparison shows no useful gain, unacceptable added workload or inappropriate review flags against agreed acceptance criteria. Agree success criteria with the relevant users before testing; no numeric targets have been invented. A single walkthrough is exploratory evidence, not proof that a finding applies to every request type or agency.

## Next validation step

Use the [stakeholder interview plan](stakeholder-interview-plan.md) to investigate one agency workflow: ask a supervisor to walk through a recent queue review, explain what required action, and show what the current process handled well or poorly using sanitized examples. Record observations, recalled examples, opinions and counterevidence separately. Confirm field meanings with a suitable data steward before claiming public records can measure the identified gap.

If agency access is unavailable, disclose that limitation and keep the problem as a public-data research hypothesis. Other municipalities can provide comparator evidence, not verified NYC workflow findings. No recruitment, outreach or agency integration has been performed.

---

[Documentation index](README.md) · [Project overview](../README.md)
