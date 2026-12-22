# Project Status

Updated: 2026-12-22

Highest completed Day: 5

## Current stage

**WO-00 Shared Foundation is complete. The Day 1 bounded Agent Loop is
implemented and tested. Day 2 JD-first intake, Day 3 context/evidence behavior,
Day 4 Skill/Agent/human-control closeout, and the Day 5 evaluation system are
implemented and tested. Stateful Agent V0 mechanics are implemented and
deterministically tested. A seven-Skill host-native Alpha is implemented and
installable.**

Loop mechanics and Skill contracts are covered by unit tests and eval cases.
The Alpha has been dogfooded in Codex. Day 5 root-caused its open exact-source
failure to an undefined citation contract, added a deterministic
citation-resolution gate, and found the mirror failure in the strong-prompt
baseline. Six of eight deterministic checks came out identical for both systems
on the three recorded cases, so no Skill-preference claim is made. One
product-owner target-user dogfood session rated a Day 5 interview asset 8/10 and
exposed a packaging failure; this is not independent target-user validation or
proof of hiring impact. No blind reviewer has scored anything.

## Implemented

Repository foundation:

- existing Git history, `origin`, public repository, and MIT license preserved
- v6 package integrated at the repository root
- manifest-scoped product documents and Work Orders
- deterministic validation, contract-test, and inventory commands
- public Day 0–Day 7 journal

WO-00 Shared Foundation:

- versioned role profile, source registry, and shared contract
- application pack, project evidence, role profile, and gold case schemas
- ten labeled shared gold cases covering every capability domain and every
  evidence status
- reviewer and annotation guidance

Day 1 bounded Agent Loop:

- a deterministic Evidence Investigator with explicit state, action,
  observation, and state-update records
- Continue / Adjust / Ask / Stop decisions with separate turn and tool-call
  budgets and guaranteed termination
- terminal reasons for sufficient evidence, exhausted evidence, unresolved
  contradiction, budget exhaustion, required confirmation, and tool failure
- a permitted-source boundary that tool results cannot expand
- deterministic visible traces committed under `docs/build_journal/traces/`

Day 1 still uses **deterministic scripted read-only tools**. The new V0 layer
adds the WO-02 Project/JD update mechanics, but it is not a production
model-powered Agent runtime.

Stateful Agent V0:

- consent-gated local Project/JD context with cross-process reuse
- Project and JD version/change detection
- explicit allowed-action orchestrator with scripted and host-mediated planners
- dependency-aware correction, removal, Project-update, and JD-update paths
- selective output preservation, one bounded repair, visible stop conditions,
  and privacy-safe structured traces
- one real changed-artifact path through the existing Evidence Investigator;
  scores and JD Matches are recomputed but change only when evidence adds the
  corresponding capability
- one shared local renderer for Initial Analysis, Evidence Inspection, Project
  Updated, and No Relevant Changes
- observed execution-cost and replay-consistency comparison between a stateful
  update and fresh host replay

Evidence integrity (D-033):

- a quoted-support gate that rejects an exported claim whose citation has no
  verbatim quote or whose numbers the quote does not contain
- host-only evidence assessments, verified against the changed source; a Project
  file can no longer raise its own claim
- explicit `analysis_required` and `assessment_required` stops that save nothing
- change detection over every Project file type, and inventory that works under
  any parent folder name

Installable plugin (D-034):

- one plugin for Claude Code and Codex with a marketplace file for each, built
  from source and checked for drift
- no runtime dependency, and support for Python 3.9 or later
- installed from the public repository with Claude Code 2.1.353 and Codex 0.166.0
  in isolated configuration folders, where the bundled scripts ran on macOS's
  Python 3.9
- four live Claude Code runs on the synthetic sample: the first skipped the
  shared rules after a refused folder listing, which every Skill now forbids; the
  next three read the rules first. This is a smoke test,
  not an evaluation, and no live Codex run was made

Host-native Skill Alpha:

- `$p2j` low-friction router
- `$p2j-brief`, `$p2j-audit`, `$p2j-intel`, `$p2j-answer`, `$p2j-mock`, and
  `$p2j-upgrade` specialists
- six strict 0–5 Gates projected from the canonical 10 domains, with hard caps
  and N/A handling
- bounded project forensics and public company research contracts
- ranked interview-answer reconstruction with explicit factual framing
- shared career-asset packaging that separates strong copyable language from
  private evidence risks while preserving material disclosure
- installer, portable archive builder, suite validator, and behavior evals
- consent-gated local Context Registry for one Project, one JD, and compatible
  Analysis Run history, including selective reuse and invalidation

The Alpha runs inside a compatible Agent host. It depends on that host for file,
Git, search, fetch, browser, and local-storage capabilities; it is not a
standalone runtime and does not monitor or regenerate in the background.

Day 2 JD-first intake (WO-05):

- deterministic JD extraction that records every unstated field as unknown
- Role Demand Map derived from the versioned role profile
- one bounded research pass over a host-supplied search / read-only fetch /
  Playwright capability, with canonical-URL and page-body deduplication,
  official-tier-first ordering, escalation reasons, blocked-page abandonment,
  budget accounting, and one recorded stop reason on every path
- resume candidate extraction that stays `self_reported`, five routing bands,
  an evidence-availability gate that keyword overlap cannot pass, and
  `no_clear_choice` instead of a weak winner
- Required Evidence Checklist and exactly one next input
- a cross-object output validator and an executable runner for the
  intake-stage Day 2 eval cases

Day 3 context, provenance, and evidence:

- a deterministic broad/full versus manifest-scoped versus targeted-selection
  comparison over three synthetic cases and seven focused artifacts
- an inspectable committed result with observed file-open, character,
  relevance, critical-miss, irrelevant-open, claim/source, and provenance counts
- one targeted-selection bad case that misses the separate ownership boundary
- an external-export gate requiring Supported claims, a direct evidence
  ancestor, and resolved attribution
- the measured decision to retain manifest-scoped context and defer retrieval/RAG

Day 4 Skill, Agent, and human control:

- an explicit responsibility boundary for the one-off Skill, passive Context
  Registry, bounded update Agent, and user approval points
- approved correction propagation with Before / After / Why history
- selective changed/removed-evidence updates with unrelated-output preservation
- external-claim gating on Supported direct evidence and resolved attribution
- a reproducible initial run and later separate-process update
- a visible stale persistent-claim bad case
- the bounded decision to retain the Agent only for explicit update cycles,
  without claiming target-user or live-model advantage

Day 5 evaluation system (WO-04):

- an unchanged strong-prompt baseline that receives the same fixtures, evidence
  rules, and canonical schema as the Skill
- three recorded comparison pairs over the plan/ownership/implementation
  boundary cases, plus the existing bounded Agent mechanics comparison
- eight deterministic per-case checks, six severe, that override any aggregate
- one canonical source-location grammar covering absolute line spans and heading
  anchors, defined in the shared standard, the Skill contract, and the schema
- a deterministic citation-resolution gate wired into the Skill's own export
  validation, so a schema-valid output with an unresolvable citation now fails
- observed citation counts for both systems, with the failing JSON pointers
- a nine-category bad-case taxonomy in which every row cites a real artifact
- a five-layer evaluation map that keeps human judgment out of machine claims
- a written human-review protocol with unfilled blind review, disagreement, and
  pilot records
- recorded KEEP / REVISE / STOP / UNPROVEN product decisions with evidence
  pointers

The intake runtime opens no socket of its own and does not generate an
Application and Interview Pack. Its `runtime_seconds` and `total_tokens` are a
deterministic cost model, not measurements.

## Tested

- 14 Day 1 Agent-loop unit tests and 10 `D1-001`–`D1-010` eval cases
- required repository paths exist and the active document count is bounded
- JSON and JSONL files parse
- Day journal statuses form a valid completed prefix that agrees with this file
- documentation consistency checks in `tests/test_document_consistency.py`
- sample project inventory is deterministic
- seven Skill packages pass structural validation and install validation
- fifty Skill behavior case definitions cover routing, Brief UX, shared context, Gates,
  Answer Lab, research,
  N/A, source caps, ownership, conflict, injection, no-event recovery, and One
  Next Build, plus career-asset packaging and visibly labeled mock practice
- twenty Context Registry unit tests cover consent, cross-process and
  cross-Skill reuse, versioning, incremental invalidation, controls, identity,
  privacy, and corrupt-state failure
- integrated tests cover separate-process restore, the real changed-artifact
  path, all Project/JD/correction flag combinations, invalid action rejection,
  and the Upgrade handoff boundary
- fresh Codex host dogfood produced a concise Brief and a grounded Answer Lab
  without executing the inspected project
- product-owner target-user dogfood exposed limitation leakage in a Day 5
  interview answer; the 8/10 rating and stated willingness to use after
  minor-to-moderate editing do not establish independent validation or actual
  external use
- 43 Day 2 intake behavior tests, plus the 17 intake-stage `D2-0xx` eval cases
  executed end to end with 85 checks and no failure
- every Intake Result the eval cases produce validates against
  `schemas/intake_result.schema.json` and passes the cross-reference validator
- one JD-first dogfood over committed fixtures, pinned to the runtime
- ten focused Day 3 tests cover the deterministic comparison, citation-only
  grounding failure, direct evidence, unresolved attribution, and bounded repair
- focused Day 4 closeout coverage reuses the Stateful Agent, integrated
  cross-process, external-claim, and comparison tests; the stale-state eval is
  explicitly labeled
- seven focused Day 5 package tests pass, all six recorded comparison outputs
  passed full Application Pack schema validation in an isolated
  `jsonschema>=4` environment, and the full default suite ran 250 tests with
  233 passing and 17 optional schema tests skipped
- the career-asset packaging fix passes 90 focused Skill/Application Pack tests
  with `jsonschema>=4`; the full default suite runs 256 tests with 239 passing
  and 17 optional schema tests skipped
- eighteen focused selective-routing tests cover capability preservation,
  per-request invocation, Brief company prerequisites, all three profile
  reuse/freshness paths, added/changed-section updates, JD/company-key mismatch,
  exact-track reuse, no unchanged-file reread, distinct JD framing, Private
  Defense, improvement stories, question economy, factual grounding, usage
  reporting, the stateful-planner boundary, and the executed two-JD dogfood
  record
- the selective-routing change passes all 275 repository tests in an isolated
  `jsonschema>=4` environment and builds the standalone Skill archive
- the documented per-module reproduce commands in `DAY_1.md`, `DAY_3.md`,
  `DAY_5.md`, and `lab/day5/README.md` now resolve to this repository, and two
  regression tests in `tests/test_document_consistency.py` fail if a
  documented `unittest` module stops importing or the `tests` package is
  shadowed by an installed distribution
- sixteen Day 5 evaluation tests and twenty-four source-resolution tests cover
  the recorded blank-line and unresolvable-format failures, the heading-anchor
  dogfood, grader symmetry between the two systems, stable bad-case IDs,
  taxonomy backing, null human results, evidence-cited product decisions, and
  the absence of machine-specific paths in a committed public record
- seventeen claim-support tests, six project-scan tests, and eleven added
  integrated Agent tests cover the five failures reproduced by the 2026-12-22
  audit
- six schema-checker tests hold the built-in validator to `jsonschema` on every
  single-step corruption of four real outputs, and ten plugin tests run a copy of
  the plugin outside the repository
- the full suite is 363 tests

See `docs/build_journal/DAY_1.md` for Agent-loop traceability,
`docs/build_journal/DAY_2.md` for intake traceability,
`docs/dogfood/SKILL_ALPHA_DOGFOOD.md` for the Alpha inspection report, and
`docs/dogfood/DAY2_JD_FIRST_DOGFOOD.md` for the JD-first dogfood.

## Planned

- Day 5 human review: two independent blind reviews, disagreement
  adjudication, and a bounded target-user pilot. The evaluation system is
  implemented and tested; every human score remains null.
- WO-05 pack handoff: the Intake Result is produced but no pack generator
  consumes it, so the three `pack`-stage Day 2 cases stay unexecuted
- a live-host research pass; every executed case uses a fixture host
- target-user testing and cross-host behavior comparison
- live-corpus and live-model context comparison beyond deterministic fixtures
- blind human evaluation, model decision, target-user pilot, and measured
  product results

## Not yet proven

- that an exported claim means what its quote says; the gate checks quotes and
  numbers, and semantic support still needs a reader
- behavior of the Skill eval cases against a live model; tests check the case
  definitions, not model output
- user value or adoption
- product quality
- Skill runtime outside fresh Codex dogfood, including cross-host behavior;
  install validation succeeded in Codex and Claude Code locations, but the
  Claude invocation was blocked by an expired host OAuth token
- production Web UI and production RAG behavior; the local report is a
  demonstration surface only
- production retrieval quality; Day 3 intentionally defers a retrieval layer
- model token use, latency, and cost for the Day 3 context strategies; only file
  opens and characters were observed
- production model behavior
- Skill advantage over a strong generic prompt; six of eight Day 5 checks tied,
  and each system failed source resolution on one different case
- Agent advantage beyond the single observed execution-cost and
  replay-consistency comparison
- latency, token, and cost targets
- role-standard relationship to hiring outcomes
- that the JD-first ordering matches how users actually work
- that the project recommendation beats the user's own instinct
- that public evidence plus optional user-supplied material will support a useful
  company brief
- intake behavior against a live host: search results, page structure, latency,
  and token cost are all fixture-level
- that the routing bands agree with a human reviewer on real resume prose

## Next required action

Complete the Day 5 blind review and bounded target-user pilot using
`lab/day5/REVIEW_PROTOCOL.md`. The exact-source failure is root-caused, gated,
and regression-covered; the ownership case in `lab/day5/bad_cases.jsonl` still
needs human adjudication. Do not add retrieval, fine-tuning, or product scope
without evidence from that review.
