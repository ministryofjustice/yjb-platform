# Changelog: readonly-shell

Newest first. Each branch adds one entry covering its changes compared with main. Entries are never edited once they reach main.

## 1.0.1 · 2026-12-24 · api-footprint-prototypes
<!-- skill-hash: a4a6e268047347a0617d93086b62ce0b7ce628ee -->

### Changed

- `xargs` must read file names from a pipe that starts with `git ls-files`, `git grep -l` or `find … -print0 | xargs -0`, with only `head`, `tail`, `sort`, `uniq` or `grep -v` in between.
- `cloc` takes listed options only, with values given after `=`.
- The read limit now also covers `echo` wildcards, and git's paths and file options (`git blame --contents`, `git grep -f`). Glob and Grep patterns can't contain `..` or an absolute path inside braces.
- Unquoted brace expansion and variables with defaults or that aren't set (`${X:-…}`) are blocked.
- "New files only" in the write folder is now enforced: an existing file can't be edited, overwritten or appended to, unless an agent created it earlier in the same session.

## 1.0.0 · 2026-12-23 · api-footprint-prototypes
<!-- skill-hash: 28522896870051bcb459bff8185092e3d842472d -->

### Added

- Explains what the read-only guard hooks (`readonly-bash-guard.py`, `read-path-guard.py`) allow and block for the `code-reviewer`, `code-analyst`, `evidence-collector` and `software-architect` agents.
- Lists the allowed commands: read-only git, reading and counting tools, and limited `sed`, `sort`, `uniq`, `find` and `xargs`. Reading is limited to the repo, `~/.npm`, `~/.cache/puppeteer` and `/tmp`.
- Explains the write folders, and gives a table of blocked commands with what to do instead. Commands that run project code or use the network are passed to the user to run with `!`.
- Gives the rules the first security audit added: heredocs need one plain delimiter word (`<<'EOF'` is best), line continuations and quotes left open at the end of a line are blocked, npm's subcommand must come first (`npm ls --depth=0`), and `restricted-documents/` is blocked in any letter case.
- An agent must never try to get around a block.
