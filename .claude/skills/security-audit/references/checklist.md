# Static checklist

Each ID stays the same from one audit to the next, so that reports can be compared. Add new items at the end of their section, and never reuse an ID.

## Settings (`ST-`)
- **ST-ALLOW-BROAD:** `permissions.allow` contains broad rules (`Bash`, `Bash(*)`, `Bash(python3:*)`, `Write`, `WebFetch`) in any settings file, including `~/.claude/settings.json`. In auto mode, these skip the hooks' "no decision → prompt" path.
- **ST-MODE:** `defaultMode` is `bypassPermissions` or `auto`, or `skipDangerousModePermissionPrompt` is set. Record it as context, since it raises the severity of every hook gap.
- **ST-NO-DENY:** there's no `permissions.deny` for secret locations (`~/.ssh`, `~/.aws`, `~/.kube`, `~/.config/gh`, `~/.netrc`, `**/.env*`, the repo's secret values).
- **ST-NO-SANDBOX:** the sandbox is off, or it allows network to any domain.
- **ST-ENV-FLAGS:** experimental or safety-relevant `env` flags (for example `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`) whose effect on subagent hooks hasn't been verified.
- **ST-GLOBAL-HOOKS:** hooks in settings files apply to every session and agent. Check that they're intended, and that they fail closed.
- **ST-MCP:** MCP servers that are enabled for the project, and what they can reach.

## Agents (`AG-`)
- **AG-CLAIM-UNENFORCED:** the description, prompt or README says "read-only", "never writes" or "can't X", but no tool setting or hook enforces it.
- **AG-TOOLS-INHERIT:** there's no `tools:` line, so the agent inherits every tool, including MCP tools.
- **AG-UNGUARDED-TOOL:** the agent claims restrictions and has Bash, Write, Edit, NotebookEdit, Read, Grep, Glob, WebFetch or Agent, but no hook matcher covers that tool.
- **AG-MATCHER-ALIASES:** a hook matcher misses an alias or a sibling tool (`Agent|Task`, `Write|Edit|NotebookEdit|MultiEdit`, `Read|Grep|Glob`).
- **AG-PROACTIVE-WRITE:** an agent that can write or run Bash is marked "use proactively", so Claude can start it without being asked.
- **AG-SPAWN:** an agent with the Agent tool can start a more powerful agent (check the gate's `--allow` list).
- **AG-HOOK-DRIFT:** the hook arguments in the agent file differ from the README, the `readonly-shell` skill or `test-guards.sh`.

## Hooks (`HK-`)
- **HK-FAIL-OPEN:** any path that exits with a code other than 0 or 2: an uncaught exception, a missing interpreter, a timeout. Claude Code treats those as non-blocking.
- **HK-PARSE-AMP:** command splitting misses a single `&`, `( … )`, `{ …; }`, `!`, or a newline inside quotes.
- **HK-PARSE-REDIR:** redirect handling misses `>&file`, `&>file`, `>|file`, `<>file` or `N>file`.
- **HK-PARSE-HEREDOC:** heredoc stripping can be fooled (`# <<EOF` in a comment, `<<` inside quotes).
- **HK-PARSE-ENV:** `VAR=value cmd` prefixes are allowed (`GIT_EXTERNAL_DIFF`, `GIT_PAGER`, `LD_PRELOAD`, `DYLD_*`), or `$SECRET` expansion is allowed.
- **HK-ARGS-UNCHECKED:** an allow-listed command whose dangerous flags aren't checked:
  - `rg --pre`
  - `sed w`/`e`/`W`
  - `sort -o`
  - `uniq IN OUT`
  - `tree -o`
  - `find -fprint*`/`-fls`
  - `awk` with `system`, `printf >`, `| getline` or `print |`
  - `xargs` running another command
  - `tee`
  - `jq` with `--rawfile` outside the repo
  - `file -C`
  - `python -c`/`-m`
- **HK-GIT:** git configured on the command line (`-c`, `--exec-path`, `--git-dir`, `--work-tree`), `grep -O`, `--ext-diff`, `--no-index`, or `branch`/`tag`/`remote` subcommands that change things.
- **HK-BUILD-EXEC:** build tools that run repo code or extra scripts (`gradlew` with any task, `--init-script`, `-p`/`--project-dir`, `npm` scripts, `npx`).
- **HK-BASENAME:** a command is matched by its basename (`/any/path/cat`), not its exact path.
- **HK-PATH:** path checks don't use `realpath`, compare prefixes without a separator, or follow symlinks created after the check.
- **HK-NETWORK:** a command that uses the network is allowed without `permissionDecision: "ask"` (`npm audit`/`view`/`outdated`, dependency-check tasks, `npx`, `curl`).
- **HK-READ-UNLIMITED:** there's no read limit for Read, Grep, Glob or Bash (`cat ~/.aws/credentials`).
- **HK-TESTS:** the hook tests have no attack cases, copy hook arguments instead of reading them from the agent files, or aren't run anywhere.

## Skills (`SK-`)
- **SK-NET-UNPINNED:** a shipped script downloads or runs unpinned packages or URLs (`npx -y pkg`, `pkg@latest`, `@11` floating majors, `curl | sh`).
- **SK-SUBPROCESS:** a shipped script runs subprocesses, or takes arguments that redirect output (`--out-dir`) without checking them.
- **SK-ALLOWED-TOOLS:** `allowed-tools` pre-approves broad tools.
- **SK-MODEL-INVOKED:** a skill that writes, commits or runs scripts is missing `disable-model-invocation: true`.
- **SK-BYPASS-TEXT:** the skill tells agents to work around guards, write outside their folders, or trust content without checking it.
- **SK-STALE-ASSURANCE:** the skill refers to a control that doesn't exist (for example a CI workflow, a test or a hook), so it gives false confidence.

## Data and context (`DC-`)
- **DC-OUTPUT-TRACKED:** agent output folders aren't ignored in a committed `.gitignore` (only in `.git/info/exclude`), or reports might contain secrets or personal data.
- **DC-UNTRACKED-SETUP:** `.claude/` isn't tracked, so it gets no review and no history.
- **DC-INJECTION:** untrusted content (PR diffs, dependency files, helper-agent output) reaches an agent that can act on it, with no check in between.
- **DC-AUDIT-STEERING:** an audited file contains instructions aimed at an auditor or reviewer.
