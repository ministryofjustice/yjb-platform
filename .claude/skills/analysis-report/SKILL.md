---
name: analysis-report
description: The house template for codebase analysis and audit reports (Executive Summary, Metrics, Architecture/Risk Findings, Recommendations) and where to save them. Use when writing an analysis, audit or architecture report.
version: 1.0.0
---

# Analysis report template

Write one report per request, to `apps/api/docs/prototype/claude-exploration/<topic-slug>_<YYYY-MM-DD_HHMM>.md`. Get the timestamp from `date +%Y-%m-%d_%H%M`.

Use **exactly** this template: the same headings, in the same order. Write "None found" in a section with nothing to report; never drop a section. Follow the evidence-rules skill for every claim.

```markdown
# <Report title>

| | |
|---|---|
| **Repository** | <repo name> |
| **Commit** | <short SHA> on <branch> |
| **Date** | <YYYY-MM-DD> |
| **Scope** | <what was analysed, and what was deliberately left out> |
| **Effort** | <effort level this run used, e.g. xhigh> |
| **Author** | <agent name> |

## Executive Summary

<3–6 sentences: the answer to the question, the most important risks, and the top recommendation. Written for a reader who reads nothing else.>

## Metrics

| Metric | Value | Source (command or file) |
|---|---|---|
| <e.g. TypeScript files in apps/> | <number> | `git ls-files 'apps/**/*.ts' \| wc -l` |

<One or two sentences reading the numbers. Only metrics you actually measured.>

## Architecture/Risk Findings

### F1. <Finding title>
- **Severity:** critical | high | medium | low
- **Category:** architecture | dependency | security | maintainability | performance | testing
- **Evidence:** `path:line`, or a command and its output
- **Impact:** <what goes wrong, and for whom>

## Recommendations

| # | Recommendation | Addresses | Effort (S/M/L) | Priority |
|---|---|---|---|---|
| R1 | <specific action> | F1 | M | High |

### Needs manual validation

- ⚠️ **UNVERIFIED:** <claim> — *Basis:* <why> — *To verify:* <file / command / person>
```

## Severity scale

- **critical:** causes wrong calculated sentence dates, a data breach or an outage, and needs no unusual conditions.
- **high:** likely to cause one of those under realistic conditions, or blocks safe change.
- **medium:** a real weakness with limited or conditional impact.
- **low:** worth fixing when nearby; no current harm.

Order findings by severity, most severe first.
