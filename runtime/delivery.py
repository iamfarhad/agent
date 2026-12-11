"""Lightweight delivery planner and observational hooks (no signing or authorization).

Standard-library only. The strict controller remains independent; nothing in this
module grants, records or substitutes for a signed approval or a release gate.
The `hook` command runs once per observed event: modules only setup or planning
need are imported where they are used.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shlex
import sqlite3
import stat
import sys

VERSION = "5.2.1"
LEVELS = ("trivial", "local", "feature", "architecture", "greenfield")
IMPACTS = frozenset(("product", "architecture", "database", "ui", "copy", "backend",
                     "frontend", "mobile", "business", "platform", "security", "finance",
                     "privacy", "availability", "external", "integration"))
RISKS = frozenset(("security", "finance", "privacy", "availability", "database", "external", "integration"))
ROLES = frozenset(("product-manager", "business-development-lead", "senior-software-architect",
                   "dba-lead", "design-lead", "content-lead", "software-engineer-lead",
                   "backend-lead", "frontend-lead", "mobile-lead", "platform-devops-lead",
                   "security-reliability-lead", "qa-lead", "code-reviewer", "marketing-manager",
                   "seo-lead", "social-media-lead"))
WRITERS = frozenset(("software-engineer-lead", "backend-lead", "frontend-lead", "mobile-lead",
                     "platform-devops-lead", "content-lead", "design-lead", "dba-lead"))
EVENTS = ("SessionStart", "SessionEnd", "SubagentStart", "SubagentStop", "TaskCreated", "TaskCompleted",
          "PreToolUse", "PostToolUse", "PostToolUseFailure", "PermissionDenied")
DISPATCH_TOOLS = frozenset(("Agent", "Task", "Workflow"))
TOOLS = DISPATCH_TOOLS | frozenset(("SubagentHandback", "TaskCreate", "TaskUpdate", "Skill",
                                  "Bash", "PowerShell", "Edit", "Write", "MultiEdit", "NotebookEdit"))
CONFIG = ".claude/agent-team-delivery.json"
SETTINGS = ".claude/settings.local.json"
WORKFLOW = ".claude/workflows/team-delivery.js"
PROTECTED = (".git", ".claude", ".agent-framework", ".mcp.json", "CLAUDE.md", "AGENTS.md")
MAX_INPUT = 4 * 1024 * 1024


class DeliveryError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise DeliveryError(message)


def read_json(path):
    require(path.is_file() and not path.is_symlink(), "Missing/unsafe JSON file: " + path.name)
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def json_input():
    raw = sys.stdin.buffer.read(MAX_INPUT + 1)
    require(len(raw) <= MAX_INPUT, "Input exceeds metadata limit")
    return json.loads(raw)


def strings(value, allowed, name):
    require(isinstance(value, list) and all(isinstance(x, str) and x in allowed for x in value), "Invalid " + name)
    require(len(set(value)) == len(value), "Duplicate " + name)
    return set(value)


def boolean(data, key, default=False):
    value = data.get(key, default)
    require(type(value) is bool, "Invalid " + key)
    return value


def safe_root(project):
    root = Path(project).resolve(strict=True)
    require(root.is_dir(), "Project directory required")
    # The approved installer selects the actual target checkout. No implicit Git switch.
    require((root / ".git").exists(), "Use the exact Git checkout root")
    require(not (root / ".claude").is_symlink(), "Refuse symlinked .claude")
    return root


def validate_policy(policy):
    require(isinstance(policy, dict) and set(policy) == {"schema", "mode", "governed_impacts", "native_local_build"}, "Invalid delivery policy fields")
    require(type(policy["schema"]) is int and policy["schema"] == 1, "Unsupported delivery policy schema")
    require(policy["mode"] in ("lightweight", "governed"), "Select lightweight or governed explicitly")
    strings(policy["governed_impacts"], IMPACTS, "governed_impacts")
    boolean(policy, "native_local_build")
    return policy


def settings_file(root, relative):
    p = root / relative
    require(not p.is_symlink(), "Refuse symlinked delivery settings")
    if not p.exists():
        return {}
    value = read_json(p)
    require(isinstance(value, dict), "Settings must be a JSON object")
    return value


def has_governed_hook(root):
    # Detect the reviewed controller's generated hooks in project files. Managed,
    # plugin, user and external policy still require real operator review.
    for path in (".claude/settings.json", SETTINGS):
        settings = settings_file(root, path)
        hooks = settings.get("hooks", {})
        require(isinstance(hooks, dict), "Malformed existing hooks")
        for groups in hooks.values():
            require(isinstance(groups, list), "Malformed existing hook groups")
            for group in groups:
                require(isinstance(group, dict) and isinstance(group.get("hooks"), list), "Malformed existing hook group")
                for handler in group["hooks"]:
                    require(isinstance(handler, dict), "Malformed existing hook handler")
                    cmd = handler.get("command", "")
                    if isinstance(cmd, str) and re.search(r"\bagentctl\b.*\bhook\b.*--mode\s+['\"]?governed\b", cmd):
                        return True
    return False


def load_policy(root):
    policy = validate_policy(read_json(root / CONFIG))
    require(policy["mode"] == "governed" or not has_governed_hook(root), "Existing governed hooks detected; do not downgrade. Operator migration required.")
    return policy


def fold(value):
    """Comparison key for deny-lists: equal for every spelling one file can have."""
    import unicodedata
    return unicodedata.normalize("NFC", unicodedata.normalize("NFC", value).casefold())


PROTECTED_FOLDED = frozenset(item.casefold() for item in PROTECTED)  # ASCII names: already normalized.


def relative_scope(path, root=None):
    require(isinstance(path, str) and path and len(path) <= 512 and not any(c in path for c in "\\\x00\n\r*?[]"), "Invalid scope path")
    p = PurePosixPath(path)
    require(not p.is_absolute() and p.as_posix() == path and all(x not in (".", "..") for x in p.parts) and p.parts, "Scope must be a normalized relative path")
    # A case-insensitive filesystem opens ".CLAUDE" as ".claude": compare folded names.
    parts = [fold(x) for x in p.parts]
    require(not any(x in PROTECTED_FOLDED for x in parts), "Protected scope path")
    require(not any(x == ".env" or x.startswith(".env.") or x.endswith((".pem", ".key")) for x in parts), "Sensitive scope path")
    if root is not None:
        # Check existing ancestors as well as future files. No symlink traversal.
        for i in range(1, len(p.parts) + 1):
            require(not root.joinpath(*p.parts[:i]).is_symlink(), "Symlink scope is not supported")
    return path


def overlap(a, b):
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def _make_plan(spec, policy, root=None):
    """Parent supplies evidence-based classification, not a model authorization token."""
    validate_policy(policy)
    required = {"level", "impacts", "available_roles", "architecture_fit", "writers", "brief_ref"}
    optional = {"product_questions", "layout_brief", "unknown_impact", "separate_qa", "replay_safe", "intent"}
    require(isinstance(spec, dict) and required <= set(spec) <= required | optional, "Invalid plan input fields")
    require(spec["level"] in LEVELS, "Invalid work level")
    require(spec.get("intent", "change") in ("change", "review", "evaluate"), "Invalid intent")
    intent = spec.get("intent", "change")
    impacts = strings(spec["impacts"], IMPACTS, "impacts")
    available = strings(spec["available_roles"], ROLES, "available_roles")
    fit = spec["architecture_fit"]
    require(fit in ("existing", "changed", "unknown"), "Invalid architecture_fit")
    require(isinstance(spec["brief_ref"], str) and 0 < len(spec["brief_ref"].strip()) <= 512, "Use a unique task and base revision reference")
    flags = {k: boolean(spec, k) for k in optional - {"intent"}}
    require(not flags["layout_brief"] or "ui" in impacts, "Layout brief requires UI impact")
    require(fit != "changed" or "architecture" in impacts, "Changed architecture requires architecture impact")
    level = LEVELS.index(spec["level"])
    if impacts or spec["writers"] or flags["product_questions"] or fit != "existing" or flags["unknown_impact"]:
        level = max(level, 1)
    if "architecture" in impacts or fit == "changed":
        level = max(level, 3)
    if spec["level"] == "greenfield":
        level = 4
    risks = sorted(impacts & RISKS)
    required_mode = "governed" if policy["mode"] == "governed" or set(policy["governed_impacts"]) & impacts else "lightweight"
    stages = []
    missing = set()
    blocked = []
    writers = spec["writers"]
    require(isinstance(writers, list) and len(writers) <= 2, "Use one writer or at most two independent slices")
    if intent != "change":
        require(not writers, "Read-only review/evaluation planning has no writers")
    seen_roles = set()
    for w in writers:
        require(isinstance(w, dict) and set(w) == {"role", "paths", "resources"}, "Invalid writer fields")
        require(isinstance(w["role"], str) and w["role"] in WRITERS and w["role"] not in seen_roles, "Invalid/duplicate writer role")
        seen_roles.add(w["role"])
        require(isinstance(w["paths"], list) and 0 < len(w["paths"]) <= 64, "Writer needs narrow explicit paths")
        paths = [relative_scope(p, root) for p in w["paths"]]
        require(len({fold(x) for x in paths}) == len(paths), "Duplicate writer paths")
        require(isinstance(w["resources"], list) and all(isinstance(r, str) and re.fullmatch(r"[A-Za-z0-9_.:-]{1,100}", r) for r in w["resources"]), "Invalid shared resource identifiers")
        require(len(set(w["resources"])) == len(w["resources"]), "Duplicate resources")
    if len(writers) == 2:
        a, b = writers
        require(not any(overlap(fold(p), fold(q)) for p in a["paths"] for q in b["paths"]), "Overlapping writer scopes; serialize or narrow them")
        require(not (set(a["resources"]) & set(b["resources"])), "Shared write resources; serialize")
    def stage(name, tasks, *, executor="read-only", depends=()):
        if not tasks:
            return
        for t in tasks:
            if t["role"] not in available:
                missing.add(t["role"])
        stages.append({"id": name, "depends_on": list(depends), "executor": executor, "tasks": tasks})

    def task(role, action, scope=None):
        return {"role": role, "action": action, **({"scope": scope} if scope else {})}

    def deps(*names):
        existing = {s["id"] for s in stages}
        return [name for name in names if name in existing]

    def terminal_dependencies():
        # Join only actual prerequisite leaves; independent branches can progress.
        consumed = {dep for s in stages for dep in s["depends_on"]}
        return [s["id"] for s in stages if s["id"] not in consumed]

    if intent == "evaluate":
        # No model evaluation is launched by this route. Budget and real signed cases first.
        return {"schema": 1, "intent": intent, "level": LEVELS[level], "impacts": sorted(impacts), "risks": risks,
                "required_mode": required_mode, "stages": [], "missing_roles": [],
                "blocked": ["Use the separately authorized qualification workflow; no automatic live evaluation."],
                "qualification": "NOT_ESTABLISHED", "authorization": "NONE"}
    if intent == "change":
        if impacts & {"external", "integration"}:
            blocked.append("Separate external/integration authorization required; plan local work separately before any mutation.")
        if level == 4 or flags["product_questions"] or (level >= 2 and "product" in impacts):
            stage("product", [task("product-manager", "Resolve only consequential unanswered requirements and acceptance. Reuse an active PM session or invoke the named subagent; ask owner through parent.")])
        decision = []
        if level >= 2 or fit != "existing":
            decision.append(task("senior-software-architect", "Read current ADRs and produce a short fit note if unchanged. Do not edit any ADR unless a specific material decision changes; identify only the affected ADRs."))
        if impacts & {"security", "finance", "privacy"}:
            decision.append(task("security-reliability-lead", "Check mandatory security/financial/privacy controls, abuse paths, step-up policy and negative acceptance; escalate uncertainty before build."))
        if "business" in impacts:
            decision.append(task("business-development-lead", "Review affected commercial terms and unit economics; no commitments."))
        if "platform" in impacts or "availability" in impacts:
            decision.append(task("platform-devops-lead", "Check deployment/operational contracts, failures and rollback; no live changes."))
        # Two at a time; the stage runner enforces that limit without re-planning.
        stage("decision", decision, depends=deps("product"))
        if "database" in impacts:
            stage("data", [task("dba-lead", "Resolve only affected schema/query/transaction/migration contracts and safe validation; no live SQL.")], depends=deps("product", "decision"))
        if "copy" in impacts:
            if flags["layout_brief"]:
                stage("design-brief", [task("design-lead", "Return state IDs, slots, length/locale/accessibility constraints and questions; no final Figma write or placeholder approval.")], depends=deps("product", "decision"))
            stage("content", [task("content-lead", "Return exact strings and variants for approved states and layout slots. Propose scoped voice/terminology reference updates only if necessary.")], depends=deps("product", "decision", "design-brief"))
        if "ui" in impacts:
            stage("design", [task("design-lead", "Use the approved text and state contract; reuse current foundations. Return final design proposal and conformance criteria; no external write in this phase.")], depends=deps("product", "decision", "design-brief", "content"))
        if flags["unknown_impact"]:
            blocked.append("Impact unknown: resolve discovery and rerun plan before mutation.")
        if fit == "unknown":
            blocked.append("Architecture fit unknown: obtain Architect result and replan affected scope before mutation.")
        if (impacts & {"backend", "frontend", "mobile", "architecture", "database", "platform"} or level >= 2) and "software-engineer-lead" not in available:
            missing.add("software-engineer-lead")
        if writers and level >= 2:
            stage("engineering", [task("software-engineer-lead", "Validate actual approved contracts, smallest implementation slices and dependencies, file/resource ownership, acceptance and test/rollback plan. No code changes.")], depends=terminal_dependencies())
        if writers:
            # Native workflow agents may replay after a stall. Only explicitly opted-in,
            # low-risk reversible local work is eligible; all else uses parent dispatch.
            native = (required_mode == "lightweight" and policy["native_local_build"] and flags["replay_safe"]
                      and not risks and level <= 2 and not impacts & {"architecture", "database", "ui", "copy", "business", "platform"}
                      and not flags["unknown_impact"] and fit == "existing" and all(w["role"] in {"software-engineer-lead", "backend-lead", "frontend-lead", "mobile-lead"} for w in writers))
            stage("build", [task(w["role"], "Implement only the exact approved local slice; inspect existing diff first, preserve other changes, run focused tests, report paths/evidence and stop on uncertainty.", w) for w in writers],
                  executor="native-local" if native else "parent", depends=terminal_dependencies())
        elif level == 0:
            # A direct parent correction does not require an extra agent invocation.
            pass
        else:
            blocked.append("No approved writer scope proposed; determine local slices before mutation.")
    if intent == "change" and writers and level > 0:
        # No extra model merely to run deterministic project commands. The parent
        # executes the reviewed checks after slice-specific tests and before review.
        stages.append({"id": "validate", "depends_on": terminal_dependencies(), "executor": "parent-checks", "tasks": []})
    if level > 0 or intent == "review":
        review = [task("code-reviewer", "Review exact candidate and acceptance independently; report findings and missing negative tests. Do not fix or approve your own work.")]
        if impacts & {"security", "finance", "privacy"}:
            review.append(task("security-reliability-lead", "Review actual candidate for policy, abuse, bypass and fail-closed behavior; no implementation or self-approval."))
        if flags["separate_qa"] or level >= 3:
            review.append(task("qa-lead", "Check actual regression/edge/failure evidence and independently verify required tests.") )
        if "ui" in impacts:
            review.append(task("design-lead", "Check candidate against the independently approved design/text/states; do not approve your own implementation."))
        if "database" in impacts:
            review.append(task("dba-lead", "Check candidate data contracts, migration safety and relevant test/query evidence; no live SQL."))
        if "architecture" in impacts:
            review.append(task("senior-software-architect", "Check candidate against the approved architecture delta; do not rewrite unaffected ADRs."))
        stage("review", review, depends=terminal_dependencies())
    if missing:
        blocked.append("Missing required role(s): " + ", ".join(sorted(missing)))
    return {"schema": 1, "intent": intent, "level": LEVELS[level], "impacts": sorted(impacts), "risks": risks,
            "required_mode": required_mode, "stages": stages, "missing_roles": sorted(missing), "blocked": blocked,
            "direct_parent_build": intent == "change" and level == 0 and not writers,
            "validation": {"per_slice": "Run focused tests as each slice is ready; serialize shared mutable test fixtures.",
                           "integrated": "Run the affected project-required full suites once on the integrated candidate. Reuse exact unchanged-input evidence only with identical candidate, command, dependencies, configuration and environment; never waive required gates.",
                           "repair": "Parent may fix a small in-scope review finding under existing authority; otherwise resume the responsible worker. Re-run affected tests and independent review of the new candidate; no automatic retry of uncertain effects.",
                           "report": "Report actual commands, exit codes, failed checks and scoped skips with reasons. Unrun required checks block integration."},
            "scheduling": {"max_parallel_workers": 2, "join": "Wait only on a real dependency or integrated candidate; do not make a completed slice wait to run its focused checks.",
                           "progress": "Report active/last observed workers and concrete blockers, not a time estimate."},
            "qualification": "NOT_ESTABLISHED", "authorization": "NONE"}


def make_plan(spec, policy, root=None):
    result = _make_plan(spec, policy, root)
    # Bind routing to the declared task, reviewed inputs, and checkout. Not a signature.
    payload = {"plan": result, "input": spec, "policy": policy, "root": str(root) if root else None}
    result["plan_id"] = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return result


def hooks(root):
    require(os.name != "nt", "Use WSL or reviewed native hook configuration on Windows")
    command = " ".join(shlex.quote(s) for s in (sys.executable, "-I", "-m", "delivery", "hook", "--project", str(root)))
    result = {}
    for event in EVENTS:
        handler = {"type": "command", "command": command, "timeout": 5}
        group = {"hooks": [handler]}
        if event == "PreToolUse":
            group["matcher"] = "Agent|Task|Workflow"
        elif event == "PostToolUse":
            group["matcher"] = "|".join(sorted(TOOLS))
        elif event in ("PostToolUseFailure", "PermissionDenied"):
            group["matcher"] = "*"
        # Sparse telemetry only: don't spawn a process for each successful Read,
        # Glob or Grep. Asynchronous post events do not delay the model loop;
        # they may be lost at shutdown. They never authorize/block anything.
        if event in ("PostToolUse", "PostToolUseFailure", "PermissionDenied"):
            handler["async"] = True
        result[event] = [group]
    return {"hooks": result}


def generated_hook(command, root):
    """True only for the exact command shape `hooks()` generates for this checkout."""
    if not isinstance(command, str) or " -I -m delivery hook --project " not in command:
        return False
    try:
        tokens = shlex.split(command)
    except ValueError:
        return False
    return (len(tokens) == 7 and tokens[1:] == ["-I", "-m", "delivery", "hook", "--project", str(root)]
            and os.path.isabs(tokens[0]) and re.fullmatch(r"(python|pypy)[0-9.]*", os.path.basename(tokens[0])) is not None)


def outdated_handlers(groups, fragment):
    """Yield (event, group, handlers): delivery observer entries that are not the current generated group."""
    for name, existing in groups.items():
        for group in existing:
            if group in fragment["hooks"].get(name, ()):
                continue
            found = [h for h in group["hooks"] if isinstance(h.get("command"), str) and " -I -m delivery hook --project " in h["command"]]
            if found:
                yield name, group, found


def checked_groups(settings):
    groups = settings.get("hooks", {})
    require(isinstance(groups, dict), "Malformed settings hooks")
    for existing in groups.values():
        require(isinstance(existing, list), "Malformed existing hook groups")
        for group in existing:
            require(isinstance(group, dict) and isinstance(group.get("hooks"), list), "Malformed hook group")
            require(all(isinstance(handler, dict) for handler in group["hooks"]), "Malformed hook handler")
    return groups


def stale_hooks(settings, root):
    """Count outdated observer entries: (replaceable by `setup --upgrade`, needing a manual edit)."""
    found = [h for _, _, group in outdated_handlers(checked_groups(settings), hooks(root)) for h in group]
    replaceable = sum(generated_hook(h["command"], root) for h in found)
    return replaceable, len(found) - replaceable


def merge_hooks(settings, fragment, root=None, upgrade=False):
    """Add the generated observer hooks; return the number of replaced entries.

    An entry from an earlier runtime (same generated shape, same checkout, another
    interpreter) is replaced only with `upgrade`. Unknown hooks, strict controller
    hooks and a delivery hook of any other shape are never changed.
    """
    settings.setdefault("hooks", {})
    groups = checked_groups(settings)
    outdated = list(outdated_handlers(groups, fragment))
    for _, _, found in outdated:
        require(upgrade and root is not None and all(generated_hook(h["command"], root) for h in found),
                "Earlier or custom delivery hook present. Review it, then rerun setup with --upgrade to replace "
                "this checkout's own generated entries; change any other entry by hand")
    for name, group, found in outdated:
        rest = [h for h in group["hooks"] if h not in found]
        position = next(i for i, g in enumerate(groups[name]) if g is group)
        if rest:
            groups[name][position] = {**group, "hooks": rest}
        else:
            del groups[name][position]
    for name, additions in fragment["hooks"].items():
        existing = groups.setdefault(name, [])
        for addition in additions:
            if addition not in existing:
                existing.append(addition)
    for name in {name for name, _, _ in outdated}:
        if not groups[name]:
            del groups[name]
    return sum(len(found) for _, _, found in outdated)


def atomic_write(path, data):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    require(not path.parent.is_symlink() and not path.is_symlink(), "Refuse symlinked settings")
    import tempfile
    fd, temporary = tempfile.mkstemp(prefix=".delivery-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def atomic_json(path, value):
    atomic_write(path, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def setup(root, policy, workflow_source, upgrade=False):
    """Run only after local installation approval; never changes authority settings.

    `upgrade` replaces exactly two generated artifacts of an earlier runtime: this
    checkout's own observer hook entries and the installed stage workflow. The
    delivery policy, permissions and every other hook are never replaced.
    """
    validate_policy(policy)
    path = root / CONFIG
    if path.exists() or path.is_symlink():
        require(load_policy(root) == policy, "Existing delivery policy differs; operator review/migration required")
    require(policy["mode"] == "governed" or not has_governed_hook(root), "Existing governed hooks detected; operator migration required")
    source = Path(workflow_source)
    require(source.name == "team-delivery.js" and source.is_file() and not source.is_symlink(), "Select the reviewed native workflow source")
    workflow = source.read_bytes()
    require(0 < len(workflow) <= 128 * 1024 and workflow.startswith(b"export const meta = {"), "Invalid native workflow source")
    destination = root / WORKFLOW
    require(not destination.parent.is_symlink() and not destination.is_symlink(), "Refuse symlinked workflow destination")
    previous = None
    if destination.exists():
        require(destination.is_file(), "Existing native workflow is not a regular file")
        current = destination.read_bytes()
        if current != workflow:
            require(upgrade, "Existing native workflow differs. Review the difference, then rerun setup with --upgrade to replace it")
            previous = hashlib.sha256(current).hexdigest()
    before = settings_file(root, SETTINGS)
    # Validate all merging before any write. No automatic changes to permissions.
    import copy
    after = copy.deepcopy(before)
    replaced = merge_hooks(after, hooks(root), root, upgrade)
    if not path.exists():
        atomic_json(path, policy)
    if previous is not None or not destination.exists():
        atomic_write(destination, workflow)
    if before != after:
        atomic_json(root / SETTINGS, after)
    return {"mode": policy["mode"], "policy": CONFIG, "settings": SETTINGS, "activity": "CONFIGURED_NOT_VERIFIED",
            "workflow": WORKFLOW, "workflow_sha256": hashlib.sha256(workflow).hexdigest(),
            "replaced_workflow_sha256": previous, "replaced_hook_entries": replaced, "authorization": "NONE"}


def fingerprint(root, value):
    if not isinstance(value, str) or not value or len(value) > 1024:
        return None
    return hashlib.sha256((str(root) + "\0" + value).encode()).hexdigest()


def activity_path(root):
    return Path.home().resolve() / ".local" / "state" / "agent-team" / "activity" / hashlib.sha256(str(root).encode()).hexdigest()


def activity_db(root):
    state = activity_path(root)
    require(not state.resolve().is_relative_to(root), "Activity state must be outside project")
    require(not state.is_symlink() and state.resolve() == state.absolute(), "Refuse symlinked activity directory")
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    require(not state.is_symlink() and state.resolve() == state.absolute(), "Refuse symlinked activity directory")
    if os.name == "posix":
        info = state.stat()
        require(info.st_uid == os.getuid() and stat.S_IMODE(info.st_mode) & 0o077 == 0, "Activity directory must be owner-private")
    path = state / "events.sqlite3"
    require(not path.is_symlink(), "Refuse symlinked activity database")
    # Private directory protects sqlite sidecars; the file itself is private too.
    require(not path.exists() or path.is_file(), "Activity database must be a regular file")
    fd = os.open(path, os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0), 0o600)
    try:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "Activity file must be regular and unlinked from other names")
        if os.name == "posix":
            require(info.st_uid == os.getuid() and stat.S_IMODE(info.st_mode) & 0o077 == 0, "Activity file must be owner-private")
    finally:
        os.close(fd)
    db = sqlite3.connect(path, timeout=3)
    try:
        db.execute("CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, ts TEXT NOT NULL, event TEXT NOT NULL, session TEXT NOT NULL, worker TEXT, task TEXT, tool TEXT, call TEXT, role TEXT, duration_ms INTEGER)")
        db.execute("CREATE INDEX IF NOT EXISTS events_session ON events(session)")
        db.execute("CREATE INDEX IF NOT EXISTS events_call ON events(session,call,event)")
        db.commit()
    except BaseException:
        db.close()
        raise
    return db


def observe(root, event):
    require(isinstance(event, dict) and event.get("hook_event_name") in EVENTS, "Unsupported activity event")
    name = event["hook_event_name"]
    cwd = event.get("cwd")
    require(isinstance(cwd, str) and Path(cwd).resolve().is_relative_to(root), "Activity from different checkout")
    session = fingerprint(root, event.get("session_id"))
    require(session is not None, "Missing activity session ID")
    worker = fingerprint(root, event.get("agent_id"))
    task_id = fingerprint(root, event.get("task_id"))
    call = fingerprint(root, event.get("tool_use_id"))
    role = event.get("agent_type")
    role = role if isinstance(role, str) and role in ROLES else "other"
    tool = event.get("tool_name")
    tool = tool if isinstance(tool, str) and tool in TOOLS else "other" if tool is not None else None
    if name == "PostToolUse" and tool not in TOOLS:
        return  # Do not log every successful file read/search.
    if name == "PreToolUse" and tool not in DISPATCH_TOOLS:
        return
    duration = event.get("duration_ms")
    duration = duration if type(duration) is int and 0 <= duration <= 86_400_000 else None
    db = activity_db(root)
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            if call and db.execute("SELECT 1 FROM events WHERE session=? AND call=? AND event=?", (session, call, name)).fetchone():
                return
            db.execute("INSERT INTO events(ts,event,session,worker,task,tool,call,role,duration_ms) VALUES(?,?,?,?,?,?,?,?,?)",
                       (datetime.now(timezone.utc).isoformat(), name, session, worker, task_id, tool, call, role, duration))
    finally:
        db.close()


def summary(root, session=None):
    rows = []
    selected = fingerprint(root, session) if session is not None else None
    require(session is None or selected is not None, "Invalid session ID")
    if (activity_path(root) / "events.sqlite3").exists():
        db = activity_db(root)
        try:
            query = "SELECT event,session,worker,task,tool,role,duration_ms,ts FROM events"
            rows = db.execute(query + (" WHERE session=?" if selected else ""), (selected,) if selected else ()).fetchall()
        finally:
            db.close()
    counts = Counter(r[0] for r in rows)
    starts = {(r[1], r[2]) for r in rows if r[0] == "SubagentStart" and r[2]}
    stops = {(r[1], r[2]) for r in rows if r[0] == "SubagentStop" and r[2]}
    workers = {}
    for event, sid, worker, task, tool, role, duration, ts in rows:
        if not worker:
            continue
        w = workers.setdefault((sid, worker), {"worker": worker, "session": sid, "role": role, "first_start": None,
                                                "last_stop": None, "last_observed": ts, "observed_tool_returns": 0,
                                                "observed_tool_failures": 0, "observed_denials": 0})
        if role != "other":
            w["role"] = role
        w["last_observed"] = max(w["last_observed"], ts)
        if event == "SubagentStart":
            w["first_start"] = min(w["first_start"] or ts, ts)
        elif event == "SubagentStop":
            w["last_stop"] = max(w["last_stop"] or ts, ts)
        elif event == "PostToolUse":
            w["observed_tool_returns"] += 1
        elif event == "PostToolUseFailure":
            w["observed_tool_failures"] += 1
        elif event == "PermissionDenied":
            w["observed_denials"] += 1
    for w in workers.values():
        a, b = w["first_start"], w["last_stop"]
        w["observed_span_seconds"] = round((datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds(), 3) if a and b and b >= a else None
        w["state"] = "STOP_OBSERVED" if b else "STOP_NOT_OBSERVED" if a else "START_NOT_OBSERVED"
    return {"status": "OBSERVED_NOT_GOVERNED" if rows else "NO_EVENTS_OBSERVED", "events": dict(counts),
            "distinct_workers_started": len(starts), "distinct_workers_stopped": len(stops),
            "worker_ids_without_observed_stop": len(starts - stops),
            "worker_ids_without_observed_start": len(stops - starts),
            "roles_started": dict(Counter(r[5] for r in rows if r[0] == "SubagentStart")),
            "distinct_tasks_created": len({(r[1], r[3]) for r in rows if r[0] == "TaskCreated" and r[3]}),
            "distinct_tasks_marked_complete": len({(r[1], r[3]) for r in rows if r[0] == "TaskCompleted" and r[3]}),
            "handback_tool_returns": sum(r[0] == "PostToolUse" and r[4] == "SubagentHandback" for r in rows),
            "tool_duration_ms_sum": sum(r[6] for r in rows if r[6] is not None),
            "tool_duration_samples": sum(r[6] is not None for r in rows),
            "recent_workers": sorted(workers.values(), key=lambda w: w["last_observed"], reverse=True)[:50],
            "coverage": "Sparse observations; not all calls or lifecycle events are guaranteed. Missing stop is not proof of running. Async events may arrive late. Tool times may overlap.",
            "tokens": None, "cost": None, "qualification": "NOT_ESTABLISHED", "authorization": "NONE"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    sub = parser.add_subparsers(dest="command", required=True)
    for cmd in ("setup", "hooks", "plan", "hook", "summary", "status"):
        p = sub.add_parser(cmd)
        p.add_argument("--project", required=True)
        if cmd == "setup":
            p.add_argument("--mode", choices=("lightweight", "governed"), required=True)
            p.add_argument("--workflow-source", required=True)
            p.add_argument("--governed-impact", choices=sorted(IMPACTS), action="append", default=[])
            p.add_argument("--native-local-build", action="store_true")
            p.add_argument("--upgrade", action="store_true",
                           help="Replace this checkout's own generated hook entries and stage workflow from an earlier runtime")
        if cmd == "summary":
            p.add_argument("--session")
    args = parser.parse_args(argv)
    try:
        root = safe_root(args.project)
        if args.command == "setup":
            result = setup(root, {"schema": 1, "mode": args.mode, "governed_impacts": sorted(set(args.governed_impact)), "native_local_build": args.native_local_build}, args.workflow_source, args.upgrade)
        elif args.command == "hooks":
            result = hooks(root)
        elif args.command == "plan":
            result = make_plan(json_input(), load_policy(root), root)
        elif args.command == "summary":
            result = summary(root, args.session)
        elif args.command == "status":
            policy = load_policy(root)
            local_settings = settings_file(root, SETTINGS)
            shared_settings = settings_file(root, ".claude/settings.json")
            configured = local_settings.get("hooks", {})
            explicitly_disabled = any(x.get("disableAllHooks") is True for x in (local_settings, shared_settings))
            expected = hooks(root)["hooks"]
            require(isinstance(configured, dict), "Malformed settings hooks")
            missing = [k for k, groups in expected.items() if not isinstance(configured.get(k), list) or not all(g in configured[k] for g in groups)]
            stale, custom = stale_hooks(local_settings, root)
            result = {"mode": policy["mode"], "runtime": VERSION, "missing_hook_events": missing,
                      "configuration": "UPGRADE_REQUIRED" if stale and not custom else "INCOMPLETE" if custom or missing or explicitly_disabled or not (root / WORKFLOW).is_file() else "CONFIGURED_NOT_VERIFIED",
                      "stale_hook_entries": stale, "custom_hook_entries": custom,
                      "next_step": ("Review and change the custom or other-checkout delivery hook entries by hand; setup does not replace them." if custom
                                    else "Rerun setup with --upgrade from this runtime after reviewing the change." if stale else None),
                      "local_hooks_disabled": explicitly_disabled,
                      "activity": summary(root), "authorization": "NONE"}
        else:
            observe(root, json_input())
            return 0
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except Exception as exc:
        if args.command == "hook":
            # Best-effort observation, never an authorization decision. No payload in
            # errors, and no failure (including a pathological payload) may surface
            # as a hook error or a traceback in the session.
            print("Agent delivery observation unavailable; inspect setup and hook status.", file=sys.stderr)
            return 0
        if not isinstance(exc, (DeliveryError, OSError, ValueError, TypeError, RecursionError, sqlite3.Error)):
            raise
        print("Delivery error: " + (str(exc) or type(exc).__name__), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
