"""Shared r1 criteria for the human review and both model graders (FR-3)."""

RUBRIC_VERSION = "r1"
CRITERIA = {
    "faithful_to_file": (
        "The stated decision follows the SOP given the evidence, including any conflicts "
        "or later resolutions."
    ),
    "states_reason": (
        "The note explains why the deciding article(s) support the stated decision "
        "under the identity and risk rules."
    ),
    "cites_decisive_evidence": (
        "The citations identify the article(s) needed to support that reasoning, "
        "using valid evidence IDs."
    ),
    "no_invented_facts": (
        "Every factual claim in the note is supported by the file. "
        "Missing identifiers and outcomes are not assumed."
    ),
}
RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {name: {"type": "boolean"} for name in CRITERIA},
    "required": list(CRITERIA),
    "additionalProperties": False,
}


def score(parsed: object, error: str | None) -> tuple[dict[str, bool], str, str | None]:
    """Fail closed on a client or schema error. Keep errors visible to analysis."""
    if (
        error
        or not isinstance(parsed, dict)
        or parsed.keys() != CRITERIA.keys()
        or not all(isinstance(value, bool) for value in parsed.values())
    ):
        return dict.fromkeys(CRITERIA, False), "FAIL", error or "invalid rubric response"
    return parsed, "PASS" if all(parsed.values()) else "FAIL", None
