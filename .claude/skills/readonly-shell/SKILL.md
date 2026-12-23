---
name: readonly-shell
description: What the read-only guard hooks (.claude/hooks/readonly-bash-guard.py, read-path-guard.py) allow and block, and how to work within them. Use when running shell commands or reading files as a read-only agent (code-reviewer, code-analyst, evidence-collector, software-architect).
version: 1.0.0
---

# Working under the read-only shell guard

Read-only agents run every Bash command through `.claude/hooks/readonly-bash-guard.py`. A blocked command fails with a "Blocked by read-only guard" message.

**If a command is blocked, never try to get around the guard.** Say what you wanted to run and why, then carry on without it.

## Allowed

- **Read-only git**, with the subcommand first (nothing such as `-C` or `--no-pager` before it): `diff`, `log`, `show`, `status`, `blame`, `grep`, `ls-files`, `ls-tree`, `rev-parse`, `rev-list`, `merge-base`, `shortlog`, `describe`. Listing only: `git branch` / `git tag` with listing options (a name only with `--list`), `git remote [-v]`, `git remote get-url <name>`
- **Reading and counting:** `ls`, `cat`, `head`, `tail`, `wc`, `grep`, `cut`, `jq` (not `env`/`$ENV`), `du`, `stat`, `file`, `diff`, `comm`, `nl`, `column`, `tr`
- **`sed`,** only as `sed -n 'N,Mp' FILE…` (`M` may be `$`)
- **`sort`,** only with `-b -d -f -h -n -r -s -u -V -c -k -t`; **`uniq`,** only with `-c -d -u -i -f -s` and at most one file
- **`find`,** without `-exec`, `-delete` or `-fprint*`
- **`xargs`,** only when it runs `wc`, `grep`, `cat`, `head`, `tail`, `ls`, `stat`, `file` or `du`
- **Commands by name only** (`cat`, not `/bin/cat`). Pipes and `&&` are fine; `2>&1` and `>/dev/null` are fine
- **Reading** only under the repo, `~/.npm`, `~/.cache/puppeteer` and `/tmp`. The Read, Grep and Glob tools have the same limit (`read-path-guard.py`; add reference repos to its `READ_EXTRA_ROOTS`)
- **Per agent, when enabled in its hook:**
  - `cloc`, with no output-file options
  - `npm ls` and `npm explain` (local only), with the subcommand first: `npm ls --depth=0`, not `npm --depth=0 ls`
- **Writing files:** only into the folder the agent's hook names with `--write-dir`, and never inside a `restricted-documents/` folder, in any letter case. That's `apps/api/docs/prototype/claude-exploration/` for both the reviewer (diagrams) and the analyst (reports). The evidence-collector and architect have none. Add new files only: never change the other documents in that folder.
- **Heredocs:** use one plain word as the delimiter, best wholly quoted (`<<'EOF'`); `<<EOF` and `<<"EOF"` also work. In an unquoted heredoc, the body can't contain `$` or backticks, or end a line with a backslash.

## Blocked, and the alternative

| Blocked | Use instead |
| --- | --- |
| `$(…)`, backticks, `<(…)`, `VAR=value`, `$…TOKEN`/`SECRET`/`KEY`/`PASSWORD` | Pipe a file list into `xargs wc -l` (or `xargs grep`, and so on). `$(date +%Y-%m-%d_%H%M)` is the one exception |
| `rg`, `awk`, `tree` | `grep -rn` or the Grep tool; `cut`/`sort`/`uniq -c`; `find` or the Glob tool |
| `sed -i`, `rm`, `mv`, `cp`, `git commit`/`checkout`/`push` | Nothing: report the change instead of making it |
| `> file` (also `>&file`, `&>`, `>\|`) outside your write folder | Print the output to the terminal |
| Heredoc delimiters that are partly quoted or escaped (`<<"E"OF`, `<<E'OF'`, `<<\EOF`), a backslash at the end of a line, or a quote left open at the end of a line | `<<'EOF'`, with the body on the lines after it; one command per line |
| npm options before the subcommand (`npm --depth=0 ls`) | Put the subcommand first: `npm ls --depth=0` |
| `npm run`, `npm test`, `npm install`, `npx`, `node`, `jest`, `tsc`, `eslint`, `docker`, `helm` | Ask the user to run it, for example `! npm run test:api`. It runs project code |
| `npm audit`/`outdated`/`view`, rendering a diagram (`render_mermaid.py`) | They use the network. Ask the user to run the exact command the block message gives (`! …`) |
| `npm run start:dev`, `docker compose up` | Reason from the code and config instead |
| Reading `~`, `/etc` or other paths outside the list above | Nothing: say what you would have read and why |
