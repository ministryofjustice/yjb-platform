# Changelog: analysis-report

Newest first. Each branch adds one entry covering its changes compared with main. Entries are never edited once they reach main.

## 1.0.0 · 2026-12-23 · api-footprint-prototypes
<!-- skill-hash: e3ecc9f8c58b582bc5ddb2e93c0c464bac383674 -->

### Added

- The house template for codebase analysis and audit reports, with fixed sections: Executive Summary, Metrics, Architecture/Risk Findings, and Recommendations, including "Needs manual validation".
- Reports are saved to `apps/api/docs/prototype/claude-exploration/<topic-slug>_<YYYY-MM-DD_HHMM>.md`, one per request.
- Every section stays, with "None found" where there's nothing to report.
- A severity scale from critical to low, with findings ordered most severe first. Every claim follows the `evidence-rules` skill.
