# Claude Code agents and skills

This folder sets up five Claude Code **agents** (subagents with their own model, tools and limits) and the **skills** they use (shared know-how any agent, or you, can load). Hooks enforce the read-only limits, and a test script checks the hooks. `settings.json` turns on the Bash sandbox, denies reading common credential files, and blocks commits, pushes and ways round commit signing, for every session in this repo.

The agents, their skills and hooks were adapted on 23 December 2026 from the set-up in the YJB-AI-tools repo, which was first written for a Kotlin API. See "Adapted for this repo", at the end.

`.claude/` is tracked in git, so changes here reach everyone who uses this repo.

Requirements:

- Claude Code **2.1.292 or later**, for setting effort per run
- `python3`, for the hooks
- Node/`npx`, only for rendering diagrams

After changing agents or hooks, **restart Claude Code** and accept the trust prompt for this folder. Without that, the hooks don't run.

```text
.claude/
├── CLAUDE.md      project instructions
├── agents/        5 agent definitions
├── skills/        one folder each, SKILL.md and changelog.md inside
├── hooks/         guard scripts + test-guards.sh
└── settings.json  sandbox, credential read denies, commit and push denies
apps/api/docs/prototype/claude-exploration/
                   output of the code-analyst and the generate-diagram skill,
                   alongside the other Claude research notes
```

## Agents

| Agent | Use it for | Model | Effort | Can write? |
| --- | --- | --- | --- | --- |
| `software-engineer` | Building features, fixing bugs, tests, refactoring. **Unguarded**: only call it by name. It has the core tools, but no Agent or MCP tools. Nothing enforces "by name": that's in its description only | same as your session | session default | Yes, anywhere |
| `software-architect` | Impact analysis, design reviews, comparing options, implementation plans | same as your session | session default | No |
| `code-reviewer` | Reviewing a diff, branch or PR for bugs, security and style; audits; diagrams (you run the render step) | Sonnet | Sonnet's default | Only new files in `claude-exploration/` |
| `code-analyst` | Evidence-backed reports: architecture, dependencies, risks, technical debt | Opus | **xhigh** | Only new files in `claude-exploration/` |
| `evidence-collector` | Finding, counting and quoting code for the code-analyst, on the cheap Haiku model, so Opus tokens go on judgement rather than on reading files. Returns facts only, never opinions. Not normally called directly | Haiku | medium | No |

`claude-exploration/` is short for `apps/api/docs/prototype/claude-exploration/`. No agent may write inside its `restricted-documents/` folder, in any letter case: the hooks block it.

The four read-only agents can't run anything that runs project code (`npm run`, `npm test`, `npm install`, `npx`, `node`, `jest`, `tsc`, `eslint`, `docker`, `helm`) or uses the network (`npm audit`/`outdated`/`view`, diagram rendering). They can read only the repo, `~/.npm`, `~/.cache/puppeteer` and `/tmp`. When they need one of those commands, they ask you to run it with `! …`.

**Calling an agent:** ask for it by name. To see or change them, look in `.claude/agents/`.

```text
Use the code-reviewer agent to review my branch against main.
Use the software-architect agent to plan adding a new sentence type.
Use the software-engineer agent to implement step 1 of that plan.
Use the code-analyst agent to audit how the UI calls the API.
```

Claude can also choose an agent itself, based on the agent's `description`. The software-engineer's description tells Claude to use it only when you ask for it by name.

Code-analyst reports use a fixed template and are saved as `claude-exploration/<topic>_<YYYY-MM-DD_HHMM>.md`.

### Saving tokens without losing quality

The goal is to spend less, both financially and in compute, while keeping the same quality of output. Speed isn't a priority.

- **The right model for each job.** Opus (the most expensive) is used only where judgement decides the quality: the code-analyst. Sonnet does everyday reviews. Haiku (the cheapest) does mechanical gathering. Agents without a `model:` line use your session's model.
- **Splitting the analyst's work.** On a typical analysis run, most tokens go on searching and reading files. The analyst therefore:
  1. plans its evidence questions on Opus
  2. sends them in batches of 5–15 to the Haiku `evidence-collector`, which returns `path:line` references and exact quotes
  3. reads the logic behind each finding itself, on Opus
  4. re-checks every `path:line` it cites, with one targeted read each, so a Haiku mistake can't reach the report
- **Effort only where it pays.** The analyst defaults to `xhigh`, the collector to `medium`, and you can lower either for a simple request (see Effort levels).
- **Reading only what's needed.** The `evidence-rules` skill makes every agent search first and then read only the lines it needs, never whole files, and never re-read. Numbers come from commands, not from counting by hand.
- **Short preloaded skills.** Each skill's text is added to the agent's context on every run, so skills stay short.
- **Not yet measured.** The savings are by design. To confirm them, run the same analysis with and without the collector, and compare the findings, wrong citations and tokens used. For a small, narrow question, handing work to the collector can cost more than it saves.

## Effort levels

Effort controls how much the model reasons before it acts. More effort means deeper analysis, but it's slower and uses more tokens. It doesn't change which model runs.

| Level | When to use it |
| --- | --- |
| `low` | Quick lookups and simple, well-defined tasks |
| `medium` | Routine work. The default for Haiku and Sonnet |
| `high` | Complex multi-step work. The default for most other models, including Opus |
| `xhigh` | Deep analysis where quality matters more than cost. The **code-analyst's default** |
| `max` | The deepest reasoning, at the highest cost. Use it for critical audits |

The guidance in this table is a rule of thumb. The docs only say: *"Lower effort is faster and cheaper for straightforward tasks, while higher effort provides deeper reasoning for complex problems."* If a model doesn't support the level you ask for, it uses the highest level it supports below that.

**Setting effort for one run:** say the level in your request. It overrides the agent's default for that run only.

```text
Use the code-analyst agent at medium effort to count our routes per app.
Use the code-analyst agent at max effort to audit request validation.
```

Which setting wins, from strongest to weakest:

1. The `CLAUDE_CODE_EFFORT_LEVEL` environment variable. It overrides everything, so leave it unset.
2. The level you ask for in your request.
3. The `effort:` line in the agent file.
4. The session default.

Each analysis report records the level it ran at in its **Effort** row.

## Skills

Skills hold the shared rules, so each rule lives in one place. Agents **preload** them: the skill's full text goes into the agent's context every time it starts. Edit a skill once, and every agent that uses it gets the change on its next run.

| Skill | What it holds | Preloaded by |
| --- | --- | --- |
| `repo-conventions` | Where things live in this monorepo, layering, generated files, and the npm commands | all 5 agents |
| `evidence-rules` | Reading with few tokens, `path:line` citations, checking evidence before citing it, marking unverified claims | engineer, architect, reviewer, analyst |
| `readonly-shell` | What the shell guard allows or blocks, and what to use instead of each blocked command | architect, reviewer, analyst, collector |
| `analysis-report` | The report template (Executive Summary, Metrics, Architecture/Risk Findings, Recommendations), the severity scale, where reports are saved | analyst |
| `code-review-checklist` | What to review, what to check, and how to report it | reviewer. The engineer uses it to review its own diff |
| `generate-diagram` | Mermaid diagrams drawn from the code, rendered to PNG in `claude-exploration/` (mermaid-cli version pinned in `render_mermaid.py`) | none; called when needed |
| `security-audit` | Audits this `.claude/` set-up: reads every file, probes the hooks with crafted tool calls (after you approve each batch), compares with the last report and flags regressions. Report only. `test-guards.sh` also uses its hook parser | none; runs only when you type `/security-audit` |
| `prototype` | Builds and changes the static HTML prototypes in `prototypes/` | none; runs when you type `/prototype` |
| `skill-changelog` | Records each branch's skill changes in the skill's `changelog.md`, and bumps its version. CI checks this | none; runs when you type `/skill-changelog` |

**Calling a skill yourself:** type it as a command, or ask for it.

```text
/code-review-checklist
/analysis-report
/generate-diagram -t sequence -d how a DTO sentence is calculated
/generate-diagram -l                      (lists the diagram types)
Use the repo-conventions skill, then tell me where the zod schemas live.
```

**Changing a skill:** edit its `SKILL.md`, then run `/skill-changelog` so CI accepts the change. Claude Code picks up the change in the current session, or run `/reload-skills`. Keep each skill short, because preloaded text costs tokens on every agent run. The docs say to stay under 500 lines.

## Hooks

Skills can't restrict tools; their `allowed-tools` only stops permission prompts. So the limits are enforced by hooks in each agent's frontmatter. These run **only while that agent is working**, and a blocked call fails with a message the agent can read.

| Script | Checks | Used by |
| --- | --- | --- |
| `readonly-bash-guard.py` | Every shell command. It allows read-only commands (read-only git, `grep`, `sed -n 'N,Mp'`, `wc`, `find` without `-exec`/`-fprint*`, `sort`/`uniq` with allowed options, `xargs` with read-only commands only, fed by `git ls-files`, `git grep -l` or `find … -print0 \| xargs -0`; `cloc` with allow-listed options only) and blocks everything else, including every tool that runs project code (`BUILD_CMDS`, and the npm subcommands in `NPM_RUNS_CODE`). Network commands (`npm audit`/`outdated`/`view`, the diagram render script) are blocked with the exact command for you to run with `!`. Writes are allowed only into the folder given with `--write-dir`, only as new files (or files an agent created earlier in the same session), and never inside a `restricted-documents/` folder in any letter case; path arguments, `echo` globs and git's file arguments must be readable per `read-path-guard.py`. Brace expansion and `${X:-…}`-style variables are blocked. `$(…)` is blocked, except `$(date …)`. Heredocs must use one plain delimiter word (`<<EOF`, `<<'EOF'` or `<<"EOF"`), line continuations are blocked, and npm's subcommand must come first | reviewer, architect, analyst, collector |
| `read-path-guard.py` | Read, Grep and Glob calls. It allows only the repo, `~/.npm`, `~/.cache/puppeteer` and `/tmp` (add more in `READ_HOME_DIRS`, or reference repos in `READ_EXTRA_ROOTS`), including `../` escapes, absolute glob patterns, and `..` or absolute paths anywhere in a glob | reviewer, architect, analyst, collector |
| `write-path-guard.py` | Write and Edit calls. It blocks any path outside `--write-dir`, or inside a `restricted-documents/` folder in any letter case, including `../` escapes. Inside `--write-dir`, Write may only create a new file, and Write or Edit may change only a file an agent created earlier in the same session (recorded by `session_id` in a temporary folder) | analyst |
| `agent-gate.py` | Which agents the analyst can start: only those listed with `--allow`. This is needed because `Agent(type)` allow-lists are ignored in subagent files | analyst |

All four **fail closed**: if a script crashes or gets input it doesn't expect, it blocks the call (exit 2). Any other non-zero exit would let the call through.

Each agent passes its own settings in its file, for example:

- the analyst: `--write-dir apps/api/docs/prototype/claude-exploration --extra-cmd cloc --extra-cmd npm`
- the collector: no `--write-dir`, so it can write nowhere

**Adding an allowed command:** add the flag to that agent's hook command, or extend the lists at the top of `readonly-bash-guard.py`. Then add a test case and update the `readonly-shell` skill.

**Asking instead of blocking:** network commands are blocked rather than returning `"ask"`, because it wasn't confirmed that a hook's `"ask"` brings up a prompt in auto mode and in subagents. To switch, change `network()` in `readonly-bash-guard.py` (its docstring says how) and the matching BLOCK cases in `test-guards.sh`.

### Sandbox and denies (`settings.json`)

These apply to **every** session in this repo, including the main one, not just the agents:

- `permissions.deny` blocks the Read tool from `~/.ssh`, `~/.aws`, `~/.kube`, `~/.config/gh`, `~/.netrc` and `**/.env*`. The same rules feed the sandbox's read-deny list.
- `permissions.deny` also blocks `git commit`, `git push`, `git -c`, `--no-gpg-sign`, and `git config` changes to `gpgsign`, `gpg.*` and `signingkey`. A person commits and pushes, with a signed commit.
- `sandbox.enabled` runs Bash commands in the OS sandbox. Network goes only to `registry.npmjs.org` without a prompt; other hosts prompt. `autoAllowBashIfSandboxed: false` keeps the normal Bash permission prompts.
- A command that fails in the sandbox can be retried outside it, which goes through the permission prompt (or the auto-mode classifier). `allowUnsandboxedCommands` is left at its default, so the software-engineer can still run commands the sandbox blocks, such as Docker.
- Run `/sandbox` to see the active configuration.

## Tests

```bash
bash .claude/hooks/test-guards.sh
```

The script runs 787 pretend tool calls against the hook scripts and checks each decision (**OK**, **BLOCK** or **ASK**; it also reports **CRASH** and **UNGUARDED**). It prints PASS or FAIL for each case, and exits non-zero if any case fails. Hook commands and their arguments are read from each agent's frontmatter (with the parser in the `security-audit` skill), so there's nothing to keep in sync by hand.

| Group | Checks that… |
| --- | --- |
| per-agent cases | each agent's normal work is allowed (git, reading, `xargs wc`, `cloc`, `npm ls`, writes into its own folder) and its own limits hold (no build, test or run tools, network commands blocked, writes outside its folder or inside `restricted-documents/` blocked, the analyst's Write/Edit and agent gate) |
| audit attack cases, all four read-only agents | every probe from the original security audit, tagged with its probe ID, plus the gaps found while fixing them: parser tricks, argument tricks, git and build tools, secret reads by shell and by Read/Grep/Glob, crashes on bad input |
| this repo's first `/security-audit`, all four read-only agents | the heredoc delimiter, npm option-order and `restricted-documents/` letter-case bypasses, tagged with their `EX-` probe IDs, their variants, and baselines showing normal heredocs and `npm ls` still work |

The tests run the hook scripts directly. They don't prove that Claude Code calls the hooks, so check that with a real agent run (and `/security-audit`).

Run the tests after any change to a hook, or to an agent's hook settings.

## Adapted for this repo

On 23 December 2026, these changes were made to the set-up copied from YJB-AI-tools:

- **`repo-conventions`** rewritten for this monorepo, and the Kotlin, Spring Boot and Gradle details in `code-review-checklist`, `analysis-report`, `software-architect` and `software-engineer` replaced with TypeScript, Express, zod, Jest and npm.
- **Output folder:** the code-analyst and code-reviewer write to `apps/api/docs/prototype/claude-exploration/`, which is tracked in git, in place of a git-ignored `docs/claude-output-local/`.
- **Restricted documents:** the write guards block any write inside a `restricted-documents/` folder, even inside an agent's own output folder. The folder name is matched in any letter case, because the disk may be case-insensitive.
- **Shell guard:** Gradle blocks replaced with blocks on npm scripts and installs, `npx`, `node`, `jest`, `tsc`, `eslint`, `docker`, `helm` and similar. No command may be given by path.
- **Read guard:** `~/.gradle` and the YJB-AI-tools reference repo removed from the allowed reads.
- **Tests and probes:** cases and probe IDs changed from Gradle to npm (`BASH-BUILD-TEST`, `BASH-BUILD-NPX`, `BASH-BUILD-RUN`), and new cases for `restricted-documents/`.
- **`settings.json`:** only the npm registry is allowed through the sandbox without a prompt, and commits, pushes and ways round commit signing are denied.
- **First security audit:** `/security-audit` found 3 critical bypasses: a partly quoted heredoc delimiter, an npm option value read as the subcommand, and a `restricted-documents/` path in a different letter case. They're closed, along with 5 related heredoc bypasses, and covered by new cases in `test-guards.sh`. The report is `apps/api/docs/prototype/claude-exploration/security-audit_2026-12-23_1345.md`.

Still to check:

1. **Confirm `"ask"` hooks prompt** in auto mode and in subagents, if you want network commands to ask instead of block (see "Asking instead of blocking").
2. **Re-check agent teams.** If anyone turns on `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`, check first that frontmatter hooks fire for teammates.
3. **Run a real agent** once after restarting Claude Code, to check the hooks fire, then `/security-audit` to set a baseline for this repo.
