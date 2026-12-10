# Install and bootstrap the AI Agent Team Framework

[Home](../README.md) · [Persian guide](../README.fa.md) · [Usage and maintenance](USAGE.md)

## 1. Prerequisites and what is installed

Install Git and Claude Code, with a supported account or authorized API/enterprise billing. Bash is required for the launcher (macOS/Linux/WSL); native Windows can use the manual workflow. Choose the real target project and its existing authorized tooling. No particular stack, Git remote, default branch, language, business model or MCP server is required. New Git repositories without an initial commit or remote are supported. Non-Git workspaces use the manual local-only path.

This source repository contains the complete bootstrap specification and launcher, not generated agents or a marketplace plugin. The target's agents and skills are generated after discovery and owner approval. Review source commit, scripts, existing project hooks and workspace trust before running. Do not install globally, provide credentials in prompts or enable permission bypass.

## 2. Install Claude Code

See [official setup](https://code.claude.com/docs/en/setup) for current requirements and trusted installation methods. Choose one supported method. For an organization use the approved installer.

macOS/Linux/WSL native installer:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

macOS alternative:

```bash
brew install --cask claude-code
```

Windows PowerShell:

```powershell
irm https://claude.ai/install.ps1 | iex
```

Or:

```powershell
winget install Anthropic.ClaudeCode
```

Review official installation code before executing. Open a new terminal, check `git --version`, `claude --version` and `claude --help`. Start Claude Code from a trusted project and complete its authorized authentication flow. Use `/doctor` inside Claude for diagnostics. API usage may incur cost.

## 3. Fetch, select and check the target

```bash
git clone https://github.com/iamfarhad/agent.git "$HOME/agent-framework"
cd "$HOME/agent-framework"
git log -1 --oneline

PROJECT="$HOME/path/to/your/project"
git -C "$PROJECT" status --short
bash scripts/bootstrap.sh --check "$PROJECT"
```

Set PROJECT to an existing Git working tree, outside the framework checkout. A nested directory resolves to its Git root; verify the displayed target. A dirty target or no initial commit/remote is warned about, not automatically changed. For a new empty directory, if you want Git, deliberately create it and run `git init` yourself; no commit/remote is required. For non-Git, use the manual procedure.

The preflight checks installed commands, advertised flags, prompt header/end marker, companion presence and target root; it is a sanity check, not a cryptographic integrity, account, permission, capability or evaluation check. Review/pin a trusted commit separately.

## 4. Interactive bootstrap

```bash
bash scripts/bootstrap.sh "$PROJECT"
# Or give an explicit profile hint:
bash scripts/bootstrap.sh --profile full "$PROJECT"
bash scripts/bootstrap.sh --profile saas,growth,fintech "$PROJECT"
```

Run only one bootstrap invocation at a time; the examples are alternatives. Supported hints: auto, core, full, fintech, growth, enterprise, ecommerce, saas, mobile, library. Comma-separated overlays are allowed except auto mixed with other values. Claude discovers actual needs and proposes the final composition. No role is installed just because its name appears in a profile. No fixed paths or stack assumptions.

The launcher enters the real target root, starts an interactive plan-mode session with access to the framework's prompts directory, and instructs Claude to read the entire master and three companion files. It does not write target files, change settings, create Git history, configure MCP, push, or automatically approve any operation. Plan Mode and natural-language rules are not a security boundary; inspect effective permissions, hooks and connected tools.

Review discovery: identity, actual versions, existing instructions, project profile, sources and authority, proposed roles/skills, effective tool and path permissions, migration/backup, safety safeguards, independent evaluations and cost plan. Confirm the senior expertise/freshness standard, including actual available versions and sources, not knowledge cutoff claims. Resolve critical gaps before edits.

After reviewing and approving the local plan, send:

```text
Approve the reviewed local bootstrap plan. Implement the selected V4
project-scoped agents and skills, preserving existing work and permissions.
Meet the senior expertise and current-knowledge standard for every agent and
skill. Use actual safe evaluations and report PASS / FAIL / NOT_RUN / BLOCKED
with evidence. Stop before any push, protected branch integration, live
provider or production action, external publication/contact or spending.
Request separate authorization for those actions.
```

Approve intended local edits and test commands narrowly. Do not enable bypass or blanket permissions. If runtime requires reloading definitions, inspect changes and start a fresh session. Do not accept simulated subagent conversations as actual runtime results.

## 5. Manual installation (Windows, IDE, Desktop, non-Git)

Obtain the trusted source checkout. Open the actual project in a **local Claude Code** session and provide read access to the four prompt files; avoid copying the master to global memory. CLI example (macOS/Linux/WSL):

```bash
cd "$HOME/path/to/your/project"
claude --permission-mode plan --add-dir "$HOME/agent-framework/prompts"
```

PowerShell:

```powershell
git clone https://github.com/iamfarhad/agent.git "$HOME\agent-framework"
Set-Location "$HOME\path\to\your\project"
claude --permission-mode plan --add-dir "$HOME\agent-framework\prompts"
```

In Claude, replace the path with the actual absolute directory:

```text
Read the entire AI-Agent-Team-Framework-v4.md, profiles.md, expertise.md and
evaluations.md from the selected prompts directory. This is a one-time
bootstrap, not global context. Discover my actual project, stack, policies,
language, tools and suitable profiles. Start with a read-only audit and plan.
Apply the senior expertise and current-source requirements to every agent
and skill. Wait for approval before edits. Require separate authorization
for external actions or remote integration.
```

In VS Code/Cursor use the authorized Claude Code CLI/integration. In Claude Desktop use a local Code session with actual project access. Cloud sessions/ordinary chat may not have local tools, MCP or CI; verify actual availability. If non-Git, request explicit local-only plan, file fingerprints and rollback evidence; do not create remote/history without approval. Use supported file access rather than bypassing restrictions.

## 6. MCP and research

Use approved existing tools first. The framework does not bundle Figma, web, analytics, issue trackers, providers, MCP endpoints or credentials. Verify necessary tools against actual project and installed Claude Code.

```bash
claude mcp list
```

Inside Claude use `/mcp`, `/doctor` and actual supported inspection commands. See [official MCP docs](https://code.claude.com/docs/en/mcp). Example for an authorized HTTP server (replace placeholder with trusted real endpoint):

```bash
claude mcp add --transport http --scope local approved-design https://YOUR-APPROVED-MCP-ENDPOINT
```

Never run placeholders or install random servers. Use private local credentials and narrow read/write scopes. Verify authorized research with dated primary sources; absent mandatory capability is a blocker or documented safe alternative, never fabricated access.

## 7. Expected generated artifacts (target only)

```text
your-project/
  .claude/
    agents/          # selected verified roles
    skills/          # selected skills or reused equivalents
  docs/agents/       # or existing canonical docs
    PROJECT.md      # project facts/profile/source map (or equivalent)
    README.md       # authority, routing, models, permissions, usage
    evals.md        # actual evaluation evidence
  CLAUDE.md         # minimal routing, preserve existing rules
  ...               # scoped validators/guards, knowledge record, ignore rules
```

Exact paths/role count depend on discovery. Keep existing valid artifacts, avoid duplicate skill folders, do not copy all master text into runtime files. Commit only intended safe project definitions if authorized; never local settings, transcripts or credentials.

## 8. Verify actual installation

From target root (Git project):

```bash
git status --short
git diff --stat
find .claude/agents -name '*.md' -print
find .claude/skills -name 'SKILL.md' -print
git ls-files .claude/agents .claude/skills docs/agents
```

Adjust paths if canonical layout differs. Untracked files won't appear in git ls-files until added. Review exact scope and effective permissions. Reopen Claude Code at target root. Use installed version's available agent/skill inspection (e.g. /agents where supported), /doctor and /mcp. Listing files is not proof of actual invocation. Request real role and skill tests:

```text
Explicitly invoke the installed requirements/product owner and independent
reviewer on safe fixtures. Verify the actual resolved identities, permissions,
skill invocation and expertise evidence. Run the required role/skill/system
evaluations with the predeclared rubric. Reject outdated or invented future
knowledge, unauthorized UI changes and fabricated results. Do not publish,
push, access live data or modify external systems.
```

See [full acceptance cases](../prompts/evaluations.md). Required failures/unrun cases block readiness. Only separately authorized integration after exact candidate review/CI. No specific branch or gate is assumed. The installer cannot certify quality, security or cost savings itself.

## 9. Maintenance, rollback and troubleshooting

Follow [usage and maintenance](USAGE.md). Updating framework source does not update generated definitions. Review source/target separately, rerun controlled migration and affected/critical evaluations, preserve existing work and approval history. No automatic external install/model upgrade. Revert only reviewed generated changes, never delete the whole .claude directory.

| Problem | Action |
| --- | --- |
| claude not found | Official setup, new terminal, PATH |
| Wrong target | Check real Git root; keep source checkout outside target |
| Missing prompt/companion | Check out complete reviewed source |
| Unsupported flags/models/tools | Verify installed version/docs, use safe alternative or mark blocker |
| Agent/skill absent | Check exact path, name, effective scope/precedence, trust and fresh session |
| MCP disconnected | Verify trusted server, permissions and revision; block affected work |
| Stale source or future release | Verify actual version and current dated sources, report unknown if unavailable |
| Failed evaluation/CI | Preserve evidence, fix cause within budget and rerun; no fake PASS |
| Interrupted session | Inspect actual candidate/worktree, decisions and pending side effects; no blind retries |

Offline launcher tests (no API calls):

```bash
cd "$HOME/agent-framework"
bash scripts/test-bootstrap.sh
```

They exercise a mocked CLI, not live model knowledge or target evaluations. See [official troubleshooting](https://code.claude.com/docs/en/troubleshooting).
