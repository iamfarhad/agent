# Claude Code in Terminal, Desktop, Cursor and VS Code

The team is project-scoped, not installed into an editor's private agent system. Use one reviewed target checkout and the same project-local definitions in each local Claude Code interface. The official extension works in Cursor; Cursor's own Agent is a different runtime and is not qualified by this framework. Claude Desktop must be in **Code**, not ordinary Chat or Cowork. Local, SSH/WSL and cloud sessions are distinct execution environments; local files, MCP credentials, operator state and absolute paths do not automatically follow a remote/cloud session.

Official references (recheck the actual installed versions): [Claude Code overview](https://code.claude.com/docs/en/overview), [Desktop](https://code.claude.com/docs/en/desktop), [VS Code/Cursor extension](https://code.claude.com/docs/en/vs-code), [settings](https://code.claude.com/docs/en/settings), [subagents](https://code.claude.com/docs/en/sub-agents), [skills](https://code.claude.com/docs/en/skills), [MCP](https://code.claude.com/docs/en/mcp).

## 1. Install once for the real project

Clone and review the framework outside the target; prepare the trusted Python runtime per [installation](INSTALL.md). Set the absolute target path to the actual project root, not the framework checkout. For an empty new product, deliberately `git init` the target first. The installation plan generates the target's `CLAUDE.md` routing, `.claude/agents/`, `.claude/skills/`, reviewed settings and project-specific documents. Use the actual project layout; never overwrite existing instructions or settings blindly. Keep the applicable ongoing workflow documents (`greenfield`, `feature`, `redesign`, `bugfix`, `review`, `evaluate`) in a documented project-local directory (recommended `docs/agent-team/workflows/`), referenced from the short routing in `CLAUDE.md`. The bootstrap-only prompts and source catalog stay in the reviewed framework checkout unless deliberately adapted. Do not duplicate the one-time master in routine context. Include the approved workflow documents and route in the manifest's supporting-file inventory. They are Markdown instructions, not new executable agent/skill definitions. Register reviewed source revision and location for on-demand framework references. Runtime, policy, protected keys, MCP and actual qualification require the operator steps in [runtime](RUNTIME.md).

### Terminal or an editor's integrated terminal (recommended)

```bash
cd "$HOME/agent-framework"
source "$HOME/.venvs/agent-team-v5/bin/activate"
PROJECT="$HOME/path/to/project"
bash scripts/bootstrap.sh --check "$PROJECT"
bash scripts/bootstrap.sh --profile auto "$PROJECT"
```

The script selects the initial workflow and starts a Claude Code CLI Plan Mode session. Approve only the reviewed local plan, not product work or external actions. After actual generation and validation, reopen the target in your chosen GUI. You can also use `/desktop` in a supported signed-in terminal session to continue in Claude Desktop, if advertised by the installed version and permitted by your plan. This is a session handoff, not a second installation.

### Bootstrap from the GUI itself

You do not need a separately installed Claude CLI just to generate the launch instruction. You still need Git and Bash on the machine running the launcher, and the trusted Python runtime before governed operation.

```bash
cd "$HOME/agent-framework"
PROJECT="$HOME/path/to/project"
bash scripts/bootstrap.sh --prompt-only --profile auto "$PROJECT"
```

Only the generated instruction is written to stdout; preflight diagnostics go to stderr. On macOS you may append `| pbcopy` to copy it. Open the **same local target** in the GUI, select Plan mode, authorize read access to the reviewed framework folder via the GUI's supported folder/access mechanism, and submit that instruction. Do not select the framework as the primary project. If the interface cannot read the framework folder or does not support a safe planning session, use the terminal route instead. `--prompt-only` does not install, launch, authenticate, grant permissions or test the GUI engine. Verify the actual target and effective capabilities in that session. Never grant broad write access to the framework to make a read succeed.

For an intentional greenfield project with existing notes/scaffolding use `--workflow greenfield`; for an already installed project use a daily workflow without a profile, e.g. `--prompt-only --workflow feature`. See the [workflow catalog](../prompts/workflows/README.md).

## 2. Claude Desktop (local Code session)

1. Open Claude Desktop and sign in to an eligible account; select **Code**.
2. Start a local session selecting the existing project root. For first installation or verification, leave optional **Worktree** isolation off so the selected root matches the reviewed policy and manifest. Select Plan mode for bootstrap or new-task planning. Add the separate framework folder only if needed and explicitly authorize read access.
3. If already installed in that same checkout, start a fresh session and verify project instructions, real agents/skills, effective permissions and tool availability. Do not bootstrap again merely because you changed interface.
4. Desktop includes its own Code engine. A terminal's `claude --version`, PATH or activated virtualenv does not establish Desktop compatibility. Use the actual GUI engine's version/capability information, inspect supported commands/settings, and run the acceptance probes below.

A Desktop worktree is a separate working directory and may share some settings with the main checkout while files/branches differ. Never assume a main-checkout policy, absolute hook path or signed candidate applies to a worktree. Review actual roots/definitions and register the correct policy, manifest and state before governed work. Do not copy secrets into a worktree just to make a test pass.

## 3. Cursor or VS Code (official Claude Code extension)

1. Install the official Anthropic Claude Code extension from the [official instructions](https://code.claude.com/docs/en/vs-code), then sign in through the extension.
2. Open the target project as the workspace root. In multi-root or remote workspaces verify the primary working directory and execution environment explicitly.
3. Open Claude Code's own panel through the editor icon or Command Palette; use Plan mode for bootstrap/new-task review. Do not use the unrelated built-in Cursor Agent and assume its rules/agents/MCP match Claude Code.
4. If the team has already been installed in that checkout, open a fresh Claude Code session. Otherwise bootstrap from the integrated terminal or use `--prompt-only` as described above. The extension includes an engine for its panel; CLI availability in the terminal is a separate check.

## 4. Acceptance checklist in each actual interface

- Check active root, Git worktree/branch, version, account/provider and model/effort; verify the correct `CLAUDE.md`, `.claude/agents/`, `.claude/skills/`, and actual settings precedence. Use advertised `/agents`, `/mcp`, `/status` or equivalent UI/CLI inspection where available; do not assume every slash command exists in every GUI.
- Ask for a read-only invocation of a selected specialist and relevant skill on an isolated synthetic example; verify actual subagent identity, skill load and returned evidence rather than a role-played answer. Repeat real installed-team checks on changed runtime/provider/tool versions.
- Confirm MCP servers and permissions in that interface, including Figma/Figwright if required. Test actual authorized read and harmless synthetic writes; never use production resources for compatibility probes. Cursor's native MCP list or Claude Desktop's ordinary-chat integrations are not proof that the Code session has those tools.
- Verify the trusted Python and controller from the **actual execution environment**. The generated POSIX hooks use an absolute Python interpreter and explicit state path; do not rely on a terminal venv activation or PATH inheritance from Finder/the IDE. As operator, check that the reviewed environment can execute `$HOME/.venvs/agent-team-v5/bin/agentctl --version` (adjust for the actual host) and that the GUI engine can use the configured hook command. Protect operator keys/state; do not grant the model signing authority or unrestricted state access.
- Start with observe hooks, inspect actual identity/events and trace, then verify positive/negative native permission, failure, timeout, sandbox and recovery cases before enabling governed mode. The included governed hook generator probes the standalone `claude --version` (requires 2.1.332+), even if the chosen GUI includes its own Code engine. Install a supported reviewed CLI for generation, and separately verify the bundled engine and effective hooks. Without that CLI, observe generation is available; governed generation is blocked unless a separately reviewed supported configuration is used. Do not fake the version. The standalone CLI version alone is insufficient for a bundled GUI engine. If a capability cannot be verified, mark it BLOCKED; do not silently relax the controls or downgrade reasoning to make it work.
- Recheck actual qualification with current manifest, independent evidence and release gates. Local source tests and mocked launch tests do not establish GUI integration, MCP behavior, model expertise, or isolation.

## 5. Daily use without a long prompt

In any local Claude Code interface on the installed project, use natural language. The project routing must point the orchestrator to the relevant local workflow on demand (using the actual installed documentation path). Examples:

```text
Start product discovery using the greenfield workflow. Interview me in Persian.
Use the feature workflow: add the following feature ...
Use the redesign workflow: improve this existing flow ...
Use the bugfix workflow: reproduce and fix ...
Use the review workflow: review the current candidate ...
Use the evaluate workflow: qualify the installed team; first propose budget and tests.
```

The workflow prompts do not grant authorization. Keep milestone/financial/design/technical approvals and exact candidate review intact. If an existing installation lacks the workflow documents or short route, use a reviewed bootstrap migration to add them; do not assume `git pull` of the separate framework checkout changed the target.
