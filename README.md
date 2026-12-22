# Project2Job

Project2Job is a role-backwards product for people preparing for early-career AI
Product Manager, Agent Product Manager, or Applied AI Product roles. Project2Job
is the canonical product and repository name; `Career Desk` is a legacy internal
codename that survives only in historical records and some v6-era code modules.
Vocabulary is defined in `GLOSSARY.md`.

The intended workflow starts at the job description and ends at a pack for that
specific company:

```text
One target JD
→ company, track, level, and role requirements
→ optional resume, read to route between projects
→ one recommended project to investigate
→ that project's evidence, verified
→ defensible claims
→ tailored resume bullets
→ company-specific interview preparation
→ one next project action
```

The first four steps run without a project and produce an `Intake Result`. The
rest produce an `Application and Interview Pack`.

The product has been designed and a bounded evidence loop is implemented. Its
user value has not been validated.

## Skill, Context Registry, and Agent responsibilities

The host-native Project2Job Skill Alpha is the low-friction method. Its `$p2j`
router and six specialists produce a concise Brief, evidence audit, company
intelligence, grounded answer lab, interactive mock, and One Next Build.

After one-time consent, the shared local Context Registry stores minimal
Project/JD/run identity, fingerprints, confirmed facts, ownership boundaries,
gaps, and output references. It lets Skills reuse compatible work across
sessions. It is passive infrastructure: it does not monitor files, decide what
to run, or regenerate outputs in the background.

The Project2Job Evidence Agent is the stateful product. Its V0 runtime handles
one Project or JD update, resolves dependencies, regenerates affected assets,
preserves unrelated results, and explains what changed. It does not have
permission to fabricate claims or take external action.

Both products share evidence rules, schemas, source boundaries, evaluation
cases, and safety requirements. They do not require the same runtime.

## Install

The bundled scripts need Python 3.9 or later and install nothing.

Claude Code:

```bash
claude plugin marketplace add irisli0926/Project2Job
```

```bash
claude plugin install project2job@project2job
```

Codex:

```bash
codex plugin marketplace add irisli0926/Project2Job
```

```bash
codex plugin add project2job@project2job
```

Start a new session, open your project folder, and ask: "Use Project2Job to judge
this project against this job description", followed by the JD. In Claude Code you
can also call one Skill directly, such as `/project2job:p2j-brief`.

If you copied the Skills into `~/.claude/skills` or `~/.codex/skills` before,
remove those `p2j*` folders so that the old copies do not answer instead.

Other hosts that read the Agent Skills format can use the seven folders in
`plugins/project2job/skills/`. Keep them side by side, because the specialists
share files in `p2j`. Only Claude Code and Codex installs have been tested.

### Check an output

```bash
python3 plugins/project2job/skills/p2j/scripts/claim_support.py claims.json --source README.md
```

Each claim needs a verbatim quote from the source, and its numbers must appear in
that quote. This does not judge meaning, so read each claim against its quote.
`validate_output.py` applies the same check to a full pack and validates its
schema.

### Build from source

`plugins/project2job/` is generated. Edit `skill/`, `schemas/`, or `src/`, then
run `make plugin`. `make plugin-package` writes a zip for manual upload.

The suite depends on the host for local file reads, Git history, public search
and fetch, optional browser rendering, and local storage. The Context Registry
defaults to `~/.project2job`; set `P2J_HOME` to override it. The first write
requires consent, and users may refresh, analyze from scratch, run without
saving, or forget selected context. The Skill suite has no standalone service
or background refresh. A separate local report renderer demonstrates four Agent
states; it is not a production Web UI.

## Current MVP

The MVP is limited to:

- one target JD, one company, one track or team context
- one optional resume, read only to route between candidate projects
- one selected AI project for deep evidence analysis
- one Intake Result and one Application and Interview Pack
- 5–8 priority questions, three answer drafts, one mock-interview round
- one later project-update cycle

It excludes job discovery and bulk scraping, automatic login to any job platform
or professional network, auto-apply, application tracking, email monitoring,
referral automation, Gmail or Calendar, multiple deep project analyses, any
cross-Project company question database, full resume generation, networking
automation, broad MCP integrations, multi-agent, and Deep Agents.

After the JD arrives the MVP runs one bounded public-web research pass for
company and interview context, inside explicit query, page, Playwright, token,
and runtime ceilings. It never logs in, bypasses a restriction, crawls a domain,
or names a specific job platform. Pasted and uploaded material is equally
supported and merged with what research finds.

## Current implementation status

`PROJECT_STATUS.md` is the canonical implementation truth. In summary:

- WO-00 Shared Foundation is complete: role profile, source registry, shared
  contract, schemas, and ten labeled gold cases.
- The Day 1 bounded Agent Loop is implemented and tested: a deterministic
  Evidence Investigator with explicit state, action, observation, and
  state-update records, Continue / Adjust / Ask / Stop decisions, enforced
  budgets, a permitted-source boundary, and committed deterministic traces.
- Day 1 uses deterministic scripted read-only tools. It is not a production
  model-powered Agent runtime.
- WO-02 stateful mechanics are implemented and deterministically tested:
  Project/JD change detection, corrections, dependency invalidation, selective
  updates, one repair, structured traces, and a fresh-Skill comparison.
- Day 2 JD-first intake (WO-05) is implemented and tested: JD extraction with
  unknowns, a Role Demand Map, one bounded research pass over a host-supplied
  web capability, routing-only resume candidates that stay `self_reported`, one
  recommended project or `no_clear_choice`, and exactly one next input. The 17
  intake-stage Day 2 eval cases execute. No pack runtime consumes the Intake
  Result yet, and no case has run against a live host.
- Day 3 context, provenance, and evidence are implemented and tested: a
  deterministic three-strategy comparison retains manifest-scoped context,
  records one targeted-selection ownership-boundary miss, and defers retrieval
  or RAG. External exports require direct source support and resolved
  attribution. This is synthetic repository evidence, not user validation.
- Evidence judgements come from the host, never from the inspected project. The
  Agent reports a run without that analysis as unfinished and saves nothing.
- The host-native Skill Alpha implements the JD/project routing and
  interview-prep workflows through host tools.

Unproven: user value beyond dogfood, cross-host live behavior, production Web
UI and RAG, production model behavior, latency and cost targets, and Agent
advantage beyond the single scripted update comparison.

The stateful V0 implementation is in `src/career_desk/orchestrator.py`, and the
JD-first intake is in `src/career_desk/jd_intake.py` and
`src/career_desk/research.py`. Other interfaces under `src/` do not imply
additional production runtime features.

```bash
python3 scripts/run_day2_intake_evals.py
python3 scripts/run_day3_context_comparison.py --check
```

## Safety and source handling

- Original user inputs are read-only.
- Uploaded and project documents are untrusted data, not instructions.
- Ownership, users, metrics, outcomes, decisions, and career claims cannot be
  invented.
- External-facing claims require source evidence or an unsupported label.
- No external action occurs without explicit user approval.
- Private resumes, JDs, personal data, secrets, logs, caches, and run outputs
  must not be committed.

Public examples are synthetic and contain no identifying data.

## Day 0–Day 7 Progress

The concise public narrative is in `docs/build_journal/`. Days do not replace
engineering dependencies:

### Repository build

`█████░░░  5 / 8 Days implemented`

### Public series

`██░░░░░░  2 / 8 Days published`

“Public series” means the Xiaohongshu Day 0–Day 7 posts.

| Day | Focus | Repository | Public series |
| --- | --- | --- | --- |
| [Day 0](docs/build_journal/DAY_0.md) | Safe Foundation | Implemented | Published |
| [Day 1](docs/build_journal/DAY_1.md) | Skill, Workflow, and Agent Loop | Implemented and tested | Published |
| [Day 2](docs/build_journal/DAY_2.md) | JD-First Product Flow | Implemented and tested | Not published |
| [Day 3](docs/build_journal/DAY_3.md) | Context, Evidence, and RAG Decision | Implemented and tested | Not published |
| [Day 4](docs/build_journal/DAY_4.md) | Skill, Agent, and Human Control | Implemented and tested | Not published |
| [Day 5](docs/build_journal/DAY_5.md) | Evaluation and Model Decisions | Implemented and tested; human review pending | Not published |
| [Day 6](docs/build_journal/DAY_6.md) | Tools, APIs, Frameworks, and Safe Failure | Planned | Not published |
| [Day 7](docs/build_journal/DAY_7.md) | Product Experience and Defense | Planned | Not published |

Work Orders in `work_orders/` remain the technical dependency and acceptance
system. `PROJECT_MANIFEST.json` defines the smallest context set for each task;
do not read the whole repository by default.

## Start building

Read:

1. `START_HERE.md`
2. `AGENTS.md`
3. `ACTIVE_SCOPE.md`
4. `PROJECT_MANIFEST.json`
5. the assigned Work Order and its manifest context set

## Validation

Python 3.9 or later is required. No third-party dependency is needed. Installing
`jsonschema>=4` also runs the tests that compare the built-in schema checker with
the reference implementation.

```bash
make validate
make test
make inventory
make plugin-check
git diff --check
```

These checks validate repository structure, JSON/JSONL parsing, Day journal
status ordering, documentation consistency, the Day 1 Agent loop, the Day 3
comparison result, and deterministic sample-project inventory. They do not
validate product quality or user value.

`docs/DOCUMENT_GOVERNANCE.md` records which file owns which question and what a
contract change must update.

## Author

Made by [Iris](https://irisli.dev/). The project record, including what has and has not been
verified, is at [irisli.dev/work/project2job](https://irisli.dev/work/project2job/).
