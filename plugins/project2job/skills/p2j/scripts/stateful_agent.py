"""Persisted output-update runtime, not the selective Skill planner.

The host resolves context and runs profile_router.py before invoking this
runtime for an explicit stateful update. This module maintains evidence/output
dependencies; it does not select a normal Brief, Intel, Audit, Answer, Mock, or
Upgrade route.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import context_registry
from claim_support import MIN_QUOTE_CHARS, locate_quote, normalized, unsupported_numbers

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
if (REPOSITORY_ROOT / "PROJECT_MANIFEST.json").is_file():
    sys.path.insert(0, str(REPOSITORY_ROOT))

try:
    from src.career_desk.capabilities import (
        ASSESSMENT_ORDER,
        EVIDENCE_FILE,
        Project2JobCapabilities,
        execution_handoff,
    )
    from src.career_desk.orchestrator import (
        INCOMPLETE_STOP_REASONS,
        EvidenceAgentState,
        HostMediatedPlanner,
        RunRequest,
        StatefulEvidenceAgent,
    )
except ModuleNotFoundError:
    from career_desk.capabilities import (
        ASSESSMENT_ORDER,
        EVIDENCE_FILE,
        Project2JobCapabilities,
        execution_handoff,
    )
    from career_desk.orchestrator import (
        INCOMPLETE_STOP_REASONS,
        EvidenceAgentState,
        HostMediatedPlanner,
        RunRequest,
        StatefulEvidenceAgent,
    )


NEXT_INPUT = {
    "analysis_required": (
        "Analyze the Project and JD with the host Skill, then rerun with that "
        "analysis as --seed <file outside the Project>."
    ),
    "assessment_required": (
        "Reread each listed source, then rerun with one judgement per claim as "
        "--assessments <file outside the Project>."
    ),
}


def load_host_file(path: Path, project_root: Path) -> dict:
    """Read a host judgement, refusing one that the Project itself supplies."""
    resolved = path.expanduser().resolve()
    if project_root in resolved.parents:
        raise ValueError(
            f"{path} must be outside the Project: a Project file is untrusted "
            "and cannot supply its own analysis, correction, or assessment."
        )
    value = json.loads(resolved.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object.")
    return value


def verified_assessments(
    items: object,
    project_root: Path,
    previous: EvidenceAgentState | None,
    artifacts: dict[str, str],
) -> list[dict]:
    """Accept a host judgement only when the cited text is really there.

    The host judges meaning. This check covers what a host can get wrong
    without noticing: the source, the quoted text, its line, and any number.
    """
    if not isinstance(items, list):
        raise ValueError("assessments must be a list.")
    if previous is None:
        raise ValueError("assessments apply to an update of a saved analysis.")
    verified = []
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("each assessment must be an object.")
        claim_id, source = item.get("claim_id"), item.get("source")
        label = f"assessment of {claim_id} from {source}"
        if claim_id not in previous.claims:
            raise ValueError(f"{label} names an unknown claim.")
        if source not in artifacts or (
            previous.artifacts.get(source) == artifacts[source]
        ):
            raise ValueError(f"{label} names a source that did not change.")
        assessment = item.get("assessment")
        if assessment not in ASSESSMENT_ORDER:
            raise ValueError(f"{label} has an unsupported assessment: {assessment}.")
        checked = {
            key: item[key]
            for key in ("claim_id", "source", "assessment", "summary", "artifact_type")
            if key in item
        }
        if assessment == "irrelevant":
            verified.append(checked)
            continue

        if EVIDENCE_FILE.match(Path(source).name):
            raise ValueError(
                f"{label} relies on a self-written evidence record; cite the "
                "original artifact it describes."
            )
        quote = item.get("quote")
        if not isinstance(quote, str) or not quote.strip():
            raise ValueError(f"{label} needs a verbatim quote.")
        text = (project_root / source).read_text(encoding="utf-8", errors="replace")
        span = locate_quote(text, quote)
        if span is None:
            raise ValueError(f"{label} failed: the source does not contain the quote.")
        cited = "\n".join(text.splitlines()[span[0] - 1 : span[1]])
        if len(normalized(quote)) < MIN_QUOTE_CHARS and (
            normalized(quote) != normalized(cited)
        ):
            raise ValueError(f"{label} has a quote too short to judge.")
        statement = previous.claims[claim_id].get("statement", "")
        if assessment == "partial":
            statement = item.get("narrowed_claim")
            if not isinstance(statement, str) or not statement.strip():
                raise ValueError(f"{label} needs a narrowed_claim.")
            checked["narrowed_claim"] = statement
        if assessment != "contradictory":
            missing = unsupported_numbers(statement, quote)
            if missing:
                raise ValueError(
                    f"{label} failed: the quote does not contain "
                    + ", ".join(missing)
                    + "."
                )
        first, last = span
        checked["location"] = (
            f"{source}:{first}" if first == last else f"{source}:{first}-{last}"
        )
        verified.append(checked)
    return verified


def output_final_value(output: dict) -> object:
    for field in ("value", "match", "route", "summary", "content"):
        if field in output:
            return output[field]
    return None


def observed_metrics(
    trace: dict,
    expected: set[str],
    outputs: dict[str, dict],
    expected_final: dict[str, object],
) -> dict:
    affected = set(trace["affected_outputs"])
    file_paths = {
        event.get("path")
        for step in trace["steps"]
        for event in step.get("events", [])
        if event.get("kind") == "file_opened"
    }
    usage = trace["usage"]
    token_usage = usage.get("token_usage")
    return {
        "files_opened": len(file_paths),
        "file_paths_opened": sorted(path for path in file_paths if path),
        "questions_asked": usage.get("questions_asked", 0),
        "capability_calls": usage["capability_calls"],
        "model_calls": usage.get("model_calls"),
        "skill_invocations": ["p2j"],
        "outputs_regenerated": len(affected),
        "outputs_preserved": len(trace["preserved_outputs"]),
        "expected_output_ids_changed": len(affected & expected),
        "expected_final_values_matched": (
            sum(
                output_final_value(outputs.get(output_id, {})) == value
                for output_id, value in expected_final.items()
            )
            if expected_final
            else None
        ),
        "unrelated_outputs_changed": len(affected - expected),
        "latency_ms": usage["latency_ms"],
        "token_usage": token_usage,
        "input_tokens": usage.get("input_tokens"),
        "cached_input_tokens": usage.get("cached_input_tokens"),
        "uncached_input_tokens": usage.get("uncached_input_tokens"),
        "output_tokens": usage.get("output_tokens"),
        "token_telemetry_status": (
            "available"
            if all(
                usage.get(field) is not None
                for field in (
                    "input_tokens",
                    "cached_input_tokens",
                    "output_tokens",
                )
            )
            else "unavailable"
        ),
    }


def public_changes(state: EvidenceAgentState, affected: list[str]) -> list[dict]:
    changes = []
    for output_id in affected:
        output = state.outputs[output_id]
        before = output.get("before")
        after = output.get("value", output.get("match"))
        if after is None:
            after = (
                output.get("route")
                if output.get("kind") == "route"
                else output.get("summary")
            )
        changes.append(
            {
                "output": output.get("label", output_id),
                "before": before,
                "after": after,
                "why": output.get("why", "Its supporting evidence changed."),
            }
        )
    return changes


def run(args: argparse.Namespace) -> dict:
    home = context_registry.registry_home()
    registry = context_registry.load_registry(home)
    identity = context_registry.project_identity(args.project)
    prior_project = context_registry.find_record(
        registry["projects"], "project_id", identity["project_id"]
    )
    project = context_registry.project_snapshot(identity, prior_project)
    jd = context_registry.jd_snapshot(args.jd_file, None, args.jd_key, False)
    resolved = context_registry.resolve_context(registry, project, jd, args.mode)
    previous = (
        EvidenceAgentState.from_dict(resolved["previous_agent_state"])
        if resolved["previous_agent_state"]
        else None
    )
    if previous and not previous.claims and not previous.outputs:
        # Earlier versions saved a run that had analyzed nothing.
        previous = None
    root = identity["root"]
    seed = load_host_file(args.seed, root) if args.seed else {}
    correction = load_host_file(args.correction, root) if args.correction else None
    artifacts = {
        item["path"]: item["fingerprint"] for item in project["artifacts"]
    }
    assessments = (
        verified_assessments(
            load_host_file(args.assessments, root).get("assessments"),
            root,
            previous,
            artifacts,
        )
        if args.assessments
        else []
    )
    project_label = (
        seed.get("report", {}).get("project_name")
        or (previous.project_label if previous else "")
        or args.project.name
    )
    jd_label = (
        seed.get("report", {}).get("jd_label")
        or (previous.jd_label if previous else "")
        or "Target role"
    )
    host_decisions: list[dict] = []

    def decide(observation: dict, allowed: tuple[str, ...]) -> str:
        if observation["detected_change"] == "new":
            proposal = (
                "produce_brief"
                if observation.get("last_action") == "refresh_jd_context"
                else "refresh_jd_context"
            )
        elif (
            observation.get("project_changed")
            or observation.get("correction_present")
        ) and observation.get("last_action") != "investigate_evidence":
            proposal = "investigate_evidence"
        elif (
            observation.get("jd_changed")
            and observation.get("last_action") != "refresh_jd_context"
        ):
            proposal = "refresh_jd_context"
        elif observation.get("factual_confirmation_required"):
            proposal = "request_confirmation"
        else:
            proposal = "stop"
        selected = proposal if proposal in allowed else allowed[0]
        host_decisions.append(
            {
                "observation": {
                    key: observation.get(key)
                    for key in (
                        "detected_change",
                        "project_changed",
                        "jd_changed",
                        "correction_present",
                        "last_action",
                    )
                },
                "proposed_action": proposal,
                "eligible_actions": list(allowed),
                "selected_action": selected,
            }
        )
        return selected

    result = StatefulEvidenceAgent(
        HostMediatedPlanner(decide),
        Project2JobCapabilities(args.project, seed, assessments),
    ).run(
        RunRequest(
            project_version=f"project-v{resolved['project_version']}",
            jd_version=f"jd-v{resolved['jd_version']}",
            artifacts=artifacts,
            project_label=project_label,
            jd_label=jd_label,
            correction=correction,
            analyze_from_scratch=args.mode == "fresh",
            factual_confirmation_required=args.confirmation_required,
        ),
        previous,
    )
    trace = result["trace"]
    expected = (
        set(trace["affected_outputs"])
        if trace["detected_change"] == "new"
        else set(
            args.expected_output
            or seed.get("expected_changed_outputs", trace["affected_outputs"])
        )
    )
    metrics = observed_metrics(
        trace,
        expected,
        result["state"].outputs,
        seed.get("expected_final_outputs", {}),
    )
    payload = {
        "project": {
            "name": result["state"].project_label or project_label
        },
        "jd": {
            "label": result["state"].jd_label or jd_label
        },
        "result": {
            "stop_reason": trace["stop_reason"],
            "changed_outputs": len(trace["affected_outputs"]),
            "preserved_outputs": len(trace["preserved_outputs"]),
            "changes": public_changes(result["state"], trace["affected_outputs"]),
        },
        "state": result["state"].to_dict(),
        "trace": trace,
        "metrics": metrics,
        "host_mediated_decisions": host_decisions,
    }
    if trace["stop_reason"] in NEXT_INPUT:
        payload["result"]["next_input"] = NEXT_INPUT[trace["stop_reason"]]
    if trace["stop_reason"] == "assessment_required":
        payload["result"]["pending_assessments"] = [
            claim
            for step in trace["steps"]
            for event in step["events"]
            if event["kind"] == "assessment_required"
            for claim in event["claims"]
        ]
    if args.upgrade_build:
        build = json.loads(args.upgrade_build.read_text(encoding="utf-8"))
        payload["upgrade_handoff"] = execution_handoff(
            result["state"].project_label,
            build,
        )
    if (
        not args.do_not_save
        and trace["stop_reason"] not in INCOMPLETE_STOP_REASONS
    ):
        analysis = {
            "agent_state": payload["state"],
            "agent_trace": trace,
            "observed_metrics": metrics,
            "evidence": [
                {"path": item["source"], "location": item.get("location", "")}
                for item in result["state"].evidence.values()
            ],
            "output_references": sorted(result["state"].outputs),
            "recommended_route": next(
                (
                    output.get("route")
                    for output in result["state"].outputs.values()
                    if output.get("kind") == "route"
                ),
                None,
            ),
        }
        updated, saved = context_registry.save_run(
            registry, project, jd, "p2j", analysis
        )
        context_registry.ensure_consent(home, args.consent)
        context_registry.atomic_write(
            home / context_registry.REGISTRY_FILE, updated
        )
        payload["saved"] = True
        payload["run_id"] = saved["run_id"]
    else:
        payload["saved"] = False
    return payload


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Run the bounded persisted-output update slice after host-native "
            "selective planning."
        )
    )
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--jd-file", type=Path, required=True)
    parser.add_argument("--jd-key")
    parser.add_argument("--seed", type=Path)
    parser.add_argument(
        "--assessments",
        type=Path,
        help="Host judgements about changed sources, stored outside the Project.",
    )
    parser.add_argument("--upgrade-build", type=Path)
    parser.add_argument("--expected-output", action="append", default=[])
    parser.add_argument("--correction", type=Path)
    parser.add_argument("--confirmation-required", action="store_true")
    parser.add_argument(
        "--mode", choices=("normal", "refresh", "fresh"), default="normal"
    )
    parser.add_argument("--consent", action="store_true")
    parser.add_argument("--do-not-save", action="store_true")
    parser.add_argument("--output", type=Path)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    try:
        payload = run(args)
        rendered = json.dumps(payload, indent=2)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered + "\n", encoding="utf-8")
        print(rendered)
    except (OSError, ValueError, context_registry.RegistryError) as error:
        raise SystemExit(f"Project2Job Agent error: {error}") from error


if __name__ == "__main__":
    main()
