# Changelog: evidence-rules

Newest first. Each branch adds one entry covering its changes compared with main. Entries are never edited once they reach main.

## 1.0.0 · 2026-12-23 · api-footprint-prototypes
<!-- skill-hash: d858c68e1571c765bd66540feaab3f6e813a1214 -->

### Added

- Rules for gathering evidence with few tokens: search first and then read only the lines needed, measure with commands, and plan the questions before reading.
- Citation rules: a `path:line` or a command and its output for every non-trivial claim, and short quotes where the wording matters.
- Verify before citing: helper-agent output and memory are leads, not proof.
- Statements are kept apart as verified, inferred or `⚠️ UNVERIFIED`, and each unverified one is repeated in a closing "Needs manual validation" list.
