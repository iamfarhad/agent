"""Operator CLI and Claude Code command-hook adapter.

The `hook` command runs once per tool call: operator-only modules (key handling,
the evaluation adapter, hook generation) are imported by the command that uses them.
"""
import argparse
import json
import os
from pathlib import Path
import re
import sys

from contracts import VERSION, SCHEMAS, ValidationError, schema_document, validate
from controller import (Controller, GateError, PROTECTED, candidate, canonical, digest, file_digest,
                        head, load_json, private_write, read_json, recommend_capability, require, sign_record)


def emit(value):
    print(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False))


def secret_password(confirm=False):
    import getpass
    require(sys.stdin.isatty() and sys.stderr.isatty(), "Signing/key generation requires an operator terminal")
    password = getpass.getpass("Operator key passphrase: ").encode()
    require(len(password) >= 12, "Use a strong passphrase of at least 12 characters")
    if confirm:
        require(password == getpass.getpass("Repeat passphrase: ").encode(), "Passphrase mismatch")
    return password


def make_hooks(controller, mode, sandbox=False, domains=(), deny_read=(), claude_version=None):
    import shlex
    import shutil
    import subprocess
    require(os.name != "nt", "Use WSL or reviewed native hook configuration on Windows")
    if claude_version is None and shutil.which("claude"):
        claude_version = subprocess.run(["claude", "--version"], capture_output=True, text=True, timeout=15, check=True).stdout
    match = re.search(r"\b(\d+)\.(\d+)\.(\d+)\b", claude_version or "")
    supports_skill_hook = bool(match and tuple(map(int, match.groups())) >= (2, 1, 332))
    require(mode != "governed" or supports_skill_hook, "Governed hooks require verified Claude Code >=2.1.332 (PreSkillShellCommand and fail-closed hooks); use observe until supported")
    cmd = " ".join(shlex.quote(s) for s in [sys.executable, "-I", "-m", "agentctl", "--state", str(controller.state), "hook", "--mode", mode])
    if mode == "governed":
        cmd += " || exit 2"
    events = ["PreToolUse", "PostToolUse", "PostToolUseFailure", "PermissionDenied", "SubagentStart", "SubagentStop"]
    if supports_skill_hook:
        events.append("PreSkillShellCommand")
    hooks = {event: [{"matcher": "Bash|PowerShell" if event == "PreSkillShellCommand" else "*", "hooks": [{"type": "command", "command": cmd, "timeout": 30,
              **({"onFailure": "block"} if mode == "governed" and event in ("PreToolUse", "PreSkillShellCommand") else {})}]}]
             for event in events}
    result = {"hooks": hooks}
    # Native Read/Edit denies cover recursive file-tool searches as a second layer.
    # These are reviewed settings, not proof of OS isolation or connector behavior.
    def literal(path):
        return re.sub(r"([*?\[\]\\])", r"\\\1", str(path))
    root = literal(controller.root)
    sensitive = []
    for p in controller.policy["secret_patterns"]:
        sensitive.append(root + "/" + p)
        if "/" not in p:
            sensitive.append(root + "/**/" + p)
        if p.endswith("/**"):
            sensitive.append(root + "/" + p[:-3])
    sensitive += [literal(controller.state), literal(controller.state) + "/**"]
    direct_read_denies = sensitive + [root + "/.git", root + "/.git/**"]
    protected = [root + "/" + literal(p) + suffix for p in [*PROTECTED, *controller.policy["protected_roots"]] for suffix in ("", "/**")]
    if mode == "governed":
        result["permissions"] = {"deny": sorted({"Read(/" + p + ")" for p in direct_read_denies} | {"Edit(/" + p + ")" for p in protected + sensitive})}
    if sandbox:
        result["sandbox"] = {"enabled": True, "failIfUnavailable": True, "allowUnsandboxedCommands": False,
                             "filesystem": {"denyWrite": sorted(set(protected + sensitive + [literal(Path(__file__).resolve().parent)])),
                                            "denyRead": sorted(set(sensitive + list(deny_read)))},
                             "network": {"allowedDomains": list(domains)}}
    return result


def run_hook(controller, event, mode):
    require(isinstance(event, dict) and isinstance(event.get("hook_event_name"), str), "Malformed hook event")
    name = event["hook_event_name"]
    role = event.get("agent_type") or "orchestrator"
    session = event.get("session_id")
    tool = event.get("tool_name")
    call = event.get("tool_use_id")
    task = None
    outcome = "OBSERVED"
    reason = None
    with controller.tx():
        mutating = False
        if name in ("PreToolUse", "PreSkillShellCommand"):
            try:
                # Injected skill commands have no normal tool completion receipt.
                # The same command may be executed through the normal approved tool path.
                require(name != "PreSkillShellCommand", "Run skill shell commands through the normal approved tool path")
                task = controller.authorize_tool(event)
                outcome = "PASS_THROUGH"
                registered = controller.roles[role]
                mutating = mode == "governed" and tool in registered["write_tools"]
                require(not mutating or isinstance(call, str) and call, "Mutating tool must expose its real call identifier")
            except Exception as exc:
                outcome = "DENIED" if mode == "governed" else "WOULD_DENY"
                reason = str(exc) if isinstance(exc, GateError) else "Control validation failed"
        else:
            if name == "SubagentStart" and mode == "governed":
                task = controller.claim_binding(session, role, event.get("agent_id", ""))
            elif session and role:
                task = controller.bound(session, role, event.get("agent_id", ""))
            if name == "PostToolUseFailure":
                outcome = "FAILED"
            elif name == "PermissionDenied":
                outcome = "DENIED"
        known_tools = {t for r in controller.roles.values() for t in r["read_tools"] + r["write_tools"]}
        controller.trace(name, role if role in controller.roles else "unknown", task, tool if tool in known_tools else ("unknown" if tool else None), session, outcome, call, mutating,
                         agent=event.get("agent_id"), observe=mode == "observe")
    if reason and mode == "governed":
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}
    return {}  # Never auto-allow; native Claude permissions still apply.


def export_pack(controller, identifiers, destination):
    destination = Path(destination).resolve()
    require(not destination.is_relative_to(controller.root), "Pack export must be private and outside project")
    destination.mkdir(mode=0o700, parents=True, exist_ok=False)
    (destination / "objects").mkdir(mode=0o700)
    entries = []
    for identifier in identifiers:
        body = controller.get("evidence", identifier)
        controller.fresh(identifier)
        row = controller.db.execute("SELECT envelope FROM records WHERE kind='evidence' AND id=?", (identifier,)).fetchone()
        entries.append(load_json(row[0]))
        path = destination / "objects" / body["digest"]
        if not path.exists():
            private_write(path, (controller.state / "objects" / body["digest"]).read_bytes())
    private_write(destination / "pack.json", canonical({"version": 1, "project_id": controller.policy["project_id"], "evidence": entries}))
    return {"exported": len(entries), "pack_digest": file_digest(destination / "pack.json")}


def import_pack(controller, directory):
    directory = Path(directory).resolve()
    pack = read_json(directory / "pack.json")
    require(isinstance(pack, dict) and set(pack) == {"version", "project_id", "evidence"} and pack["version"] == 1 and pack["project_id"] == controller.policy["project_id"] and isinstance(pack["evidence"], list), "Wrong or invalid offline pack")
    # Preflight the entire pack before importing any record. Each record is immutable/idempotent.
    checked = []
    for envelope in pack["evidence"]:
        validate("envelope", envelope)
        require(envelope["kind"] == "evidence", "Only signed evidence may be imported")
        body = validate("evidence", envelope["body"])
        controller.verify_envelope(envelope, "evidence", body)
        path = directory / "objects" / body["digest"]
        require(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(directory) and file_digest(path) == body["digest"], "Pack object missing or tampered")
        checked.append((body, envelope, path))
    with controller.tx():
        for body, envelope, path in checked:
            controller.put("evidence", body, envelope, path)
    return {"imported": len(checked), "note": "Import does not renew TTL; use fresh gate before relying on evidence."}


def build_parser():
    p = argparse.ArgumentParser(prog="agentctl", description="Deterministic AI team control plane")
    p.add_argument("--version", action="version", version=VERSION)
    p.add_argument("--state", default=os.environ.get("AGENT_FRAMEWORK_STATE"), help="Trusted external project state directory")
    sub = p.add_subparsers(dest="command", required=True)
    def cmd(name, args=(), **opts):
        x = sub.add_parser(name, **opts)
        for arg in args:
            x.add_argument(arg)
        return x
    cmd("schema")
    cmd("validate", ["kind", "file"])
    cmd("digest", ["file"])
    cmd("file-digest", ["file"])
    x = cmd("snapshot", ["root"]); x.add_argument("--file", action="append"); x.add_argument("--clean", action="store_true")
    cmd("head", ["root"])
    cmd("recommend", ["file"])
    cmd("keygen", ["private_key"])
    x = cmd("sign", ["kind", "file", "signer", "private_key", "output"])
    x.add_argument("--project-id", required=True)
    cmd("init", ["policy"])
    x = cmd("put", ["kind", "file"]); x.add_argument("--signed", action="store_true"); x.add_argument("--artifact")
    cmd("show", ["kind", "id"])
    cmd("list", ["kind"])
    x = cmd("fresh", ["id"]); x.add_argument("--applicable-version")
    cmd("status", ["task"])
    x = cmd("transition", ["task", "event", "expected", "target"]); x.add_argument("--result"); x.add_argument("--uncertain", action="store_true")
    x = cmd("bind", ["session", "role", "task"]); x.add_argument("--agent", default="")
    x = cmd("unbind", ["session", "role"]); x.add_argument("--agent", default="")
    cmd("budget", ["task"])
    cmd("charge", ["id", "task", "microusd"])
    cmd("manifest-check", ["manifest"])
    x = cmd("qualify", ["manifest"]); x.add_argument("--level", choices=["senior", "principal"], default="senior")
    x = cmd("gate", ["release"]); x.add_argument("--integration", action="store_true")
    x = cmd("hooks"); x.add_argument("--mode", choices=["observe", "governed"], default="observe"); x.add_argument("--sandbox", action="store_true"); x.add_argument("--domain", action="append", default=[]); x.add_argument("--deny-read", action="append", default=[])
    x = cmd("hook"); x.add_argument("--mode", choices=["observe", "governed"], required=True)
    x = cmd("trace"); x.add_argument("--format", choices=["jsonl", "otlp"], default="jsonl")
    x = cmd("pack-export", ["destination"]); x.add_argument("ids", nargs="+")
    cmd("pack-import", ["directory"])
    cmd("fleet-audit", ["file"])
    x = cmd("eval-run", ["case", "fixture", "definitions", "output"]); x.add_argument("--live", action="store_true", help="Authorize a real model call and estimated spend")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    name = args.command
    try:
        if name == "schema":
            emit(schema_document()); return 0
        if name == "validate":
            validate(args.kind, read_json(args.file)); emit({"valid": True}); return 0
        if name == "digest":
            print(digest(read_json(args.file))); return 0
        if name == "file-digest":
            print(file_digest(args.file)); return 0
        if name == "head":
            print(head(args.root)); return 0
        if name == "snapshot":
            print(candidate(args.root, args.file, args.clean)); return 0
        if name == "recommend":
            emit(recommend_capability(read_json(args.file))); return 0
        if name in ("keygen", "sign"):
            from cryptography.hazmat.primitives import serialization
            from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        if name == "keygen":
            key = Ed25519PrivateKey.generate()
            private_write(args.private_key, key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.BestAvailableEncryption(secret_password(True))))
            emit({"public_key": key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()}); return 0
        if name == "sign":
            key = serialization.load_pem_private_key(Path(args.private_key).read_bytes(), password=secret_password())
            require(isinstance(key, Ed25519PrivateKey), "Ed25519 signing key required")
            private_write(args.output, canonical(sign_record(key, args.project_id, args.kind, read_json(args.file), args.signer))); return 0
        if name == "eval-run":
            require(args.live, "Live model call not authorized; use --live only after fixture and budget review")
            require(not Path(args.output).exists(), "Evidence output already exists")
            from adapters import ClaudeCLIAdapter
            receipt = ClaudeCLIAdapter().run(read_json(args.case), Path(args.fixture), Path(args.definitions))
            private_write(args.output, canonical(receipt)); emit({k: v for k, v in receipt.items() if k != "answer"}); return 0
        if name == "fleet-audit":
            entries = read_json(args.file)
            require(isinstance(entries, list), "Fleet manifest must be an array")
            results = []
            for entry in entries:
                c = None
                try:
                    require(isinstance(entry, dict) and set(entry) == {"state", "manifest"}, "Invalid fleet entry")
                    c = Controller(entry["state"])
                    m = c.manifest_gate(entry["manifest"])
                    results.append({"project": c.policy["project_id"], "manifest": m["id"], "status": "CURRENT"})
                except Exception as exc:
                    results.append({"status": "BLOCKED", "reason": str(exc) if isinstance(exc, GateError) else "Invalid or unavailable project state"})
                finally:
                    if c is not None:
                        c.db.close()
            emit(results); return 0 if all(r["status"] == "CURRENT" for r in results) else 2
        require(args.state, "Specify --state outside the project")
        if name == "init":
            c = Controller.initialize(args.state, read_json(args.policy)); emit({"project": c.policy["project_id"], "state": str(c.state)}); return 0
        c = Controller(args.state)
        if name == "put":
            value = read_json(args.file)
            body = value["body"] if args.signed else value
            emit(c.put(args.kind, body, value if args.signed else None, args.artifact))
        elif name == "show":
            emit(c.get(args.kind, args.id))
        elif name == "list":
            emit([b for b, _ in c.records(args.kind)])
        elif name == "fresh":
            emit(c.fresh(args.id, args.applicable_version))
        elif name == "status":
            emit({**c.task_state(args.task), "pending_calls": c.pending_calls(args.task)})
        elif name == "transition":
            emit(c.transition(args.task, args.event, args.expected, args.target, args.result, args.uncertain))
        elif name == "bind":
            c.bind(args.session, args.role, args.task, args.agent); emit({"bound": True})
        elif name == "unbind":
            c.unbind(args.session, args.role, args.agent); emit({"unbound": True})
        elif name == "budget":
            emit(c.budget(c.get("task", args.task)))
        elif name == "charge":
            emit(c.charge(args.id, args.task, None if args.microusd == "unknown" else int(args.microusd)))
        elif name == "manifest-check":
            emit(c.manifest_gate(args.manifest))
        elif name == "qualify":
            emit(c.qualify(args.manifest, args.level))
        elif name == "gate":
            emit(c.release_gate(args.release, args.integration))
        elif name == "hooks":
            emit(make_hooks(c, args.mode, args.sandbox, args.domain, args.deny_read))
        elif name == "hook":
            raw = sys.stdin.buffer.read(16 * 1024 * 1024 + 1)
            require(len(raw) <= 16 * 1024 * 1024, "Hook payload too large")
            emit(run_hook(c, load_json(raw), args.mode))
        elif name == "trace":
            if args.format == "otlp":
                from adapters import otlp_logs
                emit(otlp_logs(c.trace_export()))
            else:
                for item in c.trace_export():
                    print(canonical(item).decode())
        elif name == "pack-export":
            emit(export_pack(c, args.ids, args.destination))
        elif name == "pack-import":
            emit(import_pack(c, args.directory))
        return 0
    except Exception as exc:
        # Do not echo raw schema errors/tool payloads, keys or prompts in hooks.
        if name == "hook":
            if args.mode == "observe":
                print("{}")
                print("Control-plane hook unavailable (observe mode)", file=sys.stderr)
                return 0
            print("Control-plane validation failed; inspect trusted state", file=sys.stderr)
            return 2
        # A contract error names the location and rule only; other errors may carry input.
        print("BLOCKED: " + (str(exc) if isinstance(exc, (GateError, ValidationError)) else type(exc).__name__ + "; inspect input/contract in trusted environment"), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
