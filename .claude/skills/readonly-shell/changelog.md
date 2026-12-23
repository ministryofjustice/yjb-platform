# Changelog: readonly-shell

Newest first. Each branch adds one entry covering its changes compared with main. Entries are never edited once they reach main.

## 1.0.0 · 2026-12-23 · api-footprint-prototypes
<!-- skill-hash: 09ac22ba1c7c351d631a716523062fd0da09baae -->

### Added

- Explains what the read-only guard hooks (`readonly-bash-guard.py`, `read-path-guard.py`) allow and block for the `code-reviewer`, `code-analyst`, `evidence-collector` and `software-architect` agents.
- Lists the allowed commands: read-only git, reading and counting tools, and limited `sed`, `sort`, `uniq`, `find` and `xargs`. Reading is limited to the repo, `~/.npm`, `~/.cache/puppeteer` and `/tmp`.
- Explains the write folders, and gives a table of blocked commands with what to do instead. Commands that run project code or use the network are passed to the user to run with `!`.
- An agent must never try to get around a block.
