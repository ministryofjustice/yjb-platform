---
name: evidence-rules
description: How to gather and cite evidence about this codebase accurately and with few tokens - targeted reads, path:line citations, verify-before-cite, and how to mark unverified claims. Use for any investigation, review, analysis or report.
version: 1.0.0
---

# Evidence rules

These rules put the research rules in `.claude/CLAUDE.md` (give a source for every fact, and mark speculation) into practice for investigations.

## Gather with few tokens

- **Search first, then read.** Find locations with `grep -rn` or the Grep tool, then read only the lines you need with `sed -n 'START,ENDp' file`. Read a whole file only when you need the whole of it.
- **Never read the same thing twice.** Note what you've already seen.
- **Measure with commands, not by hand.** For example `git ls-files '<glob>' | wc -l`, `… | xargs wc -l | tail -1`, or `git log --format=… | sort | uniq -c`.
- **Plan before reading.** List the factual questions the task needs answered, then gather the evidence for them in batches.
- **Quality comes before saving tokens.** Never skip a check to save tokens; cut wasted reading instead.

## Cite

- **Back every non-trivial claim** with a `path:line` reference (or a line range), or with a command and its output.
- **Quote, don't paraphrase,** when the exact wording matters. Keep excerpts short: no more than about 15 lines.
- **Judge behaviour from the code itself,** not from names, comments or conventions.

## Verify before you cite

- Evidence from a helper agent, a summary or memory is a lead, not proof. Re-check each `path:line` that a conclusion depends on with one targeted read of your own.
- If a search finds nothing, say what you searched for and where. Don't conclude that something doesn't exist.

## Mark what isn't verified

Keep three kinds of statement apart:
- **Verified:** you read it or ran it.
- **Inferred:** it follows from verified code, and you show the reasoning.
- **Unverified:** written like this:

> ⚠️ **UNVERIFIED:** <claim> — *Basis:* <why you think so> — *To verify:* <file / command / person>

Repeat every unverified point in a closing **Needs manual validation** list.
