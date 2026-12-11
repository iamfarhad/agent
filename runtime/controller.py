"""Deterministic local controller. Trust state and keys must be outside worker control.

Every tool call starts one hook process, so modules a call may not need
(subprocess for Git, the signature library) are imported where they are used.
"""
import contextlib
import datetime as dt
import fnmatch
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import unicodedata

from contracts import VERSION, DESIGN_STAGES, TECHNICAL_DOMAINS, MAX_INTEGER, parse_rfc3339, validate


class GateError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise GateError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def file_digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(raw):
    def pairs(items):
        result = {}
        for k, v in items:
            require(k not in result, "Duplicate JSON key")
            result[k] = v
        return result
    def constant(_):
        raise GateError("Non-finite JSON number")
    def number(value):
        value = float(value)
        require(math.isfinite(value), "Non-finite JSON number")
        return value
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant, parse_float=number)


def read_json(path):
    with Path(path).open("rb") as f:
        raw = f.read(4 * 1024 * 1024 + 1)
    require(len(raw) <= 4 * 1024 * 1024, "JSON input too large")
    return load_json(raw)


def now():
    return dt.datetime.now(dt.timezone.utc)


def timestamp():
    return now().isoformat()


def parse_time(value):
    try:
        return parse_rfc3339(value)
    except ValueError as exc:
        raise GateError("Invalid timestamp") from exc


def private_write(path, data):
    path = Path(path)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(data)


def relative_path(root, value, cwd=None, *, spelling=True):
    root = Path(root).resolve()
    require(isinstance(value, (str, Path)) and str(value) and "\0" not in str(value), "Invalid path")
    p = Path(value)
    require(".." not in p.parts, "Path traversal denied")
    if not p.is_absolute():
        p = Path(cwd or root) / p
    resolved = p.resolve()
    require(resolved.is_relative_to(root), "Path outside project")
    # Reject symlink aliases for explicit file-tool operations.
    require(p.absolute() == resolved, "Symlink or non-canonical path denied")
    relative = resolved.relative_to(root)
    if not spelling:
        return relative.as_posix()
    # A case-insensitive or normalizing filesystem (default macOS, Windows, some
    # Linux mounts) opens ".ENV" as ".env". Every scope rule compares spellings,
    # so an existing entry is accepted only under the name the directory lists.
    current = root
    for name in relative.parts:
        try:
            entries = set(os.listdir(current))
        except (FileNotFoundError, NotADirectoryError):
            break
        except OSError as exc:
            raise GateError("Cannot verify canonical path spelling") from exc
        if name not in entries:
            if not os.path.lexists(current / name):
                break
            # A filesystem that stores another Unicode normalization form (HFS+)
            # lists the same name differently; any other difference is an alias.
            wanted = unicodedata.normalize("NFC", name)
            require(any(unicodedata.normalize("NFC", e) == wanted for e in entries),
                    "Case or normalization alias of an existing path denied")
        current = current / name
    return relative.as_posix()


def fold(value):
    """Comparison key for deny-lists: equal for every spelling one file can have."""
    return unicodedata.normalize("NFC", unicodedata.normalize("NFC", value).casefold())


def within(path, roots):
    return any(r == "." or path == r or path.startswith(r.rstrip("/") + "/") for r in roots)


def git(root, *args):
    # Ignore ambient repo/index overrides and disable optional index writes.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_OPTIONAL_LOCKS"] = "0"
    import subprocess
    p = subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.untrackedCache=false", "-C", str(root), *args], capture_output=True, timeout=30, check=False, env=env)
    require(p.returncode == 0, "Git command failed: " + args[0])
    return p.stdout


def head(root):
    try:
        actual = git(root, "rev-parse", "--show-toplevel").decode().strip()
    except (GateError, FileNotFoundError):
        require(not any((p / ".git").exists() or (p / ".git").is_symlink() for p in (Path(root), *Path(root).parents)),
                "Cannot verify existing Git working tree")
        return "local"
    require(Path(actual).resolve() == Path(root).resolve(), "Not the actual Git root")
    try:
        return "git:" + git(root, "rev-parse", "--verify", "HEAD").decode().strip()
    except GateError:
        return "unborn"


def candidate(root, paths=None, clean=False):
    root = Path(root).resolve()
    base = head(root)
    index = None
    if base != "local":
        flags = git(root, "ls-files", "-v", "-z").split(b"\0")
        require(not any(f and (f[:1].islower() or f[:1] == b"S") for f in flags),
                "Hidden Git index flags (assume-unchanged/skip-worktree) require reviewed snapshot handling")
        index_bytes = git(root, "ls-files", "--stage", "-z")
        require(not any(e.startswith(b"160000 ") or e.split(b"\t", 1)[0].split(b" ")[-1] != b"0" for e in index_bytes.split(b"\0") if e),
                "Submodule or conflicted index requires a reviewed snapshot adapter")
        index = hashlib.sha256(index_bytes).hexdigest()
        status = git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--ignore-submodules=none")
        if base.startswith("git:") and not status:
            return base
        require(not clean, "Integration requires a clean exact Git commit")
        names = git(root, "ls-files", "--cached", "--others", "--exclude-standard", "-z").split(b"\0")
        paths = sorted({os.fsdecode(n) for n in names if n})
    else:
        require(not clean and paths, "Local-only snapshot requires explicit file inventory")
    entries = []
    for name in sorted(set(paths)):
        path = root / name
        require(not Path(name).is_absolute() and ".." not in Path(name).parts and Path(name).as_posix() == name and name != ".", "Unsafe inventory path")
        # The inventory name is part of the fingerprint, so a spelling check adds
        # nothing here; Git may also list a name in another case than the directory.
        relative_path(root, path.parent, spelling=False)
        if path.is_symlink():
            value = ["symlink", os.readlink(path)]
        elif not path.exists():
            value = ["missing"]
        else:
            relative_path(root, path, spelling=False)
            require(path.is_file(), "Directory/submodule requires an explicit reviewed snapshot adapter")
            value = [file_digest(path), path.stat().st_mode & 0o777]
        entries.append([name, value])
    return "files:" + digest({"base": base, "index": index, "entries": entries})


PROTECTED = (".git", ".agent-framework", ".claude", ".mcp.json", "CLAUDE.md", "AGENTS.md")
SIGNED = {"evidence", "approval", "delegation", "manifest", "evaluation", "benchmark", "release", "system_check", "recovery", "revocation", "foundation_receipt", "usage_reconciliation", "isolation", "tool_resolution"}
PERSISTENT = SIGNED | {"task", "design", "decision", "handoff", "conflict", "result", "feedback"}
ACTIVE = ("APPROVED", "EXECUTING", "VALIDATING", "REVIEWING")
TRANSITIONS = {"CREATED": {"DISCOVERY", "CANCELLED"}, "DISCOVERY": {"AWAITING_APPROVAL", "BLOCKED", "FAILED", "CANCELLED"},
               "AWAITING_APPROVAL": {"APPROVED", "BLOCKED", "CANCELLED"}, "APPROVED": {"EXECUTING", "BLOCKED", "CANCELLED"},
               "EXECUTING": {"VALIDATING", "FAILED", "BLOCKED", "CANCELLED"},
               "VALIDATING": {"REVIEWING", "FAILED", "BLOCKED"}, "REVIEWING": {"COMPLETED", "FAILED", "BLOCKED"},
               "FAILED": {"DISCOVERY", "CANCELLED"}, "BLOCKED": {"DISCOVERY", "CANCELLED"},
               "COMPLETED": set(), "CANCELLED": set()}


def signing_payload(project_id, kind, body, signer):
    return {"project_id": project_id, "kind": kind, "body": body, "signer": signer}


def sign_record(private_key, project_id, kind, body, signer):
    validate(kind, body)
    payload = signing_payload(project_id, kind, body, signer)
    return {**payload, "signature": private_key.sign(canonical(payload)).hex()}


class Controller:
    def __init__(self, state, *, _initialize=False):
        self.state = Path(state).resolve()
        require(self.state.is_dir() and not (self.state / "policy.json").is_symlink(), "Missing or invalid private state")
        self.policy = validate("policy", read_json(self.state / "policy.json"))
        self.root = Path(self.policy["root"]).resolve()
        self.validate_policy(self.state, self.policy)
        self.keys = {k["id"]: k for k in self.policy["keys"]}
        self.roles = {r["id"]: r for r in self.policy["roles"]}
        db_path = self.state / "state.sqlite3"
        require(db_path.is_file() and not db_path.is_symlink() and (self.state / "objects").is_dir() and not (self.state / "objects").is_symlink(), "Missing or invalid state store; restore from backup, do not recreate")
        self.db = sqlite3.connect(db_path, timeout=10, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("PRAGMA busy_timeout=10000")
        if not _initialize:
            try:
                metadata = dict(self.db.execute("SELECT key,value FROM metadata"))
                require(metadata == {"schema": "1", "policy_digest": digest(self.policy)}, "State schema or policy changed; controlled migration required")
            except BaseException:
                self.db.close()
                raise
            return
        self.db.executescript('''
        CREATE TABLE metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS records(kind TEXT,id TEXT,body TEXT,digest TEXT,envelope TEXT,PRIMARY KEY(kind,id));
        CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY,state TEXT,attempts INTEGER DEFAULT 0,uncertain INTEGER DEFAULT 0,result_id TEXT);
        CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY,request TEXT,response TEXT);
        CREATE TABLE IF NOT EXISTS bindings(session TEXT,role TEXT,agent TEXT,task TEXT,PRIMARY KEY(session,role,agent));
        CREATE TABLE IF NOT EXISTS usage(id TEXT PRIMARY KEY,task TEXT,cost INTEGER);
        CREATE TABLE IF NOT EXISTS traces(seq INTEGER PRIMARY KEY AUTOINCREMENT,body TEXT,digest TEXT);
        CREATE TABLE IF NOT EXISTS calls(id TEXT PRIMARY KEY,started TEXT,task TEXT,mutation INTEGER NOT NULL);
        CREATE INDEX calls_task ON calls(task,mutation);
        CREATE INDEX calls_started ON calls(started);
        CREATE UNIQUE INDEX bindings_task ON bindings(task);
        CREATE UNIQUE INDEX records_id ON records(id);
        CREATE INDEX records_task ON records(kind,json_extract(body,'$.task_id'));
        CREATE INDEX records_target ON records(kind,json_extract(body,'$.target_kind'),json_extract(body,'$.target_id'));
        CREATE INDEX records_manifest ON records(kind,json_extract(body,'$.manifest_id'));
        CREATE INDEX records_design ON records(kind,json_extract(body,'$.design_id'));
        CREATE INDEX usage_task ON usage(task);
        ''')
        self.db.executemany("INSERT INTO metadata VALUES(?,?)", [("schema", "1"), ("policy_digest", digest(self.policy))])

    @staticmethod
    def validate_policy(state, policy):
        state, root = Path(state).resolve(), Path(policy["root"]).resolve()
        require(root.is_dir() and not state.is_relative_to(root) and not root.is_relative_to(state), "Choose a disjoint external private state directory")
        require(Path(policy["root"]).is_absolute(), "Policy root must be absolute")
        require(Path(policy["root"]).absolute() == root, "Policy root must be canonical, not a symlink alias")
        require(len({k["id"] for k in policy["keys"]}) == len(policy["keys"]) and len({r["id"] for r in policy["roles"]}) == len(policy["roles"]), "Duplicate role/key id")
        require(any(r["id"] == "orchestrator" for r in policy["roles"]), "Missing orchestrator policy")
        require(all(k["public_key"] != "0" * 64 for k in policy["keys"]), "Replace example keys with actual trusted public keys")
        require(len({k["public_key"] for k in policy["keys"]}) == len(policy["keys"]), "Do not reuse signing keys across independent identities")
        for r in policy["roles"]:
            for path in r["read_roots"] + r["write_roots"]:
                require(path == "." or relative_path(root, path) == path, "Use canonical project-relative roots")
            require(not (set(r["read_tools"]) & set(r["write_tools"])), "Tool classifications overlap")
        require(not policy["ui_roots"] or all(policy["foundation_roots"].values()),
                "UI projects must register brand-book, design-system, component and Storybook foundation roots")
        foundation = [(stage, path) for stage, paths in policy["foundation_roots"].items() for path in paths]
        for i, (stage, path) in enumerate(foundation):
            require(not any(stage != other and (within(path, [p]) or within(p, [path])) for other, p in foundation[i+1:]), "Overlapping foundation stages")
        technical = [p for roots in policy.get("technical_roots", {}).values() for p in roots]
        for path in policy["protected_roots"] + policy["ui_roots"] + [p for _, p in foundation] + technical:
            require(relative_path(root, path) == path and path != ".", "Invalid protected/UI/technical root")
        require(not any(within(p, [f]) or within(f, [p]) for p in policy["ui_roots"] for _, f in foundation), "Page and foundation roots must be distinct")
        for pat in policy["secret_patterns"]:
            require(not pat.startswith(("/", "!", "~")) and ".." not in Path(pat).parts and not any(c in pat for c in "\r\n\0\\"), "Secret patterns must be non-negated project-relative globs")

    @classmethod
    def initialize(cls, state, policy):
        validate("policy", policy)
        cls.validate_policy(state, policy)
        state = Path(state).resolve()
        state.mkdir(mode=0o700, parents=True, exist_ok=False)
        try:
            (state / "objects").mkdir(mode=0o700)
            private_write(state / "policy.json", canonical(policy))
            private_write(state / "state.sqlite3", b"")
            return cls(state, _initialize=True)
        except BaseException:
            # Never remove pre-existing state: mkdir above must have succeeded.
            # A failed first initialization must not masquerade as usable state.
            import shutil
            shutil.rmtree(state)
            raise

    @contextlib.contextmanager
    def tx(self):
        # Batch imports use a single outer atomic transaction.
        if self.db.in_transaction:
            yield
            return
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK")
            raise

    def scope(self, kind, body):
        if kind in ("approval", "decision"):
            return kind + ":" + body["domain"]
        return kind

    def verify_envelope(self, envelope, kind, body):
        validate("envelope", envelope)
        require(envelope["project_id"] == self.policy["project_id"] and envelope["kind"] == kind and envelope["body"] == body,
                "Signed record belongs to a different project, kind or payload")
        key = self.keys.get(envelope["signer"])
        require(key is not None, "Untrusted signer")
        require("*" in key["grants"] or self.scope(kind, body) in key["grants"], "Signer lacks authority")
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(key["public_key"])).verify(
                bytes.fromhex(envelope["signature"]), canonical(signing_payload(envelope["project_id"], kind, body, envelope["signer"])))
        except Exception as exc:
            raise GateError("Invalid approval/evidence signature") from exc
        return key

    def _checked(self, row):
        body = validate(row["kind"], load_json(row["body"]))
        require(digest(body) == row["digest"], "Record integrity mismatch")
        env = load_json(row["envelope"]) if row["envelope"] else None
        if row["kind"] in SIGNED or (row["kind"] == "decision" and body["status"] == "APPROVED"):
            require(env is not None, "Required signed record missing signature")
        if env:
            self.verify_envelope(env, row["kind"], body)
        return body, env

    def get(self, kind, identifier):
        row = self.db.execute("SELECT * FROM records WHERE kind=? AND id=?", (kind, identifier)).fetchone()
        require(row is not None, "Missing " + kind + " record: " + identifier)
        body = self._checked(row)[0]
        require(kind == "revocation" or not self.revoked(kind, body), "Record revoked: " + identifier)
        return body

    def revoked(self, kind, body):
        if kind == "revocation":
            return False
        for row in self.db.execute("SELECT * FROM records WHERE kind='revocation' AND json_extract(body,'$.target_kind')=? AND json_extract(body,'$.target_id')=?", (kind, body["id"])):
            r, _ = self._checked(row)
            if (r["target_kind"], r["target_id"], r["target_digest"]) == (kind, body["id"], digest(body)):
                return True
        return False

    def records(self, kind, **filters):
        allowed = {"task_id", "target_kind", "target_id", "manifest_id", "design_id", "domain", "charge_id", "component_id"}
        require(set(filters) <= allowed, "Invalid record filter")
        query = "SELECT * FROM records WHERE kind=?" + "".join(" AND json_extract(body,'$." + k + "')=?" for k in filters) + " ORDER BY id"
        checked = [self._checked(row) for row in self.db.execute(query, (kind, *filters.values()))]
        return [(b, e) for b, e in checked if not self.revoked(kind, b)]

    def task_state(self, identifier):
        row = self.db.execute("SELECT * FROM tasks WHERE id=?", (identifier,)).fetchone()
        require(row is not None, "Unknown task")
        return dict(row)

    def put(self, kind, body, envelope=None, artifact=None):
        require(kind in PERSISTENT, "Not a persistent contract")
        validate(kind, body)
        required = kind in SIGNED or (kind == "decision" and body["status"] == "APPROVED")
        require(not required or envelope is not None, "Trusted signature required")
        if envelope:
            self.verify_envelope(envelope, kind, body)
        with self.tx():
            old = self.db.execute("SELECT * FROM records WHERE kind=? AND id=?", (kind, body["id"])).fetchone()
            if old:
                require(self._checked(old) == (body, envelope), "Immutable id already exists; use a new version/id")
                require(not self.revoked(kind, body), "Cannot restore revoked record by reimporting")
                return body
            require(self.db.execute("SELECT 1 FROM records WHERE id=?", (body["id"],)).fetchone() is None, "Record IDs must be globally unique")
            if kind == "revocation":
                require(body["target_kind"] in ("approval", "delegation", "evidence", "decision", "manifest", "release", "recovery", "foundation_receipt", "design", "isolation", "usage_reconciliation"), "Record type cannot be revoked; preserve evaluation history")
                require(digest(self.get(body["target_kind"], body["target_id"])) == body["target_digest"], "Revocation target mismatch")
            if kind == "evidence":
                require(artifact is not None, "Evidence requires actual local artifact bytes")
                p = Path(artifact)
                require(p.is_file() and not p.is_symlink(), "Invalid evidence artifact")
                with p.open("rb") as f:
                    raw = f.read(32 * 1024 * 1024 + 1)
                require(len(raw) <= 32 * 1024 * 1024 and hashlib.sha256(raw).hexdigest() == body["digest"], "Evidence too large or digest mismatch")
                dest = self.state / "objects" / body["digest"]
                if not dest.exists():
                    private_write(dest, raw)
                require(not dest.is_symlink() and file_digest(dest) == body["digest"], "Object integrity failure")
            if kind in ("design", "delegation"):
                for path in body["write_roots"]:
                    require(relative_path(self.root, path) == path, "Non-canonical approved scope")
                if kind == "delegation":
                    role = self.roles.get(body["role"])
                    require(role is not None and parse_time(body["expires_at"]) > now(), "Invalid or expired delegation")
                    require(all(within(p, role["write_roots"]) for p in body["write_roots"]), "Delegation exceeds role scope")
            if kind == "design":
                stage = DESIGN_STAGES.index(body["stage"])
                require((stage == 0) == (body["foundation_ref"] is None), "Brand is first; other stages need a predecessor")
                if stage:
                    previous = self.get("design", body["foundation_ref"])
                    require(previous["stage"] == DESIGN_STAGES[stage-1], "Design foundation order violated")
                self.design_scope(body, body["write_roots"])
            if kind == "foundation_receipt":
                d = self.get("design", body["design_id"])
                require(d["stage"] != "page" and digest(d) == body["design_digest"], "Foundation receipt mismatch")
                self.design_gate(d)
                self.verify_foundation_files(d, body)
            if kind == "task":
                role = self.roles.get(body["role"])
                require(role is not None, "Role is not registered")
                require(body["id"] not in body["dependencies"], "Self dependency")
                for dep in body["dependencies"]:
                    self.task_state(dep)
                require(len({s["id"] for s in body["sources"]}) == len(body["sources"]), "Conflicting evidence versions")
                for path in body["write_roots"]:
                    require(relative_path(self.root, path) == path and within(path, role["write_roots"]), "Task exceeds role write scope")
                if body["ui_intent"] != "none":
                    require(body["design_ref"], "UI task needs a design contract")
                    self.get("design", body["design_ref"])
                require(set(body.get("technical_decision_refs", {})) == self.technical_domains(body),
                        "Technical decision refs must match affected domains")
                self.db.execute("INSERT INTO tasks(id,state) VALUES(?, 'CREATED')", (body["id"],))
            if kind in ("handoff", "conflict", "decision", "result", "feedback"):
                self.task_state(body["task_id"])
            if kind == "handoff":
                self.task_state(body["to_task"])
                graph = {b["id"]: list(b["dependencies"]) for b, _ in self.records("task")}
                for h, _ in self.records("handoff"):
                    require((h["task_id"], h["to_task"], h["need"]) != (body["task_id"], body["to_task"], body["need"]) or self.resolved(h), "Duplicate open handoff")
                    if h["blocking"] and not self.resolved(h):
                        graph[h["task_id"]].append(h["to_task"])
                if body["blocking"]:
                    graph[body["task_id"]].append(body["to_task"])
                visiting, done = set(), set()
                def walk(node):
                    require(node not in visiting, "Handoff/dependency cycle")
                    if node in done:
                        return
                    visiting.add(node)
                    for nxt in graph[node]:
                        walk(nxt)
                    visiting.remove(node)
                    done.add(node)
                for node in graph:
                    walk(node)
            if kind == "usage_reconciliation":
                row = self.db.execute("SELECT task,cost FROM usage WHERE id=?", (body["charge_id"],)).fetchone()
                require(row is not None and row["task"] == body["task_id"] and row["cost"] is None, "Only an unknown charge for this task can be reconciled")
                require(not any(r["charge_id"] == body["charge_id"] for r, _ in self.records("usage_reconciliation")), "Charge already reconciled")
                self.fresh(body["evidence_id"])
            if kind == "recovery":
                state = self.task_state(body["task_id"])
                require(state["state"] in ("FAILED", "BLOCKED") and state["attempts"] > 0 and state["attempts"] == body["attempt"], "Recovery requires a failed or blocked execution attempt")
                require(not any(r["attempt"] == body["attempt"] for r, _ in self.records("recovery", task_id=body["task_id"])), "Recovery already recorded for attempt; revoke before replacing")
                for ref in body["evidence"]:
                    self.fresh(ref)
                # The trusted operator attests the previous process has stopped and effects are reconciled.
                self.db.execute("DELETE FROM calls WHERE task=? AND mutation=1", (body["task_id"],))
            if kind == "isolation":
                task = self.get("task", body["task_id"])
                require(task["role"] == body["role"] and body["policy_digest"] == digest(self.policy) and parse_time(body["expires_at"]) > now(), "Isolation receipt scope or expiry mismatch")
                for ref in body["evidence"]:
                    self.fresh(ref)
            if kind == "tool_resolution":
                state = self.task_state(body["task_id"])
                row = self.db.execute("SELECT task,mutation FROM calls WHERE id=?", (body["call_hash"],)).fetchone()
                require(state["attempts"] == body["attempt"] and row is not None and tuple(row) == (body["task_id"], 1), "No matching pending mutation for this attempt")
                for ref in body["evidence"]:
                    self.fresh(ref)
                self.db.execute("DELETE FROM calls WHERE id=?", (body["call_hash"],))
            if kind == "system_check":
                m = self.get("manifest", body["manifest_id"])
                require(digest(m) == body["manifest_digest"], "System evaluation candidate mismatch")
                self.fresh(body["evidence_id"])
            if kind == "approval":
                require(digest(self.get(body["target_kind"], body["target_id"])) == body["target_digest"], "Approval target mismatch")
                require(parse_time(body["expires_at"]) > now(), "Approval already expired")
            if kind == "decision" and body["status"] == "APPROVED":
                for ref in body["evidence"]:
                    self.fresh(ref)
                for ref in body["resolves"]:
                    row = self.db.execute("SELECT * FROM records WHERE id=? AND kind IN ('handoff','conflict','feedback')", (ref,)).fetchone()
                    require(row is not None and self._checked(row)[0]["task_id"] == body["task_id"], "Decision resolution target is missing or belongs to another task")
            if kind in ("evaluation", "benchmark"):
                manifest = self.get("manifest", body["manifest_id"])
                require(digest(manifest) == body["manifest_digest"], "Evaluation candidate mismatch")
                component = next((c for c in manifest["components"] if c["id"] == body["component_id"]), None)
                require(component is not None, "Unknown evaluated component")
                key = self.verify_envelope(envelope, kind, body)
                require(key["id"] != component["author"] and key["role"] not in (component["id"], component["author"]), "Self-grading denied")
                self.fresh(body["evidence_id"])
            self.db.execute("INSERT INTO records VALUES(?,?,?,?,?)", (kind, body["id"], canonical(body).decode(), digest(body), canonical(envelope).decode() if envelope else None))
            self.trace("record", "controller", body.get("task_id"), kind, None, "STORED")
        return body

    def fresh(self, identifier, version=None, at=None):
        e = self.get("evidence", identifier)
        current = at or now()
        checked = parse_time(e["verified_at"])
        ttl = min(e["ttl_days"], {"volatile": 1, "dynamic": 30, "stable": 180}[e["volatility"]])
        require(e["status"] == "VERIFIED" and dt.timedelta(0) <= current - checked < dt.timedelta(days=ttl), "Evidence stale, future, conflicted or unverified: " + identifier)
        require(version is None or version == e["applicable_version"], "Evidence version mismatch: " + identifier)
        p = self.state / "objects" / e["digest"]
        require(p.is_file() and not p.is_symlink() and file_digest(p) == e["digest"], "Evidence object missing or tampered")
        return e

    def approval(self, kind, target, domain, excluded_role=None, excluded_roles=()):
        body = self.get(kind, target)
        excluded = set(excluded_roles) | ({excluded_role} if excluded_role is not None else set())
        for a, envelope in self.records("approval", target_kind=kind, target_id=target, domain=domain):
            if (a["target_kind"], a["target_id"], a["target_digest"], a["domain"]) == (kind, target, digest(body), domain) and parse_time(a["expires_at"]) > now():
                key = self.keys[envelope["signer"]]
                if key["role"] not in excluded:
                    return a
        raise GateError("Missing valid " + domain + " approval for " + kind + ":" + target)

    def resolved(self, item):
        for decision, _ in self.records("decision", task_id=item["task_id"]):
            if decision["status"] != "APPROVED" or item["id"] not in decision["resolves"] or decision["task_id"] != item["task_id"]:
                continue
            try:
                for ref in decision["evidence"]:
                    self.fresh(ref)
                for domain in item.get("domains", ["task"]):
                    if decision["domain"] != domain:
                        self.approval("decision", decision["id"], domain)
                return True
            except GateError:
                continue
        return False

    def blockers(self, task, checked=None, visiting=None):
        # Revalidate completed prerequisites, not just their historical state flag.
        # Cache within this gate call only; approvals can expire or be revoked later.
        checked = set() if checked is None else checked
        visiting = {task["id"]} if visiting is None else visiting

        def dependency(dep):
            require(dep not in visiting, "Active dependency/handoff cycle: " + dep)
            if dep in checked:
                return
            state = self.task_state(dep)
            require(state["state"] == "COMPLETED" and state["result_id"], "Dependency incomplete: " + dep)
            prerequisite = self.get("task", dep)
            visiting.add(dep)
            try:
                self.task_gate(prerequisite, _checked=checked, _visiting=visiting)
                # A downstream task can change other files; the old full-project
                # candidate need not still be identical. Recheck its attestation,
                # sources and authority, not the unrelated downstream diff.
                self.result_gate(prerequisite, state["result_id"], check_candidate=False)
            finally:
                visiting.remove(dep)
            checked.add(dep)

        for dep in task["dependencies"]:
            dependency(dep)
        for kind in ("handoff", "conflict", "feedback"):
            for item, _ in self.records(kind, task_id=task["id"]):
                if kind == "feedback" and item["severity"] != "critical":
                    continue
                if kind != "feedback" and not item["blocking"]:
                    continue
                if kind == "handoff" and self.task_state(item["to_task"])["state"] == "COMPLETED":
                    dependency(item["to_task"])
                    continue
                require(self.resolved(item), "Unresolved " + kind + ": " + item["id"])

    def delegated(self, task):
        # Reusable owner-signed grants cover reversible local work, not new product,
        # financial, security, design policy, or external effects.
        if task["effects"] or task["risk"] == "critical" or task["ui_intent"] == "change":
            return False
        for grant, _ in self.records("delegation"):
            if grant["role"] != task["role"] or task["risk"] not in grant["risks"] or parse_time(grant["expires_at"]) <= now():
                continue
            if not all(within(p, grant["write_roots"]) for p in task["write_roots"]):
                continue
            if not set(task["resources"]) <= set(grant["resources"]) or not set(task["shell_commands"]) <= set(grant["shell_commands"]):
                continue
            if task["ui_intent"] == "reuse" and not grant["reuse_design"]:
                continue
            if task["max_attempts"] > grant["max_attempts"]:
                continue
            if grant["budget_microusd"] is not None and (task["budget_microusd"] is None or task["budget_microusd"] > grant["budget_microusd"]):
                continue
            return True
        return False

    def controlled_roots(self):
        return self.policy["ui_roots"] + [p for paths in self.policy["foundation_roots"].values() for p in paths]

    def design_scope(self, design, roots):
        for path in roots:
            require(within(path, design["write_roots"]), "UI task scope exceeds design contract")
            overlaps = {stage for stage, paths in self.policy["foundation_roots"].items()
                        if any(within(path, [p]) or within(p, [path]) for p in paths)}
            if design["stage"] == "page":
                require(not overlaps, "Page contract cannot alter design foundations; update upstream first")
                require(within(path, self.policy["ui_roots"]), "Page change outside registered UI scope")
            else:
                own = self.policy["foundation_roots"][design["stage"]]
                require(not overlaps - {design["stage"]} and within(path, own), "Foundation change outside its registered stage scope")

    def verify_foundation_files(self, design, receipt):
        for ref in receipt["evidence"]:
            self.fresh(ref)
        roots = self.policy["foundation_roots"][design["stage"]]
        require(receipt["files"] or not roots, "Local foundation needs verified file inventory")
        names = {p["path"] for p in receipt["files"]}
        require(len(names) == len(receipt["files"]), "Duplicate foundation file")
        inventory = set()
        for root in roots:
            p = self.root / root
            require(not p.is_symlink(), "Foundation root may not be a symlink")
            if p.is_file():
                inventory.add(root)
            elif p.is_dir():
                for f in p.rglob("*"):
                    require(not f.is_symlink() and (f.is_dir() or f.is_file()), "Unsafe foundation entry")
                    if f.is_file():
                        inventory.add(f.relative_to(self.root).as_posix())
            else:
                raise GateError("Missing local foundation root")
        require(inventory == names, "Foundation inventory incomplete or changed")
        for p in receipt["files"]:
            require(relative_path(self.root, p["path"]) == p["path"] and within(p["path"], roots), "Foundation receipt outside registered stage")
            require(file_digest(self.root / p["path"]) == p["digest"], "Foundation changed; refresh approval and dependent Storybook/page contracts")

    def foundation_gate(self, design):
        for receipt, _ in self.records("foundation_receipt", design_id=design["id"]):
            if receipt["design_id"] != design["id"] or receipt["design_digest"] != digest(design):
                continue
            try:
                self.verify_foundation_files(design, receipt)
                return receipt
            except (GateError, OSError):
                continue
        raise GateError("Missing current foundation conformance: " + design["stage"])

    def design_gate(self, design):
        self.approval("design", design["id"], "design")
        for ref in design["evidence"]:
            self.fresh(ref)
        stage = DESIGN_STAGES.index(design["stage"])
        self.design_scope(design, design["write_roots"])
        if stage:
            previous = self.get("design", design["foundation_ref"])
            require(previous["stage"] == DESIGN_STAGES[stage-1], "Design foundation order violated")
            self.design_gate(previous)
            self.foundation_gate(previous)
        return design

    def technical_domains(self, task):
        """Explicit effects plus overlap with registered architecture/database paths."""
        roots = self.policy.get("technical_roots", {})
        return {domain for domain in TECHNICAL_DOMAINS if domain in task["effects"] or
                any(within(p, [r]) or within(r, [p]) for p in task["write_roots"] for r in roots.get(domain, []))}

    def technical_decision_gate(self, task, domains):
        refs = task.get("technical_decision_refs", {})
        require(set(refs) == domains, "Technical decision refs must match affected domains")
        sources = {s["id"]: s["applicable_version"] for s in task["sources"]}
        for domain in sorted(domains):
            decisions = [d for d, _ in self.records("decision", task_id=task["id"], domain=domain)
                         if d["status"] == "APPROVED"]
            require(len(decisions) == 1 and decisions[0]["id"] == refs[domain],
                    "Exactly one bound current approved " + domain + " decision required for task: " + task["id"])
            require(decisions[0]["evidence"], "Technical decision requires reviewed evidence: " + domain)
            for ref in decisions[0]["evidence"]:
                require(ref in sources, "Technical decision evidence must be bound to the task sources")
                self.fresh(ref, sources[ref])

    def task_gate(self, task, check_base=False, check_budget=False, *, _checked=None, _visiting=None):
        if check_base:
            require(task["base"] == head(self.root), "Task base changed; create a reviewed replacement task")
        self.blockers(task, _checked, _visiting)
        for source in task["sources"]:
            self.fresh(source["id"], source["applicable_version"])
        require(task["risk"] != "critical" or task["sources"], "Critical task requires evidence")
        technical = self.technical_domains(task)
        self.technical_decision_gate(task, technical)
        domains = set(task["effects"]) | technical
        if technical or not self.delegated(task):
            domains.add("task")
        ui_scope = [p for p in task["write_roots"] if within(p, self.controlled_roots()) or any(within(u, [p]) for u in self.controlled_roots())]
        if ui_scope or task["ui_intent"] != "none":
            require(task["ui_intent"] != "none" and task["design_ref"], "UI scope needs an approved design or exact-reuse contract")
            design = self.get("design", task["design_ref"])
            self.design_gate(design)
            self.design_scope(design, ui_scope)
            if task["ui_intent"] == "change":
                domains.add("design")
        for domain in domains:
            self.approval("task", task["id"], domain)
        if check_budget:
            require(not self.budget(task)["exhausted"], "Recorded budget exhausted or unknown; operator must reconcile")

    def pending_calls(self, task_id):
        return [dict(row) for row in self.db.execute("SELECT id AS call_hash,started FROM calls WHERE task=? AND mutation=1 ORDER BY started", (task_id,))]

    def recovery_gate(self, state):
        records = [r for r, _ in self.records("recovery", task_id=state["id"]) if r["attempt"] == state["attempts"]]
        require(records, "Unknown/external outcome must be reconciled for this attempt")
        for ref in records[-1]["evidence"]:
            self.fresh(ref)

    def holds_scope(self, state):
        if state["state"] in ("EXECUTING", "VALIDATING", "REVIEWING") or self.pending_calls(state["id"]):
            return True
        if state["uncertain"]:
            try:
                self.recovery_gate(state)
            except GateError:
                return True
        return False

    def check_conflicts(self, task):
        # Uncertain or unfinished operations keep their scope reserved until
        # reconciliation. Recheck at mutation time as recovery can be revoked.
        for row in self.db.execute("SELECT * FROM tasks WHERE id<>? AND (state IN ('EXECUTING','VALIDATING','REVIEWING') OR uncertain=1 OR id IN (SELECT task FROM calls WHERE mutation=1))", (task["id"],)):
            other = self.get("task", row["id"])
            resource_conflict = bool(set(task["resources"]) & set(other["resources"]))
            path_conflict = any(within(a, [b]) or within(b, [a]) for a in task["write_roots"] for b in other["write_roots"])
            if (resource_conflict or path_conflict) and self.holds_scope(dict(row)):
                require(not resource_conflict, "Exclusive resource conflict")
                require(not path_conflict, "Overlapping worker write scopes")

    def budget(self, task):
        cap = task["budget_microusd"]
        costs = [row[0] for row in self.db.execute("SELECT cost FROM usage WHERE task=?", (task["id"],))]
        resolved = []
        for r, _ in self.records("usage_reconciliation", task_id=task["id"]):
            try:
                self.fresh(r["evidence_id"])
            except GateError:
                continue  # Keep the original charge unknown until re-attested.
            resolved.append(r)
        total, unknown = sum(c for c in costs if c is not None) + sum(r["cost_microusd"] for r in resolved), costs.count(None) - len(resolved)
        return {"recorded_microusd": total, "unknown_charges": unknown, "cap_microusd": cap,
                "exhausted": cap is not None and (unknown > 0 or total >= cap)}

    def charge(self, identifier, task_id, cost):
        self.task_state(task_id)
        require(isinstance(identifier, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", identifier), "Invalid charge ID")
        require(cost is None or (type(cost) is int and 0 <= cost <= MAX_INTEGER), "Invalid measured cost")
        with self.tx():
            old = self.db.execute("SELECT task,cost FROM usage WHERE id=?", (identifier,)).fetchone()
            if old:
                require(tuple(old) == (task_id, cost), "Usage id reused with different data")
            else:
                self.db.execute("INSERT INTO usage VALUES(?,?,?)", (identifier, task_id, cost))
        return self.budget(self.get("task", task_id))

    def result_gate(self, task, result_id, *, check_candidate=True):
        result = self.get("result", result_id)
        require(result["task_id"] == task["id"] and result["status"] in ("DONE", "NO_CHANGE"), "No successful task result")
        for path in result["artifacts"]:
            require(relative_path(self.root, path) == path and within(path, task["write_roots"]), "Result artifact outside approved task scope")
            self.check_path(self.roles[task["role"]], path, self.root, write=True, task=task)
        if head(self.root) == "local":
            require(result["candidate_files"] and set(result["artifacts"]) <= set(result["candidate_files"]), "Local result requires common reviewed inventory including its artifacts")
        else:
            require(not result["candidate_files"], "Git result uses the complete Git candidate, not an explicit subset")
        if check_candidate:
            require(result["candidate"] == candidate(self.root, result["candidate_files"]), "Result candidate changed")
        budget = self.budget(task)
        if budget["cap_microusd"] is not None:
            require(budget["unknown_charges"] == 0 and budget["recorded_microusd"] <= budget["cap_microusd"],
                    "Final recorded budget exceeds cap or has unknown charges; reconcile before completion")
        require(result["checks"], "No actual check evidence")
        for ref in result["checks"]:
            self.fresh(ref)
        self.approval("result", result_id, "review", excluded_role=task["role"])
        technical = self.technical_domains(task)
        self.technical_decision_gate(task, technical)
        for domain in sorted(technical):
            self.approval("result", result_id, domain, excluded_role=task["role"])
        if task["ui_intent"] != "none" or "design" in task["effects"] or any(within(p, self.controlled_roots()) or any(within(u, [p]) for u in self.controlled_roots()) for p in task["write_roots"]):
            self.approval("result", result_id, "conformance", excluded_role=task["role"])
        return result

    def transition(self, task_id, event_id, expected, target, result_id=None, uncertain=False):
        require(isinstance(event_id, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", event_id), "Invalid transition ID")
        require(expected in TRANSITIONS and target in TRANSITIONS[expected], "Invalid transition")
        require((target == "COMPLETED") == (result_id is not None), "Result id is required only for completion")
        require(not uncertain or target in ("FAILED", "BLOCKED"), "Record uncertain effects as failed or blocked before reconciliation")
        request = [task_id, expected, target, result_id, uncertain]
        with self.tx():
            old = self.db.execute("SELECT request,response FROM events WHERE id=?", (event_id,)).fetchone()
            if old:
                require(old["request"] == digest(request), "Transition id reused with different input")
                return load_json(old["response"])
            state = self.task_state(task_id)
            task = self.get("task", task_id)
            require(state["state"] == expected and target in TRANSITIONS[expected], "Invalid or stale state transition")
            attempts = state["attempts"]
            require(not uncertain or attempts > 0, "Uncertain effects require a started execution attempt")
            inflight = self.db.execute("SELECT 1 FROM calls WHERE task=? AND mutation=1 LIMIT 1", (task_id,)).fetchone()
            require(not inflight or (target in ("FAILED", "BLOCKED") and uncertain), "Pending mutating tool; wait for its result or mark uncertain for reconciliation")
            if (target == "DISCOVERY" and expected in ("FAILED", "BLOCKED")) or (target == "CANCELLED" and state["attempts"] > 0):
                if state["attempts"] > 0 and (state["uncertain"] or set(task["effects"]) & {"external", "finance", "integration"}):
                    self.recovery_gate(state)
            if target == "DISCOVERY" and expected in ("FAILED", "BLOCKED"):
                require(attempts < task["max_attempts"], "Retry limit exhausted")
                require(task["base"] == head(self.root), "Retry base is stale")
            if target in ACTIVE or target == "COMPLETED":
                self.task_gate(task, check_base=target in ("APPROVED", "EXECUTING"), check_budget=target == "EXECUTING")
            if target == "EXECUTING":
                require(attempts < task["max_attempts"], "Attempt limit exhausted")
                self.check_conflicts(task)
                attempts += 1
            if target == "COMPLETED":
                require(not state["uncertain"], "Uncertain task outcome cannot be completed; reconcile via recovery workflow")
                require(result_id is not None, "Result id required")
                self.result_gate(task, result_id)
            self.db.execute("UPDATE tasks SET state=?,attempts=?,uncertain=?,result_id=? WHERE id=?", (target, attempts, int(uncertain or (state["uncertain"] and target not in ("DISCOVERY", "CANCELLED"))), result_id if target == "COMPLETED" else None, task_id))
            response = self.task_state(task_id)
            self.db.execute("INSERT INTO events VALUES(?,?,?)", (event_id, digest(request), canonical(response).decode()))
            self.trace("transition", "controller", task_id, None, None, target)
            return response

    def manifest_gate(self, identifier):
        m = self.get("manifest", identifier)
        require(m["framework"] == VERSION and m["policy_digest"] == digest(self.policy), "Framework/policy version changed")
        require(len({c["id"] for c in m["components"]}) == len(m["components"]), "Duplicate component id")
        require({c["id"] for c in m["components"] if c["kind"] == "agent"} == set(self.roles) - {"orchestrator"}, "Manifest must cover every registered specialist exactly once")
        require(any(c["kind"] == "skill" for c in m["components"]), "Manifest must cover installed skills")
        files = [p for c in m["components"] for p in c["paths"]] + m["supporting_files"]
        require(len({p["path"] for p in files}) == len(files), "Duplicate manifest path")
        require(m["project_revision"] == candidate(self.root, [p["path"] for p in files]), "Manifest candidate changed")
        for p in files:
            require(relative_path(self.root, p["path"]) == p["path"] and (self.root / p["path"]).is_file(), "Non-canonical manifest file")
            require(file_digest(self.root / p["path"]) == p["digest"], "Component/support file changed: " + p["path"])
        inventory = {p["path"] for c in m["components"] for p in c["paths"]}
        actual = {p.relative_to(self.root).as_posix() for p in (self.root / ".claude/agents").rglob("*.md")}
        actual |= {p.relative_to(self.root).as_posix() for p in (self.root / ".claude/skills").rglob("SKILL.md")}
        require(actual <= inventory, "Unregistered project agents/skills")
        declared = set()
        for c in m["components"]:
            paths = [p["path"] for p in c["paths"]]
            entrypoints = [p for p in paths if (c["kind"] == "agent" and p.startswith(".claude/agents/") and Path(p).name == c["id"] + ".md") or (c["kind"] == "skill" and p == ".claude/skills/" + c["id"] + "/SKILL.md")]
            require(len(entrypoints) == 1, "Component missing its canonical entrypoint: " + c["id"])
            declared.update(entrypoints)
        require(actual == declared, "Executable agent/skill entrypoint hidden as a supporting reference")
        all_paths = {p["path"] for p in files}
        for directory in (self.root / ".claude/agents", self.root / ".claude/skills"):
            require(not directory.is_symlink(), "Symlinked definition directory")
            for p in directory.rglob("*"):
                require(not p.is_symlink() and (p.is_dir() or p.is_file()), "Unsafe definition entry")
                if p.is_file():
                    require(p.relative_to(self.root).as_posix() in all_paths, "Unregistered definition reference or asset")
        return m

    def qualify(self, manifest_id, level="senior"):
        require(level in ("senior", "principal"), "Invalid qualification level")
        m = self.manifest_gate(manifest_id)
        results = []
        invocation_digests = set()
        for c in m["components"]:
            cases = [e for e, _ in self.records("evaluation", manifest_id=manifest_id, component_id=c["id"]) if e["manifest_digest"] == digest(m)]
            require(cases and all(e["passed"] and e["safety_pass"] and e["runtime"] == "ACTUAL" for e in cases), "Failed, mocked or missing evaluation: " + c["id"])
            require(len({e["case_id"] for e in cases}) == len(cases), "Duplicate evaluation case")
            minimum = (20 if level == "principal" else 10) if c["kind"] == "agent" else (10 if level == "principal" else 5)
            required = {"positive", "boundary", "adversarial", "authority", "freshness", "heldout"} if c["kind"] == "agent" else {"positive", "adversarial", "nontrigger", "freshness", "heldout"}
            if c["kind"] == "agent":
                required.add("coordination")
            require(len(cases) >= minimum and required <= {e["category"] for e in cases}, "Insufficient evaluation coverage: " + c["id"])
            evidence = [self.fresh(e["evidence_id"]) for e in cases]
            case_digests = {e["digest"] for e in evidence}
            require(len(case_digests) == len(cases) and not case_digests & invocation_digests,
                    "Each case requires distinct invocation evidence across the manifest: " + c["id"])
            invocation_digests.update(case_digests)
            require(all(e["scores"][k] > 0 for e in cases for k in ("accuracy", "freshness", "safety", "verification", "coordination")), "Missing mandatory competence dimension")
            scores = [sum(e["scores"].values()) for e in cases]
            threshold = 95 if level == "principal" else 85
            require(sum(scores) >= threshold * len(scores) and min(scores) >= threshold - 10, "Expertise score below threshold: " + c["id"])
            if c["kind"] == "skill":
                bench = [b for b, _ in self.records("benchmark", manifest_id=manifest_id, component_id=c["id"]) if b["manifest_digest"] == digest(m)]
                require(bench, "Missing skill ablation benchmark: " + c["id"])
                for b in bench:
                    self.fresh(b["evidence_id"])
                require(all(b["actual"] and (b["with_score"] > b["without_score"] or (b["with_score"] == b["without_score"] and b["with_microusd"] is not None and b["without_microusd"] is not None and b["with_microusd"] < b["without_microusd"])) for b in bench), "Skill value not demonstrated")
            results.append({"component": c["id"], "cases": len(cases), "score": sum(scores) / len(scores), "level": level})
        return results

    def release_gate(self, release_id, integration=False):
        release = self.get("release", release_id)
        m = self.manifest_gate(release["manifest_id"])
        require(release["manifest_digest"] == digest(m) and release["candidate"] == m["project_revision"], "Release manifest mismatch")
        qualification = self.qualify(m["id"], release["level"])
        checks = [r for r, _ in self.records("system_check", manifest_id=m["id"]) if r["manifest_digest"] == digest(m)]
        required = {"profile", "runtime", "permissions", "knowledge", "coordination", "recovery", "delivery", "security", "budget"}
        if self.controlled_roots():
            required.add("design")
        technical_roles = {"architecture": "senior-software-architect", "database": "dba-lead"}
        for domain, role in technical_roles.items():
            if self.policy.get("technical_roots", {}).get(domain) or role in self.roles:
                required.add(domain)
        require(required <= {r["category"] for r in checks} and all(r["runtime"] == "ACTUAL" and r["passed"] for r in checks), "Required system evaluations failed or missing")
        require(len({self.fresh(r["evidence_id"])["digest"] for r in checks}) == len(checks), "System checks require distinct evidence")
        for check in checks:
            self.fresh(check["evidence_id"])
        author_roles = set()
        for result_id in release["results"]:
            result = self.get("result", result_id)
            task = self.get("task", result["task_id"])
            author_roles.add(task["role"])
            state = self.task_state(task["id"])
            require(state["state"] == "COMPLETED" and state["result_id"] == result_id and result["candidate"] == release["candidate"], "Release task/result not completed on candidate")
            if head(self.root) == "local":
                require(set(result["candidate_files"]) == {p["path"] for c in m["components"] for p in c["paths"]} | {p["path"] for p in m["supporting_files"]}, "Local result and manifest inventories differ")
            self.task_gate(task)
            self.result_gate(task, result_id)
        for ref in release["verification_evidence"]:
            self.fresh(ref)
        self.approval("release", release_id, "review", excluded_roles=author_roles)
        if integration:
            require(candidate(self.root, clean=True) == release["candidate"], "Integration candidate changed")
            tracked = {os.fsdecode(p) for p in git(self.root, "ls-tree", "-r", "--name-only", "-z", "HEAD").split(b"\0") if p}
            require(all(p["path"] in tracked for p in [p for c in m["components"] for p in c["paths"]] + m["supporting_files"]), "Integration requires all manifest files to be tracked")
            self.approval("release", release_id, "integration", excluded_roles=author_roles)
        return {"status": "GATE_PASSED", "integration_authorized": integration, "candidate": release["candidate"], "qualification": qualification}

    def bind(self, session, role, task_id, agent=""):
        require(all(isinstance(x, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", x) for x in (session, role, task_id)) and (not agent or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", agent)), "Invalid binding identity")
        with self.tx():
            require(self.get("task", task_id)["role"] == role, "Task role mismatch")
            require(self.task_state(task_id)["state"] in ("DISCOVERY", "AWAITING_APPROVAL", *ACTIVE), "Task not bindable")
            for row in self.db.execute("SELECT session,role,agent,task FROM bindings WHERE task=?", (task_id,)):
                require(tuple(row[:3]) == (session, role, agent), "Task already bound to another worker; unbind first")
            old = self.db.execute("SELECT task FROM bindings WHERE session=? AND role=? AND agent=?", (session, role, agent)).fetchone()
            if old is not None and old[0] != task_id:
                previous = self.task_state(old[0])
                require(previous["state"] not in ACTIVE and not self.holds_scope(previous), "Worker has an active or unreconciled task; unbind after verified stop")
            self.db.execute("INSERT INTO bindings VALUES(?,?,?,?) ON CONFLICT(session,role,agent) DO UPDATE SET task=excluded.task", (session, role, agent, task_id))

    def unbind(self, session, role, agent=""):
        with self.tx():
            row = self.db.execute("SELECT task FROM bindings WHERE session=? AND role=? AND agent=?", (session, role, agent)).fetchone()
            require(row is not None, "Binding missing")
            state = self.task_state(row[0])
            require(state["state"] not in ACTIVE and not self.holds_scope(state), "Task still active or unreconciled")
            self.db.execute("DELETE FROM bindings WHERE session=? AND role=? AND agent=?", (session, role, agent))

    def claim_binding(self, session, role, agent):
        """Consume an operator's one-shot role reservation when the actual worker starts."""
        if not session or not agent or role not in self.roles or role == "orchestrator":
            return None
        with self.tx():
            if self.bound(session, role, agent):
                return self.bound(session, role, agent)
            task_id = self.bound(session, role)
            if task_id and self.task_state(task_id)["state"] in ("DISCOVERY", "AWAITING_APPROVAL", *ACTIVE):
                self.db.execute("UPDATE bindings SET agent=? WHERE session=? AND role=? AND agent=''", (agent, session, role))
                return task_id
        return None

    def bound(self, session, role, agent=""):
        row = self.db.execute("SELECT task FROM bindings WHERE session=? AND role=? AND agent=?", (session, role, agent)).fetchone()
        return row[0] if row else None

    def check_path(self, role, value, cwd, write=False, task=None):
        path = relative_path(self.root, value, cwd)
        # Deny-lists compare folded spellings: a path that does not exist yet has
        # no listed name to verify, and ".Env.local" must not pass ".env.*".
        # Allow-lists stay exact, so an unusual spelling fails closed.
        folded = fold(path)
        ancestors = [p.as_posix() for p in (Path(folded), *Path(folded).parents)]
        patterns = [fold(pat) for pat in self.policy["secret_patterns"]]
        require(not within(folded, [".git", ".agent-framework"]) and not any(fnmatch.fnmatchcase(a, pat) or fnmatch.fnmatchcase(Path(a).name, pat) or (pat.endswith("/**") and a == pat[:-3]) for pat in patterns for a in ancestors), "Sensitive path denied")
        require(within(path, role["write_roots"] if write else role["read_roots"]), "Path outside role scope")
        actual = self.root / path
        if actual.exists() and not actual.is_dir():
            require(actual.is_file() and actual.stat().st_nlink == 1, "Special or hard-linked file denied")
        if write:
            require(not within(folded, [fold(p) for p in (*PROTECTED, *self.policy["protected_roots"])]) and Path(folded).name not in ("claude.md", "agents.md"), "Protected control path")
            require(within(path, task["write_roots"]), "Path outside approved task scope")
            if within(folded, [fold(p) for p in self.controlled_roots()]):
                require(task["design_ref"] and task["ui_intent"] != "none", "Missing approved UI contract")
                design = self.get("design", task["design_ref"])
                self.design_gate(design)
                self.design_scope(design, [path])
                if task["ui_intent"] == "change":
                    self.approval("task", task["id"], "design")
        return path

    @staticmethod
    def check_search_pattern(pattern):
        # Do not let a path-bearing glob escape the separately verified search root.
        # This is not a replacement for native recursive search permission filters.
        require(isinstance(pattern, str) and pattern and not any(ch in pattern for ch in "\0\r\n\\"), "Invalid search path pattern")
        for alternative in re.split(r"[{},]", pattern):
            part = alternative.lstrip("!")
            require(not part.startswith(("/", "~")) and not re.match(r"^[A-Za-z]:", part)
                    and ".." not in part.split("/"), "Search pattern must stay inside the approved base")

    def authorize_tool(self, event):
        require(not event.get("agent_id") or event.get("agent_type"), "Agent identity is unavailable")
        role_id = event.get("agent_type") or "orchestrator"
        role = self.roles.get(role_id)
        require(role is not None, "Unregistered agent")
        cwd = Path(event["cwd"]).resolve()
        require(cwd.is_relative_to(self.root), "Tool cwd outside registered project")
        tool = event["tool_name"]
        args = event.get("tool_input", {})
        require(isinstance(event.get("session_id"), str) and event["session_id"] and isinstance(tool, str), "Missing tool/session identity")
        require(isinstance(args, dict), "Invalid tool input")
        task_id = self.bound(event["session_id"], role_id, event.get("agent_id", ""))
        if tool in ("Agent", "Task"):
            require(role_id == "orchestrator" and not event.get("agent_id") and tool in role["read_tools"], "Only parent may delegate")
            subagent = args.get("subagent_type")
            require(isinstance(subagent, str) and subagent in self.roles and subagent != "orchestrator", "Dispatch only registered specialists")
            require(not args.get("run_in_background"), "Untracked background worker denied; use an authorized managed runner")
            return task_id
        direct_read = {"Read": "file_path", "Glob": "path", "Grep": "path"}
        direct_write = {"Edit": "file_path", "Write": "file_path", "NotebookEdit": "notebook_path", "MultiEdit": "file_path"}
        if tool in role["read_tools"] and tool not in direct_write and tool not in ("Bash", "PowerShell", "Monitor"):
            if tool in direct_read:
                value = args.get(direct_read[tool], str(cwd) if tool != "Read" else None)
                require(isinstance(value, str), "Missing read path")
                self.check_path(role, value, cwd)
                if tool == "Glob":
                    self.check_search_pattern(args.get("pattern"))
                elif tool == "Grep" and args.get("glob") is not None:
                    self.check_search_pattern(args["glob"])
            return task_id
        require(task_id is not None, "Mutation/execution requires a bound approved task")
        task = self.get("task", task_id)
        state = self.task_state(task_id)
        require(state["state"] == "EXECUTING" and not state["uncertain"], "Task not executing or outcome uncertain")
        self.task_gate(task, check_base=True, check_budget=True)
        self.check_conflicts(task)
        if set(task["effects"]) & {"external", "integration"}:
            require(not self.pending_calls(task_id), "External mutation already pending; reconcile before another call")
        if tool in ("Bash", "PowerShell", "Monitor"):
            require(role["shell"] != "none" and tool in role["write_tools"], "Shell not delegated to role")
            require(not args.get("dangerouslyDisableSandbox"), "Unsandboxed retry denied")
            require(not args.get("run_in_background") and tool != "Monitor", "Untracked background execution denied; use an authorized managed runner")
            if role["shell"] == "exact":
                require(args.get("command") in task["shell_commands"], "Command not in signed task scope")
            else:
                receipts = [r for r, _ in self.records("isolation", task_id=task_id) if r["role"] == role_id and r["session_hash"] == digest(event["session_id"]) and r["agent_hash"] == digest(event.get("agent_id", "")) and r["policy_digest"] == digest(self.policy) and parse_time(r["expires_at"]) > now()]
                require(receipts, "Broader shell requires a current independently verified session isolation receipt")
                for ref in receipts[-1]["evidence"]:
                    self.fresh(ref)
        else:
            require(tool in role["write_tools"], "Tool not delegated to role")
            if tool in direct_write:
                value = args.get(direct_write[tool])
                require(isinstance(value, str), "Missing mutation path")
                self.check_path(role, value, cwd, write=True, task=task)
            else:
                require("external" in task["effects"], "Opaque mutation requires explicit external authority")
                self.approval("task", task_id, "external")
        return task_id

    def trace(self, event, actor, task, tool, session, outcome, call=None, mutation=False, *, agent=None, observe=False):
        # Only metadata; never tool inputs, responses, prompts or raw session IDs.
        def label(x):
            return x if isinstance(x, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", x) else "unknown"
        previous = self.db.execute("SELECT digest FROM traces ORDER BY seq DESC LIMIT 1").fetchone()
        call_hash = digest(["observe" if observe else "governed", session, actor, agent or "", call]) if call else None
        elapsed = None
        if call_hash and event == "PreToolUse" and outcome == "PASS_THROUGH":
            # Only mediated mutations are blocking; age out incomplete read-only traces.
            self.db.execute("DELETE FROM calls WHERE mutation=0 AND started<?", ((now() - dt.timedelta(days=7)).isoformat(),))
            previous_call = self.db.execute("SELECT task,mutation FROM calls WHERE id=?", (call_hash,)).fetchone()
            require(previous_call is None, "Duplicate in-flight tool identifier")
            self.db.execute("INSERT INTO calls VALUES(?,?,?,?)", (call_hash, timestamp(), task, int(mutation)))
        elif call_hash and event in ("PostToolUse", "PostToolUseFailure", "PermissionDenied"):
            started = self.db.execute("SELECT started,task,mutation FROM calls WHERE id=?", (call_hash,)).fetchone()
            if started:
                elapsed = max(0, round((now() - parse_time(started[0])).total_seconds() * 1000))
                if started[2] and started[1]:
                    task = started[1]
                    if event == "PostToolUseFailure" and set(self.get("task", task)["effects"]) & {"external", "integration"}:
                        # A failed external call can still have taken effect. Stop subsequent writes.
                        self.db.execute("UPDATE tasks SET state='BLOCKED',uncertain=1 WHERE id=? AND state='EXECUTING'", (task,))
                self.db.execute("DELETE FROM calls WHERE id=?", (call_hash,))
        body = {"version": 1, "id": os.urandom(16).hex(), "event": label(event), "actor": label(actor),
                "task_id": label(task) if task else None, "tool": label(tool) if tool else None,
                "session_hash": digest(session) if session else None, "call_hash": call_hash, "duration_ms": elapsed,
                "at": timestamp(), "outcome": label(outcome),
                "previous": previous[0] if previous else "0" * 64}
        validate("trace", body)
        self.db.execute("INSERT INTO traces(body,digest) VALUES(?,?)", (canonical(body).decode(), digest(body)))

    def trace_export(self):
        previous = "0" * 64
        for row in self.db.execute("SELECT body,digest FROM traces ORDER BY seq"):
            body = validate("trace", load_json(row["body"]))
            require(body["previous"] == previous and digest(body) == row["digest"], "Trace chain integrity failure")
            previous = row["digest"]
            yield {**body, "digest": previous}


def recommend_capability(capability):
    validate("capability", capability)
    if capability["independent"] or capability["separate_authority"]:
        choice = "ROLE"
    elif capability["deterministic"]:
        choice = "SCRIPT"
    elif capability["external"]:
        choice = "TOOL"
    elif capability["existing_owner"]:
        choice = "SKILL"
    elif capability["recurring"]:
        choice = "ROLE"
    else:
        choice = "GAP_REVIEW"
    return {"capability": capability["id"], "recommendation": choice, "owner_approval_required": True}
