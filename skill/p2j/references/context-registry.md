# Local Context Registry

Use the registry automatically before every Project2Job Skill run. It is shared
infrastructure, not a Skill or the future Agent.

## Resolve

Run:

```text
python3 ../p2j/scripts/context_registry.py resolve \
  --project <project> --jd-file <jd> --company <company> --track <track>
```

For a URL-backed JD, also pass `--jd-url <url>` so changed page content becomes
a new version of the same JD. For pasted text, use a temporary `--jd-file` plus
`--jd-key <stable role label>` or pipe it with `--jd-stdin`.
When a bounded freshness check produced a current company-source fingerprint,
pass `--company-source-fingerprint <sha256>` so material source change marks the
company profile stale.

- Reuse returned confirmed facts, ownership boundaries, compatible evidence,
  unresolved questions, and output references.
- When `reuse_notice` is true, say: “Previous Project2Job context found. The
  unchanged project evidence and confirmed information were reused.” Adjust
  “project” to “JD” when only JD context was reused.
- Never show internal context states, versions, IDs, hashes, paths, or storage
  details in normal user output.
- If identity is ambiguous, ask one focused Project or JD identity question
  before merging records.
- Treat current sources as authoritative. Follow `changes`, `recompute`, and
  invalidated output references; do not revive a saved claim whose source
  changed or disappeared.
- Every Project file counts as a possible change, including notebooks, PDFs, and
  other binary files. Desktop metadata, generated caches, `.env` files, and key
  files are not tracked.
- Do not reopen unchanged source content unless a named evidence gap requires it.
  The resolver reuses cached fingerprints for unchanged files.
- Read `profiles.project_evidence`, `profiles.company_intelligence`, and
  `profiles.jd_demand` before planning. `hit` is reusable, `stale` must be
  refreshed if required by the requested asset, and `miss` must be built only
  when required. `mismatch` means the JD Demand Map belongs to a different
  Company profile key and must be re-extracted.
- Company profile reuse requires an exact normalized company and exact
  normalized track-string match. There is no implicit "compatible track"
  expansion.
- An added Project source returns `surface_inspection_required`. Open that new
  source, identify its evidence surfaces, and update every potentially affected
  Project profile section; old `source_paths` cannot name a file that did not
  exist.

`--mode refresh` forces source analysis and result recomputation while retaining
compatible confirmed facts. `--mode fresh` bypasses all reuse without deleting
history.

## Save

After producing a useful result, prepare a small JSON analysis record and run:

```text
python3 ../p2j/scripts/context_registry.py save-run \
  --project <project> --jd-file <jd> --skill <skill> \
  --analysis <analysis.json>
```

The first persistent write must follow the user's one-time consent and include
`--consent`. If the user says not to save, add `--do-not-save`; this writes
nothing and does not request consent.

One-time Skill use remains a first-class path. `$p2j`, `$p2j-brief`,
`$p2j-intel`, and `$p2j-upgrade` may produce their normal useful host-native
result without loading or invoking the stateful update runtime. Do not create a
registry directory or consent file merely because a Skill was invoked.

Selective Skill planning is host-native. The host resolves this registry and
runs `profile_router.py` before invoking a specialist or asset generator.
`stateful_agent.py` updates persisted evidence dependencies and outputs for the
explicit Agent update path; it does not choose a normal selective Skill route.

## Agent update path

`stateful_agent.py` records and propagates judgements. It never makes one, so
the host supplies them in files kept outside the Project:

- `--seed <analysis.json>`: the host analysis for a first run, a fresh run, or a
  changed JD, as `{"state": {"evidence", "claims", "outputs", "dependencies"}}`.
- `--assessments <assessments.json>`: one judgement per claim and changed source,
  as `{"assessments": [{"claim_id", "source", "assessment", "quote",
  "summary"}]}`. `assessment` is `direct`, `partial` (add `narrowed_claim`),
  `contradictory`, or `irrelevant` (no quote needed). Copy the quote verbatim;
  the runtime finds its line and refuses a quote or number that is not there.

`analysis_required` and `assessment_required` mean the run is unfinished:
nothing was updated or saved. Reread the sources in `pending_assessments`,
follow `next_input`, and rerun. Never present either as a completed update. A
`p2j-evidence--<claim_id>.md` file only points at a claim to recheck; cite the
original artifact, not the record.

Save only supported or user-confirmed facts, claim-level ownership boundaries,
source references, the canonical Agent evidence/claim/output/dependency state,
privacy-safe traces, observed usage, unresolved questions, known gaps, output
references, and the recommended route. Never save source bodies, credentials,
secrets, full generated answers, or unrelated personal data.
An Audit run may save `project_evidence_profile`; an Intel run may save
`company_intelligence_profile`; any JD run may save `jd_demand_map`. Validate
each with its canonical schema before saving.
Use `fact_id`, `claim_id`, `question_id`, or `gap_id` plus `source_paths` on
saved items, and use the canonical lowercase evidence statuses in JSON.

The default directory is `~/.project2job`. Respect `P2J_HOME`; tests must point
it to a temporary directory.

## Forget

Run `forget` with the selected `--project`, `--jd-file`, or `--jd-url`. Delete
only that record and linked Project2Job runs; do not delete source files or
unrelated Project2Job context.

If the registry is corrupt or unreadable, report the failure visibly, do not
write over it, and continue without reuse only after telling the user.
