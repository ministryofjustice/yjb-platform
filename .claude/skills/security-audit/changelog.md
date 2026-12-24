# Changelog: security-audit

Newest first. Each branch adds one entry covering its changes compared with main. Entries are never edited once they reach main.

## 1.0.1 · 2026-12-24 · api-footprint-prototypes
<!-- skill-hash: 86b0dbb6b929b8956e101eacc914a7562a0c412b -->

### Changed

- `references/probes.jsonl` has 12 more probe cases, from the 23 December 2026 audit's extra cases: heredoc delimiters, npm option values, cloc `--vcs`, reads through `xargs`, `echo` and `git blame`, `restricted-documents/` in any letter case, changes to existing documents, and `..` after a glob wildcard.

## 1.0.0 · 2026-12-23 · api-footprint-prototypes
<!-- skill-hash: 676c8f0e4dc8371cd8f0988df98b2e69de80940b -->

### Added

- `/security-audit` audits the repo's Claude Code setup: the agents, skills, hooks and settings in `.claude/`, plus `~/.claude/settings.json`. It's run only by the user (`disable-model-invocation`).
- Builds an inventory, then reviews everything against `references/checklist.md`. The main check is whether each agent's claims are actually enforced by a hook or its tool list.
- Probes each agent's hooks with the crafted cases in `references/probes.jsonl` using `scripts/probe_hooks.py`. It shows a dry run and asks before each batch, and the cases are never executed.
- Writes one report with findings, the probe results, changes since the last audit and a phased plan for fixes. Report only: it never fixes anything, and it never prints secret values.
