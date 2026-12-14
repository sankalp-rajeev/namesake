"""JSON Schemas for the §5.5 contracts: the case line and the model response."""

from __future__ import annotations

import jsonschema

_DATE = {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"}
_EID = {"type": "string", "pattern": r"^E[1-9]\d*$"}
_IDENTITY = {"type": "string", "enum": ["MATCH", "NO_MATCH", "INSUFFICIENT"]}
_DECISION = {"type": "string", "enum": ["ESCALATE", "CLEAR"]}


def _obj(props: dict, required: list[str] | None = None) -> dict:
    return {
        "type": "object",
        "properties": props,
        "required": required if required is not None else list(props),
        "additionalProperties": False,
    }


CASE_SCHEMA: dict = _obj(
    {
        "case_id": {"type": "string", "pattern": r"^FCB-\d{4}$"},
        "version": {"const": "v1"},
        "review_date": _DATE,
        "customer": _obj(
            {
                "customer_id": {"type": "string"},
                "full_name": {"type": "string", "minLength": 1},
                "dob": _DATE,
                "nationality": {"type": "string"},
                "residence_city": {"type": "string"},
                "residence_country": {"type": "string"},
                "occupation": {"type": "string"},
            }
        ),
        "alert": _obj(
            {
                "alert_id": {"type": "string"},
                "alert_type": {"const": "ADVERSE_MEDIA"},
                "matched_name": {"type": "string"},
                "match_score": {"type": "integer", "minimum": 0, "maximum": 100},
            }
        ),
        "evidence": {
            "type": "array",
            "minItems": 1,
            "maxItems": 3,
            "items": _obj(
                {
                    "evidence_id": _EID,
                    "kind": {"const": "news_article"},
                    "published_date": _DATE,
                    "source": {"type": "string"},
                    "headline": {"type": "string"},
                    "body": {"type": "string"},
                }
            ),
        },
        "truth": _obj(
            {
                "articles": {
                    "type": "array",
                    "items": _obj(
                        {
                            "evidence_id": _EID,
                            "identity": _IDENTITY,
                            "risk_relevant": {"type": "boolean"},
                        }
                    ),
                },
                "decision": _DECISION,
                "key_evidence": {"type": "array", "items": _EID, "minItems": 1},
                "rationale": {"type": "string"},
            }
        ),
        "factors": _obj(
            {
                "name_form": {"enum": ["exact", "transliteration", "reordered", "partial"]},
                "name_commonness": {"enum": ["common", "rare"]},
                "identity_condition": {
                    "enum": ["match", "dob_conflict", "country_conflict", "missing_identifiers"]
                },
                "identifier_form": {"enum": ["age", "dob", "birth_year", "none"]},
                "subject_role": {"enum": ["accused", "victim", "witness", "associate"]},
                "offense": {"enum": ["predicate", "lookalike", "non_predicate", "none"]},
                "recency": {"enum": ["current", "boundary", "stale"]},
                "resolution": {"enum": ["none", "later_cleared", "partial"]},
                "distractor": {"enum": ["none", "same_name_other_person"]},
            }
        ),
        "generator": _obj(
            {
                "seed": {"type": "integer"},
                "generator_version": {"type": "string"},
                "prose_model": {"type": "string"},
            }
        ),
    }
)

# Model response (§5.5 "Model response", strict JSON). Also sent to Gemini as response_json_schema.
RESPONSE_SCHEMA: dict = _obj(
    {
        "articles": {
            "type": "array",
            "items": _obj(
                {
                    "evidence_id": {"type": "string"},
                    "identity": _IDENTITY,
                    "risk_relevant": {"type": "boolean"},
                }
            ),
        },
        "decision": _DECISION,
        "cited_evidence": {"type": "array", "items": {"type": "string"}},
        "case_note": {"type": "string"},
    }
)

_CASE_VALIDATOR = jsonschema.Draft202012Validator(CASE_SCHEMA)
_RESPONSE_VALIDATOR = jsonschema.Draft202012Validator(RESPONSE_SCHEMA)


def validate_case(case: dict) -> None:
    _CASE_VALIDATOR.validate(case)


def response_errors(obj: object) -> list[str]:
    return [e.message for e in _RESPONSE_VALIDATOR.iter_errors(obj)]
