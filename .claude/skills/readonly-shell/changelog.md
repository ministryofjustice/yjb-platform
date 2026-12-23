# Changelog: readonly-shell

Newest first. Each branch adds one entry covering its changes compared with main. Entries are never edited once they reach main.

## 1.0.0 · 2026-12-23 · api-footprint-prototypes
<!-- skill-hash: 28522896870051bcb459bff8185092e3d842472d -->

### Added

- Explains what the read-only guard hooks (`readonly-bash-guard.py`, `read-path-guard.py`) allow and block for the `code-reviewer`, `code-analyst`, `evidence-collector` and `software-architect` agents.
- Lists the allowed commands: read-only git, reading and counting tools, and limited `sed`, `sort`, `uniq`, `find` and `xargs`. Reading is limited to the repo, `~/.npm`, `~/.cache/puppeteer` and `/tmp`.
- Explains the write folders, and gives a table of blocked commands with what to do instead. Commands that run project code or use the network are passed to the user to run with `!`.
- Gives the rules the first security audit added: heredocs need one plain delimiter word (`<<'EOF'` is best), line continuations and quotes left open at the end of a line are blocked, npm's subcommand must come first (`npm ls --depth=0`), and `restricted-documents/` is blocked in any letter case.
- An agent must never try to get around a block.
