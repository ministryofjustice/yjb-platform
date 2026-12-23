# Changelog: code-review-checklist

Newest first. Each branch adds one entry covering its changes compared with main. Entries are never edited once they reach main.

## 1.0.0 · 2026-12-23 · api-footprint-prototypes
<!-- skill-hash: 1f1dc16925ee2cb14b14c17ccd5ff31866c8121a -->

### Added

- A checklist for reviewing a branch, PR or path. By default it reviews the current branch against `main`, plus uncommitted work.
- Checks for bugs (including date and period arithmetic), security (zod validation, security headers, Nunjucks escaping, personal data in logs, SSRF), the API contract with `shared-types`, style and layering, and tests.
- A report with a one-line verdict, findings ranked by severity with `path:line` and a fix, the commands run, and a "Needs manual validation" list.
