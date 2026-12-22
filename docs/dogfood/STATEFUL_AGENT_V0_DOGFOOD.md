# Stateful Agent V0 Dogfood

Date: 2026-07-26

Status: real repository evidence execution with host-mediated research and
generation. This is not live-model planner validation and not target-user
validation.

## Inputs and safety boundary

- Project: the existing Etsy 0-1 Auto-Test Lab used in prior dogfood
- JD: a retained TikTok Shop Product Operations Intern posting used only as a
  temporary dogfood fixture; it is not a confirmed target role, canonical
  Project2Job role, or evidence of actual job-search fit
- execution surface: a temporary Project copy and temporary `P2J_HOME`
- original Project: read-only; no source was modified and no Project code or
  tests were executed
- controlled updates: three clearly labeled artifacts were added only to the
  temporary copy and contain no invented users, outcomes, ownership, or results

## What is real, scripted, and unproven

| Surface | Evidence level |
| --- | --- |
| Context identity, versioning, atomic restore/save, change detection, policy, dependency traversal, validation, and metrics | deterministic implementation and tests |
| Changed-artifact inspection | real `EvidenceInvestigator` execution over the changed local evidence surface |
| Initial Brief and bounded company/interview synthesis | host-mediated Codex generation from inspected Project/JD sources and public research |
| Action proposal | host-mediated callback after an observation; deterministic policy enforced eligibility |
| Upgrade execution | simulated handoff in a temporary Project copy |
| Report fixtures | deterministic scripted demonstrations except the three reports rendered from the real dogfood traces |
| Live-model planning | not run |
| Target-user value | not validated |

## A. Initial run

The Agent opened five Project evidence files, called two capabilities
(`$p2j-intel` host research and `$p2j-brief` host analysis), regenerated 23
outputs, validated the result, and saved the canonical evidence, claims,
outputs, dependencies, trace, and observed metrics.

The result contains the five visible Project score dimensions, five JD Matches,
two compact intelligence items, seven basis-labeled likely questions, two
interview stories, one Project Verdict, and exactly one route:
`$p2j-upgrade`.

## Company and interview intelligence

The bounded public pass used eight searches and opened five selected pages.
Official sources were used first for product context and early-career interview
guidance; one independent Product Operations report page supplied single-report
questions. No browser-rendered fallback or authenticated access was used.

Supported context:

- seller-authorized apps, public/custom app models, app review, access scopes,
  and seller workflow automation are part of the official TikTok Shop developer
  surface
- official early-career guidance says interviews typically last 30–60 minutes
- independent reports mention recruiter, hiring-manager, case, and multi-round
  variants

Boundaries:

- the specific team and exact interview loop remain unknown
- the reported questions are labeled single-report and are not guarantees
- no exact question had enough independent repetition to be labeled repeatedly
  reported
- company research changes emphasis and question priority only; it is not
  Project evidence and did not change the candidate fact set

## B. Separate-process unchanged run

A new process using the same `P2J_HOME` restored five evidence items, seven
claims, 23 outputs, dependencies, and Project/JD version 1. It opened zero
files, asked zero questions, made zero capability calls, regenerated zero
outputs, preserved all 23 outputs, and stopped with no relevant changes.

The saved unresolved ownership boundary was reused and was not asked again.

## C. Controlled Project update

> Superseded on 2026-12-22 by D-033. The runs in sections C and D let a
> `p2j-evidence--*.md` file inside the Project declare its own assessment. That
> path is removed: the record is kept as a description of what ran, and these
> steps no longer reproduce with the current runtime.

The temporary copy received `p2j-evidence--c_eval.md`, explicitly labeled as a
controlled summary of the existing committed QA report and reflection. It is
not original candidate evidence, a new capability, or an executed result. A
new process detected Project version 2 while preserving JD version 1.

The real Evidence Investigator opened only that file, updated the inspectable
source link, and recomputed the dependent outputs. The Project score remained 3
and the UAT match remained `TRANSFERABLE` because the summary added no new
capability. Exactly two presentation outputs changed:

- the Project-triggered failure question
- the failure/repair interview story

The trace records Before / After / Why for both and states that the controlled
summary added no new capability. Twenty-one outputs were preserved and zero
unrelated outputs changed.

## D. Upgrade handoff loop

The remaining target-platform design gap routed to `$p2j-upgrade`. The output
prioritized the material gaps, selected one source-grounded TikTok Shop partner
API design and UAT plan, rejected the primary-research runner-up, and produced a
copyable Codex/Claude Code handoff prompt.

The prompt requires repository inspection, architecture preservation, one named
artifact, concrete acceptance checks, real verification, and an exact execution
report. It prohibits invented metrics, users, outcomes, ownership, and test
results. Project2Job did not execute the build.

For loop verification, `tiktok-shop-partner-api-uat-plan.md` and
`p2j-evidence--c_platform.md` were added only to the temporary copy and clearly
labeled simulated proposed artifacts. They are not original candidate evidence
and do not establish direct TikTok Shop experience, a completed integration,
seller or ISV experience, executed UAT, or commercial impact. The next process
opened only the changed evidence record and changed exactly three
planning-related outputs:

- proposed target-platform product design: `GAP` → `TRANSFERABLE`
- the likely technical follow-up
- route: `$p2j-upgrade` → `$p2j-answer`

Twenty outputs were preserved. No actually executed new result was added during
this dogfood. This verifies the mechanism; it is not evidence that a target user
completed or valued the handoff.

## E. Interview path

Codex used the existing `$p2j-answer` contract on the prioritized
Project-triggered failure question, then passed the grounded answer into the
existing `$p2j-mock` contract. The answer stayed in an observed-project frame
because personal ownership is unresolved.

The Mock exposed one precise weakness: the answer states the repair sequence
but leaves the rejected alternative, repair rationale, and ownership boundary
implicit. It supplied narrower replacement wording and one follow-up. The
Project fact set remained seven claims before and after, with zero facts added
or changed.

## Execution-cost and replay-consistency comparison

The comparison runs the integrated CLI for both paths. The fresh path replays
the same final source-grounded host analysis from scratch; its metrics come
from adapter events and traces, not fixture-assigned numbers.

| Metric | Stateful update | Fresh run |
| --- | ---: | ---: |
| Files opened | 1 | 6 |
| Questions asked | 0 | 0 |
| Capability calls | 1 | 2 |
| Outputs regenerated | 2 | 23 |
| Outputs preserved | 21 | 0 |
| Expected output IDs changed | 2 | 2 |
| Expected final values matched | 2 | 2 |
| Unrelated outputs changed | 0 | 0 |
| Latency | 1.123 ms | 0.759 ms |
| Token usage | unavailable | unavailable |

The stateful run reduced reads, calls, and regeneration while the fresh replay
matched the two named final values in this case. This is an execution-cost and
replay-consistency comparison, not an independent quality comparison or
evidence of general Agent superiority. The changed file remains a controlled
summary of existing facts, not new capability evidence. The local latency
difference is too small and environment-dependent to support a latency
advantage claim.

## Visible artifacts

`docs/dogfood/etsy-agent-v0/` contains the six structured run records and four
self-contained reports. Open any report directly in a browser:

- `report-initial.html`
- `report-evidence-inspection.html`
- `report-project-updated.html`
- `report-no-relevant-changes.html`

The Evidence Inspection report remains a deterministic correction fixture
because the real dogfood update did not require a human correction. The other
three reports use the real dogfood Agent outputs and traces.

## Remaining boundaries

- no live-model planner quality or token-use result
- no actually executed new Project result was added in the controlled update
- company/interview synthesis is host-mediated, not a deterministic research
  adapter
- initial Brief generation, Answer, and Mock remain host-provided capability
  adapters
- no target-user comprehension, usefulness, adoption, or handoff completion
  evidence
- no production latency, concurrency, monitoring, or recovery claim
- no Claude live invocation result; package installation can be validated
  independently of host authentication
