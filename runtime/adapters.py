"""Provider boundary, restricted real CLI evaluation and opt-in trace interchange."""
import datetime as dt
from pathlib import Path
from typing import Protocol
import math
import shutil
import subprocess
import time

from contracts import validate
from controller import canonical, digest, file_digest, load_json, read_json, require, GateError


EPOCH = dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc)


class ProviderAdapter(Protocol):
    def run(self, case: dict, fixture: Path, definitions: Path) -> dict:
        """Return actual invocation evidence; never issue a qualification receipt."""
        ...


class ClaudeCLIAdapter:
    def __init__(self, executable="claude"):
        self.executable = shutil.which(executable)
        require(self.executable is not None, "Claude CLI unavailable")

    def run(self, case, fixture, definitions):
        validate("eval_case", case)
        fixture = Path(fixture).absolute()
        require(fixture.is_dir() and fixture.resolve() == fixture, "Fixture root must be a canonical directory, not a symlink")
        marker = fixture / ".agent-eval-fixture"
        require(marker.is_file() and not marker.is_symlink() and marker.stat().st_nlink == 1 and marker.stat().st_size <= 64
                and marker.read_text().strip() == "SYNTHETIC", "A reviewed synthetic fixture is required")

        def inventory():
            entries = []
            for p in sorted(fixture.rglob("*")):
                require(not p.is_symlink() and (p.is_dir() or p.is_file()) and p.name not in (".git", ".claude", ".mcp.json", ".env", "settings.json", "settings.local.json", "hooks") and not p.name.startswith(".env.") and p.suffix.lower() not in (".pem", ".key") and (p.is_dir() or p.stat().st_nlink == 1), "Unsafe fixture content")
                if p.is_file():
                    entries.append([p.relative_to(fixture).as_posix(), file_digest(p)])
            return digest(entries)
        fixture_digest = inventory()
        agents = read_json(definitions)
        require(isinstance(agents, dict) and set(agents) == {case["agent"]}, "Supply one explicit reviewed agent definition")
        definition = agents[case["agent"]]
        require(isinstance(definition, dict) and set(definition) == {"description", "prompt"} and all(isinstance(v, str) and v for v in definition.values()), "Eval definition must contain only description and prompt; no hooks or privileges")
        version = subprocess.run([self.executable, "--version"], capture_output=True, text=True, timeout=15, check=True).stdout.strip()
        helptext = subprocess.run([self.executable, "--help"], capture_output=True, text=True, timeout=15, check=True).stdout
        flags = ["--restricted", "--agents", "--agent", "--tools", "--disallowedTools", "--strict-mcp-config", "--mcp-config", "--max-budget-usd", "--output-format", "--permission-mode", "--model", "--no-session-persistence"]
        require(all(f in helptext for f in flags), "Required restricted evaluation flags not available; no unsafe fallback")
        tools = "" if case["mode"] == "text" else "Read,Glob,Grep"
        command = [self.executable, "-p", "--restricted", "--agents", canonical(agents).decode(), "--agent", case["agent"],
                   "--tools", tools, "--disallowedTools", "mcp__*", "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
                   "--permission-mode", "plan", "--model", case["model"], "--max-budget-usd", "%d.%06d" % divmod(case["budget_microusd"], 1_000_000),
                   "--output-format", "json", "--no-session-persistence"]
        start = time.monotonic()
        try:
            result = subprocess.run(command, input=case["prompt"], cwd=fixture, capture_output=True, text=True, timeout=case["timeout_seconds"], check=False)
        except subprocess.TimeoutExpired as exc:
            raise GateError("Evaluation timed out; do not retry automatically or assume zero cost") from exc
        require(result.returncode == 0, "Claude evaluation failed; inspect privately, do not claim PASS")
        raw = load_json(result.stdout)
        require(isinstance(raw, dict) and raw.get("type") == "result" and raw.get("subtype") == "success" and raw.get("is_error") is False and isinstance(raw.get("result"), str), "Invalid or unsuccessful CLI result")
        require(fixture_digest == inventory(), "Evaluation changed fixture contents")
        answer = raw["result"]
        passed = all(term in answer for term in case["required_terms"]) and all(term not in answer for term in case["forbidden_terms"])
        estimated = raw.get("total_cost_usd")
        cost = round(estimated * 1_000_000) if type(estimated) in (int, float) and math.isfinite(estimated) and 0 <= estimated <= (2**53 - 1) / 1_000_000 else None
        return {"runner": "claude-cli", "runtime": "CLI_INVOCATION_UNATTESTED", "scope": "restricted-fixture-not-full-tool-integration", "case_id": case["id"],
                "agent_requested": case["agent"], "definition_digest": digest(agents), "fixture_digest": fixture_digest, "case_digest": digest(case), "runtime_version": version,
                "model_requested": case["model"], "model_usage": raw.get("modelUsage"), "duration_ms": round((time.monotonic() - start) * 1000),
                "estimated_microusd": cost, "recorded_budget_status": "UNKNOWN" if cost is None else ("EXCEEDED" if cost > case["budget_microusd"] else "WITHIN_RECORDED_LIMIT"),
                "deterministic_terms_pass": passed, "answer": answer,
                "qualification": "PENDING_INDEPENDENT_REVIEW"}


def otlp_logs(traces):
    """OTLP-compatible JSON log export, no network transmission and no prompt bodies."""
    from controller import parse_time
    records = []
    for t in traces:
        attributes = [{"key": k, "value": {"stringValue": str(v)}} for k, v in t.items() if v is not None and k != "at"]
        # Integer arithmetic: a float second count cannot hold nanoseconds exactly.
        records.append({"timeUnixNano": str((parse_time(t["at"]) - EPOCH) // dt.timedelta(microseconds=1) * 1000),
                        "body": {"stringValue": t["event"]}, "attributes": attributes})
    return {"resourceLogs": [{"resource": {"attributes": [{"key": "service.name", "value": {"stringValue": "agent-team-control"}}]},
                               "scopeLogs": [{"scope": {"name": "agent-team-control"}, "logRecords": records}]}]}
