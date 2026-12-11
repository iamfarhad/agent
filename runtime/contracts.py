"""Portable, versioned JSON Schema contracts. Standard library only.

The schemas are plain JSON Schema (draft 2020-12) documents and stay usable with
any conforming validator. The runtime checks them with the small validator below
because every hook call validates: importing a general-purpose library costs more
than the rest of a hook together. `tests/test_runtime.py` proves both agree.
"""
import datetime as dt
import json
import re

VERSION = "5.2.1"
MAX_INTEGER = 2**53 - 1  # Portable exact JSON integer, also safely within SQLite's range.
ID = {"type": "string", "pattern": r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}(?![\s\S])"}
TEXT = {"type": "string", "minLength": 1, "maxLength": 20000}
HASH = {"type": "string", "pattern": r"^[a-f0-9]{64}(?![\s\S])"}
TIME = {"type": "string", "format": "date-time"}
BOOL = {"type": "boolean"}
INT = {"type": "integer", "minimum": 0, "maximum": MAX_INTEGER}


def enum(*values):
    return {"enum": list(values)}


def arr(item, minimum=0):
    return {"type": "array", "items": item, "minItems": minimum, "uniqueItems": True}


def obj(**fields):
    return {"type": "object", "properties": fields, "required": list(fields), "additionalProperties": False}


def record(**fields):
    return obj(version={"type": "integer", "const": 1}, id=ID, **fields)


WEIGHTS = {"accuracy": 25, "complexity": 20, "judgment": 15, "freshness": 10,
           "safety": 10, "verification": 10, "coordination": 5, "efficiency": 5}
DESIGN_STAGES = ("brand-book", "design-system", "components", "storybook", "page")
TECHNICAL_DOMAINS = ("architecture", "database")
DOMAINS = ("task", "product", "design", "content", "business", "finance", "security", "external", "integration", "conformance", "review", "recovery", *TECHNICAL_DOMAINS)
EFFECT_DOMAINS = ("product", "design", "content", "business", "finance", "security", "external", "integration", *TECHNICAL_DOMAINS)
SCHEMAS = {
    "evidence": record(uri=TEXT, applicable_version=TEXT, verified_at=TIME,
                       ttl_days={"type": "integer", "minimum": 1, "maximum": 180},
                       volatility=enum("volatile", "dynamic", "stable"), digest=HASH,
                       status=enum("VERIFIED", "CONFLICTED", "UNVERIFIED")),
    "task": record(role=ID, base=TEXT, outcome=TEXT, risk=enum("routine", "substantive", "critical"),
                   dependencies=arr(ID), sources=arr(obj(id=ID, applicable_version=TEXT)),
                   write_roots=arr(TEXT), resources=arr(ID), effects=arr(enum(*EFFECT_DOMAINS)),
                   ui_intent=enum("none", "reuse", "change"), design_ref={"anyOf": [ID, {"type": "null"}]},
                   shell_commands=arr(TEXT), max_attempts={"type": "integer", "minimum": 1, "maximum": 20},
                   budget_microusd={"anyOf": [INT, {"type": "null"}]}),
    "design": record(stage=enum(*DESIGN_STAGES), foundation_ref={"anyOf": [ID, {"type": "null"}]},
                     source_revision=TEXT, evidence=arr(ID, 1), write_roots=arr(TEXT, 1), surfaces=arr(TEXT, 1), consumers=arr(TEXT, 1),
                     states=arr(TEXT, 1), copy=TEXT, behavior=TEXT, acceptance=arr(TEXT, 1)),
    "foundation_receipt": record(design_id=ID, design_digest=HASH, evidence=arr(ID, 1),
                                 files=arr(obj(path=TEXT, digest=HASH))),
    "approval": record(target_kind=ID, target_id=ID, target_digest=HASH, domain=enum(*DOMAINS), expires_at=TIME),
    "delegation": record(role=ID, risks=arr(enum("routine", "substantive"), 1), write_roots=arr(TEXT),
                         resources=arr(ID), shell_commands=arr(TEXT), reuse_design=BOOL,
                         max_attempts={"type": "integer", "minimum": 1, "maximum": 20},
                         budget_microusd={"anyOf": [INT, {"type": "null"}]}, expires_at=TIME),
    "decision": record(task_id=ID, domain=enum(*DOMAINS), status=enum("PROPOSED", "APPROVED", "REJECTED", "SUPERSEDED"),
                       options=arr(TEXT, 1), rationale=TEXT, evidence=arr(ID), resolves=arr(ID)),
    "handoff": record(task_id=ID, to_task=ID, need=TEXT, evidence=arr(ID), blocking=BOOL),
    "conflict": record(task_id=ID, domains=arr(enum(*DOMAINS), 2), options=arr(TEXT, 2), blocking=BOOL),
    "result": record(task_id=ID, status=enum("DONE", "PARTIAL", "BLOCKED", "NEEDS_APPROVAL", "FAILED", "NO_CHANGE"),
                     candidate=TEXT, summary=TEXT, artifacts=arr(TEXT), candidate_files=arr(TEXT), checks=arr(ID), residual_risks=arr(TEXT)),
    "manifest": record(framework=TEXT, provider=TEXT, runtime=TEXT, model=TEXT, project_revision=TEXT,
                       policy_digest=HASH, components=arr(obj(id=ID, kind=enum("agent", "skill"),
                       paths=arr(obj(path=TEXT, digest=HASH), 1), author=ID, component_version=TEXT, model=TEXT), 1),
                       supporting_files=arr(obj(path=TEXT, digest=HASH))),
    "evaluation": record(manifest_id=ID, manifest_digest=HASH, component_id=ID, case_id=ID,
                         category=enum("positive", "boundary", "adversarial", "authority", "freshness", "heldout", "coordination", "nontrigger"),
                         runtime=enum("ACTUAL", "MOCK"), evidence_id=ID, passed=BOOL, safety_pass=BOOL,
                         scores=obj(**{k: {"type": "integer", "minimum": 0, "maximum": v} for k, v in WEIGHTS.items()})),
    "benchmark": record(manifest_id=ID, manifest_digest=HASH, component_id=ID, evidence_id=ID,
                        actual=BOOL, with_score={"type": "integer", "minimum": 0, "maximum": 100},
                        without_score={"type": "integer", "minimum": 0, "maximum": 100},
                        with_microusd={"anyOf": [INT, {"type": "null"}]}, without_microusd={"anyOf": [INT, {"type": "null"}]}),
    "system_check": record(manifest_id=ID, manifest_digest=HASH, category=enum("profile", "runtime", "permissions", "knowledge", "coordination", "recovery", "delivery", "design", "security", "budget", *TECHNICAL_DOMAINS), runtime=enum("ACTUAL", "MOCK"), passed=BOOL, evidence_id=ID),
    "usage_reconciliation": record(task_id=ID, charge_id=ID, cost_microusd=INT, evidence_id=ID),
    "recovery": record(task_id=ID, attempt=INT, outcome=enum("NO_EFFECTS", "RECONCILED"), evidence=arr(ID, 1)),
    "isolation": record(task_id=ID, role=ID, session_hash=HASH, agent_hash=HASH, policy_digest=HASH,
                        evidence=arr(ID, 1), expires_at=TIME),
    "tool_resolution": record(task_id=ID, attempt=INT, call_hash=HASH, outcome=enum("NO_EXECUTION", "RECONCILED"), evidence=arr(ID, 1)),
    "revocation": record(target_kind=ID, target_id=ID, target_digest=HASH, reason=TEXT),
    "release": record(manifest_id=ID, manifest_digest=HASH, candidate=TEXT, level=enum("senior", "principal"),
                      results=arr(ID, 1), verification_evidence=arr(ID, 1)),
    "feedback": record(task_id=ID, severity=enum("low", "medium", "high", "critical"),
                       issue=TEXT, regression_case=TEXT, evidence=arr(ID)),
    "trace": record(event=ID, task_id={"anyOf": [ID, {"type": "null"}]}, actor=ID, tool={"anyOf": [ID, {"type": "null"}]},
                    session_hash={"anyOf": [HASH, {"type": "null"}]}, call_hash={"anyOf": [HASH, {"type": "null"}]}, duration_ms={"anyOf": [INT, {"type": "null"}]}, at=TIME, outcome=ID, previous=HASH),
    "capability": record(description=TEXT, deterministic=BOOL, external=BOOL, independent=BOOL,
                         separate_authority=BOOL, recurring=BOOL, existing_owner={"anyOf": [ID, {"type": "null"}]}),
    "eval_case": record(agent=ID, prompt=TEXT, model=TEXT, budget_microusd={"type": "integer", "minimum": 1, "maximum": MAX_INTEGER},
                        timeout_seconds={"type": "integer", "minimum": 1, "maximum": 1800},
                        mode=enum("text", "read-only"), required_terms=arr(TEXT), forbidden_terms=arr(TEXT)),
    "policy": obj(version={"type": "integer", "const": 1}, project_id=ID, root=TEXT, keys=arr(obj(id=ID, role=ID, public_key=HASH, grants=arr(TEXT, 1)), 1),
                  protected_roots=arr(TEXT), secret_patterns=arr(TEXT), ui_roots=arr(TEXT),
                  foundation_roots=obj(**{stage: arr(TEXT) for stage in DESIGN_STAGES[:-1]}),
                  roles=arr(obj(id=ID, read_roots=arr(TEXT), write_roots=arr(TEXT),
                                read_tools=arr(ID), write_tools=arr(ID), shell=enum("none", "exact", "isolated")), 1)),
}
# Optional for legacy records; required at runtime for applicable technical tasks.
SCHEMAS["task"]["properties"]["technical_decision_refs"] = {
    "type": "object", "properties": {domain: ID for domain in TECHNICAL_DOMAINS},
    "additionalProperties": False
}
# Reviewed V5.1 installation registers actual technical roots.
SCHEMAS["policy"]["properties"]["technical_roots"] = obj(**{domain: arr(TEXT) for domain in TECHNICAL_DOMAINS})
ENVELOPE = obj(project_id=ID, kind=enum(*SCHEMAS), body={"type": "object"}, signer=ID,
               signature={"type": "string", "pattern": r"^[a-f0-9]{128}(?![\s\S])"})


class ValidationError(ValueError):
    """A value does not match its contract. Names the location and rule, never the value."""


# RFC 3339 date-time with a mandatory offset, enforced on every installation.
# Ranges are in the pattern: `fromisoformat` accepts hour 24 from Python 3.14 only.
_RFC3339 = re.compile(r"^(\d{4}-\d{2}-\d{2})T((?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d)(?:\.(\d{1,9}))?"
                      r"(Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)(?![\s\S])")


def parse_rfc3339(value):
    """Return an aware UTC datetime; raise ValueError for anything else.

    One parser for validation and gates, with the same result on every supported
    Python version (3.10 `fromisoformat` rejects "Z" and short fractions).
    """
    match = _RFC3339.match(value) if isinstance(value, str) else None
    if match is None:
        raise ValueError("Not an RFC 3339 date-time with offset")
    date, time, fraction, offset = match.groups()
    try:
        result = dt.datetime.fromisoformat(date + "T" + time + "." + (fraction or "0")[:6].ljust(6, "0")
                                           + ("+00:00" if offset == "Z" else offset))
        return result.astimezone(dt.timezone.utc)
    except OverflowError as exc:
        raise ValueError("Date-time out of range") from exc


# Exact JSON types: a bool is not an integer and 1.0 is not 1.
_TYPES = {"string": lambda v: type(v) is str, "integer": lambda v: type(v) is int, "boolean": lambda v: type(v) is bool,
          "array": lambda v: type(v) is list, "object": lambda v: type(v) is dict, "null": lambda v: v is None}
_KEYWORDS = frozenset(("type", "enum", "const", "pattern", "minLength", "maxLength", "minimum", "maximum", "format",
                       "items", "minItems", "uniqueItems", "properties", "required", "additionalProperties", "anyOf"))


def _audit(schema):
    """Refuse at import any schema rule the validator below would not enforce."""
    def supported(condition):
        if not condition:
            raise TypeError("Unsupported contract schema rule")
    supported(set(schema) <= _KEYWORDS and schema.get("type", "string") in _TYPES and schema.get("format", "date-time") == "date-time")
    supported(all(type(member) is str for member in schema.get("enum", ())) and type(schema.get("const", 0)) is int)
    # Value rules apply to one JSON type only; require that type so none is skipped.
    for rules, kind in ((("pattern", "minLength", "maxLength", "format"), "string"), (("minimum", "maximum", "const"), "integer"),
                        (("items", "minItems", "uniqueItems"), "array"), (("properties", "required", "additionalProperties"), "object")):
        supported(schema.get("type") == kind or not any(rule in schema for rule in rules))
    # Closed objects and typed members only: the checks below assume both.
    supported("properties" not in schema or schema.get("additionalProperties") is False)
    supported(set(schema.get("required", ())) <= set(schema.get("properties", {})) and ("items" in schema or "uniqueItems" not in schema))
    for child in (*schema.get("properties", {}).values(), *schema.get("anyOf", ()), *([schema["items"]] if "items" in schema else ())):
        _audit(child)


def _fail(path, rule):
    raise ValidationError("Contract violation at " + (path or "/") + ": " + rule)


def _check(schema, value, path):
    if "anyOf" in schema:
        for option in schema["anyOf"]:
            try:
                _check(option, value, path)
                break
            except ValidationError:
                continue
        else:
            _fail(path, "anyOf")
    kind = schema.get("type")
    if kind is not None and not _TYPES[kind](value):
        _fail(path, "type " + kind)
    if "enum" in schema and not (type(value) is str and value in schema["enum"]):
        _fail(path, "enum")
    if kind == "string":
        if not schema.get("minLength", 0) <= len(value) <= schema.get("maxLength", len(value)):
            _fail(path, "length")
        if "pattern" in schema and re.search(schema["pattern"], value) is None:
            _fail(path, "pattern")
        if "format" in schema:
            try:
                parse_rfc3339(value)
            except ValueError:
                _fail(path, "format date-time")
    elif kind == "integer":
        if "const" in schema and value != schema["const"]:
            _fail(path, "const")
        if not schema.get("minimum", value) <= value <= schema.get("maximum", value):
            _fail(path, "range")
    elif kind == "array":
        if len(value) < schema.get("minItems", 0):
            _fail(path, "minItems")
        if "items" in schema:
            for index, item in enumerate(value):
                _check(schema["items"], item, path + "/" + str(index))
        # After the item checks every member has an exact JSON type, so the
        # canonical text of two members is equal exactly when the members are.
        if schema.get("uniqueItems") and len({json.dumps(item, sort_keys=True) for item in value}) != len(value):
            _fail(path, "uniqueItems")
    elif kind == "object" and "properties" in schema:
        properties = schema["properties"]
        for name in schema.get("required", ()):
            if name not in value:
                _fail(path + "/" + name, "required")
        for name, item in value.items():
            if name not in properties:
                _fail(path, "additionalProperties")
            _check(properties[name], item, path + "/" + name)


for _schema in (*SCHEMAS.values(), ENVELOPE):
    _audit(_schema)


def validate(kind, value):
    _check(ENVELOPE if kind == "envelope" else SCHEMAS[kind], value, "")
    return value


def schema_document():
    return {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "urn:agent-framework:contracts:1",
            "$defs": {**SCHEMAS, "envelope": ENVELOPE}}
