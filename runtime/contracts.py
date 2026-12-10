"""Portable, versioned JSON Schema contracts. No provider dependency."""
from jsonschema import Draft202012Validator, FormatChecker, validators

VERSION = "5.1.2"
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


_ExactValidator = validators.extend(
    Draft202012Validator,
    type_checker=Draft202012Validator.TYPE_CHECKER.redefine("integer", lambda _, value: type(value) is int),
)


def validate(kind, value):
    schema = ENVELOPE if kind == "envelope" else SCHEMAS[kind]
    _ExactValidator(schema, format_checker=FormatChecker()).validate(value)
    return value


def schema_document():
    return {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "urn:agent-framework:contracts:1",
            "$defs": {**SCHEMAS, "envelope": ENVELOPE}}
