# Person Data Standard alignment: prioritised tasks

| Item | Detail |
| --- | --- |
| **Repository** | yjb-platform |
| **Commit** | `5088570` on `api-footprint-prototypes` |
| **Date** | 2026-12-23 (the file name carries 24 December 2026, as requested in the brief) |
| **Scope** | Turns the misalignments M1–M17, recommendations R1–R11 and the standard's gaps in `person-standard-alignment-2026-12-23.md` into tasks, and applies the constraints given on 23 December 2026. Locations in `swagger.yaml` and `proposed-transfer-api.yaml` were checked at this commit. Left out: re-checking the standard itself (no network access) and the report's citations of the v12 XSDs |
| **Effort** | default (xhigh) |
| **Author** | code-analyst |

Written for Owen Blacker, who hasn't read the report yet. The report, `person-standard-alignment-2026-12-23.md`, has a recommendations table with a priority for each row, but no task list, so this file adds one. The analysis-report template is adapted: the findings are the places where the report's recommendations need adjusting, and the recommendations are the tasks.

> ⚠️ Speculation: the tasks, their sizes, priorities and dependencies, and the suggested patch names are Claude's proposals. They don't come from a source, except where cited.

## Update of 24 December 2026

Owen answered Q1–Q9 on 24 December 2026 [User 2026-12-24; report "Questions for Owen"]. This list keeps its numbering and order; the "Status" columns in the summary and question tables show what changed. In short:

- **Ready to start:** T4 and T5 (Q2, Q4) and T8 (Q1).
- **On hold:** T10, T17 and T19, because YJP will neither supply nor consume `Person` records for now (Q3).
- **Dropped:** T16, because the latest completed Stage wins and there will be no person-level update (Q8). ⚠️ This leaves duplicates draft gap 4, that a child's details can't be corrected, open.
- **Drafted:** T12, as `person-standard-feedback-for-mais-2026-12-24.md`, for Owen to share with his MAIS contacts. It leaves out the date-of-birth accuracy encoding, which Owen expects to align with MAIS, and G28.
- **Done:** T7, as `api-patch-010-uprn-usrn-strings.patch`, which Owen applied on 24 December 2026 [User 2026-12-24]. Ordnance Survey gives the UPRN as an integer of size 12 and the USRN as size 8 [OS AddressBase, Address; OS AddressBase Premium, Street (Type 11 Record)], which settles the pattern lengths without waiting for T3. A UPRN may have leading zeros, but a USRN never does [User 2026-12-24]. The OS Places API takes `uprn` as an integer, so a padded and an unpadded UPRN are the same [OS Places API, UPRN; User 2026-12-24].
- **Partly done:** T3. The standard was read in full at `8719d35` on 24 December 2026, and G1–G27 hold, with one correction: the README does give an effective date [README.md L7], so G18's "no date" means no date by which systems must conform. Checking for a newer version and the outside facts is still to do.
- **Passed to YJB:** the identifier-system registers (Q2) and the v12 `Sex` codes (Q5), as Q28 and Q29 in `api-scope-and-options.md`.
- **Still unconfirmed:** F3's rule that an export carries only the NHS number is Claude's inference from "only the SUI crosses domains", not something Owen said. It matters less while there are no exports (Q3).
- **For the risk log:** treating the SUI as the NHS number now, as MAIS did (Q4).

## Executive summary

This list turns the report's 17 misalignments, 11 recommendations and the standard's gaps that affect us into 19 tasks: 9 to do now, 7 before the standard comes into force and 3 for later, and every misalignment has at least one task. Owen's constraint of 23 December 2026 changes 3 recommendations: the youth justice identifiers in R1 stay inside youth justice, an export under R2 carries only the NHS number (so a child without one can't be exported as a conformant `Person`), and the person URI in R4 contains the `ypid`, so it mustn't be exported either [User 2026-12-23]. Two answers gate most of the NHS-number work: whether YJP has its own legal basis to hold and trace NHS numbers, which is open for YJB and MoJ, and what the v12 sex codes mean, which only YJB can say. The API also already accepts a SUI in a querystring, before that legal basis is settled. Start with T1–T5: send those 2 questions, verify the report's second-hand facts about the standard, decide the identifier systems and the cross-domain rule, and patch `IdentifierArray` to key identifiers by system.

## Metrics

| Metric | Value | Source (command or file) |
| --- | --- | --- |
| Misalignments in the report | 17 (M1–M17): 3 high, 9 medium, 5 low | `grep -c '^### M[0-9]'` on the report; its "Metrics" table |
| Recommendations in the report | 11 (R1–R11) | `grep -c '^. R[0-9]'` on the report |
| Gaps in the standard listed in the report | 27 (G1–G27); this list adds G28 | `grep -c '^. G[0-9]'` on the report |
| Questions for Owen in the report | 9 (Q1–Q9) | `grep -c '^- [*][*]Q[0-9]'` on the report |
| Tasks in this list | 19: 9 now, 7 before the standard comes into force, 3 later | This file |
| Misalignments with at least one task | 17 of 17 | "Coverage of misalignments" below |
| Lists served by `/reference-data/{list}` | 10, none for gender, sex or ethnicity | proposed-transfer-api.yaml `paths./reference-data/{list}` |
| Hits for `UPN` (whole word) and "unique pupil" in `swagger.yaml`, `proposed-transfer-api.yaml` and the v12 XSDs | 0 | `grep -rn -w 'UPN'` and `grep -rn -i 'unique pupil'` |
| Changes to `swagger.yaml` and `proposed-transfer-api.yaml` since the report's commit, `958a6c9` | None | `git diff --stat 958a6c9 HEAD -- …` gives no output |

Neither spec has changed since the report was written, so its citations of them still hold. No line counts were needed, so neither `cloc` (not installed) nor its `xargs wc -l` fallback was used.

## Findings: where the report's recommendations need adjusting

Severity uses the report's adapted scale [report "Basis of the comparison"], with one addition: sharing a domain identifier beyond youth justice counts as high.

### F1. The identifiers in R1 must stay inside youth justice

- **Severity:** high
- **Category:** security
- **Evidence:** R1 and M1 option O1 define YJB system URIs for `ypid`, OYPID, CYPID and PNCID, and return `ypid` in the identifier array [report M1 O1, R1]. MAIS expected domain identifiers such as UPN, `ypid`, OYPID, CYPID and PNCID not to be shared beyond their own domain, and only the SUI, the NHS number, crosses domains [User 2026-12-23; duplicates draft "How MAIS was designed"].
- **Impact:** R1 is fine within youth justice, between CMSs, YJSs and YJP. But if the register were treated as a cross-agency scheme, or the identifier array were copied into an export, youth justice identifiers would leave their domain. ⚠️ Inferred: the half of Q2 that asks whether MAIS has a register is probably moot for these identifiers.
- **Adjustment:** T4 records the rule, T5 states it in the spec and T10 applies it to exports.

### F2. Links built from a `ypid` would carry it out of youth justice

- **Severity:** high
- **Category:** security
- **Evidence:** R4 makes `/children/{ypid}` the canonical reference to a child [report R4, M5 O1]. M5 option O2 builds a URI from the `ypid` system URI and value, M11 option O1 puts the person URI in an exported `matchedPersonRef`, and M10 option O2 gives connected people URIs under `/children/{ypid}/` [report M5, M10, M11]. The report's G27 already warns that links built from identifiers expose them.
- **Impact:** ⚠️ Inferred: each of these, once exported, would put a `ypid` in a person-standard record, against the constraint in F1. M11 option O1 would also tell an outside party that 2 `ypid`s are the same child. R4 is still right for use inside youth justice.
- **Adjustment:** T10 leaves such links out of exports, and T11, T18 and T19 note the limit.

### F3. An export carries only the NHS number, so a child without one can't conform

- **Severity:** medium, because it affects only the rare child with no NHS number
- **Category:** architecture
- **Evidence:** the standard's `Identifier` is `1..*` [report M1, "Field-by-field mapping"]. Anything youth justice sends to MAIS, or in the person-standard format, should carry only the NHS number [User 2026-12-23]. It's very unlikely that a child reaching youth justice has no NHS number, but we mustn't assume every child has one [User 2026-12-23; duplicates draft "If we hold NHS numbers later"]. R2's export rules say nothing about identifiers [report R2, M2 O1].
- **Impact:** R2 needs a first rule: send only the NHS number, and never fill `Identifier` with a youth justice identifier. A child with no NHS number can't be exported as a conformant `Person`. R2 is rated High, but nothing can be exported until YJP may hold NHS numbers (F4), so the full rules move to T10, before the standard comes into force, and the core rule goes into T4 now.
- **Adjustment:** T4 and T10.

### F4. The API already accepts a SUI before YJP's legal basis for NHS numbers is settled

- **Severity:** medium
- **Category:** security
- **Evidence:** `findChildren` takes `sui` as a query parameter, and its list of fields that mustn't go in the querystring names only `family_name`, `given_names`, `date_of_birth` and `postcode` [swagger.yaml `findChildren`]. `searchChildren` and `MinimalChild.Identifier` also accept a SUI, which "is likely to be a child's NHS Number" [swagger.yaml `searchChildren`, `MinimalChild`, `info.description`], and MAIS used the NHS number as the SUI [duplicates draft "How MAIS was designed"]. YJSs in England are section 11 bodies under the Children Act 2004, but YJB isn't named, and YJP's own legal basis to hold and trace NHS numbers is an open question for YJB and MoJ [User 2026-12-23; `children-act-2004-section-11-2026-12-23.md` L44–47; duplicates draft gap 22].
- **Impact:** ⚠️ Inferred: a CMS could send NHS numbers to YJP today, in URLs that may be logged, before anyone has confirmed that YJP may hold them. R1's "accept the NHS number" has the same dependency. Q4 is partly answered, because MAIS treated the SUI as the NHS number.
- **Adjustment:** T1 asks the question, T5 words the SUI as conditional, and T6 keeps identifiers out of URLs.

### F5. The facts about the standard are second-hand and 7 months old

- **Severity:** medium
- **Category:** maintainability
- **Evidence:** every fact about the standard came through a reader agent's summary of commit `8719d35`, dated 13 May 2026, not from the standard itself [report "Basis of the comparison", "Needs manual validation"]. R2 pins our export rules to that commit, and R11 sends feedback based on it [report R2, R11].
- **Impact:** ⚠️ Speculation: the standard may have moved on since May 2026. Pinning to it, or sending feedback on gaps that are already fixed, would waste effort and credibility.
- **Adjustment:** T3 comes before T8, T10 and T12.

### F6. `/reference-data/{list}` has no lists for gender, sex or ethnicity yet

- **Severity:** low
- **Category:** maintainability
- **Evidence:** the `list` path parameter allows 10 values, from `transfer-rejection-reasons` to `organisation-types`, none of them a person code list [proposed-transfer-api.yaml `paths./reference-data/{list}`]. R3 proposes serving the sex, gender and ethnicity code lists there [report R3, M3 O1].
- **Impact:** R3 needs 3 new list names as well as the labels. It's small, but easy to miss.
- **Adjustment:** T9.

## Recommendations: the task list

Tasks are ordered by priority, then by dependency, so that every task comes after the tasks it depends on:

- **Now:** blocks other tasks, stops wrong data entering the platform, or changes the API while it's still cheap to change.
- **Before the standard comes into force:** needed to export or exchange a conformant `Person`. The standard has no date for coming into force [report G18], so treat these as the next round.
- **Later:** waits for the standard to settle, or for a design decision outside this work.
- **Sizes:** S is a question, or a patch to 1 or 2 components. M is a patch across several components, or a note that needs decisions. L is a new route with storage and history.

### Summary

| Task | Title | Priority | Size | Depends on | Answer first | Status (24 December 2026) |
| --- | --- | --- | --- | --- | --- | --- |
| T1 | Ask YJB and MoJ about YJP's legal basis for NHS numbers | Now | S | None | None | Open |
| T2 | Ask YJB what the v12 sex and ethnicity values mean | Now | S | None | Q5 | Waiting for YJB: who can confirm isn't known (Q5; api-scope Q29) |
| T3 | Verify the report's facts, and check for a newer version of the standard | Now | M | None | None | Partly done: standard checked at `8719d35`; newer version and outside facts still to check |
| T4 | Decide the identifier systems, their owner and the cross-domain rule | Now | S | None | Q2, Q4 | Ready: Q2 (YJB to publish registers) and Q4 (SUI as NHS number) answered |
| T5 | Key identifiers by system in `IdentifierArray` | Now | M | T4 | Q2, Q4 | Ready once T4 is done |
| T6 | Keep identifiers, especially NHS numbers, out of URLs | Now | M | T5 | None | Open |
| T7 | Fix the `UPRN` and `USRN` types | Now | S | T3 | None | Done: `api-patch-010-uprn-usrn-strings.patch`, applied on 24 December 2026 |
| T8 | Pin the standard's version in the spec | Now | S | T3 | Q1 | Ready: Q1 answered (0.3 at `8719d35`) |
| T9 | Publish the sex, gender and ethnicity code lists, and the v12 mapping | Now | M | T2, T3 | Q5 | Waiting for YJB (T2) |
| T10 | Write export rules for a conformant `Person` | Before in force | M | T1, T3, T4, T5, T8, T9 | Q3, Q6 | On hold: no `Person` exports for now (Q3) |
| T11 | Add a person resource for use inside youth justice | Before in force | M | T5 | None | Open |
| T12 | Send feedback to the standard's maintainers | Before in force | S | T3 | Q9 | Drafted: `person-standard-feedback-for-mais-2026-12-24.md` |
| T13 | Names: several preferred names, `use` and aliases | Before in force | S | None | None | Open |
| T14 | Addresses: several, with use, period and "no fixed abode" | Before in force | M | T7 | None | Open |
| T15 | Hold people as structured values, not strings | Before in force | M | None | None | Open |
| T16 | Add a person-level update with history | Before in force | L | T5, T11, T13, T14 | Q8 | Dropped: the latest completed Stage wins (Q8) |
| T17 | Add an optional `Deceased` | Later | S | T10 | Q3 | On hold (Q3) |
| T18 | Map connected people when drafting `Stage.data` | Later | M | T15 | Q7 | Approach confirmed: inside Stage data (Q7) |
| T19 | Decide on a JSON-LD export form | Later | M | T10, T11 | Q3 | On hold (Q3) |

### Tasks to do now

#### T1. Ask YJB and MoJ about YJP's legal basis for NHS numbers

- **What to do:** ask YJB and MoJ whether YJP may hold NHS numbers, and trace or validate them through PDS, in its own right or only on the YJSs' behalf. The approval Owen last saw covers "section 11 organisations"; section 11(1)(k) of the Children Act 2004 names "a youth offending team for an area in England", but not YJB, and the section covers England only [User 2026-12-23; `children-act-2004-section-11-2026-12-23.md` L28, L44–47]. Also ask whether accepting a SUI from a CMS, which the API already allows (F4), counts as holding one.
- **Addresses:** M1; R1 (the NHS-number part); duplicates draft gap 22.
- **Where:** a question to YJB and MoJ. It's already recorded as an open gap [duplicates draft gap 22], so the task is to send it and record the answer.
- **Size and timing:** S, now, with no dependencies and no questions to answer first.
- **Note:** ⚠️ Speculation: until this is answered, treat every NHS-number change in this list as groundwork, a slot in the schema, not a commitment to hold the number.

#### T2. Ask YJB what the v12 sex and ethnicity values mean

- **What to do:** ask YJB what v12 `Sex` codes `0` and `9` mean, and whether `Sex` records stated gender or phenotypic sex [report M3]. Ask how each of the 19 v12 ethnicity labels, including "Information not obtainable", maps to the ONS 2021 codes in `EthnicCode` [report M7]. Offer the report's mapping as a starting point: v12 `0` and `9` both to `"X"` [report M3 O1].
- **Addresses:** M3, M7; R3 (the mapping half); G8.
- **Where:** a question to YJB.
- **Size and timing:** S, now, with no dependencies; answer Q5 (who at YJB can confirm) first.

#### T3. Verify the report's facts, and check for a newer version of the standard

- **What to do:** check the report's facts about the standard against the standard itself at commit `8719d35`, and see whether a later version exists (F5). Then check the outside facts in the report's "Needs manual validation" list: the NHS stated gender and phenotypic sex codes, the ONS order and `-8`, `format: float16` in OpenAPI 3.0, the length of a UPRN and USRN, and the FHIR date accuracy extension. If the standard has moved on, decide whether to re-run the comparison before T8, T10 and T12.
- **Addresses:** the factual basis of M2, M3, M7, M12, M13 and M17, and of G1–G27; R2 (the version pin) and R11.
- **Where:** no change to the specs. It needs network access, which this agent didn't have. Record the results in a short note in `claude-exploration/`, or as corrections to the report.
- **Size and timing:** M, now, with no dependencies and no questions to answer first.

#### T4. Decide the identifier systems, their owner and the cross-domain rule

- **What to do:** decide the system URIs for `ypid`, OYPID, CYPID and PNCID, and who owns them [report M1 O1, Q2]. Model the SUI as the NHS number, under `https://fhir.nhs.uk/Id/nhs-number`, since MAIS used the NHS number as the SUI [duplicates draft "How MAIS was designed"]. Record the cross-domain rule with it: the youth justice URIs are for use inside youth justice only, and anything sent to MAIS or in the person-standard format carries only the NHS number [User 2026-12-23].
- **Addresses:** M1; R1, adjusted as in F1; G15; and the proposed G28 (see T12).
- **Where:** a decision note in `claude-exploration/` or in `session-context.md`, and a question to YJB about ownership.
- **Size and timing:** S, now, with no dependencies; answer Q2 and Q4 first.
- **Note:** Q4 stays open only to confirm that the arrangements under the Children's Wellbeing and Schools Act 2026 didn't choose something else, because Owen's knowledge of MAIS is out of date from 1 January 2026 [duplicates draft "Owen's lessons from MAIS"]. ⚠️ Speculation: the PNCID belongs to policing, so YJB may not be the right owner of its URI, or one may already exist; Q2 should cover it.

#### T5. Key identifiers by system in `IdentifierArray`

- **What to do:** change the identifier model as R1 proposes, with the adjustments from F1 and F4:
  - In `IdentifierArray`, require `system` and `value`, and keep `identifierType` as an optional label [report M1 O1].
  - Return `ypid` in `Identifier` as well as in `MinimalChild.properties.ypid` [report R1].
  - Describe the SUI as the NHS number and keep it optional, because we mustn't assume every child has one [User 2026-12-23]. Until T1 is answered, word its acceptance as conditional.
  - Say that `ypid`, OYPID, CYPID and PNCID aren't for use outside youth justice [User 2026-12-23].
  - ⚠️ Speculation: add an optional status and "replaced by" as our own extension, for retired `ypid`s and superseded NHS numbers (G22), as the duplicates draft's groundwork suggests [duplicates draft "If we hold NHS numbers later"].
- **Addresses:** M1; R1; G15, G22.
- **Where:** a new patch in `claude-exploration/` (the next free number is 010), against `swagger.yaml` `IdentifierArray`, `MinimalChild.properties.Identifier`, `MinimalChild.properties.ypid`, the `MinimalChild` description and the SUI item in `info.description`.
- **Size and timing:** M, now, after T4; answer Q2 and Q4 first.

#### T6. Keep identifiers, especially NHS numbers, out of URLs

- **What to do:** replace the named `oypid`, `sui` and `pncid` search parameters with a generic identifier search, a system and a value, sent in the body or `X-Parameters` like other personal data [report M1]. If that has to wait, at least add `sui` to the fields that `findChildren` refuses in the querystring (F4) [swagger.yaml `findChildren`]. Say in the `getChild` description, which says future versions "might additionally accept other identifiers", that NHS numbers will never be accepted in the `{ypid}` path [swagger.yaml `getChild`; report M1].
- **Addresses:** M1 (search); the search advice that goes with R1 [report M1]; G27.
- **Where:** a new patch, or the T5 patch, against `findChildren`, `searchChildren`, `getChild` and the comment in `Ypid`.
- **Size and timing:** M (S for the minimum), now, after T5, with no questions to answer first.

#### T7. Fix the `UPRN` and `USRN` types

- **What to do:** change `UPRN` and `USRN` from `type: number` with `format: float16` to strings of digits with a pattern, because they're identifiers, not quantities [report M12 O1; swagger.yaml `Address`]. Set the pattern's length once T3 confirms how many digits each can have.
- **Addresses:** M12; R5 (the fix; the report to the maintainers is in T12); G9.
- **Where:** a new patch against `swagger.yaml` `Address`.
- **Size and timing:** S, now, after T3 for the pattern length only, with no questions to answer first.

#### T8. Pin the standard's version in the spec

- **What to do:** name the standard's version and commit in the `MinimalChild` and `CompleteChild` descriptions, which today claim alignment without naming a version [report M17 O1]. Say that the person objects borrow the standard's vocabulary, and link to a mapping table such as the report's [report M14 O1]. Use the version that Q1 and T3 settle.
- **Addresses:** M17, M14 (option O1); R2 (the version pin); G1, G2.
- **Where:** a new patch against the `MinimalChild` and `CompleteChild` descriptions.
- **Size and timing:** S, now, after T3; answer Q1 first.

#### T9. Publish the sex, gender and ethnicity code lists, and the v12 mapping

- **What to do:** add lists for stated gender, phenotypic sex and ethnicity to `/reference-data/{list}` (F6). In `CompleteChild`, name the exact ONS table and version, give each `EthnicCode` value its label, and decide whether codes are numbers or strings [report M7 O1, O2]. Record the v12 mapping agreed in T2, so that the AP06 adapter is built to it.
- **Addresses:** M3, M7; R3; G8.
- **Where:** `proposed-transfer-api.yaml` `paths./reference-data/{list}`; `swagger.yaml` `CompleteChild` (`Gender`, `SexCode` and `EthnicCode`); and the mapping in a new note in `claude-exploration/`.
- **Size and timing:** M, now, because it must be settled before any adapter is built [report M3 O1]; after T2 and T3; answer Q5 first.

### Tasks to do before the standard comes into force

#### T10. Write export rules for a conformant `Person`

- **What to do:** write the rules for exporting a child as a `Person`, pinned to the version from T8 [report R2], with these rules first:
  - **Identifiers:** send only the NHS number. Never send `ypid`, OYPID, CYPID, PNCID or any other domain identifier, such as a UPN [User 2026-12-23].
  - **No NHS number:** `Identifier` is `1..*`, so the child can't be exported as a conformant `Person`. Withhold or flag the record, and never fill the gap with a youth justice identifier. Expect this to be rare [User 2026-12-23].
  - **Links:** never send a URI that contains a `ypid`, in `matchedPersonRef`, `RelatedPerson.ref` or anywhere else (F2). Leave links out unless an opaque reference is defined, and don't export retired records.
  - **Facts we don't hold:** use a "not known" code where the list has one (`Gender` `"X"`), leave out what can't be filled, and never default a fact, such as `deceasedStatus: false` [report M2 O1, M9]. ⚠️ Speculation, as in the report: send a null date of birth as a `DateOfBirth` with `accuracyIndicator` `UUU` and no `date` [report M13 O1].
  - **Current values:** say which values win when the child record and the latest Stage disagree [report M4].
  - **What YJP vouches for:** YJP answers only for what YJB holds, and Searchers should assume that similar records within youth justice may have drifted apart [duplicates draft "What it means for youth justice"].
  - **Testing:** the standard has no machine-validatable schema [report G17], so write our own conformance check.
- **Addresses:** M1, M2, M4, M5, M9, M11, M13, M17; R2, adjusted as in F2 and F3; G3, G4, G5, G17, G20, G23, G25, G27, G28.
- **Where:** a new note in `claude-exploration/`, later linked from the `MinimalChild` description.
- **Size and timing:** M, before the standard comes into force, after T1, T3, T4, T5, T8 and T9; answer Q3 and Q6 first.
- **Note:** the report rates R2 High; the core identifier rule is recorded now in T4, and the rest waits for T1 (F3). Q3 is partly informed: Owen thinks YJP would be a MAIS custodian in its own right, though MAIS didn't discuss it [duplicates draft "What it means for youth justice"].

#### T11. Add a person resource for use inside youth justice

- **What to do:** add `GET /children/{ypid}`, returning the child's person details without Stages, as the canonical reference to a child inside youth justice [report M5 O1, R4]. Add the `308 Permanent Redirect` for a retired `ypid`, which is decided but not yet in `swagger.yaml` [report M5]. The URI contains the `ypid`, so it must never appear in an export (F2, T10).
- **Addresses:** M5, M11; R4, adjusted as in F2; G12, G27.
- **Where:** a new patch against `swagger.yaml`: a new path and operation, and the `getChild` description. Who may read it is still open [duplicates draft gap 9].
- **Size and timing:** M, before the standard comes into force, after T5, with no questions to answer first.

#### T12. Send feedback to the standard's maintainers

- **What to do:** send the maintainers our date-accuracy encoding and the gaps that affect us [report R11]. Lead with plain errors and gaps that block a conformant record: Float16 (G9), no "not known" guidance (G20), no way to say "no fixed abode" (G25), no aliases (G21), date-of-birth requiredness (G5, G23) and the disagreements between files (G1–G4, G6, G7). Then send G8, G10–G12, G14–G18, G22, G24, G26 and G27, with G13 and G19 as minor points.
- **New gap:** add G28. ⚠️ Inferred: the standard doesn't say which identifiers may cross domains, or how to send a person who has no NHS number, although MAIS expected only the SUI to cross [User 2026-12-23; report G15].
- **Addresses:** M12, M13, and the standard's side of most other misalignments; R5 (the report of the error) and R11; G1–G28.
- **Where:** feedback to the standard's authors, through Owen's MAIS contacts if Q9 says so.
- **Size and timing:** S, before the standard comes into force, and the earlier the better while it's a draft; after T3; answer Q9 first.

#### T13. Names: several preferred names, `use` and aliases

- **What to do:** rename `preferredName` to `preferredNames`, an array, and add an optional `use`, as in the standard; keep `familyName` a string until the standard settles G6 [report M8 O1]. Add other names and aliases, each with a type and optional dates, outside `Name` as our own extension. Give the search fields the same names as `Name`, or document the mapping [report M8 O1, M14].
- **Addresses:** M8, M14; R7; G6, G21.
- **Where:** a new patch against `Name`, the `searchChildren` request body, `familyNameHeaderParameter` and `givenNamesHeaderParameter`.
- **Size and timing:** S, before the standard comes into force, with no dependencies and no questions to answer first.
- **Note:** ⚠️ Speculation: it renames a property, so it's cheapest before CMS suppliers build against the spec. Name changes and other names are also a known cause of duplicates [duplicates draft S5].

#### T14. Addresses: several, with use, period and "no fixed abode"

- **What to do:** make `MinimalChild.Address` an array, and add an optional `use` with the FHIR address-use codes and an optional period as our own extension [report M6 O1]. Record "no fixed abode" on the child, not as a placeholder address. ⚠️ Speculation: define a postcode normalisation rule for matching, since neither we nor the standard has one [report G26].
- **Addresses:** M6; R8; G3, G14, G25, G26.
- **Where:** a new patch against `Address` and `MinimalChild.properties.Address`, with a new property on the child for "no fixed abode".
- **Size and timing:** M, before the standard comes into force, after T7, which changes the same schema; no questions to answer first.

#### T15. Hold people as structured values, not strings

- **What to do:** hold people as structured values, such as a user ID from the token, a display name and an OU code, so that they can become references once the standard defines `Professional` [report M15 O1]. This covers `Stage.owner` and `Countersignature`, and in the transfer API `StageHistoryEvent.by`, `Transfer.requested_by` and `DuplicateReport.reported_by` [report M15].
- **Addresses:** M15; R10 (the structured-values part); G12.
- **Where:** a new patch against `swagger.yaml` `Stage` and `Countersignature`, and a change to `proposed-transfer-api.yaml` `StageHistoryEvent`, `Transfer` and `DuplicateReport`.
- **Size and timing:** M, before the standard comes into force, with no dependencies and no questions to answer first.
- **Note:** ⚠️ Speculation: M15 is low severity, but turning strings into objects later would break clients, so it's placed here, not under "later".

#### T16. Add a person-level update with history

- **What to do:** add a person-level update, such as `PATCH` with `If-Match` on the T11 resource, as the Stage routes already work [report M4 O1, R6]. Keep names, addresses and identifiers with effective dates and the source organisation, export only current values, and keep the history as our own data. This also closes duplicates draft gap 4, which is that a child's details can't be corrected.
- **Addresses:** M4, M6, M8; R6; G16.
- **Where:** a new patch against `swagger.yaml`, on the T11 resource.
- **Size and timing:** L, before the standard comes into force, after T5, T11, T13 and T14; answer Q8 first.
- **Note:** provenance matters more because similar records within youth justice may drift apart [duplicates draft "What it means for youth justice"]. ⚠️ Speculation: the duplicates work may pull this task forward.

### Tasks for later

#### T17. Add an optional `Deceased`

- **What to do:** add an optional, nullable `Deceased`, with a status and a date, to `CompleteChild`, and change its description, which says `Deceased` is ignored [report M9 O1; swagger.yaml `CompleteChild`]. Export it only when it's known (T10).
- **Addresses:** M9; R9; G2, G10, G20.
- **Where:** a new patch against `CompleteChild`.
- **Size and timing:** S, later, after T10; answer Q3 first.

#### T18. Map connected people when drafting `Stage.data`

- **What to do:** when drafting `Stage.data` under option E1, keep each parent's or carer's name parts separate, and note the mapping to `ConnectedPerson`, including telephone numbers to `PersonalContact.telephone` [report M10 O1, M16 O1]. Code relationships only once the standard publishes its vocabulary [report G11]. If connected people become sub-resources instead (M10 option O2), their URIs contain the `ypid`, so they mustn't be exported either (F2).
- **Addresses:** M10, M16; R10 (the main part); G11, G12, G14.
- **Where:** the design of `Stage.properties.data`, which is "structure TBC" [report M10].
- **Size and timing:** M, later, when `Stage.data` is drafted, after T15 and the decision on option E1; answer Q7 first.

#### T19. Decide on a JSON-LD export form

- **What to do:** decide whether to offer the standard's JSON-LD form through content negotiation (`Accept: application/ld+json`) on the T11 resource [report M14 O2]. The report would keep our extensions in our own namespace, but an export in the person-standard format should carry only the NHS number, so leave `ypid` and the other youth justice identifiers out [User 2026-12-23].
- **Addresses:** M14 (option O2); no recommendation row; no G item.
- **Where:** `swagger.yaml`, on the T11 resource.
- **Size and timing:** M, later, once the standard is in force, after T10 and T11; answer Q3 first.

### Coverage of misalignments

| M | Misalignment | Severity in the report | Tasks | Note |
| --- | --- | --- | --- | --- |
| M1 | Identifiers needn't carry a `system` | High | T1, T4, T5, T6, T10, T12 | Adjusted for the cross-domain rule (F1, F4) |
| M2 | Valid for us, but not a conformant `Person` | High | T3, T10, T12 | Adjusted: no NHS number means no conformant export (F3) |
| M3 | v12 sex codes probably mean something else | High | T2, T3, T9 | None |
| M4 | No single, current set of details | Medium | T10, T16 | None |
| M5 | No person-level URI | Medium | T10, T11 | Adjusted: the URI is for use inside youth justice only (F2) |
| M6 | One address, with no use, history or "no fixed abode" | Medium | T12, T14, T16 | None |
| M7 | Ethnicity in 3 representations | Medium | T2, T3, T9 | None |
| M8 | One preferred name, no `use`, no aliases | Medium | T12, T13, T16 | None |
| M9 | Deceased status isn't held | Medium | T10, T12, T17 | None |
| M10 | Parents, carers and other connected people | Medium | T18 | None |
| M11 | We merge, the standard links | Medium | T10, T11, T12 | Option O2, a list of matched records, has no task: the report doesn't recommend it |
| M12 | `UPRN` and `USRN` as 16-bit floats | Medium | T3, T7, T12 | None |
| M13 | Date of birth requiredness | Low | T3, T10, T12 | None |
| M14 | Property names and wire format | Low | T8, T13, T19 | None |
| M15 | Professionals held as free text | Low | T15 | None |
| M16 | Contact details | Low | T18 | Needs no task of its own: the report recommends no change, apart from mapping telephone numbers for connected people, which T18 does |
| M17 | Aligned, but to which version | Low | T3, T8, T10 | None |

### Coverage of recommendations

| R | Tasks | Change from the report |
| --- | --- | --- |
| R1 | T4, T5, T6 | The youth justice identifiers stay inside youth justice (F1), and using NHS numbers waits for T1 (F4) |
| R2 | T8, T10 | Only the NHS number is exported, so a child without one can't conform; the full rules wait for T1 (F3) |
| R3 | T2, T9 | Needs 3 new reference-data lists (F6) |
| R4 | T11 | The URI is for use inside youth justice only (F2) |
| R5 | T7, T12 | Split: the fix now, and the report of the error with the rest of the feedback |
| R6 | T16 | None |
| R7 | T13 | None |
| R8 | T14 | Adds a postcode normalisation rule (G26) |
| R9 | T17 | None |
| R10 | T15, T18 | Split: structured people in existing schemas first, and connected people when `Stage.data` is drafted |
| R11 | T12 | Adds G28, and waits for T3 (F5) |

### Questions to answer first

| Q | Question, in short | Needed before | Status |
| --- | --- | --- | --- |
| Q1 | Which version of person.json the model followed | T8 | Answered: pin to 0.3 at `8719d35` [User 2026-12-24] |
| Q2 | Who owns the youth justice identifier-system URIs | T4, T5 | Answered: we'll make sure YJB publishes the registers; now api-scope Q28 [User 2026-12-24] |
| Q3 | Whether the platform supplies `Person` records, consumes them, or neither | T10, T17, T19 | Answered: neither, for now [User 2026-12-24] |
| Q4 | Whether the SUI is the NHS number system | T4, T5 | Answered: treat the SUI as the NHS number now, as MAIS did, and record it in the risk log [User 2026-12-24] |
| Q5 | Who at YJB can confirm the v12 `Sex` codes | T2, T9 | Not known yet; now api-scope Q29 [User 2026-12-24] |
| Q6 | How MAIS implementers used `matchedPersonRef` | T10 | Closed as not applicable for now [User 2026-12-24] |
| Q7 | Whether connected people stay inside Stage data | T18 | Answered: inside Stage data [User 2026-12-24] |
| Q8 | Whether a person-level update is back on the table | T16 | Answered: no; the latest completed Stage wins [User 2026-12-24] |
| Q9 | Whether to send feedback through Owen's MAIS contacts | T12 | Answered: assume the date-accuracy encoding aligns; send the other gaps as a report through Owen's MAIS contacts [User 2026-12-24] |

### Coverage of gaps in the standard

Every gap goes into the feedback in T12, and T3 checks all of them against the standard. This table shows the other tasks that each gap affects.

| G | Other tasks |
| --- | --- |
| G1 | T8 |
| G2 | T8, T17 |
| G3 | T10, T14 |
| G4 | T10 |
| G5 | T10 |
| G6 | T13 |
| G7 | None: feedback only, with our encoding |
| G8 | T2, T9 |
| G9 | T7 |
| G10 | T17 |
| G11 | T18 |
| G12 | T11, T15, T18 |
| G13 | None: little effect on us |
| G14 | T14, T18 |
| G15 | T4, T5 |
| G16 | T16 |
| G17 | T10 |
| G18 | None: feedback, and the answer to Q3 |
| G19 | None: little effect on us |
| G20 | T10, T17 |
| G21 | T13 |
| G22 | T5 |
| G23 | T10 |
| G24 | None: feedback, and the answer to Q6 |
| G25 | T10, T14 |
| G26 | T14 |
| G27 | T6, T10, T11 |
| G28 (new) | T4, T10 |

### Needs manual validation

- ~~⚠️ **UNVERIFIED:** every fact about the standard that the tasks rely on, including its cardinalities and G1–G27.~~ **Verified on 24 December 2026** against the standard's files at `8719d35`, read in full, with the one correction to G18 given in "Update of 24 December 2026".
- ⚠️ **UNVERIFIED:** the standard hasn't changed since commit `8719d35` (13 May 2026) — *Basis:* no network access to check — *To verify:* the repository's history (T3).
- ⚠️ **UNVERIFIED:** MAIS still expects only the SUI to cross domains, and still uses the NHS number as the SUI — *Basis:* Owen's knowledge of MAIS, which is out of date from 1 January 2026 [duplicates draft "Owen's lessons from MAIS"] — *To verify:* DfE.
- ⚠️ **UNVERIFIED:** an NHS number sent as `sui` in the `findChildren` querystring would be logged — *Basis:* URLs usually appear in access logs, and the spec treats querystring personal data as a risk [swagger.yaml `findChildren`] — *To verify:* the platform's logging design.
- ⚠️ **UNVERIFIED:** the outside facts the report couldn't check: the NHS gender and sex codes, the ONS ethnicity order and `-8`, how tools treat `format: float16`, the length of a UPRN, and the FHIR date accuracy extension — *Basis:* carried over from the report's "Needs manual validation" — *To verify:* the sources listed there (T3).

## Sources

- **The report:** `claude-exploration/person-standard-alignment-2026-12-23.md`, cited as [report M1], [report M1 O1] (an option within a misalignment), [report R2], [report G9] or by section name. Its "Questions for Owen" are Q1–Q9.
- **swagger.yaml:** `apps/api/docs/prototype/swagger.yaml` at `5088570`, unchanged since the report's commit, cited by `operationId` or component name.
- **proposed-transfer-api.yaml:** `claude-exploration/proposed-transfer-api.yaml`, cited by path or component name, because its operations have no `operationId`s.
- **Duplicates draft:** `claude-exploration/duplicate-records-mitigation-draft-2026-12-22.md`, cited by section name, cause (S1–S11) or gap number. Its "Owen's lessons from MAIS" section records the constraints from 23 December 2026, and gap 22 records the open question about YJP's legal basis.
- **Children Act 2004, section 11:** `claude-exploration/children-act-2004-section-11-2026-12-23.md`, cited by line.
- **User 2026-12-24:** Owen's answers to Q1–Q9 on 24 December 2026, recorded in the report's "Questions for Owen".
- **User 2026-12-23:** Owen's statements of 23 December 2026, as given in the brief for this task: MAIS expected domain identifiers not to be shared beyond their own domain, with only the SUI (the NHS number) crossing domains; a child reaching youth justice very probably has an NHS number, but not certainly; and YJP's own legal basis for NHS numbers is open for YJB and MoJ.
- **Commands:** `grep`, `sed -n`, `git diff --stat` and `git log`, and one evidence-collector run that indexed the files. Every location cited here was re-read. No network access was used.
