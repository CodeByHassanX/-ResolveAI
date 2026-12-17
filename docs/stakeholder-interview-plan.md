# Stakeholder map and interview protocol

Date: 2026-12-16. Domain: municipal non-emergency service-request management using NYC 311, selected by the project owner. No agency partnership, interview, deployment authorization or validated product requirement is claimed.

## Evidence register

These are published descriptions of NYC services, not observations of staff workflows or proof of unmet needs.

| ID | Evidence | Source | Boundary |
| --- | --- | --- | --- |
| E-01 | NYC311 accepts service requests and describes updates by email or text, plus agency response expectations | [NYC311 Service Requests](https://portal.311.nyc.gov/article/?kanumber=KA-03116) | Does not establish staff tooling quality or response performance |
| E-02 | Most requests have a status lookup; some types use other channels or agency systems | [Service Request Status](https://portal.311.nyc.gov/article/?kanumber=KA-01066) | Exceptions exist; do not assume one universal workflow |
| E-03 | NYC311 describes resolution-satisfaction surveys and reporting to agency management and the Mayor's Office | [NYC311 Service Requests](https://portal.311.nyc.gov/article/?kanumber=KA-03116) | Does not prove all requesters participate or establish a link to our dataset |
| E-04 | NYC publishes a satisfaction dashboard for agency handling of closed requests | [Resolution Satisfaction](https://www.nyc.gov/site/311reporting/311-reports/resolution-satisfaction.page) | Existing reporting must be considered before proposing a replacement |
| E-05 | Agency Open Data Coordinators maintain published datasets; the Open Data Team supports publication | [What is Open Data?](https://www.nyc.gov/opendata/get-started/what-is-open-data-) | These are data-publication roles, not necessarily operational product approvers |

## Proposed stakeholder map

Organizational existence is supported where cited; exact responsibilities, influence and access for our chosen agency need confirmation. Interview priority is our research judgment, not an official NYC designation.

| ID | Stakeholder | Evidence versus assumption | What to learn | Proposed priority |
| --- | --- | --- | --- | --- |
| S-01 | Requesters: residents, workers or businesses affected by reported issues | Public request/feedback workflow: E-01–E-04; additional need for ResolveAI is unvalidated | Actual outcome, understandable status, accessibility, repeat contact | First round; include affected users |
| S-02 | NYC311 intake and support staff | Customer support/status channels: E-01–E-02; exact internal handoffs are unverified | Intake, category ambiguity, routing and follow-up | First round where accessible |
| S-03 | Receiving-agency case handlers, inspectors or field staff | Agencies handle requests: E-01–E-04; these specific job roles and permissions are proposed | Work execution, blockers, status updates and closure evidence | First round; agency dependent |
| S-04 | Receiving-agency operations supervisor or service manager | Agency management receives feedback: E-03; queue ownership and decision authority are unverified | Prioritization, existing queue visibility, resource constraints, escalation | First round; provisional primary user |
| S-05 | Agency performance analyst and management sponsor | Agency reporting: E-03–E-04; analyst role and sponsor identity require confirmation | Metric definitions, existing dashboards, business success and acceptance | Second round |
| S-06 | Agency Open Data Coordinator or data steward | Publication role: E-05; access to operational interpretations needs confirmation | Field meanings, freshness, changes and linkage limits | Early data-feasibility consultation |
| S-07 | Agency IT, security, privacy and accessibility reviewers | Proposed governance stakeholders; no named team or sign-off authority verified | Permitted data use, access, audit, integration and inclusive design | Before prototype integration or user testing |

The developer/project owner controls portfolio scope, not NYC operational policy. NYC deployment ownership and approval authority remain unidentified. Community advocates can help reach underrepresented users; they cannot substitute for all resident experiences.

## Interview method

Use a 20–30 minute semi-structured conversation: explain the independent portfolio research, request permission to take notes, ask about recent events, then summarize for correction. Select three to five relevant questions rather than asking every question below. Participation is voluntary; people may skip questions or stop. Do not record without separate consent. Do not collect account details, exact home addresses or private case documents; request sanitized examples. No participant recruitment or messaging has been performed or authorized by this plan.

Begin with: “We are learning how service requests are handled today. We have not decided that a new tool or AI is needed. Please avoid identifying people or sharing confidential records.”

Ask each participant to describe their role, request types handled, current tools and what works well. Use neutral probes: “What happened next?”, “How often?”, “How do you know?”, “Can you describe a recent example?”, and “When does this work without difficulty?” Distinguish examples from estimates.

## Questions by stakeholder

### S-01: Requesters

1. Tell me about the last non-emergency request you submitted, from noticing the issue to the latest outcome.
2. How did you find out what was happening, and what did the updates mean to you?
3. What happened to the underlying issue when the request status changed? What did you do next, if anything?
4. What made submission or follow-up easy or difficult, including language, disability access, phone or internet access? Share only what you are comfortable sharing.

### S-02: Intake and support staff

1. Walk me through a recent request from intake to handoff. Which information and tools did you use?
2. How do you choose a category or destination when the information is unclear? Can you describe a case where no ambiguity arose too?
3. What reasons bring people back for follow-up, and how do you handle those contacts today?
4. Which parts of the current process work well, and which, if any, require extra effort? How could that effort be measured?

### S-03: Agency case handlers or field staff

1. How do you receive and select your next item of work? Walk through a recent example.
2. What, if anything, prevents action on a request, and where is that reason recorded?
3. What must be true before you mark a request closed? Which closure reasons do not mean the reported condition was fixed?
4. How do you distinguish separate reports about the same condition from accidental duplicates? When must reports stay separate?

### S-04: Agency supervisor — recommended starting interview

1. Walk me through how you reviewed yesterday's or your last shift's queue. What decisions did you make, using which tools?
2. Which requests, if any, are difficult to identify or prioritize? Describe the most recent example and a case the current process handled well.
3. What makes a request require review, and where are those rules documented? Ask about specific factors only after the participant has described their own criteria.
4. Tell me about a request that remained open longer than expected. What actions were available, what prevented action, and what information, if any, would have changed the decision?
5. What evidence would demonstrate that a process change helped? What outcome would suggest keeping the current process instead?

### S-05: Analyst or management sponsor

1. Which existing reports support operational decisions, and what questions, if any, can they not answer?
2. How do you define response, closure, satisfactory resolution and timeliness for the request types you oversee?
3. Which measurable outcome would justify a change, and who could approve a limited evaluation? What trade-offs would be unacceptable?

### S-06: Data steward or Open Data Coordinator

1. How should we interpret dates, status values and closure reasons, including missing values, reopened requests and later corrections?
2. How closely does the published extract reflect operational records, and what important workflow history is absent?
3. Which terms, privacy constraints, refresh delays and category changes must a prototype account for? What identifiers, if any, support approved linkage?

### S-07: IT and governance reviewers

1. For an independent prototype, what data and interactions are permitted, and who can authorize access or integration?
2. Which actions must remain under human control, and what access controls and audit records would be required?
3. What security, accessibility, language, retention and failure-recovery criteria would be needed before testing with users?

Only after understanding the existing process, ask: “If a queue summary were useful, how would it fit your work, who would review it, and when should it not be sent?” This tests a possible n8n use case without presenting automation as an established requirement.

## Assumptions to test and disconfirm

| ID | Unvalidated assumption | Evidence to seek | Evidence against it |
| --- | --- | --- | --- |
| H-01 | Staff lack useful queue visibility | Specific recent missed-review cases, workflow observation and tool walkthrough | Existing tools make the relevant cases visible and actionable |
| H-02 | Visibility is a meaningful cause of delay | Cases where missing information changed or blocked a decision, with timing evidence | Delays chiefly reflect capacity, legal constraints or unavoidable dependencies |
| H-03 | Age helps staff choose review cases | Staff explain request-type rules and demonstrate useful age-based review | Age alone produces distracting or inappropriate priorities |
| H-04 | Public data can measure the desired outcome | Steward confirms field meaning and a small sample supports it | Needed events, outcomes or time history are missing |
| H-05 | Another summary would improve work | Current task measurements and a later comparison against existing tools | Duplicate reporting adds work without changing decisions |
| H-06 | Automated assistance is acceptable | Clear boundaries, accountable reviewer and approval process | Human-only rules or governance restrictions preclude the proposed action |

Do not label a request late using a universal cutoff. Validate the applicable request-type commitment and event definition first. Administrative closure and resident satisfaction must remain separate concepts.

## Evidence capture template

For each interview, record: pseudonymous participant ID; role and agency context at an appropriate level; date; consent; question; paraphrased answer; optional consented short quote; recent example; evidence type (opinion, recalled event, observed workflow or approved artifact); related hypothesis; counterevidence; uncertainty; follow-up. A coded ID does not guarantee anonymity: distinctive job roles and case details can identify a person. Keep raw notes and any ID-to-contact mapping outside Git; agree access, retention and deletion arrangements before collecting them. Publish only reviewed, consented, de-identified summaries.

No interviews have been conducted. Interview questions, fictional personas, AI role-play and public documentation must never be labeled interview findings. Store any identifying recruitment/contact records outside version control.

## First validation round and completion gate

Proposed first round: one supervisor, one handler and two requesters, with an intake/support interview and data-steward consultation where access permits. This is purposive exploratory research, not a representative sample. Broaden it when findings conflict or important user groups are absent.

Review findings before finalizing a problem: document existing tools, one concrete affected workflow, evidence for and against each major assumption, unresolved disagreements, a plausible measurable outcome and feasibility limits. Revise or reject the hypothesis if the existing process meets the need. Interviews can support need discovery but do not establish causal business impact by themselves.

If NYC participants are unavailable, document secondary research as such. Interviews with another municipality provide comparator evidence, not verified NYC workflow facts. Do not fabricate primary validation; keep the portfolio problem provisional and disclose access limits.

## Follow-up

The [supervisor scenario](supervisor-interview-scenario.md) illustrates how to test H-01 with a neutral question and record evidence against the hypothesis. No interviews have been conducted.

---

[Documentation index](README.md) · [Project overview](../README.md)
