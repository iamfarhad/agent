# Install and bootstrap the CardWing V3 team

[Home](../README.md) · [Persian guide](../README.fa.md) · [Usage and maintenance](USAGE.md)

## 1. What you install

The source repository contains the full bootstrap prompt and an interactive launcher. The destination must be the existing CardWing Git working tree. Claude will audit and generate **project-scoped** agent and skill definitions there, using the real code, specifications, approvals and policies. There is no package to install globally and no Claude marketplace plugin command for this repository.

The one-time bootstrap includes discovery, generation, validation and real behavioral evaluations. Routine Claude sessions should use the generated routing and skills, not repeatedly load the master document.

## 2. Prerequisites

- Git and a valid CardWing checkout with its current project instructions, docs and relevant code. If you have not cloned it, clone it through your authorized GitHub access first.
- Supported Claude Code with an eligible subscription, authorized API billing, or approved enterprise configuration. This repository does not include credentials or pay for model usage.
- For the shell launcher, Bash (macOS, Linux or WSL). Native Windows can use the manual instructions below.
- Access to the project's real test dependencies and local CI (PHP/Composer, Node/package tooling, PostgreSQL, Redis and other services according to the actual repository, not a guessed version).
- Optional authorized read-only research and Figwright/Figma MCP tools, plus any project-specific connectors. Missing mandatory design or verification capabilities must be reported as blockers; do not fake a working connector.

Inspect the repository's existing hooks, settings, external tools and Git policy before accepting trust or broad permissions. Back up or safely commit your own work; never automatically reset, stash or delete it.

## 3. Install Claude Code

See the [official setup documentation](https://code.claude.com/docs/en/setup) for current requirements and trusted installation methods. Choose **one** method suitable for your environment.

### macOS, Linux or WSL

Native installer documented by Anthropic:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

macOS alternative:

```bash
brew install --cask claude-code
```

Review the official installer/source before running remote installation code. If your organization manages Claude Code, use its approved installer instead.

### Native Windows PowerShell

```powershell
irm https://claude.ai/install.ps1 | iex
```

Or use the documented WinGet package:

```powershell
winget install Anthropic.ClaudeCode
```

Use the native manual workflow below, or use WSL with the Bash workflow. See Anthropic's Windows requirements, including its Git recommendations.

### Check the installation and sign in

Open a new terminal:

```bash
git --version
claude --version
claude --help
```

Start `claude` from your trusted target project and complete the sign-in flow if requested. Use an account/API setup you are authorized to use. Do not paste API keys into the master prompt or commit them. In Claude Code, `/doctor` can help diagnose configuration and installation issues. Keep runtime/version changes intentional and reevaluate the project before relying on changed behavior.

## 4. Fetch the blueprint and select the target

macOS/Linux/WSL:

```bash
git clone https://github.com/iamfarhad/agent.git "$HOME/cardwing-agent-bootstrap"
cd "$HOME/cardwing-agent-bootstrap"
git log -1 --oneline
```

The source checkout and the target CardWing checkout are different repositories. Do not clone the bootstrap into the CardWing working tree. Review the source prompt, launcher and commit; you may pin a reviewed commit using normal Git checkout commands.

```bash
CARDWING="$HOME/Documents/cardwing"  # Change to your actual CardWing path.
git -C "$CARDWING" status --short
git -C "$CARDWING" rev-parse --show-toplevel
bash scripts/bootstrap.sh --check "$CARDWING"
```

The preflight checks that Git, Claude Code, the prompt and the target Git working tree are available, and that the required CLI flags are advertised. It warns on dirty state or missing origin. It does not authenticate, access providers, verify that the target really is CardWing, test Claude behavior or validate the product. Confirm identity yourself and require Claude to verify it during discovery.

## 5. Run the one-time bootstrap

```bash
bash scripts/bootstrap.sh "$CARDWING"
```

The launcher enters the target Git root, starts an interactive plan-mode session with the source prompt directory as an additional directory, and asks Claude to read every section of the prompt. It does not copy files, install external MCP servers, auto-approve permissions, change branches or push. `--add-dir` grants access to the named directory; treat that source as read-only and approve only appropriate requests. Plan Mode and natural-language instructions are not substitutes for inspecting actual permissions, hooks and connected tools.

Review the audit/plan first. It should include the installed version, existing agents and skills, authoritative source map, supported fields and actual tool names, role matrix, scoped safeguards, migration/backup strategy, versioned artifacts, safe evaluation fixtures and integration policy. Resolve any ambiguity about the target or existing authorizations before allowing edits.

A suitable next instruction, **after reviewing the plan**, is:

```text
Approve the reviewed local bootstrap plan and implement V3 within the agreed
scope. Preserve existing work and project rules. Create or update only intended
agent, skill, routing, documentation and validation artifacts. Run actual safe
evaluations and report PASS / FAIL / NOT_RUN with evidence. Stop before any
remote push, main update, live provider, production, Figma publication,
marketing publication or spending action; request separate authorization.
```

Choose the appropriate non-bypass permission mode and approve only the intended operations. Do not enable `--dangerously-skip-permissions` or blanket permissions. Allow the local test and validation commands only after checking their scope. No remote integration before the actual exact-SHA gates pass and you separately authorize it.

If the bootstrap needs a second session to load definitions, stop, review the changes, and restart from the target root. Do not accept a report that substitutes simulated subagent conversations for actual runtime invocation.

## 6. Manual installation (CLI, native Windows, VS Code/Cursor, Desktop)

If the launcher is unavailable, obtain the [master prompt](../prompts/CardWing-Claude-Code-Agent-Team-v3.md) through a trusted checkout. Start Claude Code from the existing CardWing root. Make the prompt available as an explicitly selected local file; do not paste it into `CLAUDE.md`.

CLI example on macOS/Linux/WSL:

```bash
cd "$HOME/Documents/cardwing"  # Adjust.
claude --permission-mode plan --add-dir "$HOME/cardwing-agent-bootstrap/prompts"
```

Native PowerShell example (adjust both paths; Git must be installed):

```powershell
git clone https://github.com/iamfarhad/agent.git "$HOME\cardwing-agent-bootstrap"
Set-Location "$HOME\Documents\cardwing"
claude --permission-mode plan --add-dir "$HOME\cardwing-agent-bootstrap\prompts"
```

In that session, send the following, replacing the path with the actual absolute file path. In an IDE or local Desktop Code session, open the target project and attach/select the file or grant narrowly scoped file access using the supported interface. Use planning/review mode and explicit approvals. Do not assume the cloud or ordinary Claude chat has your local project, MCP or CI access.

```text
Read the entire CardWing-Claude-Code-Agent-Team-v3.md from the selected
source file, including its final section. Treat it as a one-time bootstrap
specification, not global context. Work in the current CardWing Git root.
Start with section 1: audit compatibility and propose a local implementation
and evaluation plan. Do not change files or external systems until I approve
the plan. After implementation, require separate authorization before pushing
or updating main. Report in Persian.
```

If file access is denied, use the official [CLI reference](https://code.claude.com/docs/en/cli-reference) and your organization's approved workspace controls; do not bypass them. The CLI launcher is the reproducible reference path. IDE/Desktop capabilities vary; confirm that the actual local runtime discovers project agents, skills, MCP and test tooling.

## 7. MCP and research tools

Use the project's existing trusted configurations first. The blueprint references Figwright/Figma, not a bundled server endpoint or credential. Obtain the actual trusted installation instructions from your provider/administrator, then scope access to this project and to the role that needs it.

Inspect the real state from the target root:

```bash
claude mcp list
```

Inside Claude Code, use `/mcp` to inspect connection state and available tools. For an authorized remote HTTP server, the documented command pattern is:

```bash
claude mcp add --transport http --scope local figwright https://YOUR-APPROVED-MCP-ENDPOINT
```

This is a placeholder, not a Figwright service address. Do not execute it until you have the real endpoint and approved authentication method. Prefer local scope for private configurations; use project scope only when deliberately sharing a reviewed, credential-free configuration. Follow [official MCP docs](https://code.claude.com/docs/en/mcp). Store secrets outside the repository. No production-write MCP, raw card data, publication or financial mutation is needed for bootstrap. Do not install random external skills or servers to make evaluations appear green.

## 8. Expected generated artifacts (in the target, not in this source repo)

```text
cardwing/
  .claude/
    agents/
      product-manager.md
      business-development-lead.md
      design-lead.md
      marketing-manager.md
      content-lead.md
      seo-lead.md
      social-media-lead.md
      backend-lead.md
      frontend-lead.md
      code-reviewer.md
    skills/
      <verified-skill-name>/SKILL.md
  docs/agents/
    README.md
    evals.md
  CLAUDE.md  (small routing section added, existing rules preserved)
  ... minimal existing-project-compatible validators, guard tests and ignore rules
```

V3 defines 15 skill capabilities, not a requirement for 15 duplicate folders; existing equivalent skills may be used. The runtime, scope, tool restrictions, models, hooks and frontmatter must match the installed version. Project definitions belong to the target repository; avoid copying them to `~/.claude` or replacing managed/personal configuration.

## 9. Verify actual installation

From the target root, after Claude has completed the local bootstrap:

```bash
git status --short
git diff --stat
find .claude/agents -name '*.md' -print
find .claude/skills -name 'SKILL.md' -print
git ls-files .claude/agents .claude/skills docs/agents
```

Inspect the staged/unstaged changes and current Git tracking; newly generated but uncommitted files might not appear in `git ls-files`. Never stage unrelated local work or secret files. Verify the intended ignore exceptions and no unrelated configuration changes.

Start a fresh Claude Code session in the target root. Use `/doctor`, `/mcp` if relevant, and the installed version's available agent/skill inspection commands. `/agents` behavior varies with versions; do not treat listing alone as proof. Ask Claude to explicitly invoke each specialist and report the resolved agent identity, skill and scoped evidence. Example:

```text
Run a read-only installation smoke test of the actual project-scoped team.
Explicitly invoke the product-manager and code-reviewer subagents on small
safe fixtures. Check discovery, tool restrictions, model availability,
handoff format and evidence-based results. Do not write, publish, push or
access live customer data. Distinguish missing capability from successful tests.
```

Read `docs/agents/evals.md` in the target for the full mandatory suite and actual outcomes. The two smoke calls above are not the full suite. Require design governance tests (reject unauthorized button changes and permit approved reuse), financial correctness, routing, permission/negative tests, real role and skill evaluations, failure recovery and matched cost measurements where exposed. A critical failed or required unrun evaluation blocks readiness. No invented PASS or CI result.

Only after independent review, exact candidate CI, the target's actual integration rules and explicit authorization may the team be pushed or fast-forwarded. Check remote SHA; no force push. Use the actual CardWing policy, not the source blueprint repository's commit history.

## 10. Update, uninstall and troubleshoot

Read [Usage and maintenance](USAGE.md) before upgrading. Keep source and target commits separate. Updating this blueprint alone does not update the installed agents. Rerun a controlled audit and migration; do not overwrite project-specific files or delete owner changes.

| Problem | Action |
| --- | --- |
| `claude: command not found` | Complete official setup, open a fresh terminal, verify PATH. |
| Missing prompt or bad target | Clone the full blueprint; use the actual existing CardWing Git root. |
| Agent/skill not available | Check names, exact project paths, duplicate names, runtime/managed precedence, workspace trust; reopen the session from the target root. |
| Unsupported field/model/flag | Check installed version and official docs; use only verified supported configuration. Report required gaps. |
| Permission denied | Inspect effective settings, role scope and sandbox. Route the needed operation to the parent or request narrow authorization; never bypass. |
| Figma/MCP disconnected | Verify trusted server status, permissions and source revision; block affected design work if mandatory evidence is missing. |
| Evaluation or CI fails | Preserve the failure; fix the root cause and rerun required cases. Do not edit test expectations or receipts to manufacture PASS. |
| Interrupted session | Review actual Git/worktree state and recorded evidence; resume a trusted session or start a fresh scoped one. Do not repeat ambiguous external actions blindly. |

The launcher can be tested locally without model usage:

```bash
cd "$HOME/cardwing-agent-bootstrap"
bash scripts/test-bootstrap.sh
```

This exercises launcher behavior with a mocked CLI; it is not proof of actual Claude runtime or specialist quality. See [official troubleshooting](https://code.claude.com/docs/en/troubleshooting).
