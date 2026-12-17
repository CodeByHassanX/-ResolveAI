# Project roadmap

ResolveAI has a working local prototype and an exploratory analysis of NYC 311 data. The next step is to evaluate how easily residents and staff can use the review workflow. The [phase register](phase-delivery-status.md) retains the original 25-phase plan and records the evidence for each phase.

## Delivered locally

| Milestone | Evidence |
| --- | --- |
| Research and scope | [Domain comparison](domain-recommendation.md), [oversight findings](official-oversight-and-workflow-findings.md) and [field mapping](data-evidence-mapping.md) |
| Reproducible analysis | [Bounded extraction](january-extraction-guide.md), [exploratory baselines](prototype-specification.md) and a dashboard with local annotations |
| Complaint management | [Resident and staff workflow](demo-complaint-workflow.md) with tracking, team assignment, version checks and history |
| Lahore adaptation | [Five fictional scenarios](lahore-pilot-acceptance-results.md) tested through the local interface |

## Next decisions

1. **Review disputed resolutions.** Walk through the [resident request workflow](problem-still-exists-requirements.md). Decide whether one request per resolution is appropriate and how to explain a decision to keep a report resolved. Record disagreements before revising the rules.
2. **Check usability.** Ask local readers to try the [Lahore demo](lahore-demo-guide.md) with fictional inputs. Record confusing steps, assistance required and whether they can find a past resolution. Review draft Urdu labels and reading direction separately.
3. **Validate the service problem.** Compare the proposed workflow with existing channels. Seek evidence of a specific unmet need, identify who experiences it and define a measurable outcome. Narrow or stop the pilot if existing services already meet that need.

## Conditions for expansion

| Direction | Evidence needed before proceeding |
| --- | --- |
| Prediction or language models | A validated decision, usable labels, permitted data and an evaluation against a simple baseline |
| Retrieval or agents | Approved sources, representative questions, failure tests and explicit human control over actions |
| External automation | Authorized process, permissions, retry and failure handling, and a responsible operator |
| Public deployment | Identity and access controls, privacy and retention review, security testing, recovery exercises and service ownership |

The [progress tracker](progress-tracker.md) separates technical delivery from learning assessments. No delivery dates have been set.

---

[Documentation index](README.md) · [Project overview](../README.md)
