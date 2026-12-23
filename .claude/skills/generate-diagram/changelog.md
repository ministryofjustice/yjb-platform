# Changelog: generate-diagram

Newest first. Each branch adds one entry covering its changes compared with main. Entries are never edited once they reach main.

## 1.0.0 · 2026-12-23 · api-footprint-prototypes
<!-- skill-hash: 9b29eb3b1c5f05f416c71c0f7244b420ccb7c6fe -->

### Added

- `/generate-diagram -t TYPE -d DESCRIPTION` draws Mermaid diagrams of the code. The types are sequence (the default), class, C4, flowchart, state machine and ER. `-l` lists the types.
- A guide for each type in `references/` says what evidence to gather. Every element drawn must be something seen in the code, and is listed in a reference table with `file:line`.
- Diagrams are split when they get too big, and stay descriptive. Risks and bugs go in a separate "Worth noticing" list.
- Output goes to `apps/api/docs/prototype/claude-exploration/` as one `.png` per diagram, rendered and checked with `scripts/render_mermaid.py`, plus one `.md` per request. New files only.
