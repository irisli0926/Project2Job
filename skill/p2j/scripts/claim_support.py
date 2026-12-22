"""Check that an exported claim is backed by the text it cites.

`source_resolution.py` proves a citation points at real text. It cannot tell
whether that text has anything to do with the claim, so an invented metric
behind a valid line number used to pass. This gate adds two deterministic
requirements:

1. every citation on an exported claim carries a verbatim `quote` from the
   cited span
2. every number in the claim appears in one of those quotes

It does not judge meaning. "Launched to production" next to a real but
unrelated quote still passes, so the report pairs each claim with its quotes
and always marks semantic review as required.

Known limits: numbers written in Chinese characters (such as 二十) and a bare
"one" are not checked, and a number can match while the thing it counts does not.
"""

from __future__ import annotations

import argparse
import json
import re
from decimal import Decimal
from pathlib import Path
from typing import Any, Iterator

from source_resolution import RESOLVED, parse_source_arguments, resolve_refs

MIN_QUOTE_CHARS = 12

_SCALES = {
    "k": 10**3,
    "thousand": 10**3,
    "m": 10**6,
    "million": 10**6,
    "b": 10**9,
    "billion": 10**9,
    "千": 10**3,
    "万": 10**4,
    "百万": 10**6,
    "千万": 10**7,
    "亿": 10**8,
}
_PERCENTS = {"%", "％", "percent"}
_DIGITS = re.compile(
    r"(?P<number>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)"
    r"(?P<unit>\s*[%％]|\s*(?:percent|thousand|million|billion)\b|[kmb]\b"
    r"|\s*(?:百万|千万|[千万亿]))?",
    re.IGNORECASE,
)
_UNITS = {
    word: value
    for value, word in enumerate(
        "zero one two three four five six seven eight nine ten eleven twelve "
        "thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
    )
}
_TENS = {
    word: value * 10
    for value, word in enumerate(
        "twenty thirty forty fifty sixty seventy eighty ninety".split(), start=2
    )
}
_WORD_SCALES = {
    "hundred": 100,
    "thousand": 10**3,
    "million": 10**6,
    "billion": 10**9,
}
_WORD = "|".join([*_UNITS, *_TENS, *_WORD_SCALES])
_WORDS = re.compile(
    rf"\b(?:{_WORD})(?:[\s-]+(?:{_WORD}))*\b(?P<percent>\s+percent\b)?", re.IGNORECASE
)
_MULTIPLIERS = re.compile(r"\b(?P<stem>doubl|tripl|quadrupl|halv)(?:e|ed|es|ing)\b", re.I)


def _word_value(phrase: str) -> int:
    total = current = 0
    for word in re.split(r"[\s-]+", phrase.lower()):
        if word in _UNITS:
            current += _UNITS[word]
        elif word in _TENS:
            current += _TENS[word]
        elif word == "hundred":
            current = max(current, 1) * 100
        else:
            total += max(current, 1) * _WORD_SCALES[word]
            current = 0
    return total + current


def _numbers(text: str) -> list[tuple[str, tuple[str, object]]]:
    """Every number in reading order, as its wording and a comparable value."""
    found = []
    for match in _DIGITS.finditer(text):
        unit = (match.group("unit") or "").strip().lower()
        value = Decimal(match.group("number").replace(",", ""))
        kind = "percent" if unit in _PERCENTS else "number"
        found.append(
            (match.start(), match.group(0), (kind, value * _SCALES.get(unit, 1)))
        )
    digit_spans = [(start, start + len(raw)) for start, raw, _ in found]
    for match in _WORDS.finditer(text):
        # "5 million" was already read as one number.
        if any(start <= match.start() < end for start, end in digit_spans):
            continue
        percent = match.group("percent") or ""
        phrase = match.group(0)[: len(match.group(0)) - len(percent)]
        kind = "percent" if percent else "number"
        found.append(
            (match.start(), match.group(0), (kind, Decimal(_word_value(phrase))))
        )
    for match in _MULTIPLIERS.finditer(text):
        found.append(
            (match.start(), match.group(0), ("multiplier", match.group("stem").lower()))
        )
    return [(raw, value) for _, raw, value in sorted(found, key=lambda item: item[0])]


def unsupported_numbers(claim: str, source: str) -> list[str]:
    """Numbers the claim states and the source text does not."""
    available = {value for _, value in _numbers(source)}
    return [
        raw
        for raw, value in _numbers(claim)
        # A bare "one" is usually an article, as in "one of the tools".
        if value not in available and raw.lower() != "one"
    ]


def normalized(text: str) -> str:
    return " ".join(text.split())


def locate_quote(text: str, quote: str) -> tuple[int, int] | None:
    """The 1-based line span that carries `quote`, or None when it is absent."""
    wanted = normalized(quote)
    joined = ""
    starts: list[tuple[int, int]] = []
    for number, line in enumerate(text.splitlines(), start=1):
        content = normalized(line)
        if not content:
            continue
        joined += " " if joined else ""
        starts.append((len(joined), number))
        joined += content
    first = joined.find(wanted) if wanted else -1
    if first < 0:
        return None
    last = first + len(wanted) - 1
    return (
        max(number for offset, number in starts if offset <= first),
        max(number for offset, number in starts if offset <= last),
    )


def _quote_problems(
    refs: list[dict[str, Any]], sources: dict[str, Path]
) -> tuple[list[str], list[dict[str, Any]]]:
    if not refs:
        return [], [{"code": "citation_missing"}]
    quotes: list[str] = []
    problems: list[dict[str, Any]] = []
    for ref in refs:
        resolved = resolve_refs({"source_refs": [ref]}, sources)
        location = ref.get("location")
        if not resolved or resolved[0]["status"] != RESOLVED:
            problems.append({"code": "citation_unresolved", "location": location})
            continue
        quote = ref.get("quote")
        if not isinstance(quote, str) or not quote.strip():
            problems.append({"code": "quote_missing", "location": location})
            continue
        wanted = normalized(quote)
        excerpt = normalized(resolved[0]["excerpt"])
        if wanted not in excerpt:
            problems.append({"code": "quote_not_in_source", "location": location})
        elif len(wanted) < MIN_QUOTE_CHARS and wanted != excerpt:
            problems.append({"code": "quote_too_short", "location": location})
        else:
            quotes.append(quote)
    return quotes, problems


def _cited_claims(
    node: Any, pointer: str = ""
) -> Iterator[tuple[str, str, list[dict[str, Any]], bool]]:
    """Yield (pointer, text, refs, refs_are_own) for every exported claim."""
    if isinstance(node, dict):
        if isinstance(node.get("text"), str) and isinstance(
            node.get("source_refs"), list
        ):
            yield pointer, node["text"], node["source_refs"], True
        if isinstance(node.get("intro_30_seconds"), str):
            yield (
                f"{pointer}/intro_30_seconds",
                node["intro_30_seconds"],
                node.get("intro_source_refs", []),
                True,
            )
        if isinstance(node.get("grounded_draft"), str):
            # A draft cites nothing itself. Its facts are checked on their own,
            # so only the draft's numbers are compared with their quotes here.
            refs = [
                ref
                for fact in node.get("verified_evidence", [])
                for ref in fact.get("source_refs", [])
            ]
            yield f"{pointer}/grounded_draft", node["grounded_draft"], refs, False
        for key, value in node.items():
            yield from _cited_claims(value, f"{pointer}/{key}")
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from _cited_claims(value, f"{pointer}/{index}")


def check_claims(instance: Any, sources: dict[str, Path]) -> dict[str, Any]:
    """Report every exported claim with its quotes and any support problem."""
    claims = []
    for pointer, text, refs, refs_are_own in _cited_claims(instance):
        quotes, problems = _quote_problems(refs, sources)
        if not refs_are_own:
            problems = []
        # With no usable quote the numbers fail for the same reason; naming
        # that reason once is clearer.
        if quotes or not problems:
            missing = unsupported_numbers(text, "\n".join(quotes))
            if missing:
                problems.append({"code": "number_not_in_quote", "values": missing})
        claims.append(
            {"pointer": pointer, "text": text, "quotes": quotes, "problems": problems}
        )
    return {
        "all_supported": bool(claims) and not any(item["problems"] for item in claims),
        "semantic_review": "required",
        "claims": claims,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Check that every claim in a Project2Job asset is backed by a "
            "verbatim quote and that its numbers appear in the quoted text."
        )
    )
    parser.add_argument(
        "output",
        type=Path,
        help="JSON holding one or more {text, source_refs} claims, or a full pack.",
    )
    parser.add_argument(
        "--source",
        action="append",
        required=True,
        metavar="[SOURCE_ID=]PATH",
        help="A permitted source. Repeat once per file.",
    )
    args = parser.parse_args()
    try:
        instance = json.loads(args.output.read_text(encoding="utf-8"))
        report = check_claims(instance, parse_source_arguments(args.source))
    except (OSError, ValueError) as exc:
        print(json.dumps({"all_supported": False, "errors": [str(exc)]}, indent=2))
        raise SystemExit(2) from exc
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if not report["all_supported"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
