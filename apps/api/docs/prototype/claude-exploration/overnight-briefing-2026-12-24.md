# Overnight briefing: 24 December 2026

Written overnight on 23 December 2026 by Claude, for Owen Blacker. Nothing from tonight is staged or committed. Suggested commit messages are at the end.

## Today's tasks

### 1. Person-standard questions Q1–Q9

From `person-standard-alignment-2026-12-23.md`, "Questions for Owen", quoted in full:

- **Q1:** which version of person.json was the `swagger.yaml` person model written against, and should we pin it to version 0.3 at `8719d35` (M17)?
- **Q2:** who should own Youth Justice identifier-system URIs: YJB, the MoJ or the standard's maintainers? Does MAIS or the standard's working group already have a register (M1)?
- **Q3:** is the platform expected to supply `Person` records to Single View systems, to consume them, or neither? The answer decides how much M2, M9 and M10 matter.
- **Q4:** should the SUI be modelled as the NHS number system, or as its own system until the arrangements under the Children's Wellbeing and Schools Act 2026 settle what it is (M1)?
- **Q5:** who at YJB can confirm what v12 `Sex` codes 0 and 9 mean, and whether `Sex` is stated gender or phenotypic sex (M3)?
- **Q6:** from MAIS, how did Single View implementers use `matchedPersonRef` (confirmed matches only, or candidates too), and how did they refer to a `ConnectedPerson` with no identifier (M11, G12, G24)?
- **Q7:** should connected people stay inside Stage data (option E1), or become person-level data with their own URIs (M10)?
- **Q8:** is a person-level update route, struck out in `todo.md`, back on the table now that current details and history matter (M4)?
- **Q9:** should we send the standard's maintainers our date-accuracy encoding and the gaps found here, through your MAIS contacts (R11)?

### 2. UI summaries, review items R6–R12 (due by the end of today)

Proposals are in `ui-summaries-r6-r12-proposals-2026-12-22.md`. I suggest 2 rounds: R6–R9 (proposed gaps 8–11), then R10–R12 (gap 12). Then R13–R16, which are small.

### 3. Duplicates draft review (due by the end of today)

`duplicate-records-mitigation-draft-2026-12-22.md` has your MAIS lessons written in and needs only your review. Line 3 still says your lessons are "still to be added", which is now out of date. The vault's checking pass found this.

### 4. Other items

- **Book the call with Mehroze** (you do this).
- **`.mcp.json` and `.claude/alan/`:** commit, keep local or git-ignore them (security finding F12).
- **Security findings F4–F15:** decide who fixes them; the audit's plan puts F4 (read-limit bypasses), F6 (`software-engineer` not gated) and F9 (deny rules sidestepped) first.
- **Purpose-specific endpoints:** review whether the routes in `proposed-transfer-api.yaml` are needed, or generic ones could replace them [session-context.md outstanding item 8].
- **Ask DfE for the Wigan pilot results,** and the source of the MAIS match figures.
- **MAIS grill:** paused after the breadth pass; it can go deeper on duplicate NHS numbers, transliteration, drift within a domain and the untested offline-resolution assumption.
- **Before the statement of work ends (end of January 2027):** whether incoming Stages need accepting or rejecting at all, and what incoming changes might look like in a CMS.

## Person Data Standard alignment

The full report is `person-standard-alignment-2026-12-23.md`. The new task list is `person-standard-alignment-tasks-2026-12-24.md`.

### What the report found

- **Already close:** the API's child schemas were modelled on the standard. Of 32 `Person` fields, 10 are aligned, 4 can be mapped, 7 partly align and 11 are missing, mostly by a recorded decision (such as no `Deceased`). None of the 10 `ConnectedPerson` fields is covered [report, "Metrics"].
- **Main misalignments:**
  - Identifiers needn't carry a `system`, and no Youth Justice system URIs exist (M1).
  - A record that's valid for us may not be a conformant `Person` (M2).
  - The v12 sex codes probably mean something different from the NHS codes the API uses (M3).
  - There's no single current set of a child's details, and no person-level URI (M4, M5).
  - There's only one address and one preferred name, with no aliases (M6, M8).
  - We merge matched records, while the standard links them (M11).
  - `UPRN` and `USRN` are typed as 16-bit floats, copying the standard's error (M12).
  - The spec says it's aligned, but not to which version (M17).
- **Top recommendations:**
  - Require `system` and define YJB identifier-system URIs (R1).
  - Write export rules for a conformant `Person` (R2).
  - Agree code mappings with YJB (R3).
  - Give each child a person URI (R4).
  - Fix the `UPRN` and `USRN` types (R5).
- **Gaps in the standard (G1–G27):** among them, conflicting versions and dates, no list of identifier systems, no code values, no machine-checkable schema, no way to send aliases or "no fixed abode", and no rule on what `matchedPersonRef` may hold.
- **Caveat:** every fact about the standard is second-hand, from a reader agent's summary.

### The task list

There are 19 tasks: T1–T9 now, T10–T16 before the standard comes into force, and T17–T19 later. The first 5 are:

1. **T1:** ask YJB and MoJ whether YJP has its own legal basis for NHS numbers (duplicates gap 22).
2. **T2:** ask YJB what the v12 sex and ethnicity values mean.
3. **T3:** check the report's facts against the standard itself, and look for a newer version.
4. **T4:** decide the identifier-system URIs, their owner and the cross-domain rule.
5. **T5:** a new patch, 010, keying identifiers by system in `IdentifierArray`.

It adds a finding the report missed (F4): `findChildren` accepts `sui` in the query string, and `sui` isn't on its list of personal data that must stay out of URLs, so NHS numbers could end up in logs. I checked this against `swagger.yaml`; T6 covers it.

> ⚠️ For you to check: the task list goes a step beyond what you said on 23 December 2026. You said that in MAIS only the SUI crosses domains. The list turns that into a rule that anything youth justice sends in the person-standard format carries only the NHS number, and cites you for it (its F3, T4 and T10). That may be what you meant, but it's an inference.

The agent couldn't run markdownlint; I ran it and the file is clean.

## The knowledge vault

### Where and what

`knowledge-vault/` at the repo root holds an Open Knowledge Format (OKF v0.2) vault: 52 notes and 8 index or log files, in 6 folders.

| Folder | Notes | What it holds |
| --- | --- | --- |
| `domain/` | 9 | AssetPlus, Stages, transfers and caretaking, organisations, identifiers, SUI and NHS number, section 11, MAIS, the Person Data Standard |
| `decisions/` | 16 | The design decisions, grouped by topic, each citing its grill-me question |
| `api/` | 7 | Operations, proposed routes, the data-sync flow, child records, concurrency, reviews, patches |
| `workstream/` | 5 | Duplicates, person-standard alignment, UI summaries, a roll-up of open questions, the Claude Code setup |
| `sources/` | 10 | AP02, AP03, AP06, the v12 XSDs, the prototype workbook, the slide, the walkthrough, the HLD workstream, the SUI Matcher documentation, documents not held |
| `conventions/` | 5 | Citations, restricted documents, terminology, writing style, the patch workflow |

Start at `knowledge-vault/index.md`, which gives a reading order. `log.md` records tonight's work.

### How it was checked

- **Facts:** evidence-collector agents gathered the facts from the repo, and I wrote the notes. Your memory notes were used only to find sources; facts from you are cited `[User date]`.
- **Review:** 2 read-only `code-reviewer` agents checked every note against its cited sources. Between them they found 3 errors and about 35 imprecise citations or wordings. I fixed them all. The errors were:
  - a claim that the task list already existed
  - unsourced claims about who developed the Person Data Standard
  - wrong note counts in the log
- **Your preferences:** I removed a few of your personal preferences from the conventions notes (the "doop" wording and some style rules), as you asked.
- **Validator:** after the fixes, the OKF validator reports 0 hard failures, 0 broken links and 0 notes without a link to them. All 60 files pass markdownlint.

### What's unverified

All 52 notes are marked `status: draft`, with no `verified` field. The reviewers couldn't check against the restricted documents directly, only against the repo documents that quote them. They also couldn't check facts that exist only in conversation, such as the due dates and `[User 2026-12-18]`.

### To do

- Review the notes, and add `verified: { by: human:owenblacker, at: … }` to those you confirm.
- Decide whether to commit the vault, and whether it should become the place where decisions are recorded from now on.
- The vault's own `.markdownlint.jsonc` turns off the frontmatter-title check for MD025 and MD041, because every note has a `title`.

## Suggested commit messages

Nothing is staged. These assume you commit each piece separately.

### Commit message for the task list and this briefing

```text
Add the person-standard task list and the 24 December briefing

A `code-analyst` turned the Person Data Standard alignment report
into 19 prioritised tasks (T1–T19), applying the constraints from
23 December 2026. It adds a finding: `findChildren` accepts `sui`
in the query string, so NHS numbers could end up in URLs and logs.

The overnight briefing for 24 December 2026 lists today's tasks,
with person-standard questions Q1–Q9 first, and summarises the
report, the task list and the new knowledge vault.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```

### Commit message for the knowledge vault

```text
Add a repo-wide knowledge vault in Open Knowledge Format

Adds `knowledge-vault/`, an OKF v0.2 vault of 52 notes on the
AssetPlus API workstream: domain facts, 16 design decisions, the
API as it stands, workstream items, sources and conventions.

Evidence-collector agents gathered the facts from the repo, and
2 read-only `code-reviewer` agents checked every note against its
sources; their findings are fixed. The vault validates with no
broken links and passes markdownlint.

Notes reviewed by Owen Blacker are marked `verified`; the rest
are drafts.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```

Update the last paragraph of the vault message to match how many notes you verify before committing.
