# What the SUI Matcher can teach us about matching child records

> **Superseded.** On 23 December 2026 this analysis was merged into the "Lessons from MAIS" section of `duplicate-records-mitigation-draft-2026-12-22.md`, which is now the current version. That version uses "SUI Matcher docs/…" citations, numbers the documentation gaps SM1–SM7, and records Owen's answers to the questions below. This file is kept unchanged below as a record of the analysis before the merge.

Draft for Owen Blacker to review. It was written on 23 December 2026 from the SUI Matcher documentation, as context for the lessons from MAIS in `duplicate-records-mitigation-draft-2026-12-22.md` [User 2026-12-23]. Nothing in it has been reviewed by a person yet.

## Summary

- **What the SUI Matcher is.** A Department for Education (DfE) pilot that finds a child's NHS number from a local authority's case-management record, by searching the NHS Personal Demographics Service (PDS) [SUI docs/index.md:4; SUI docs/matching-algorithm/overview.md:1-2]. It works in the adjacent field of safeguarding. It has possible links to our work but doesn't constrain it [User 2026-12-23].
- **It doesn't match records itself.** PDS does the candidate search, the fuzzy matching and the scoring. The SUI Matcher chooses which searches to send, in what order, and how to read the score that comes back [SUI docs/matching-algorithm/overview.md:10-33; SUI docs/architecture.md:246-248]. So we can reuse its rules and its process, but not an algorithm: we'd have to build our own matcher.
- **Strategy 5 version 1** adds 2 fallback searches that leave out the given name, after the searches that use it. It raised the overall match rate "by several percentage points" [SUI docs/matching-algorithm/strategies.md:93-130]. It relies on PDS's name history, which we don't have.
- **What we can use without NHS numbers:**
  - a cascade from strict rules to loose ones, recording which rule matched
  - given names split into tokens
  - a swapped day and month in the date of birth
  - a ±6-month date-of-birth window, used only for estimated dates
  - phonetic name matching
  - an outcome model where anything less than a confident match goes to a person, including an explicit "many matches" result
  - data-quality and field-difference output for reviewers
- **What we can't use safely as it is:** the given-name-omitted fallback as grounds for a merge. Family name, date of birth and postcode can't tell twins or same-sex siblings apart (⚠️ inference). For us it's only useful to find candidates for a person to review.
- **Groundwork for NHS numbers later:** hold identifiers as a typed, multi-valued set with a verification status, keep name and address history, and keep the estimated-date-of-birth flag. Then an NHS-number rule can be added at the top of the cascade without redesigning anything.

## How the SUI Matcher works

- **Inputs.** Given name, family name and date of birth are required; the date of birth "can be a range". Gender, postcode, email and phone are optional [SUI docs/architecture.md:163-172]. The client doesn't send a record that lacks a given name, family name or date of birth [SUI docs/clientarchitecture.md:38-41].
- **Search modes in PDS** [SUI docs/matching-algorithm/overview.md:74-110]:
  - **Exact:** every field must match exactly.
  - **Non-fuzzy:** allows wildcards in names and postcodes, and searches history only when asked.
  - **Fuzzy:** matches names that sound alike and swapped given and family names, and always searches previous names and addresses.
- **Rules and strategies.** A rule is one PDS search with a set of fields. A strategy is an ordered list of rules. The strategy is chosen when the service is deployed [SUI docs/matching-algorithm/overview.md:28-33].
- **Outcomes.** Each search ends in one of 6 statuses [SUI docs/matching-algorithm/overview.md:40-64]:
  - **Match:** a score of at least 0.95, by default, which "can be used operationally without review"
  - **PotentialMatch:** at least 0.85 and below 0.95
  - **LowConfidenceMatch:** below 0.85
  - **ManyMatch:** "too close to call"
  - **NoMatch**
  - **Error**
- **People check everything else.** In the process diagram, PotentialMatch, LowConfidenceMatch, ManyMatch and NoMatch all go to a manual process [SUI docs/architecture.md:250-282].
- **Output for each record:** the NHS number, the match status, the score, the stage at which it stopped, validation issues, and data quality for each field (`valid`, `invalid` or `notProvided`) [SUI docs/architecture.md:180-227; SUI docs/clientarchitecture.md:47-58].
- **Reconciliation.** A separate feature compares local records with PDS. It lists fields that differ, fields missing locally and fields missing in PDS, compares addresses, and flags superseded NHS numbers [SUI docs/reconciliation/reconciliation.md:15-51].

## Strategy 5 version 1

### Why it exists

The given-name field is often "noisy": several names merged into one field, special characters, or a placeholder such as "baby" or "infant" before a child is named [SUI docs/matching-algorithm/strategies.md:99-103]. The idea is that, without the given name, PDS can find the child "using its internal name history and other demographic anchors" [SUI docs/matching-algorithm/strategies.md:105-106].

### The rules, in order

It starts from strategy 4 version 2, which splits the given name into several given names [SUI docs/matching-algorithm/strategies.md:71-91], and inserts 2 searches that leave out the given name as steps 3 and 4 [SUI docs/matching-algorithm/strategies.md:121-129]:

1. Non-fuzzy: given name, family name and exact date of birth.
2. Fuzzy: given name, family name and exact date of birth.
3. **Fuzzy, without the given name:** family name, date of birth, gender and postcode.
4. **Fuzzy, without the given name:** family name, date of birth and postcode.
5. Fuzzy: all the fields given.
6. Non-fuzzy: given name, family name, a date of birth within 6 months either side, and postcode.
7. Fuzzy: the same as rule 6.

Rules that use the given name come first, "to minimize risk", and the fallbacks only help records that are still unmatched [SUI docs/matching-algorithm/strategies.md:108-112].

### What it found

The 2 new searches "had only a small effect on the specific records they were designed to target". But they improved the overall match rate "by several percentage points", and raised some matches from non-confident to confident [SUI docs/matching-algorithm/strategies.md:117-119]. They ran on every record, not only on poor-quality ones [SUI docs/matching-algorithm/strategies.md:113].

### Gaps in the evidence

- **The docs give no figures:** no dataset size, no match rates and no false-match rate. Testing is listed only as an aspiration, and a test dataset is "to be developed" [SUI docs/waysof.md:26-28].
- **The examples contradict the rules.** The examples for rules 3 and 4 include the given name and use an exact date of birth, although the rules are meant to leave out the given name and their names say "Range" [SUI docs/matching-algorithm/rules.md:96-111]. So the docs don't settle exactly what those 2 searches send. This draft follows the strategy text.
- **They disagree on how a result is chosen.** The overview says the highest score "returned by any of the rules" decides the result [SUI docs/matching-algorithm/overview.md:28-30, 48-55]. The process diagram stops at the first single match [SUI docs/architecture.md:266-279].
- **Missing fields aren't covered.** The docs don't say what a postcode rule does when there's no postcode.

## What we can use without NHS numbers

Youth Justice records don't hold NHS numbers today, and we must be able to match without them, at least in the short term [User 2026-12-23]. Our identifiers are a mandatory `OYPID` and an optional PNC number, plus name, date of birth, sex and, in some flows, an address [duplicate-records-mitigation-draft-2026-12-22.md gap 21]. The letters A to D below are the options in the duplicates draft: A is matching at search, B is the check at create time, C is detection after creation, and D is correction.

| # | Idea from the SUI Matcher | Can we use it? | What it needs from our data | Where it fits |
| --- | --- | --- | --- | --- |
| 1 | **A cascade from strict rules to loose ones**, recording which rule matched (strategies 1–5; `processStage`) | Yes, adapted: we'd write the rules ourselves, because there's no PDS | Nothing new | A2, B4 and C2. Record the rule with every match decision, for audit |
| 2 | **A fallback that leaves out the given name** (strategy 5, rules 3 and 4) | Only to find candidates, never as grounds for a merge. ⚠️ Inference: family name, date of birth and postcode can't tell twins or same-sex siblings apart. In the SUI Matcher, PDS's name history and scoring protect against this; we have neither | A postcode, which some of our records lack (S7). Family name and date of birth alone would match too widely | A2, as a "possible match" shown to the user; C2; merge review |
| 3 | **Given names split into tokens**, matching if any of them agrees (strategy 4) | Yes | Given and middle names held as a list | A2, B4, C2 |
| 4 | **Placeholder names treated as missing**, such as "baby" (strategy 5 rationale) | Yes. ⚠️ Inference: detect them before matching | A list of placeholders | A2, B4, C2 |
| 5 | **Day and month swapped** in the date of birth when the day is 12 or less (strategy 1) | Yes | Nothing new | A2, C2 (S4) |
| 6 | **A date-of-birth window of 6 months either side** (strategies 1–5) | Adapted: only when the date is estimated, or it adds false matches | **The estimated-date-of-birth flag**, which the v12 schema loses (gap 10) | A2, C2 (S6) |
| 7 | **Phonetic and swapped-name matching** (PDS fuzzy search) | Adapted: we'd need our own phonetic or string-similarity method | Nothing new | A2, C2 (S4, S5) |
| 8 | **Searching previous names and addresses** (PDS fuzzy search) | Adapted | **Name and address history** for each child, which we don't keep yet | A2, C2 (S5) |
| 9 | **6 outcomes, with people checking everything below a confident match** | Adapted: the 0.95 and 0.85 thresholds are on PDS's scale, so we'd set our own. Add an explicit "many matches" outcome | Some labelled examples to set thresholds | B4 and the YJB review queue (C3) |
| 10 | **No match attempt without the minimum fields** (given name, family name, date of birth) | Yes. ⚠️ Inference: an `OYPID` or PNC number could also be enough, through the strong-identifier tier | Nothing new | A2, B4 |
| 11 | **Data quality for each field** (`valid`, `invalid`, `notProvided`) in the response | Yes | Nothing new | The search and create responses; also to keep poor-quality records out of automatic decisions |
| 12 | **Field-by-field differences** between 2 records (reconciliation) | Yes | Nothing new | Merge review (D) |
| 13 | **Address comparison rules:** postcode first, then the first address line, then the building number, with "uncertain" results for flats and number ranges [SUI docs/reconciliation/address_parsing.md:9-54] | Yes | Structured address lines | Supporting evidence for B4 and merge review |
| 14 | **Rule order tuned by how many extra matches each rule finds**, dropping rules that add nothing (strategy 3) | Yes, as a method | A labelled sample, and counts for each rule | Running C2 |
| 15 | **Telemetry without personal data:** data quality, outcome, stage and age band [SUI docs/architecture.md:284-300] | Yes | Nothing new | Tuning and assurance |
| 16 | **A restartable batch job** that logs each row [SUI adrs/004-event-client.md:13, 22-30] | Adapted. ⚠️ Inference: a merge can't be repeated safely the way a lookup can, so the job should propose matches, and merges should be a separate, reviewed step | Nothing new | C2 |

### What doesn't carry over

- **The PDS lookup itself,** and the checks for invalid or superseded NHS numbers.
- **Strong identifiers:** the SUI Matcher has no equivalent of `OYPID` or the PNC number, so our strong-identifier tier (B2) has no counterpart there.

## If we hold NHS numbers later

Changes in the next few years might require Youth Justice records to hold the NHS number [User 2026-12-23].

- **An NHS number would be a strong identifier,** like the PNC number. But it would need checking, not trusting: the SUI Matcher's reconciliation finds local NHS numbers that are invalid, not found in PDS, or superseded [SUI docs/reconciliation/reconciliation.md:44-51].
- **A superseded NHS number** suggests the NHS has merged 2 records for the same person. ⚠️ Inference: for us, that should raise a duplicate report for review, not merge records automatically.
- **Filling in NHS numbers** for existing records through PDS would need an approved use case and DTAC (the Digital Technology Assessment Criteria) [SUI docs/architecture.md:9-11]. PDS allows 5 transactions a second, and each record may need several searches [SUI docs/architecture.md:13-15]. One SUI file of 0.5–15 MB takes 1–4 hours [SUI adrs/004-event-client.md:11-13].

⚠️ Speculation: groundwork worth doing now, so that adding NHS numbers later is easy:

- Hold a child's identifiers as a typed, multi-valued set: type, value, issuer, verification status, date verified, and what replaced it. Don't plan for a fixed `nhs_number` field.
- Make the matching tiers configurable, so a new rule can be added at the top.
- Keep the estimated-date-of-birth flag, and name and address history.
- Keep a field-by-field difference output, so corrections from the NHS can be reviewed.

## Other lessons

- **Only a confident match goes without a person checking it** [SUI docs/architecture.md:270-279]. This supports option B4 in the duplicates draft, where probable matches are flagged, not merged.
- **Expect poor data:** noisy given names and placeholders [SUI docs/matching-algorithm/strategies.md:99-103], and addresses typed by hand [SUI docs/reconciliation/address_parsing.md:3-5].
- **A loose rule can help more than expected.** ⚠️ Inference: it can also add false matches, so measure both.
- **Match decisions aren't audited.** The SUI Matcher's audit design is still a draft. It logs "user searches, login attempts et cetera", but not match decisions, scores or the rule that matched [SUI adrs/003-audit-logging.md:14-18, 42-51]. ⚠️ Inference: we should record, for each match or merge decision, the inputs, the rule or tier, the score, who reviewed it and the outcome.
- **Personal data in logs.** The SUI Matcher's telemetry has no personal data [SUI docs/architecture.md:300], but its audit log records searches, which may contain demographic details. ADR 003 doesn't resolve this. We'll face the same question.

## Gaps and inconsistencies in the SUI Matcher docs

1. The examples for strategy 5's rules 3 and 4 include the given name and an exact date of birth [SUI docs/matching-algorithm/rules.md:96-111].
2. The "6 months either side" examples don't match that description [SUI docs/matching-algorithm/rules.md:65, 74, 164].
3. The overview and the process diagram disagree on how a result is chosen (see "Gaps in the evidence").
4. `processStage` is documented as 0–3, but strategies have up to 9 rules [SUI docs/architecture.md:208].
5. No results are given for any strategy, and there's no test dataset yet [SUI docs/waysof.md:26-28].
6. Handling of missing optional fields and the "canonicalise" step aren't described [SUI docs/architecture.md:255].
7. The ADR index disagrees with the ADRs on dates and status [SUI docs/adrs.md:7-10; SUI adrs/001-initial_approach.md:5; SUI adrs/002-client_distribution.md:7; SUI adrs/004-event-client.md:5].

## Questions for Owen

1. Is the SUI Matcher the matching work you did on MAIS, or related to it? Should this feed into the "Lessons from MAIS" section of the duplicates draft?
2. Do you know of results for strategy 5 that aren't in the docs, such as match rates or false matches?
3. Should the duplicates draft add the identifier groundwork above (a typed identifier set, name and address history) as a new option or gap?

## Sources

- **SUI:** the SUI Matcher documentation, `/Users/owen.blacker/Projects/other/SUI_Matcher/documentation/`, cited by path from that folder and line number. 18 of its 31 files were read: the matching, architecture, reconciliation, client and ADR pages. The runbooks, deployment notes, images and packaging files weren't read, because they don't cover matching. No file had a classification marking. Its sample data isn't repeated here.
- **duplicate-records-mitigation-draft-2026-12-22.md:** the duplicates draft in this folder, cited by option, cause or gap.
