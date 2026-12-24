# Reducing the risk of duplicate child records: draft summary

Draft for Owen Blacker to review before sharing with the team. Written unattended on 22 December 2026 and not yet reviewed by a person. MAIS is Owen's previous project, from when he was working at the English Department for Education, and the SUI Matcher was its matching work [User 2026-12-23]. The section "Lessons from MAIS" now includes an analysis of the SUI Matcher's documentation, merged in on 23 December 2026. Owen's own lessons, from a grill-me session on 23 December 2026, are in "Owen's lessons from MAIS"; that session covered the breadth of topics and can go deeper.

## Summary

- **The risk is real from day one.** The central store starts from the data YJB already holds [Walkthrough 2026-12-11, 10:53–11:02]. Children with more than one AssetPlus record already exist [Walkthrough 2026-12-11, 12:28], and YJAF's data already contains duplicate and alias records [HLD workstream `analysis/yjp-30-data-migration-research.md` §5, §7]. After that, any YJS or SE CMS that fails to find a child can create a new one [swagger.yaml `createChild`].
- **What the design has so far:** search before create, a "de-doop process" inside `createChild` that isn't designed yet, a `409` when identifiers contradict an existing record, one record for each child, and a merge route that only YJB may use [data-sync-sequence.md steps 1–4; swagger.yaml `ChildIdentifierConflict`; User 2026-11-23 Q25–Q27, Q42].
- **No source says how to match a child.** AP02 requires merging, but gives no matching method [AP02 L870 YY014], and the 11 December walkthrough left de-duplication for implementation [Walkthrough 2026-12-11, 10:12].
- **Some gaps make duplicates more likely.** `createChild` takes no `Idempotency-Key`, so a retried create can make a second record. There's also no route to correct a child's details once created (gaps 3 and 4).
- **Suggested direction (⚠️ Claude's proposal, for discussion):** prevent duplicates with ranked, typo-tolerant search; check again at create time in tiers; detect them through both CMS reports and a platform matching job; and correct them with a merge that moves Stages without rewriting them, plus a way to undo a wrong merge.
- **Lessons from the SUI Matcher, MAIS's matching work:** a cascade of rules from strict to loose, people checking every match below a confident one, and some groundwork so that an NHS number could be added later. Its looser rules are useful only to find candidates for a person to review, never as grounds for a merge.
- **Owen's lessons from MAIS (23 December 2026):** MAIS planned decentralised custodians, with only the SUI crossing domains. About 95% of PDS matches were confident, with no-match and multiple-match results going to the NHS National Back-Office. YJP would probably answer only for what YJB holds, and its own legal basis for NHS numbers is open (gap 22).
- **Still needed:** the Wigan pilot results from DfE, and decisions on the 22 gaps and questions at the end.

## What counts as a duplicate

A duplicate is a second `ypid` for a child who already has one. The team decided that each child has one AssetPlus record, and that a second record is an accidental duplicate to be merged, not a second "copy" to be kept [User 2026-11-23 Q25; proposed-transfer-api.yaml `/children/{ypid}/merges`]. That answers the earlier to-do note that "a child can currently have more than one AssetPlus record" [todo.md L17].

The opposite error matters as much: 2 different children wrongly treated as one. A false match puts one child's assessment on another child's record.

> ⚠️ Speculation: a wrong merge is probably more harmful than a missed duplicate, because it exposes one child's sensitive data to practitioners working with another. This argues for cautious automatic matching and human review before any merge.

## Where duplicates can arise

| № | How | Example | Where in the flow | Sources |
| :-- | :-- | :-- | :-- | :-- |
| S1 | A YJS creates a child who is already in the store | Search at step 1 misses the existing record, so the YJS creates a new one at step 3 | Steps 1–4 | [data-sync-sequence.md steps 1–4; Walkthrough 2026-12-11, 11:02] |
| S2 | A second YJS meets the same child | A child with parents in 2 local authorities, where neither YJS knows the other has the child | Steps 1–4, at another YJS | [Walkthrough 2026-12-11, 11:02; AP02 L870 YY014] |
| S3 | An SE creates the child | The diagram has the SE fetch the record by `ypid` [data-sync-sequence.md, SE's `GET /children/{ypid}/assetplus`], but nothing stops an SE CMS searching and creating like a YJS | Any time | [swagger.yaml `createChild`] |
| S4 | Typing errors | A misspelt name, or day and month swapped in the date of birth | Steps 1 and 3 | See note below |
| S5 | Name changes and other names | A change of family name, a preferred name, or a different spelling or transliteration | Steps 1 and 3 | [swagger.yaml `Name`; AssessmentTransfer L2269] |
| S6 | Missing or approximate date of birth | An unaccompanied child whose date of birth is estimated | Steps 1 and 3 | [swagger.yaml `MinimalChild`, `DateOfBirthAccuracy`] |
| S7 | No postcode | No fixed address, or an address not yet known | Steps 1 and 3 | [swagger.yaml `Address`] |
| S8 | Different local identifiers | Each CMS gives the child its own ID, so an "uncertain" OYPID from a second YJS won't match the first | Steps 1 and 3 | [swagger.yaml `info` (OYPID); AssessmentTransfer L2174; current-process.md §6 item 7] |
| S9 | A retried create | The response to `POST /children` is lost, the CMS retries, and the platform creates a second record | Steps 3–4 | [swagger.yaml `createChild`, `createStage`] |
| S10 | Duplicates carried in from existing data | The store starts from YJAF's data, which already has duplicates and aliases | Before go-live | [Walkthrough 2026-12-11, 10:53–11:02, 12:28; HLD workstream `analysis/yjp-30-data-migration-research.md` §5, §7; HLD workstream `open-questions.md` Q16] |
| S11 | Duplicate NHS numbers | Once we hold NHS numbers: an immigrant child given a second NHS number because the Home Office assumed they had none | Whenever an NHS number is recorded | [User 2026-12-23, from Owen's MAIS notes] |

Notes on these:

- **S4:** No source describes typing errors as a cause. It's listed because the search at step 1 sends free-text name, date of birth and postcode [data-sync-sequence.md step 1], and `findChildren` defines no tolerance for errors beyond ignoring extra whitespace and accepting a date-of-birth accuracy indicator [swagger.yaml `findChildren`, `dobAccuracyHeaderParameter`, `searchChildren`].
- **S5:** `Name` holds a family name, given names and an optional preferred name, but no previous names or aliases [swagger.yaml `Name`]. The v12 schema does carry "YP Other names / alias" [AssessmentTransfer L2269–2271]. MAIS found that names from non-Latin alphabets are transliterated into the Latin alphabet in different ways [User 2026-12-23].
- **S11:** the Home Office is a known source of duplicate NHS numbers for immigrant children, because it often assumes a person has no NHS number and creates a new one [User 2026-12-23]. This doesn't affect us until we hold NHS numbers, but it means an NHS number needs checking, not trusting (see "If we hold NHS numbers later").
- **S8:** A certain OYPID, ending `-LAC`, is the same across Youth Justice; an uncertain one is just a CYPID plus a local authority code [swagger.yaml `info`]. Every CMS has its own ID for the same child, carried in v12 as `Current_YP_ID` [current-process.md §6 item 7; AssessmentTransfer L348, L2174].
- **S9:** `createStage` takes an `Idempotency-Key`, but `createChild` doesn't [swagger.yaml `createChild`, `createStage`, `idempotencyKeyHeaderParameter`].

## Controls already in the design

| Control | What it does | Type | Sources |
| :-- | :-- | :-- | :-- |
| Search before create | The YJS searches by name, date of birth and postcode, and creates only on "no match". Search can also use OYPID, SUI or PNCID | Prevention | [data-sync-sequence.md steps 1–3; swagger.yaml `findChildren`, `searchChildren`] |
| Search returns a list | Search returns an array, so the user can choose between several possible matches | Prevention | [swagger.yaml `findChildren`; Walkthrough 2026-12-11, 12:28–12:50] |
| De-doop inside `createChild` | The note "Creates AssetPlus record in central store, including de-doop process" sits between steps 3 and 4. Its detail isn't needed for the current work | Prevention | [data-sync-sequence.md step 4 note; documents-list.md "How to read DSYNC"; User 2026-11-26] |
| `MinimalChild` must have an identifier | A new child needs at least one OYPID, SUI or PNCID, plus optional name, date of birth and address | Prevention (in part) | [swagger.yaml `MinimalChild`] |
| `409` on contradicting identifiers | If, for example, a child with the same OYPID exists but the SUI or PNCID differ, the platform refuses, and says nothing about the other child | Prevention of false links | [swagger.yaml `ChildIdentifierConflict`] |
| Approximate dates of birth | `DateOfBirthAccuracy` marks each of day, month and year as accurate (`A`), estimated (`E`) or unknown (`U`). `MinimalChild.DateOfBirth` may be null | Better matching | [swagger.yaml `DateOfBirth`, `DateOfBirthAccuracy`, `MinimalChild`; proposed-transfer-api.yaml `info` (patch 004)] |
| Child check on every Stage | `createStage` checks the `MinimalChild` against the `ypid` and returns `409` on a mismatch; `getStage` returns the `MinimalChild` for the CMS to check | Prevention of wrong-child writes | [swagger.yaml `createStage`, `getStage`] |
| No personal data in query strings | Personal search fields go in `X-Parameters` or a `POST` body | Privacy (not duplicates) | [swagger.yaml `findChildren`] |
| CMS duplicate reports | A CMS reports a suspected duplicate with a reason code and a note, and can follow the report's status (`open`, `merged`, `not_duplicate`) | Detection | [proposed-transfer-api.yaml `/children/{ypid}/duplicate-reports`, `DuplicateReport`; User 2026-11-23 Q42] |
| Merge by YJB only | YJB or a central team merges, through its internal admin UI; CMS callers get `403` | Correction | [proposed-transfer-api.yaml `/children/{ypid}/merges`; User 2026-11-23 Q27] |
| `308` for a retired `ypid` | Any request to a merged-away `ypid` is redirected to the surviving one. Revealing the link is acceptable | Correction | [proposed-transfer-api.yaml `/children/{ypid}/merges`; User 2026-11-23 Q26] |
| Webhook on resolution | A subscriber can receive `duplicate_report.resolved` | Correction | [proposed-transfer-api.yaml `/subscriptions`] |

Note that the `308` redirect is "still recommended, not yet made" in `swagger.yaml` [proposed-transfer-api.yaml `info`; session-context.md outstanding item 4]. The merge and duplicate-report routes are in `proposed-transfer-api.yaml` only, not in `swagger.yaml`.

## Prevention, detection and correction

The controls fall into 3 layers. Each layer catches what the one before it misses:

1. **Prevention** stops a duplicate being created: good search at steps 1–2 and a check at create time, at steps 3–4.
2. **Detection** finds duplicates that got through: reports from CMSs, and matching run by the platform.
3. **Correction** fixes them: merging, and undoing a wrong merge.

Today's design is furthest on at correction, where the routes and redirect behaviour are decided, though the `308` isn't in `swagger.yaml` yet and there's no way to undo a merge (gap 13). It's weakest at prevention, where the matching rules and the de-doop outcome are undefined (gaps 1 and 2).

## Options

> ⚠️ Speculation: the options, trade-offs and recommendations in this section are Claude's proposals for discussion. They don't come from a source, except where cited. "(Closest to REST)" marks the option closest to standard HTTP, where that differs between options.

### A. Matching at search (steps 1–2)

- **A1. Exact matching only:** return a child only when identifiers or all the biographic details given match exactly. Simple and predictable, but it misses typing errors, name changes and estimated dates of birth (S4–S6).
- **A2. Ranked, typo-tolerant matching (Recommended):** normalise names (case, diacritics, hyphens, spacing), allow for common errors (similar-sounding names, swapped day and month), honour `DateOfBirthAccuracy`, search other names, and return candidates in order with a match strength. It catches more duplicates, but shows practitioners more possible children, so it needs the access rules that are still undefined (gap 9).
- **A3. Check against the nationwide single unique identifier for children (SUI):** the Children's Wellbeing and Schools Act 2026 provides for a SUI [User 2026-12-23], which is likely to be the NHS number [swagger.yaml `info`]. Trace and check a child's SUI through an outside service. It's very unlikely that a child would have no NHS number by the time they reach the youth justice system, so this would be strong for nearly every child. But it adds a dependency, no source says such a service is available yet, and matching must still cope with the rare child who has none [User 2026-12-23].

The 3 options are all equally RESTful: each uses the existing `GET /children` and `POST /children/search`. A2 only adds a match strength to each result.

Both search routes return `409` (`ChildIdentifierConflict`) when the details given contradict each other [swagger.yaml `findChildren`, `searchChildren`, `ChildIdentifierConflict`]. So a search with a mistyped identifier gets no candidates at all, even if the name and date of birth would have found the child. For A2 to help, the platform may need to fall back to the biographic details in that case.

### B. What the de-doop step does at create time (steps 3–4)

- **B1. Always create, and flag possible duplicates:** the platform creates the child, and raises a duplicate report for YJB if it finds a likely match. It never blocks a practitioner, but it knowingly creates duplicates.
- **B2. Return the existing child for a strong match (Closest to REST):** when a certain OYPID, SUI or PNCID already belongs to a child, return `303 See Other` with `Location` set to the existing child's `/children/{ypid}/assetplus` (`getChild`; there's no plain `/children/{ypid}` resource [session-context.md "Work on 2026-11-30"]), as HTTP allows for a `POST` whose result matches an existing resource [RFC 9110 §9.3.3]: "an origin server MAY redirect the user agent to that resource by sending a 303 (See Other) response". Clear and standard, but only works for strong identifiers. It also covers retried creates (S9) when they carry a strong identifier. It relates to UI summaries gap 1, on `createChild` returning `200`, not `201` [data-sync-ui-summaries.md gap 1].
- **B3. Refuse a probable match until the user confirms:** return `422` (not `409`, which keeps its single meaning of an identifier mismatch [api-scope-and-options.md §3 L312; User 2026-11-23 Q21]) and require the CMS to resend with an explicit "create anyway" flag and reason. This makes the user stop and think, but adds friction, and the error can't say which child matched without disclosing data (as `ChildIdentifierConflict` already avoids) [swagger.yaml `ChildIdentifierConflict`].
- **B4. Tiered: B2 for strong matches, B1 for probable ones (Recommended):** the response to a create that raised a report carries a warning, as `updateStage` already returns a `Notification` [swagger.yaml `updateStage`], so the CMS can tell the user.

Whichever option is chosen, `createChild` should take an `Idempotency-Key`, as `createStage` does, so that a retry returns the first result and doesn't create a second record (S9).

### C. Detection after creation

- **C1. CMS reports only:** today's design [proposed-transfer-api.yaml `/children/{ypid}/duplicate-reports`]. It relies on practitioners noticing.
- **C2. Platform matching job only:** the platform compares records on a schedule, or whenever a child's details change, and raises reports itself. YJAF seems to have something similar: a scheduled job, `recalculateDuplicateYps`, which appears to refresh a view of duplicates [HLD workstream `analysis/direct-writes-research-2026-12-09.md` inconsistency 4; HLD workstream `risk-log.md` R02]. ⚠️ Inferred: this rests on one cron property name, `refresh.duplicate.yp.view.cron`, from second-hand code analysis.
- **C3. Both (Recommended):** reports from both sources go into the same YJB queue, so YJB has one place to work through them.

### D. Correction: merging, and Stages

- **D1. Move Stages to the surviving record without rewriting them (Recommended):** every Stage keeps its `stageid` and content, and appears under the surviving `ypid` in completion-date order, which meets the ordering part of YY014. It keeps to the decision that stored Stages are never migrated [User 2026-11-23 Q30], but leaves episode numbers as they were (gap 12).
- **D2. Rewrite Stages to renumber episodes:** meets all of YY014, which says episodes "should be re-numbered by Episode creation date" [AP02 L870 YY014], but contradicts Q30 and changes signed-off content. ⚠️ Q30 was decided for schema versions; that it also rules out renumbering is inferred.
- **D3. Link records instead of merging (alias model):** keep both `ypid`s and link them, as YJAF links a young person's record to another as an alias [HLD workstream `analysis/yjp-30-data-migration-research.md` §5]. It's easy to undo, but goes against the decision of one record for each child [User 2026-11-23 Q25].

Undoing a wrong merge isn't designed yet (gap 13). YJAF can split cases as well as merge them [HLD workstream `analysis/yjp-30-data-migration-research.md` §5]. 2 ways to add it:

- **D4. Undo by deleting the merge (Closest to REST):** give each merge a URI, such as `/children/{ypid}/merges/{mergeid}`, and undo it with `DELETE`. `POST …/merges` would then need to return `201 Created` with a merge ID; today it returns `200` with `ypid` and `retired_ypid` [proposed-transfer-api.yaml `/children/{ypid}/merges`]. It's clear while the merge is recent, but harder once new Stages have been added to the merged record.
- **D5. A separate split action (Recommended):** `POST /children/{ypid}/splits`, where YJB says which Stages go to which child. It handles Stages added after the merge, but is a new, purpose-specific route, which session-context.md item 8 asks us to keep under review [session-context.md outstanding item 8].

## What happens to Stages when records merge

The sources settle only some of this:

- **Order:** AP02 requires the merged record to combine all Stages in completion-date order [AP02 L870 YY014].
- **Episodes:** AP02 says episodes "should be re-numbered by Episode creation date" [AP02 L870 YY014]. Offence, ASB and disposal IDs are unique only within one transfer document [AP06 L239, L662, L670], and Episode IDs only within a Stage [AP06 L380], so a central store needs IDs that stay stable across Stages [api-scope-and-options.md §2 item 15]. This clashes with storing Stages unchanged (gap 12).
- **Caretaking:** a YJS must be able to "transfer back any completed stages" for a copy that has been merged [AP02 L871 YY029]. ⚠️ Inferred: in a central store, that probably means nothing extra, because both parties read the same record.
- **Redirected writes:** a `PATCH` or `PUT` that follows the `308` carries the old record's `ETag`, so it always gets `412`, and the CMS must fetch the Stage again. CMS suppliers need to be told [assetplus-api-design summary, "Open questions and gaps"].

Not settled by any source:

- **2 partial Stages from the same organisation.** Each organisation may have only one partial Stage for each child [swagger.yaml `createStage`; AP02 L520 GE034, "There can only be one Assessment stage in progress at any one time"]. A merge could leave 2. When 2 YJSs merge, both partial Stages carry on, and the rule applies only to new `POST`s [User 2026-11-23 Q48]. The same could apply to merged children (gap 14).
- **The child inside each Stage.** Every Stage holds a `MinimalChild`, which may include the old `ypid` [swagger.yaml `Stage`, `MinimalChild`]. A CMS that checks it against the surviving `ypid` would get a mismatch (gap 15).
- **Other things tied to the old `ypid`:** pending reviews, transfers, placement requests, attachments and subscriptions (gap 16).

## Lessons from MAIS

MAIS is Owen's previous project, from when he was working at the English Department for Education. Its matching work is the SUI Matcher [User 2026-12-23]. This section has 2 parts: what the SUI Matcher's documentation shows, merged in on 23 December 2026, and Owen's own lessons, which are still to be written up.

### The SUI Matcher

- **What it is.** A Department for Education (DfE) pilot that finds a child's NHS number from a local authority's case-management record, by searching the NHS Personal Demographics Service (PDS) [SUI Matcher docs/index.md:4; SUI Matcher docs/matching-algorithm/overview.md:1-2]. It works in the adjacent field of safeguarding. It has possible links to our work but doesn't constrain it [User 2026-12-23].
- **It doesn't match records itself.** PDS does the candidate search, the fuzzy matching and the scoring. The SUI Matcher chooses which searches to send, in what order, and how to read the score that comes back [SUI Matcher docs/matching-algorithm/overview.md:10-33; SUI Matcher docs/architecture.md:246-248]. So we can reuse its rules and its process, but not an algorithm: we'd have to build our own matcher.
- **Strategy 5 version 1** adds 2 fallback searches that leave out the given name, after the searches that use it. It raised the overall match rate "by several percentage points" [SUI Matcher docs/matching-algorithm/strategies.md:93-130]. It relies on PDS's name history, which we don't have.
- **What we can't use safely as it is:** the given-name-omitted fallback as grounds for a merge. ⚠️ Inference: family name, date of birth and postcode can't tell twins or same-sex siblings apart. For us it's only useful to find candidates for a person to review.

#### How the SUI Matcher works

- **Inputs.** Given name, family name and date of birth are required; the date of birth "can be a range". Gender, postcode, email and phone are optional [SUI Matcher docs/architecture.md:163-172]. The client doesn't send a record that lacks a given name, family name or date of birth [SUI Matcher docs/clientarchitecture.md:38-41].
- **Search modes in PDS** [SUI Matcher docs/matching-algorithm/overview.md:74-110]:

  - **Exact:** every field must match exactly.
  - **Non-fuzzy:** allows wildcards in names and postcodes, and searches history only when asked.
  - **Fuzzy:** matches names that sound alike and swapped given and family names, and always searches previous names and addresses.

- **Rules and strategies.** A rule is one PDS search with a set of fields. A strategy is an ordered list of rules. The strategy is chosen when the service is deployed [SUI Matcher docs/matching-algorithm/overview.md:28-33].
- **Outcomes.** Each search ends in one of 6 statuses [SUI Matcher docs/matching-algorithm/overview.md:40-64]:

  - **Match:** a score of at least 0.95, by default, which "can be used operationally without review"
  - **PotentialMatch:** at least 0.85 and below 0.95
  - **LowConfidenceMatch:** below 0.85
  - **ManyMatch:** "too close to call"
  - **NoMatch**
  - **Error**

- **People check everything else.** In the process diagram, PotentialMatch, LowConfidenceMatch, ManyMatch and NoMatch all go to a manual process [SUI Matcher docs/architecture.md:250-282].
- **Output for each record:** the NHS number, the match status, the score, the stage at which it stopped, validation issues, and data quality for each field (`valid`, `invalid` or `notProvided`) [SUI Matcher docs/architecture.md:180-227; SUI Matcher docs/clientarchitecture.md:47-58].
- **Reconciliation.** A separate feature compares local records with PDS. It lists fields that differ, fields missing locally and fields missing in PDS, compares addresses, and flags superseded NHS numbers [SUI Matcher docs/reconciliation/reconciliation.md:15-51].

#### Strategy 5 version 1

The given-name field is often "noisy": several names merged into one field, special characters, or a placeholder such as "baby" or "infant" before a child is named [SUI Matcher docs/matching-algorithm/strategies.md:99-103]. The idea is that, without the given name, PDS can find the child "using its internal name history and other demographic anchors" [SUI Matcher docs/matching-algorithm/strategies.md:105-106].

It starts from strategy 4 version 2, which splits the given name into several given names [SUI Matcher docs/matching-algorithm/strategies.md:71-91], and inserts 2 searches that leave out the given name as steps 3 and 4 [SUI Matcher docs/matching-algorithm/strategies.md:121-129]:

1. Non-fuzzy: given name, family name and exact date of birth.
2. Fuzzy: given name, family name and exact date of birth.
3. **Fuzzy, without the given name:** family name, date of birth, gender and postcode.
4. **Fuzzy, without the given name:** family name, date of birth and postcode.
5. Fuzzy: all the fields given.
6. Non-fuzzy: given name, family name, a date of birth within 6 months either side, and postcode.
7. Fuzzy: the same as rule 6.

Rules that use the given name come first, "to minimize risk", and the fallbacks only help records that are still unmatched [SUI Matcher docs/matching-algorithm/strategies.md:108-112].

The 2 new searches "had only a small effect on the specific records they were designed to target". But they improved the overall match rate "by several percentage points", and raised some matches from non-confident to confident [SUI Matcher docs/matching-algorithm/strategies.md:117-119]. They ran on every record, not only on poor-quality ones [SUI Matcher docs/matching-algorithm/strategies.md:113].

The evidence has gaps:

- **No figures.** The docs give no dataset size, no match rates and no false-match rate. Testing is listed only as an aspiration, and a test dataset is "to be developed" [SUI Matcher docs/waysof.md:26-28]. Owen knows of no results beyond the docs [User 2026-12-23].
- **The examples contradict the rules.** The examples for rules 3 and 4 include the given name and use an exact date of birth, although the rules are meant to leave out the given name and their names say "Range" [SUI Matcher docs/matching-algorithm/rules.md:96-111]. So the docs don't settle exactly what those 2 searches send. This draft follows the strategy text.
- **They disagree on how a result is chosen.** The overview says the highest score "returned by any of the rules" decides the result [SUI Matcher docs/matching-algorithm/overview.md:28-30, 48-55]. The process diagram stops at the first single match [SUI Matcher docs/architecture.md:266-279].
- **Missing fields aren't covered.** The docs don't say what a postcode rule does when there's no postcode.

#### What we can use without NHS numbers

Youth Justice records don't hold NHS numbers today, and we must be able to match without them, at least in the short term [User 2026-12-23]. Nearly every child will have an NHS number, even though our records don't hold it yet (see "If we hold NHS numbers later"). Our identifiers are a mandatory `OYPID` and an optional PNC number, plus name, date of birth, sex and, in some flows, an address (gap 21). The last column refers to this draft's options and causes.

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
| 13 | **Address comparison rules:** postcode first, then the first address line, then the building number, with "uncertain" results for flats and number ranges [SUI Matcher docs/reconciliation/address_parsing.md:9-54] | Yes | Structured address lines | Supporting evidence for B4 and merge review |
| 14 | **Rule order tuned by how many extra matches each rule finds**, dropping rules that add nothing (strategy 3) | Yes, as a method | A labelled sample, and counts for each rule | Running C2 |
| 15 | **Telemetry without personal data:** data quality, outcome, stage and age band [SUI Matcher docs/architecture.md:284-300] | Yes | Nothing new | Tuning and assurance |
| 16 | **A restartable batch job** that logs each row [SUI Matcher adrs/004-event-client.md:13, 22-30] | Adapted. ⚠️ Inference: a merge can't be repeated safely the way a lookup can, so the job should propose matches, and merges should be a separate, reviewed step | Nothing new | C2 |

Some things don't carry over:

- **The PDS lookup itself,** and the checks for invalid or superseded NHS numbers.
- **Strong identifiers:** the SUI Matcher has no equivalent of `OYPID` or the PNC number, so our strong-identifier tier (B2) has no counterpart there.

#### If we hold NHS numbers later

Changes in the next few years might require Youth Justice records to hold the NHS number [User 2026-12-23]. It's very unlikely that a child would have no NHS number by the time they reach the youth justice system. We shouldn't assume that every child has one, but we can expect a child without one to be very rare [User 2026-12-23].

- **An NHS number would be a strong identifier,** like the PNC number, and unlike the PNC number, nearly every child would have one. So the matching rules without it, in the table above, would become a fallback for the few children without one, and for records created before it was held. But it would need checking, not trusting: the SUI Matcher's reconciliation finds local NHS numbers that are invalid, not found in PDS, or superseded [SUI Matcher docs/reconciliation/reconciliation.md:44-51].
- **A superseded NHS number** suggests the NHS has merged 2 records for the same person. ⚠️ Inference: for us, that should raise a duplicate report for review, not merge records automatically.
- **Filling in NHS numbers** for existing records through PDS would need an approved use case and DTAC (the Digital Technology Assessment Criteria) [SUI Matcher docs/architecture.md:9-11]. PDS allows 5 transactions a second, and each record may need several searches [SUI Matcher docs/architecture.md:13-15]. One SUI Matcher file of 0.5–15 MB takes 1–4 hours [SUI Matcher adrs/004-event-client.md:11-13].

⚠️ Speculation: groundwork worth doing now, so that adding NHS numbers later is easy:

- Hold a child's identifiers as a typed, multi-valued set: type, value, issuer, verification status, date verified, and what replaced it. Don't plan for a fixed `nhs_number` field.
- Make the matching tiers configurable, so a new rule can be added at the top.
- Keep the estimated-date-of-birth flag, and name and address history.
- Keep a field-by-field difference output, so corrections from the NHS can be reviewed.

Whether this groundwork becomes part of the options waits for the person-standard alignment report, which compares our identifiers with an upcoming standard's. Owen expects it to fold into option A [User 2026-12-23].

#### Other lessons from the SUI Matcher

- **Only a confident match goes without a person checking it** [SUI Matcher docs/architecture.md:270-279]. This supports option B4, where probable matches are flagged, not merged.
- **Expect poor data:** noisy given names and placeholders [SUI Matcher docs/matching-algorithm/strategies.md:99-103], and addresses typed by hand [SUI Matcher docs/reconciliation/address_parsing.md:3-5].
- **A loose rule can help more than expected.** ⚠️ Inference: it can also add false matches, so measure both.
- **Match decisions aren't audited.** The SUI Matcher's audit design is still a draft. It logs "user searches, login attempts et cetera", but not match decisions, scores or the rule that matched [SUI Matcher adrs/003-audit-logging.md:14-18, 42-51]. ⚠️ Inference: we should record, for each match or merge decision, the inputs, the rule or tier, the score, who reviewed it and the outcome.
- **Personal data in logs.** The SUI Matcher's telemetry has no personal data [SUI Matcher docs/architecture.md:300], but its audit log records searches, which may contain demographic details. ADR 003 doesn't resolve this. We'll face the same question.

#### Gaps and inconsistencies in the SUI Matcher documentation

These are numbered SM1 to SM7, to keep them apart from this draft's own gaps.

- **SM1.** The examples for strategy 5's rules 3 and 4 include the given name and an exact date of birth [SUI Matcher docs/matching-algorithm/rules.md:96-111].
- **SM2.** The "6 months either side" examples don't match that description [SUI Matcher docs/matching-algorithm/rules.md:65, 74, 164].
- **SM3.** The overview and the process diagram disagree on how a result is chosen.
- **SM4.** `processStage` is documented as 0–3, but strategies have up to 9 rules [SUI Matcher docs/architecture.md:208].
- **SM5.** No results are given for any strategy, and there's no test dataset yet [SUI Matcher docs/waysof.md:26-28]. Owen knows of no others [User 2026-12-23].
- **SM6.** Handling of missing optional fields and the "canonicalise" step aren't described [SUI Matcher docs/architecture.md:255].
- **SM7.** The ADR index disagrees with the ADRs on dates and status [SUI Matcher docs/adrs.md:7-10; SUI Matcher adrs/001-initial_approach.md:5; SUI Matcher adrs/002-client_distribution.md:7; SUI Matcher adrs/004-event-client.md:5].

### Owen's lessons from MAIS

Captured from Owen in a grill-me session on 23 December 2026, breadth first [User 2026-12-23]. Owen's knowledge of MAIS is out of date from 1 January 2026, and describes plans, not necessarily what was delivered. The session can be resumed to go deeper (see "Still open" below).

#### How MAIS was designed

- **Decentralised custodians.** Organisations keep their own records. DfE facilitates 3 APIs:

  1. Look up a child's SUI, using PDS, with the NHS number as the SUI.
  2. Discover, from a central store, which organisations ("custodians") hold information about the child.
  3. Ask a custodian for information. The asking party is the **Searcher**, who gives their organisation and a reason that references a UK GDPR lawful basis. A custodian may refuse, but is expected to give a reason, almost certainly with contact details for someone the Searcher can talk to.

  APIs 1 and 2 are hosted centrally, by DfE, the NHS or both. API 3 is hosted by every custodian, and CMS providers would probably build it to a common pattern designed by DfE, as we'll expect them to build to ours.

- **Not decided by 1 January 2026:** whether NHS numbers are shown in the clear or encrypted so that only the central services can decode them, and whether Searchers go to custodians directly or through the centre. For our work, we assume NHS numbers are shown in the clear.
- **Rollout:** first a few local authorities' Children's Social Care services and DfE's central records for children educated in England, then every organisation involved in children's safeguarding in England. We assume Wales will have a similar arrangement, with the details decided later, probably by DfE and the Welsh Government.
- **Domain identifiers stay in their domain.** MAIS expected identifiers such as UPN, `ypid`, OYPID, CYPID and PNCID not to be shared outside their own domain. Only the SUI crosses domains. So anything youth justice sends to MAIS, or in the person-standard format, should carry only the NHS number. This bears on recommendations R1 and R2 in `person-standard-alignment-2026-12-23.md`.

#### What MAIS learned about matching

- **A pilot with Wigan.** By January 2026, MAIS had worked closely with Wigan Metropolitan Borough Council to evaluate match rates and error rates. Owen has no details of the pilot.
- **Match figures.** Owen's notes give these, he thinks from PDS matches for children known to be in the system. They need confirming:

  | Outcome | Share | What happens next |
  | --- | --- | --- |
  | Confident match to a single child | 94·6% | Used without review |
  | Potential match (85–95% confidence) | 3·3% | Not known |
  | Low-confidence match | 0·5% | Not known |
  | Multiple matches | 1·2% | Referred to the NHS National Back-Office (NBO) |
  | No match | 0·4% | Referred to the NBO |

- **The NBO** is the NHS team that specialises in complex data-matching queries.
- **Untested assumption:** potential and low-confidence matches could be resolved manually, offline.
- **Causes.** The Home Office creates duplicate NHS numbers for immigrant children (S11), and non-Latin names are transliterated in different ways (S5).
- **Wrong matches.** Plans weren't well defined, but MAIS was considering correcting the custodian index and telling Searchers who had received information about the wrong child. Our equivalents are gaps 13 and 17.

#### What it means for youth justice

- **Youth justice is expected to join MAIS.** Owen thinks each YJS would probably be a custodian, and YJP a custodian in its own right, though MAIS didn't discuss it.
- **YJSs hold children YJB doesn't know about.** YJB learns of a child only once they're suspected of a serious offence (rape, attempted murder, terrorism, GBH with or without intent, or sexual assault), or once their home YJS considers a custodial sentence likely. So YJP can't hold every child a YJS holds.
- **YJP answers only for what YJB holds.** Each YJS answers Searchers for its own case information.
- **Expect drift.** Searchers should assume that similar records within one domain may have drifted apart, for example between the old YJS, the new YJS and YJP after a transfer. YJP doesn't promise that its copy matches a YJS's copy.
- **Access within youth justice.** YJB and YJSs trust each other more than MAIS organisations do. For now, a YJS that searches YJP gets the identification details in a `CompleteChild`, with no stated reason (gap 9).
- **Legal basis.** The latest update Owen saw, on 25 May 2026, was that the legal basis for using NHS numbers had been approved for "section 11 organisations". Section 11(1)(k) of the Children Act 2004 names "a youth offending team for an area in England", so YJSs in England are covered. YJB and YJP aren't named [`children-act-2004-section-11-2026-12-23.md`]. YJP's own legal basis is gap 22.

#### Still open

- **Action for Owen:** ask DfE for the Wigan pilot results (match rates, error rates, and the main causes of failures, wrong matches and multiple matches), and confirm the source of the figures above.
- **To explore further:** how our matching should handle duplicate NHS numbers and transliterated names; what drift within a domain means for our de-doop step; and whether potential and low-confidence matches really can be resolved offline.

#### Prompts for the write-up

Prompts 1–7 are answered above, as far as Owen's knowledge goes. Prompts 8 and 9 are about YJAF, so they are for YJB, not MAIS:

1. **Answered.** How did MAIS find out that a person already had a record somewhere else, and how often did it happen?
2. **Answered.** What caused most of the duplicates on MAIS: typing errors, name changes, unknown dates of birth, local IDs, or something else?
3. **Answered.** Which identifiers did MAIS trust most for matching, and how often was each missing? Which of them have an equivalent here (PNCID, SUI or NHS number, OYPID)?
4. **Answered.** Did MAIS ever create a record when it found a probable match, or did it always stop and ask? How well did that work?
5. **Answered.** Who reviewed suspected duplicates and decided on merges, and how quickly?
6. **Answered.** Were 2 different people ever wrongly treated as one? What happened, and how was it put right?
7. **Answered.** How were merges and splits shown to users and systems that already held the retired identifier? How might that apply to the retired `ypid` here?
8. For YJB: what does YJAF's duplicate handling do today, such as the duplicate view, alias links, and merging and splitting cases? Should the new platform keep it?
9. For YJB: what data quality should we expect in the data the store starts from?

## Concerns already raised

At the walkthrough on 11 December 2026:

- A participant asked what happens when search finds no match, "but there is a match" [Walkthrough 2026-12-11, 10:04]. Owen said that the create step would include de-duplication, to be worked out in implementation [Walkthrough 2026-12-11, 10:12].
- A participant pointed out that the platform won't start with every child in the sector, so it can't know about every child [Walkthrough 2026-12-11, 10:33, 12:54]. Owen explained that the store starts from YJB's current data and anything received since, so the first local authority to raise a child creates them [Walkthrough 2026-12-11, 10:53–11:02, 12:58–13:35]. Owen also said there "shouldn't be multiple in Yjaf right now" [Walkthrough 2026-12-11, 12:58], although YJAF's data does contain duplicates (gap 20 and prompt 9 in "Lessons from MAIS").
- Another participant noted that search returns an array, so if a child has more than one AssetPlus record ("which we hope don't exist, but we know sometimes do"), the user sees every possible match [Walkthrough 2026-12-11, 12:28–12:50].
- A participant said they hadn't fully understood how duplication is prevented, and asked to discuss it separately [Walkthrough 2026-12-11, 18:02]. This draft could support that discussion.

## Gaps, inconsistencies and open questions

1. **No matching rules.** No source defines how to match a child between systems [current-process.md §6 item 7; AP02 L870 YY014; proposed-transfer-api.yaml `/children/{ypid}/duplicate-reports`]. Which fields, which tolerances, and what counts as a strong or probable match all need deciding (options A and B).
2. **The de-doop outcome isn't defined.** The diagram shows only "200 ypid" after the de-doop note [data-sync-sequence.md step 4], and `createChild` defines no response for a likely duplicate [swagger.yaml `createChild`]. The UI summary for step 2 also doesn't show what a match looks like [data-sync-ui-summaries.md gap 2].
3. **`createChild` has no `Idempotency-Key`.** A retried create can make a duplicate (S9) [swagger.yaml `createChild`, `createStage`].
4. **No way to correct a child's details.** There's no route to update a child's name, date of birth, address or identifiers; a separate `PUT` was considered and struck out [todo.md L9]. So a typo at creation can't be fixed, and identifiers learned later (such as a PNCID) can't be added, which makes later matching worse.
5. **Search may use identifiers that the diagram doesn't send.** Step 1 sends only name, date of birth and postcode [data-sync-sequence.md step 1], but the YJS must already hold at least one identifier to create the child at step 3 [swagger.yaml `MinimalChild`]. Sending it at step 1 too would make the search stronger.
6. **Search response types disagree.** `findChildren` and `searchChildren` both return arrays of `CompleteChild`, but `searchChildren` says it returns `MinimalChild` objects [swagger.yaml `findChildren`, `searchChildren`]. Both say "a new child will give a different response", and `searchChildren` mentions "201 Created" — but a search shouldn't create anything. This needs clarifying.
7. **OYPID format disagrees.** `swagger.yaml` calls the suffix a "2-letter YJS code" in one place and a "local authority code" in its examples, with an optional `-LAC` [swagger.yaml `info`]. The v12 schema's `OYPIDType` documents the CYPID, the 2-character YJS code and the date it was generated, as `YYYYMMDD`, but enforces only a maximum length of 80 [SimpleTypes L1205–1212]. What the "YJS 2-letter code" is remains an open question [session-context.md outstanding item 2; api-scope-and-options.md Q16]. Matching on OYPID needs one format.
8. **PNCID check letter disagrees.** `swagger.yaml` says the last character is a letter [swagger.yaml `info`], but the v12 schema excludes I, O and S [SimpleTypes L1243–1247]. A stricter check would catch some typing errors.
9. **Who may see search results isn't defined.** Access control for each child isn't defined in any source [assetplus-api-design summary, "Open questions and gaps"]. Typo-tolerant search (option A2) would show practitioners more children, so this matters more. **Partly answered:** for now, a YJS that searches YJP gets the identification details in a `CompleteChild`, with no stated reason, because YJB and YJSs trust each other more than MAIS organisations do [User 2026-12-23]. Still open: whether search results include AssetPlus Stage information, and whether to adopt MAIS's reason-and-refusal model later.
10. **Approximate dates of birth.** `DateOfBirth.date` is required whenever `DateOfBirth` is given, even when `DateOfBirthAccuracy` says the day or month is unknown [swagger.yaml `DateOfBirth`]. Matching needs to ignore the placeholder parts. The v12 schema requires a full date of birth whenever a Stage includes the young person's details [AssessmentTransfer L297, L2209], and has no way to mark it as estimated. But `MinimalChild.DateOfBirth` may be null [swagger.yaml `MinimalChild`].
11. **No postcode means no address.** `Address` requires `line1`, `city` and `postcode` [swagger.yaml `Address`], so a child with no known address can't send a partial one, such as a town alone.
12. **Episode renumbering clashes with never rewriting Stages.** YY014 asks for episodes to be renumbered on merge [AP02 L870 YY014], but stored Stages are never migrated [User 2026-11-23 Q30]. ⚠️ Q30 was decided for schema versions; that it also rules out renumbering is inferred. Which wins?
13. **No way to undo a wrong merge.** The merge route has no reverse [proposed-transfer-api.yaml `/children/{ypid}/merges`]; see options D4 and D5.
14. **2 partial Stages after a merge.** If the same organisation had a partial Stage on each record, does the one-partial-Stage rule [AP02 L520 GE034] apply? The YJS-merge decision [User 2026-11-23 Q48] suggests both carry on, but this hasn't been decided for children.
15. **The `MinimalChild` inside merged Stages.** Does the platform update the `ypid` in each Stage's `child` [swagger.yaml `Stage`], or accept the retired `ypid` as matching the surviving one?
16. **What else moves on a merge.** Pending reviews, transfers, placement requests, attachments and webhook subscriptions tied to the retired `ypid` aren't covered.
17. **Who is told about a merge.** `duplicate_report.resolved` goes to subscribers [proposed-transfer-api.yaml `/subscriptions`], but other CMSs holding the retired `ypid` find out only from the next `308`. Webhooks are only hints, and the polled inboxes are the source of truth (option C3 in `api-scope-and-options.md`) [User 2026-11-23 Q38; proposed-transfer-api.yaml `/subscriptions`], but no inbox covers merges. Should every organisation with Stages on either record be told?
18. **Merge and report routes aren't under `/assetplus`.** Whether `/merges` and `/duplicate-reports` move under `/children/{ypid}/assetplus` is outstanding [session-context.md outstanding item 7].
19. **Duplicate-report reason codes aren't defined.** No source gives the list [proposed-transfer-api.yaml `/reference-data/{list}`].
20. **Duplicates in the data the store starts from.** How YJAF's existing duplicates and aliases are handled is an open question in the YJP high-level design work [HLD workstream `open-questions.md` Q16]. ⚠️ Inferred: matching and merging will need to run over that data before or soon after go-live.
21. **The v12 schema carries no SUI or NHS number.** No v12 XSD has an element for either. `OYPID` is mandatory [AssessmentTransfer L2179] and `PNC_Number` optional [AssessmentTransfer L2194]. So a CMS using the AP06 adapter can't supply a SUI, and an estimated date of birth loses its accuracy flag (S6, gap 10). This weakens option A3 and bears on prompt 3 in "Lessons from MAIS".
22. **YJP's legal basis for NHS numbers.** The legal basis for using NHS numbers was approved for "section 11 organisations" by 25 May 2026 [User 2026-12-23]. Section 11(1) of the Children Act 2004 names YJSs in England, as "a youth offending team for an area in England", but not YJB or YJP, and it covers England only [`children-act-2004-section-11-2026-12-23.md`]. Whether YJP can hold and trace NHS numbers in its own right, or only on the YJSs' behalf, is open for YJB and MoJ to resolve [User 2026-12-23]. It affects option A3 and any use of NHS numbers in matching.

## Sources

- **swagger.yaml:** `apps/api/docs/prototype/swagger.yaml`, cited by `operationId` or component name.
- **proposed-transfer-api.yaml:** `claude-exploration/proposed-transfer-api.yaml`, cited by path or component name. Its routes have no `operationId`s.
- **data-sync-sequence.md:** the sequence diagram, cited by step number.
- **data-sync-ui-summaries.md:** the UI summaries draft, cited by gap number.
- **current-process.md, api-scope-and-options.md, session-context.md, documents-list.md:** in `claude-exploration/`.
- **assetplus-api-design summary:** `claude-exploration/.grill-me/assetplus-api-design-20261123T1315-summary.md`. Decisions from it are cited as `[User 2026-11-23 Qn]`.
- **todo.md:** `apps/api/docs/prototype/todo.md`.
- **AP02, AP06, AssessmentTransfer, SimpleTypes:** restricted documents, cited by line, as in `documents-list.md`.
- **Walkthrough 2026-12-11:** the transcript of the "Draft AssetPlus API improvements walkthrough" meeting on 11 December 2026, in `restricted-documents/`, cited by timestamp. Participants other than Owen aren't named here.
- **HLD workstream:** the AI-assisted YJP high-level design (HLD) workstream, used for context on YJAF, and cited by document and section. Its statements about YJAF's code are second-hand, from its own code analysis.
- **SUI Matcher:** the documentation of the SUI Matcher, MAIS's matching work, at `/Users/owen.blacker/Projects/other/SUI_Matcher/documentation/`, cited by path from that folder and line number. 18 of its 31 files were read on 23 December 2026: the matching, architecture, reconciliation, client and ADR pages. The runbooks, deployment notes, images and packaging files weren't read, because they don't cover matching. No file had a classification marking. Its sample data isn't repeated here.
- **children-act-2004-section-11-2026-12-23.md:** a copy of the list in section 11(1) of the Children Act 2004, downloaded from legislation.gov.uk on 23 December 2026.
- **person-standard-alignment-2026-12-23.md:** the report comparing the proposed API with the draft Person Data Standard, cited by recommendation number.
- **User 2026-12-23 (grill-me):** Owen's answers in the MAIS grill-me session, summarised in `.grill-me/mais-lessons-for-child-matching-20261223T1440-summary.md` (git-ignored).
- **RFC 9110 §9.3.3:** HTTP semantics for `POST`, checked against the published text on 23 December 2026.
