# Person Data Standard alignment: the proposed AssetPlus API

| Item | Detail |
| --- | --- |
| **Repository** | yjb-platform |
| **Commit** | `958a6c9` on `api-footprint-prototypes` |
| **Date** | 2026-12-23 |
| **Scope** | The proposed AssetPlus API (`swagger.yaml`, patches 001–009 and `proposed-transfer-api.yaml`), compared with the `Person` and `ConnectedPerson` models of the draft Person Data Standard (Identification). The v12 AssetPlus XSDs were read only to see what data will feed the API. Left out: the rest of `Stage.data`, authorisation and non-functional requirements |
| **Effort** | default (xhigh) |
| **Author** | code-analyst |

Written for Owen Blacker to read on its own. This is a design comparison, not a code analysis, so the analysis-report template is adapted: the findings are the misalignments M1–M17, and there are extra sections for the field-by-field mapping, the standard's own gaps and questions for Owen.

## Executive summary

The proposed API was modelled on the Person Standard from the start: its child schemas reuse the standard's property names and casing, its `{value, system}` identifier pair, its date-of-birth accuracy indicator, the NHS stated-gender and phenotypic-sex code lists and the ONS 2021 ethnicity classification [swagger.yaml `components.schemas.MinimalChild`, `CompleteChild`]. Of the 32 rows in the `Person` mapping, 10 are aligned, 4 can be mapped with a transformation, 7 are partly aligned and 11 are missing, mostly by a recorded decision (`Deceased`, `RelatedPerson`, `matchedPersonRef`). The most important misalignments are that an identifier needn't carry a `system` and no Youth Justice system URIs exist (M1), that a child record that's valid for us can lack elements the standard requires (M2), and that the sex codes in the v12 data that will feed the API probably mean something different from the NHS codes the API uses (M3). The 5 changes that would do most for later interoperation are: require `system` and define YJB identifier-system URIs, ready for the NHS number (R1); write export rules for a conformant `Person`, pinned to the standard's version (R2); agree code mappings for sex, gender and ethnicity with YJB (R3); give each child a canonical person URI (R4); and fix the `UPRN` and `USRN` types copied from the standard's error (R5). Patches 001–008 are already in `swagger.yaml` and patch 009 doesn't touch person data, so the person model compared here is `swagger.yaml` as committed.

## Metrics

| Metric | Value | Source (command or file) |
| --- | --- | --- |
| Lines in `swagger.yaml` | 1,100 | `wc -l` |
| Lines in patches 001–009 | 1,906 (490, 596, 204, 251, 96, 57, 61, 67, 84) | `wc -l` on `api-patch-00*.patch` |
| Lines in `proposed-transfer-api.yaml` | 1,318 | `wc -l` |
| Schemas in `swagger.yaml` | 19, of which 8 hold person data (`Address`, `CompleteChild`, `DateOfBirth`, `DateOfBirthAccuracy`, `IdentifierArray`, `MinimalChild`, `Name`, `Ypid`) | `sed -n '756,1100p'` piped to `grep -c` on 4-space keys; then read |
| Schemas in `proposed-transfer-api.yaml` | 24, none for a person; 2 `$ref`s to `MinimalChild` (L1001, L1223) | `sed -n '945,1318p'` piped to `grep -c`; `grep -n MinimalChild` |
| Patches already applied to `swagger.yaml` | 8 of 9 (001–008) | session-context.md L172–177; see "Basis of the comparison" |
| Unapplied patches that change a person schema | 0 (patch 009 changes only `completeStage`) | patch 009 hunks |
| `Person` mapping rows: aligned, mappable, partly aligned, conflicting, missing | 32: 10, 4, 7, 0, 11 | This report |
| `ConnectedPerson` mapping rows | 10, all missing | This report |
| Misalignments by status | 17: 1 aligned (sharing the standard's error), 3 mappable with transformation, 6 partly aligned, 1 conflicting, 6 missing | This report |
| Misalignments by severity | 3 high, 9 medium, 5 low | This report |
| Gaps in the standard that affect us | 27: 20 from the summary, 7 new | This report |

Line counts use `wc -l`, because `cloc` isn't installed (the shell guard's `xargs wc -l` fallback). The person model is small and lives entirely in `swagger.yaml`; the transfer API only refers to it.

## Basis of the comparison

- **What "the proposed API" is:** the brief asked for `swagger.yaml` with patches 001–009 applied in order, but patches 001–008 are already applied. Session-context.md lists each one as applied [session-context.md L172–177], and `swagger.yaml` already holds their results, such as the `operationId`s from patch 004, `Stage.based_on` from patch 005, the `201` from `createStage` in patch 007 and the `/assetplus` paths from patch 008. Applying them again would fail, so this report uses `swagger.yaml` as committed, plus patch 009, which changes only the `completeStage` description and its `422` response [patch 009].
- **Person schemas in the patches:** patch 003 created the shared `DateOfBirthAccuracy` and `Ypid` schemas, and patch 004 made `MinimalChild.DateOfBirth` nullable and wrapped `MinimalChild.Identifier` in `allOf` [patch 003; patch 004 note 3]. Both results are in the committed file.
- **The standard:** facts about the standard come from a reader agent's summary of its repository at commit `8719d35` (13 May 2026), not from the standard itself. Where its files differ, `person.json` (version 0.3) is treated as the latest model and `specification.md` (version 0.2) as partly out of date, as the summary advises.
- **Status values:** "aligned" means the same element, cardinality and type, or a difference with no effect on exchange. "Mappable with transformation" means a mechanical conversion that loses nothing. "Partly aligned" means a conversion that loses or can't supply some information, "conflicting" means the two can't both be met, and "missing" means our API has no equivalent.
- **Severity:** the template's scale is about wrong sentence dates and outages, so it's adapted here. High: blocks a conformant record, or risks wrong data being exchanged. Medium: needs real design work, or loses information. Low: cosmetic, or easy to handle at the boundary.

## Field-by-field mapping

Cardinalities are from `person.json`, with `specification.md` where it differs. "Our equivalent" is in `swagger.yaml` under `components.schemas` unless it says otherwise.

### Person

| Standard element | Cardinality and type | Our equivalent | Status | Notes |
| --- | --- | --- | --- | --- |
| `Identifier` | 1..* Object [person.json L15–18] | `MinimalChild.properties.Identifier`, an `IdentifierArray` with `minItems: 1` | Partly aligned | Required in both. M1 |
| `Identifier.value` | 1..1 String [person.json L21–25] | `IdentifierArray.items.properties.value` | Partly aligned | Not in a `required` list. M1 |
| `Identifier.system` | 1..1 URI [person.json L28–32] | `IdentifierArray.items.properties.system`, `format: uri` | Partly aligned | Optional: `identifierType` may replace it. No Youth Justice URIs. M1 |
| `Name` | 1..1 Object [person.json L37–40] | `MinimalChild.properties.Name`, a `Name` | Partly aligned | Optional for us. M2 |
| `Name.familyName` | 1..* String in the table, one string in the example [person.json L43–47; specification.md L48] | `Name.properties.familyName`, string, required | Aligned | Matches the example. The standard contradicts itself (G6) |
| `Name.givenNames` | 1..* String [person.json L50–54] | `Name.properties.givenNames`, array, `minItems: 1`, required | Aligned | Search sends `given_names` as one string. M8 |
| `Name.preferredNames` | 0..* String [person.json L57–61] | `Name.properties.preferredName`, one nullable string | Partly aligned | Only one preferred name. M8 |
| `Name.use` | 0..1 Code, NameUseCode [person.json L64–72] | None | Missing | M8 |
| `DateOfBirth` | 1..1 Object [person.json L77–81] | `MinimalChild.properties.DateOfBirth`, nullable, a `DateOfBirth` | Mappable with transformation | Optional for us. M2, M13 |
| `DateOfBirth.date` | 0..1 Date, ISO 8601 [person.json L84–87] | `DateOfBirth.properties.date`, `format: date`, required | Mappable with transformation | Requiredness is the other way round. M13 |
| `DateOfBirth.accuracyIndicator` | 0..1 Code: A, E or U for "which parts of the date", with no encoding [person.json L90–95; specification.md L32] | `DateOfBirth.properties.accuracyIndicator`, a `DateOfBirthAccuracy`: 27 three-letter codes for day, month and year | Mappable with transformation | Ours defines the encoding that the standard leaves open. M13 |
| `Deceased` | 1..1 Object, json only [person.json L99–103] | None; left out on purpose [`CompleteChild` description] | Missing | Required in person.json. M9 |
| `Deceased.deceasedStatus` | 1..1 Boolean [person.json L106–109] | None | Missing | M9 |
| `Deceased.date` | 0..1 Date [person.json L112–116] | None | Missing | The YJMIS v12 return has `DateOfDeath` [YJMIS-CMS-Schema L225]. M9 |
| `Address` | `1..*` in json, `0..*` SHOULD in spec [person.json L121–125; specification.md L16] | `MinimalChild.properties.Address`, one optional `Address` | Partly aligned | One address only. M6 |
| `Address.line1` | 1..1 if present [person.json L128–132] | `Address.properties.line1`, required | Aligned | |
| `Address.line2` | 0..1 [person.json L135–139] | `Address.properties.line2`, nullable | Aligned | |
| `Address.city` | 1..1 if present [person.json L142–146] | `Address.properties.city`, required | Aligned | |
| `Address.postcode` | 1..1 if present, no pattern [person.json L149–153] | `Address.properties.postcode`, required, no pattern | Aligned | Neither defines a format (G26) |
| `Address.UPRN` | 0..1 Float16 [person.json L156–159] | `Address.properties.UPRN`, `number`, `format: float16`, nullable | Aligned | Both share the standard's error (G9). M12 |
| `Address.USRN` | 0..1 Float16 [person.json L162–165] | `Address.properties.USRN`, the same | Aligned | As for `UPRN`. M12 |
| `Address.use` | 0..1 Code, AddressUseCode, json only [person.json L168–177] | None | Missing | M6 |
| `Gender` | 1..1 Code, NHS stated gender, in json; no cardinality in spec [person.json L181–190; specification.md L23] | `CompleteChild.allOf[1].properties.Gender`: `"1"`, `"2"`, `"9"` or `"X"`, nullable | Aligned | Nullable for us (M2). The source codes differ (M3) |
| `SexCode` | 0..1 Code, NHS phenotypic sex [person.json L192–201] | `CompleteChild.allOf[1].properties.SexCode`, the same 4 values, nullable | Aligned | M3 |
| `EthnicCode` | 1..1 Code, ONS 18+1 (2021 census), json only [person.json L203–211] | `CompleteChild.allOf[1].properties.EthnicCode`, `number`, `int16`, 1–19 or `-8`, nullable, no labels | Partly aligned | M7 |
| `RelatedPerson` | 0..* Object, json only [person.json L213–216] | None; left out on purpose [`CompleteChild` description] | Missing | v12 parents and carers would sit in `Stage.data`. M10 |
| `RelatedPerson.ref` | 1..1 Link [person.json L219–222] | None; there's no person-level URI | Missing | M5 |
| `RelatedPerson.relationship` | 0..1 Object with no structure [person.json L225–232] | None; v12 has a free-text `Relationship_To_Young_Person` [AssessmentTransfer L1121] | Missing | M10 |
| `primaryContactProfessional` | 0..* Object, json only [person.json L237–240] | None for the child; `Stage.owner` and the countersignatures belong to a Stage | Missing | M15 |
| `primaryContactProfessional.ref` | 1..1 Link to an undefined `Professional` [person.json L243–246] | None | Missing | M15 |
| `matchedPersonRef` | 0..1 Link, json only [person.json L251–254] | None; left out on purpose. Merges are in proposed-transfer-api.yaml | Missing | M11 |
| JSON-LD `@context` and `@type` | In the only wire example [specification.md L36–68] | None: plain `application/json` | Mappable with transformation | M14 |

### ConnectedPerson

Our API holds no people connected to the child. The nearest data is the v12 parent and carer group, which each Assessment Stage carries [AssessmentTransfer L298, L1074–1135], and which would sit in `Stage.data` if option E1 is chosen [api-scope-and-options.md L235]. The v12 notes show where a mapping would start.

| Standard element | Cardinality and type | Our equivalent | Status | Notes |
| --- | --- | --- | --- | --- |
| `ConnectedPerson` | A record, json only [person.json L258–260] | None; v12 `Parent_Carer_Group`, 0..* in each Stage | Missing | M10 |
| `Identifier` | 0..*; `value` and `system` 1..1 if present [person.json L263–280] | None; none in v12 | Missing | Optional, so no gap on export |
| `Name.familyName`, `Name.givenNames` | `Name` 1..1; both 1..* [person.json L285–320] | None; v12 `Parent_Carer_Surname` and `Parent_Carer-First_Name`, both optional [AssessmentTransfer L1086, L1111] | Missing | v12 may lack a name that the standard requires |
| `Name.preferredNames`, `Name.use` | 0..* and 0..1 [person.json L285–320] | None; v12 `Other_Names_Alias`, 0..*, holds aliases, not preferred names [AssessmentTransfer L1096] | Missing | |
| `DateOfBirth` | 0..1 [person.json L325–342] | None; none in v12 | Missing | |
| `Address` | 0..*, no `use` [person.json L347–391] | None; v12 `Parent_Carer-Address`, UK or international [AssessmentTransfer L1076; SimpleTypes L137–141] | Missing | |
| `Gender`, `SexCode` | 0..1 each [person.json L396–416] | None; none in v12 | Missing | |
| `PersonalContact.email` | 0..* String [person.json L418–433] | None | Missing | |
| `PersonalContact.telephone` | 0..* "Telephone Number" [person.json L418–433] | None; v12 `Parent_Carer-Telephone_Number`, 0..*, with number, type and preferred flag [AssessmentTransfer L1106; SimpleTypes L1817–1830] | Missing | The standard doesn't define the type (G12) |
| `matchedPersonRef` | 0..1 Link [person.json L438–441] | None | Missing | |

### What we hold that the standard has no place for

These are fine to keep. They're listed so that an export knows what it leaves behind.

| What we hold | Where | Note |
| --- | --- | --- |
| The platform's child ID, `ypid` | swagger.yaml `MinimalChild.properties.ypid`, `Ypid` | Fits in `Identifier` once it has a system URI (M1) |
| An identifier type label | swagger.yaml `IdentifierArray.items.properties.identifierType` | Redundant once `system` is required (M1) |
| Whether an OYPID is certain (the `-LAC` suffix) | swagger.yaml `info.description` | Carried only inside the value |
| The CMS's own ID (CYPID, v12 `Current_YP_ID`) and `Custody_ID` | AssessmentTransfer L2174, L2184 | Not in our API either; each would need a system URI |
| Accuracy for each part of the date of birth | swagger.yaml `DateOfBirthAccuracy` | The standard has the indicator but no encoding (M13) |
| The child as recorded in each Stage, with the owning organisation and times | swagger.yaml `Stage.properties.child`, `organisation`, `created_at`, `completed_at` | Provenance, which the standard lacks (M4) |
| Stage history: who did what, and when | proposed-transfer-api.yaml `components.schemas.StageHistoryEvent` | Audit, not person data |
| Duplicate reports and merge lineage | proposed-transfer-api.yaml `components.schemas.DuplicateReport`; `paths./children/{ypid}/merges.post` | `matchedPersonRef` is only a partial fit (M11) |
| v12 young person details that `Stage.data` would carry under option E1: religion, nationality, preferred language, whether an interpreter is needed, the gender term used, whether gender is the same as registered at birth, other names, telephone numbers, immigration or asylum issues | AssessmentTransfer L2169–2294 | The standard holds no special-category data except ethnicity, and no language or nationality [summary §5] |
| v12 address details: no fixed abode, start and end dates, county, district | SimpleTypes L1857–1888, L2021–2065 | M6 |
| v12 parent and carer flags: parental responsibility, emergency contact, medical consent, contact approved, present at court | AssessmentTransfer L1081–1130 | M10 |
| Offence, sentence and assessment content | swagger.yaml `Stage.properties.data` | Out of the standard's scope [summary §5] |

## Misalignments (architecture and risk findings)

> ⚠️ Speculation: the options, trade-offs and recommendations below are Claude's proposals for discussion. They don't come from a source, except where cited. "(Closest to REST)" is given only where the options differ in how closely they follow standard HTTP.

### M1. Identifiers needn't carry a `system`, and no Youth Justice system URIs exist

- **Rating:** high severity. Partly aligned. Category: architecture.
- **Ours:** `MinimalChild.Identifier` is required, and must hold an OYPID, SUI or PNCID [swagger.yaml `components.schemas.MinimalChild.properties.Identifier`]. Each `IdentifierArray` item has `identifierType`, `system` and `value`, none of them required, and `identifierType` "may be given as an alternative to using the `system` property" [swagger.yaml `components.schemas.IdentifierArray`]. The platform's own `ypid` sits outside the array, and searches take the named parameters `oypid`, `sui` and `pncid` [swagger.yaml `MinimalChild.properties.ypid`, `findChildren`, `searchChildren`]. The only system URI anywhere is the NHS number example.
- **Source data:** v12 makes `OYPID` mandatory and `PNC_Number`, `Current_YP_ID` and `Custody_ID` optional, and carries no SUI or NHS number [AssessmentTransfer L2174–2194; duplicates draft gap 21]. The spec says the SUI "is likely to be a child's NHS Number" [swagger.yaml `info.description`], and Youth Justice records may have to hold NHS numbers within a few years [User 2026-12-23, in SUI lessons L101].
- **Standard:** `Identifier` is 1..*, and each needs a `value` and a `system` URI [person.json L15–32; specification.md L5–7]. Only the NHS number system, `https://fhir.nhs.uk/Id/nhs-number`, is named, and there's no register of other systems, and no type, period, status or primary flag [summary §4; G15].
- **Impact:** an identifier sent as `identifierType: "OYPID"` with no `system` isn't conformant, and a receiver can't interpret it. With no agreed URIs for `ypid`, OYPID or PNCID, each integrator would make up their own, and matching across agencies would fail on spelling alone. Keying identifiers by `system` now means that the NHS number needs no schema change later.
- **Options** (all equally RESTful):
  - **O1 (Recommended):** require `system` and `value`; define a short register of YJB-owned system URIs for `ypid`, OYPID, CYPID and PNCID; use the NHS URI for NHS numbers; and return `ypid` in the array as well as on its own. Keep `identifierType` only as an optional label. This also follows the SUI lessons' advice to hold identifiers as a typed, multi-valued set [SUI lessons L109].
  - **O2:** keep `identifierType` as the key inside the platform, and convert to URIs only at an export boundary. Less change now, but every integrator has to learn 2 schemes.
  - **O3:** add a fixed `nhsNumber` property when it's needed. Simple, but every new identifier then needs a schema change.
  - **Search, whichever option is chosen:** a generic identifier search, with a system and a value sent in the body or `X-Parameters` like other personal data, avoids a new named parameter for each identifier. ⚠️ Inferred: the `Ypid` comment that "NHS numbers are 10 digits, so YPIDs must not collide" and the note that `getChild` "might additionally accept other identifiers" hint at NHS numbers in the `{ypid}` path, which would put them in URLs and logs [swagger.yaml `components.schemas.Ypid`, `getChild`]. A search is safer.

### M2. A child record that's valid for us may not be a conformant `Person`

- **Rating:** high severity. Conflicting. Category: architecture.
- **Ours:** `MinimalChild` requires only `Identifier`; `Name`, `Address` and the nullable `DateOfBirth` are optional, and `createChild` accepts a `MinimalChild` [swagger.yaml `components.schemas.MinimalChild`, `createChild`]. `Gender`, `SexCode` and `EthnicCode` are nullable [swagger.yaml `components.schemas.CompleteChild`], and there's no `Deceased` (M9).
- **Standard:** person.json makes `Name` (with `familyName` and `givenNames`), `DateOfBirth`, `Deceased`, `Address`, `Gender` and `EthnicCode` 1..1 or 1..* [person.json L37–54, L77–81, L99–103, L121–125, L181–190, L203–211]. The README's example says "A conformant record MUST include at least a `Family Name`, `Given Name(s)`, and `Date of Birth`" [README.md L46]. There's no guidance on "not known" for `Gender`, `EthnicCode` or `Deceased` [G20].
- **Impact:** a child created with only an OYPID can't be exported as a `Person`, or as a `ConnectedPerson`, which also needs a `Name` [person.json L285–320]. Unknown addresses and estimated dates of birth are real cases for us [duplicates draft S6, S7]. Filling the gaps with defaults, such as `deceasedStatus: false`, would assert facts we don't hold.
- **Options** (all equally RESTful):
  - **O1 (Recommended):** keep our cardinalities, and write export rules: use a "not known" code where the list has one (`Gender` `"X"`), leave out what can't be filled, never invent a value, and flag a record that falls below the standard's minimum. Revisit when the standard settles its cardinalities [G3, G4, G5, G20].
  - **O2:** require `Name` and `DateOfBirth` in `MinimalChild`. That meets the README's minimum, but stops a YJS creating a child that it can identify but whose details it doesn't fully know.

### M3. Sex and gender: the API matches the standard, but the v12 codes probably mean something else

- **Rating:** high severity. Mappable with transformation. Category: architecture.
- **Ours:** `Gender` and `SexCode` each take `"1"`, `"2"`, `"9"` or `"X"`, which the spec describes as male, female, "Indeterminate" and "Not known", following the NHS Data Dictionary's stated gender and phenotypic sex codes [swagger.yaml `components.schemas.CompleteChild.allOf[1].properties.Gender`, `SexCode`].
- **Standard:** `Gender` is the NHS stated gender code and "does not pertain to biological sex"; `SexCode` is phenotypic sex, "where recorded" [person.json L181–201; specification.md L23–24]. The standard lists no values [G8].
- **Source data:** v12 has one element, `Sex`, typed `GenderTypeCode`: an integer 0, 1, 2 or 9, with no labels [AssessmentTransfer L2249; SimpleTypes L983–990]. It also has `Gender_Identified_Same_Sex_Registered_Birth` and a free-text `Gender_Term_Used` [AssessmentTransfer L2254, L2259]. The YJMIS return's `Sex`, with the same 4 values, documents them as "0=Not known, 1=Male, 2=Female, 9=Not specified" [YJMIS-CMS-Schema L226–228].
- **Impact:** ⚠️ Inferred: if the AssetPlus codes mean what YJMIS says, copying `9` across turns "Not specified" into "Indeterminate", a different and sensitive statement, and `0` has no place in our enum. It's also unclear whether v12 `Sex` is stated gender or phenotypic sex, so we don't know which of our 2 properties it fills. Both errors would pass validation silently.
- **Options** (all equally RESTful):
  - **O1 (Recommended):** agree a mapping with YJB before any adapter is built (for example, `0` and `9` both to `"X"`), and decide which property v12 `Sex` fills. Serve the code lists with labels from `GET /reference-data/{list}` [proposed-transfer-api.yaml `paths./reference-data/{list}.get`], so that clients don't have to guess.
  - **O2:** keep the v12 code in a separate Youth Justice property, and leave `Gender` and `SexCode` empty until someone records them in NHS terms. Nothing is lost, but nothing can be exported either.

### M4. There's no single, current set of the child's details

- **Rating:** medium severity. Partly aligned. Category: architecture.
- **Ours:** each Stage carries its own `MinimalChild` in `child`, with the owning `organisation`, `created_at` and `completed_at` [swagger.yaml `components.schemas.Stage`, `createStage`]. The child record that `getChild`, `findChildren` and `searchChildren` return can't be updated: a separate `PUT` for it was struck out [todo.md L9; duplicates draft gap 4]. Nothing holds earlier names or addresses, or when a detail was true, although v12 addresses have start and end dates [SimpleTypes L1867–1876].
- **Standard:** one `Name` and one current set of details, with no history, effective dates, provenance or record metadata [summary §5; G16].
- **Impact:** to export a `Person` we must pick current values, but the child record may be older than the details in the latest Stage, and no rule says which wins. The export would also lose which organisation said what, and when. ⚠️ Speculation: a Single View system that gets conflicting details from several agencies would need that provenance to choose between them.
- **Options:**
  - **O1 (Recommended, Closest to REST):** add a person-level update, such as `PATCH` with `If-Match` on the person resource in M5, as the Stage routes already work, and keep history with effective dates and the source organisation. Export only current values, and keep the history as our own data. This also closes duplicates draft gap 4, and gives the name and address history that the SUI lessons recommend [SUI lessons L111].
  - **O2:** take current values from the latest completed Stage's `child`. No new route, but partial Stages and caretaking reviews make "latest" unclear.
  - **O3:** leave it, and export the child record as it was created. Simple, but it goes stale.

### M5. A child has no stable person-level URI for links to point to

- **Rating:** medium severity. Missing. Category: architecture.
- **Ours:** since patch 008, `getChild` is `GET /children/{ypid}/assetplus`, which returns the AssetPlus data packet, and "There is no plain `GET /children/{ypid}`" [swagger.yaml `getChild`; session-context.md L140]. A merged-away `ypid` is to redirect with `308 Permanent Redirect` to the surviving one, which is decided but not yet in `swagger.yaml` [proposed-transfer-api.yaml `paths./children/{ypid}/merges.post`; session-context.md L252].
- **Standard:** `RelatedPerson.ref`, `primaryContactProfessional.ref` and `matchedPersonRef` are Links, "A reference (URI)", with no format and no rule for how they resolve [person.json L219–222, L243–246, L251–254; summary §7; G12].
- **Impact:** another system that wants to refer to a Youth Justice child has no person URI to use. The `/assetplus` URI names one dataset, not the person, and would be wrong once the platform holds other data about the child.
- **Options:**
  - **O1 (Recommended, Closest to REST):** make `/children/{ypid}` a resource that returns the child's person details, without Stages, and use its URI as the canonical reference. A retired `ypid` then redirects with `308`, as already decided. Access rules for it need deciding, as they do for search [duplicates draft gap 9].
  - **O2:** use a URI that doesn't resolve, built from the `ypid` system URI (M1) and the value. Good enough for matching, but the standard doesn't say whether references must resolve.
  - **O3:** use the `/assetplus` URI. No change, but it ties the child's identity to AssetPlus.

### M6. Only one address, with no use, history or "no fixed abode"

- **Rating:** medium severity. Partly aligned. Category: architecture.
- **Ours:** `MinimalChild.Address` is one optional `Address`, which requires `line1`, `city` and `postcode`, and has no `use` or dates [swagger.yaml `components.schemas.Address`, `MinimalChild.properties.Address`]. A child with no fixed abode, or with only a known town, can't send an address [duplicates draft gap 11].
- **Standard:** `Address` is `1..*` in person.json but `0..*` SHOULD in the spec, and only the json has `use`, with values such as home and temporary [person.json L121–125, L168–177; specification.md L16, L30; G3, G14]. "A person may have more than one address", but addresses have no periods and no current flag [specification.md L30; summary §5].
- **Source data:** v12 offers a UK postal address or `NoFixedAbode`, plus start and end dates, suitability and comments [SimpleTypes L1857–1888]. Its postal address has separate building name, house number, street, district, town, county and postcode, all optional [SimpleTypes L2021–2065].
- **Impact:** a child's home address and a placement or bail address can't both be sent. The v12 parts have to be joined into `line1`, `line2` and `city`, and a child with no fixed abode can't meet person.json's 1..* at all (G25).
- **Options** (all equally RESTful):
  - **O1 (Recommended):** make `Address` an array, add an optional `use` with the FHIR address-use codes, and add an optional period as our own extension. Record "no fixed abode" on the child, not as a placeholder address. An export maps the array directly and drops the periods.
  - **O2:** keep one current address and convert at the boundary. Simple, but a second address is lost.

### M7. Ethnicity: one classification, 3 representations

- **Rating:** medium severity. Partly aligned. Category: architecture.
- **Ours:** `EthnicCode` is a nullable `number` (`int16`) from 1 to 19, or `-8`, described as "ONS 18+1 … (the categories used in the 2021 census)", with no label for any number [swagger.yaml `components.schemas.CompleteChild.allOf[1].properties.EthnicCode`].
- **Standard:** `EthnicCode` is a 1..1 Code, "ONS 18+1 (the categories used in the 2021 census)", with no values listed and no "not known" guidance [person.json L203–211; G8, G20].
- **Source data:** v12 `Ethnicity` is a text label from 19 categories, worded as in older classifications (for example "Black or Black British - African") but including "White - Roma", or "Information not obtainable" [AssessmentTransfer L2169; SimpleTypes L898–921].
- **Impact:** data passes through 3 forms: v12 labels, our numbers and the standard's unspecified codes. With no labels in our spec, a client can't tell which number means which group. ⚠️ **UNVERIFIED:** in ONS 2021 outputs, `-8` means "Does not apply", which isn't the same as v12's "Information not obtainable" — *Basis:* recollection of ONS output conventions — *To verify:* the ONS classification page linked from `EthnicCode`.
- **Options** (all equally RESTful):
  - **O1 (Recommended):** name the exact ONS table and version, list each code with its label (in the spec, or through `/reference-data/{list}`), and define the mapping from each v12 label, including "Information not obtainable". Ask the standard's working group whether codes or labels are to be exchanged.
  - **O2:** use string codes, not numbers, to match the standard's "Code" type. This can be combined with O1.
  - **O3:** pass v12 labels through unchanged. Closest to the source, but they aren't ONS codes.

### M8. Names: one preferred name, no `use`, and nowhere for aliases

- **Rating:** medium severity. Partly aligned. Category: architecture.
- **Ours:** `Name` has a required `familyName` string, a required `givenNames` array and one nullable `preferredName` [swagger.yaml `components.schemas.Name`]. Search sends `family_name` and `given_names` as single strings [swagger.yaml `searchChildren`, `familyNameHeaderParameter`, `givenNamesHeaderParameter`]. There are no aliases or previous names, although v12 has `Other_Names_Alias`, 0..* [AssessmentTransfer L2269; duplicates draft S5].
- **Standard:** one `Name`, with `familyName` 1..* in the table but one string in the example, `givenNames` 1..*, `preferredNames` 0..* and `use` 0..1 [person.json L37–72; specification.md L8–12, L48; G6]. "Store name parts separately…; avoid a single 'Full Name' text field" [specification.md L28].
- **Source data:** v12 `First_Name` is one field of up to 70 characters, so it may hold several given names that need splitting [AssessmentTransfer L2244; SimpleTypes L991–995].
- **Impact:** a second preferred name can't be held, and nothing says how a name is used. Aliases, a known cause of duplicates, have no place in our API or in the standard (G21).
- **Options** (all equally RESTful):
  - **O1 (Recommended):** rename `preferredName` to `preferredNames`, an array, and add an optional `use`, as in the standard; keep `familyName` a string until the standard settles G6. Add other names and aliases, each with a type and optional dates, outside `Name` as our own extension. Give the search fields the same names (M14).
  - **O2:** a FHIR-style list of names, each with its `use`, with the export picking the official or usual one. Most expressive, but furthest from the standard's single `Name`.
  - **O3:** leave it, and export `preferredName` as a one-item `preferredNames`. No change, but only one preferred name.

### M9. Deceased status isn't held

- **Rating:** medium severity. Missing. Category: architecture.
- **Ours:** none. `CompleteChild` says `Deceased` is ignored as "unlikely to be relevant to the AssetPlus system at the time of implementation" [swagger.yaml `components.schemas.CompleteChild`]. The YJMIS v12 return does have a young person's `DateOfDeath` [YJMIS-CMS-Schema L225].
- **Standard:** `Deceased` is 1..1, with `deceasedStatus` (Boolean, 1..1) and `date` (0..1), in person.json only [person.json L99–116; G2]. The date is described as "date of birth" in error, and there's no "not known" [G10, G20].
- **Impact:** an exported `Person` must say whether the child has died, which we can't. Sending `false` by default would be a claim we can't support.
- **Options** (all equally RESTful):
  - **O1 (Recommended):** keep the decision that AssetPlus doesn't manage it, but add an optional, nullable `Deceased` (status and date) to `CompleteChild`, so it has a home if YJB data supplies it. Export it only when known, and raise the missing "not known" with the standard's maintainers.
  - **O2:** keep ignoring it, and leave `Deceased` out of exports, accepting that they won't conform. Never default it to `false`.

### M10. Parents, carers and other connected people

- **Rating:** medium severity. Missing. Category: architecture.
- **Ours:** no person-level model, and `CompleteChild` ignores `RelatedPerson` [swagger.yaml `components.schemas.CompleteChild`]. `Stage.data` is "structure TBC" [swagger.yaml `components.schemas.Stage.properties.data`], and option E1, JSON that mirrors the v12 XSDs, is recommended but not decided [api-scope-and-options.md L235; session-context.md L251].
- **Source data:** each v12 Assessment Stage may hold any number of parent or carer groups, each with a surname, first name, aliases, address, telephone numbers, a free-text relationship and flags such as parental responsibility and emergency contact [AssessmentTransfer L298, L1074–1135].
- **Standard:** `RelatedPerson` is 0..*, with a required `ref` Link and a `relationship` Object that has no structure and points to a separate specification [person.json L213–232; G11]. `ConnectedPerson` needs a `Name`, but its `Identifier` is optional [person.json L258–320; G12].
- **Impact:** under E1, the same parent would be repeated in every Stage, with no identity across Stages and a free-text relationship. An export needs a `ConnectedPerson` with a URI, a coded relationship and a name, which v12 doesn't guarantee.
- **Options:**
  - **O1 (Recommended):** no change to the API now. When drafting `Stage.data`, keep each parent or carer's name parts separate and note the mapping to `ConnectedPerson`. Code relationships only once the standard's vocabulary is published.
  - **O2 (Closest to REST):** model connected people as sub-resources, such as `/children/{ypid}/connected-people/{id}`, each with a URI that `RelatedPerson.ref` can use. Best for the standard, but much more scope. ⚠️ Speculation: holding third-party data at person level, outside a Stage, would need its own data protection basis.
  - **O3:** extract connected people from Stages only when exporting. No change to storage, but identity across Stages is a guess.

### M11. Matched records: we merge, the standard links

- **Rating:** medium severity. Missing. Category: architecture.
- **Ours:** each child has one record. A CMS reports a suspected duplicate `ypid` with a reason; YJB merges records with `POST /children/{ypid}/merges`, which returns `ypid` and `retired_ypid`; and a resolved report gives the `surviving_ypid` [proposed-transfer-api.yaml `paths./children/{ypid}/merges.post`, `components.schemas.DuplicateReportCreate`, `DuplicateReport`]. `CompleteChild` ignores `matchedPersonRef` [swagger.yaml `components.schemas.CompleteChild`], and nothing records a match with another agency's record.
- **Standard:** `matchedPersonRef` is a 0..1 Link "to another ConnectedPerson or Person record, if a match has been identified" [person.json L251–254]. It doesn't say who identified the match, how sure it is, or whether a candidate counts (G24).
- **Impact:** after a merge we keep one record, so the field has a use only for a retired `ypid`. ⚠️ Inferred from its description: the field seems meant for links between records in different systems, which we have no place for.
- **Options** (all equally RESTful):
  - **O1 (Recommended):** keep merging inside the platform. If a retired record is ever exported, set `matchedPersonRef` to the surviving child's person URI (M5), and never fill it from an unconfirmed duplicate report. Add links to other agencies' records only if a Single View use case asks for them.
  - **O2:** add a list of matched records now, each with a system, URI, confidence and who confirmed it. Ready for Single View, but new scope, and a wrong match exposes one child's data to people working with another [duplicates draft "What counts as a duplicate"].

### M12. `UPRN` and `USRN` are typed as 16-bit floats, copying the standard's error

- **Rating:** medium severity. Aligned, because both share the error. Category: architecture.
- **Ours:** `Address.UPRN` and `Address.USRN` are `type: number`, `format: float16` [swagger.yaml `components.schemas.Address`].
- **Standard:** both are Float16 [person.json L156–165; specification.md L21–22]. The summary notes that Float16 "can't hold 12-digit UPRNs (its maximum is about 65,504)" [G9].
- **Impact:** a tool that honours `float16` would corrupt or reject almost every real UPRN. ⚠️ **UNVERIFIED:** OpenAPI 3.0 defines only `float` and `double` as number formats, so many tools may ignore `float16` and treat the value as an ordinary JSON number — *Basis:* the OpenAPI 3.0 data types, from memory — *To verify:* the OpenAPI 3.0.4 specification, and the generators and validators in use. Either way, the spec states something wrong.
- **Options** (all equally RESTful):
  - **O1 (Recommended):** make both a string of digits with a pattern, because they're identifiers, not quantities. Report G9 to the standard's maintainers.
  - **O2:** `type: integer`, `format: int64`. Also correct, but it treats an identifier as a quantity.
- **Update, 24 December 2026:** option O1 is `api-patch-010-uprn-usrn-strings.patch`, which Owen applied on 24 December 2026 [User 2026-12-24]. Ordnance Survey gives the UPRN as an integer of size 12 [OS AddressBase, Address] and the USRN as an integer of size 8 [OS AddressBase Premium, Street (Type 11 Record)]. A UPRN may have leading zeros but a USRN never does, and padded and unpadded UPRNs are the same, which follows from the OS Places API's integer `uprn` parameter [User 2026-12-24; OS Places API, UPRN]. Sources and URLs are in `knowledge-vault/domain/uprn-and-usrn.md`.

### M13. Date of birth: the same idea, with opposite requiredness

- **Rating:** low severity. Mappable with transformation. Category: architecture.
- **Ours:** `DateOfBirth` requires `date`, and its optional `accuracyIndicator` is one of 27 three-letter codes giving A, E or U for the day, month and year in turn [swagger.yaml `components.schemas.DateOfBirth`, `DateOfBirthAccuracy`]. `MinimalChild.DateOfBirth` may be null [swagger.yaml `components.schemas.MinimalChild`].
- **Standard:** `DateOfBirth` is 1..1 and its `date` 0..1, and `accuracyIndicator` is 0..1 with A, E or U for "which parts of the date", but no encoding [person.json L77–95; specification.md L13–15, L32; G5, G7].
- **Impact:** ours is a reasonable reading that fills the standard's gap, and if the standard chooses another encoding, we convert. An unknown date is `null` for us but, in the standard, a `DateOfBirth` with no `date`. The v12 schema can't carry the indicator at all, so the AP06 adapter will lose it [duplicates draft gaps 10 and 21].
- **Options** (all equally RESTful):
  - **O1 (Recommended):** keep ours, and offer the encoding to the standard's working group. At export, send a null date of birth as a `DateOfBirth` with `accuracyIndicator` `UUU` and no `date`. ⚠️ Speculation: whether the standard intends that isn't known.
  - **O2:** switch to the standard's shape now. More change, with no gain until the standard settles.

### M14. Property names and wire format

- **Rating:** low severity. Mappable with transformation. Category: maintainability.
- **Ours:** person objects use the standard's names: PascalCase at the top (`Identifier`, `Name`, `DateOfBirth`, `Address`, `Gender`, `SexCode`, `EthnicCode`), camelCase inside, and `UPRN` and `USRN` in capitals [swagger.yaml `components.schemas.MinimalChild`, `CompleteChild`, `Name`, `Address`]. The rest of the API is lower case: `ypid`, `identifierType`, snake_case in the search body and `Stage` (`family_name`, `date_of_birth_accuracy`, `stage_type`), and snake_case throughout the transfer API [swagger.yaml `searchChildren`, `components.schemas.Stage`; proposed-transfer-api.yaml `components.schemas.Transfer`]. Every body is `application/json`.
- **Standard:** the only wire example is JSON-LD, with an `@context` whose `@vocab` is `https://socialcaredata.github.io/spec/`, and `@type: Person`. Top-level names are PascalCase and children camelCase, but the json's additions mix both [specification.md L36–68; summary §3c].
- **Impact:** because our person objects already use the standard's terms, adding an `@context` would make them nearly JSON-LD `Person` objects. But the API has 3 naming styles, and the same thing has 2 names (`family_name` in search, `familyName` in `Name`). ⚠️ Inferred from how JSON-LD's `@vocab` works: our extra properties, such as `ypid`, would be read as terms in the standard's vocabulary unless they're mapped to our own.
- **Options:**
  - **O1 (Recommended):** keep the standard's names inside person objects as a borrowed vocabulary, and say so in the spec. Give the search fields the same names, or document the mapping. Don't adopt JSON-LD yet.
  - **O2 (Closest to REST):** when the standard is in force, offer its JSON-LD form through content negotiation (`Accept: application/ld+json`) on the person resource in M5, with our extensions in our own namespace. Standard HTTP, but more work.
  - **O3:** convert the whole API to one style, and map at the boundary. Consistent, but it loses the near match with the standard.

### M15. Professionals are held as free text, and only at Stage level

- **Rating:** low severity. Missing. Category: architecture.
- **Ours:** `Stage.owner` is a string, "The person who started the Stage, or for whom it was started"; each countersignature has a `name`, `job_title` and `date`; and a `Notification` has a contact email [swagger.yaml `components.schemas.Stage`, `Countersignature`, `Notification`]. The transfer API also records people as strings (`StageHistoryEvent.by`, `Transfer.requested_by`, `DuplicateReport.reported_by`), and organisations by OU code [proposed-transfer-api.yaml `components.schemas.StageHistoryEvent`, `Transfer`, `DuplicateReport`, `Organisation`]. v12 holds the case manager's name and designation, and the home YJS worker's email address [AssessmentTransfer L1526–1531, L2391].
- **Standard:** `primaryContactProfessional` is 0..*, each with a `ref` Link to a `Professional` record that the standard doesn't define [person.json L237–246; G12].
- **Impact:** there's no person-level "who to contact" for a child, and people held as text can't become references later without guesswork. It's low severity because the standard can't be implemented until `Professional` exists.
- **Options** (all equally RESTful):
  - **O1 (Recommended):** wait for the standard, but hold people as structured values (a user ID from the token, a display name and an OU code), not bare strings, so that they can become references later.
  - **O2:** add a list of primary contacts to the child, such as the case manager in each organisation. Useful in caretaking, but new scope.

### M16. Contact details

- **Rating:** low severity. Missing. Category: architecture.
- **Ours:** no contact details for the child. v12 has the young person's telephone numbers, each with a type (mobile, landline or other) and a preferred flag [AssessmentTransfer L2289; SimpleTypes L1817–1830].
- **Standard:** `Person` has no contact details; only `ConnectedPerson` has `PersonalContact`, with emails and telephone numbers [person.json L418–433; G14].
- **Impact:** none for the child, because the standard has nowhere to put them. Telephone numbers matter only if connected people are modelled (M10).
- **Options** (all equally RESTful):
  - **O1 (Recommended):** no change. Keep telephone numbers in `Stage.data`, and map them to `PersonalContact.telephone` for connected people only.
  - **O2:** add contact details to the child. No benefit for the standard.

### M17. The spec says it's aligned, but not to which version

- **Rating:** low severity. Partly aligned. Category: maintainability.
- **Ours:** `MinimalChild` and `CompleteChild` say their properties "are aligned to the Person Standard", linking to the repository with no version [swagger.yaml `components.schemas.MinimalChild`, `CompleteChild`]. The model has the json-only `EthnicCode` and names the json-only `Deceased`, `RelatedPerson` and `matchedPersonRef`, but lacks the json-only `Name.use` and `Address.use`, and has a singular `preferredName`. These schemas arrived in `swagger.yaml` in commit `36ab9e7` on 25 November 2026 [`git log -S 'EthnicCode'` and `git log -S 'preferredName'` on swagger.yaml].
- **Standard:** the README says version 0.2, "ready for testing", and person.json says 0.3, "draft" [README.md L5; person.json L4–5; G1].
- **Impact:** a reader can't tell which version we followed, and the claim will drift as the standard changes. ⚠️ Inferred: the mix suggests that the model followed an earlier person.json, or picked elements selectively.
- **Options** (all equally RESTful):
  - **O1 (Recommended):** name the version and commit (0.3 at `8719d35`) in the descriptions, link to a mapping table such as the one in this report, and update both when the standard changes.
  - **O2:** remove the claim until the standard is in force. Honest, but it loses a useful pointer.

## Gaps and inconsistencies in the standard

G1–G20 are the summary's section 8, items 1–20, with the same numbers. G21–G27 are new. None of them is resolved here.

| № | Gap or inconsistency | Effect on us |
| --- | --- | --- |
| G1 | The README and person.json disagree on version, status and effective date: 0.2, "ready for testing", 2025-09-11; and 0.3, "draft", 2026-04-01 [README.md L5, L7; person.json L4–6] | We can't claim alignment without naming a version (M17) |
| G2 | specification.md lacks `Deceased`, `Address.use`, `EthnicCode`, `RelatedPerson`, `primaryContactProfessional`, `matchedPersonRef` and `ConnectedPerson`, yet calls itself the "complete data model" [specification.md L70] | Whether `Deceased` and `EthnicCode` are required depends on which file is right (M2, M9) |
| G3 | `Address` is `0..*` SHOULD in the spec but `1..*` in the json [specification.md L16; person.json L121–125] | Decides whether a child with no known address can conform (M6) |
| G4 | The spec's `Gender` row is malformed and gives no cardinality; the json says 1..1 [specification.md L23; person.json L181–190] | Decides whether we must always send `Gender` (M2) |
| G5 | `DateOfBirth` is 1..1 but its `date` is 0..1, which conflicts with "MUST include … Date of Birth" [person.json L77–87; README.md L46] | It's unclear how to send an unknown date of birth (M13) |
| G6 | `familyName` is 1..* in the tables but one string in the example [person.json L43–47; specification.md L48] | We keep a single string for now (M8) |
| G7 | Code-list names differ between the files, and the accuracy indicator has no vocabulary [person.json L64–72, L90–95, L192–201; specification.md L12, L15, L24] | Our 3-letter encoding may need converting (M13) |
| G8 | No code values are listed; all point to outside URLs, and some links may be placeholders [summary §8 item 8] | Our NHS and ONS value lists can't be checked against the standard (M3, M7) |
| G9 | `UPRN` and `USRN` are Float16, which can't hold 12-digit UPRNs [person.json L156–165] | We copied it (M12) |
| G10 | Typos: `Deceased.date` is described as "date of birth", and there are "Person.Addres.UPRN" and "dat of birth" [summary §8 item 10] | Little, apart from `Deceased.date` (M9) |
| G11 | `RelatedPerson.relationship` is an Object with no structure [person.json L225–232] | We can't plan how to code relationships yet (M10) |
| G12 | `Link`, `Telephone Number` and `Professional` aren't defined, and `ConnectedPerson` has no required identifier, so it's unclear how to refer to one [summary §8 item 12] | Blocks `primaryContactProfessional`, and makes references to connected people uncertain (M5, M10, M15) |
| G13 | `ConnectedPerson` claims "different cardinalities for all data fields", but many are the same [person.json L259–260] | Little |
| G14 | Contact details are on `ConnectedPerson` only, and `Address.use` on `Person` only [person.json L168–177, L418–433] | The child's own telephone numbers have no place (M16) |
| G15 | Identifiers have no governance: no list of system URIs, no primary identifier, no type and no validation [summary §4] | We must define and govern our own URIs (M1) |
| G16 | There's no model of time or provenance [summary §5] | Our history and provenance can't be exported (M4) |
| G17 | There's no machine-validatable schema; a validator folder is named in `.gitignore` but missing [summary §8 item 17] | We can't test our exports for conformance |
| G18 | The scope isn't settled ("focussing initially"), with no exclusions and no date for coming into force [README.md L12; summary §1] | Youth justice isn't mentioned, so we can't tell whether we'd be a source, a consumer or neither (Q3) |
| G19 | The README's conformance example uses display labels, not field paths [README.md L46] | A small risk of misreading which fields it means |
| G20 | `EthnicCode`, `Gender` and `Deceased` are 1..1 on `Person`, with no guidance on "not known" or "not stated" [person.json L99–103, L181–190, L203–211] | Forces us to set our own export rules (M2, M7, M9) |
| G21 | `Name` is 1..1, so aliases and previous names can't be sent, and `use` on the only name adds little [person.json L37–40, L64–72] | v12 aliases can't be exported, and matching on aliases across agencies isn't supported (M8) |
| G22 | `Identifier` has no period or status, so a retired or superseded identifier can't be marked [summary §4] | Retired `ypid`s after a merge, and superseded NHS numbers [SUI lessons L104], can't be shown (M1, M11) |
| G23 | `DateOfBirth.date` must be a full date, with no year-only or year-and-month form [person.json L84–87] | A partly known date needs a placeholder and the indicator, as ours does; a receiver that ignores the indicator matches on the placeholder (M13) |
| G24 | `matchedPersonRef` is 0..1, with no confidence, no record of who confirmed it and no rule for candidates [person.json L251–254] | We can't tell what may safely go in it (M11) |
| G25 | There's no way to say "no fixed abode" or "address not known", although person.json requires at least one address [person.json L121–125] | A child with no fixed abode can't conform under the json (M6) |
| G26 | `postcode` has no format or normalisation rule [person.json L149–153] | Postcodes must be normalised before matching across systems; we don't define a rule either |
| G27 | ⚠️ Inferred: Links are URIs with no format, so a system could build them from identifiers such as NHS numbers, which would then appear in logs. The privacy-by-design principle isn't turned into a rule [README.md L65–77] | Supports keeping identifiers out of our URIs (M1, M5) |

## Recommendations

| # | Recommendation | Addresses | Effort (S/M/L) | Priority |
| --- | --- | --- | --- | --- |
| R1 | Require `system` and `value` in `IdentifierArray`; define a register of YJB identifier-system URIs (`ypid`, OYPID, CYPID, PNCID); accept the NHS number under `https://fhir.nhs.uk/Id/nhs-number`; and return `ypid` in the array too | M1 | M | High |
| R2 | Write export rules for a conformant `Person`, pinned to version 0.3 at `8719d35`: which "not known" codes to use, what to leave out, never default a fact, and flag records below the minimum | M2, M9, M13, M17 | M | High |
| R3 | Agree with YJB how v12 `Sex` (0, 1, 2 or 9) and the v12 ethnicity labels map to `Gender`, `SexCode` and `EthnicCode`, and publish each code list with labels through `/reference-data/{list}` | M3, M7 | M | High |
| R4 | Add a person resource at `/children/{ypid}`, and use its URI as the canonical reference, including for `308` redirects after merges | M5, M11 | M | Medium |
| R5 | Change `UPRN` and `USRN` to strings of digits, and report the Float16 error to the standard's maintainers | M12 | S | Medium |
| R6 | Add a person-level update with history: names, addresses and identifiers, each with effective dates and the source organisation | M4, M6, M8 | L | Medium |
| R7 | Rename `preferredName` to `preferredNames`, add `Name.use`, add other names and aliases as an extension, and use the same names in the search fields | M8, M14 | S | Medium |
| R8 | Make `Address` an array with `use` and an optional period, and record "no fixed abode" on the child | M6 | M | Medium |
| R9 | Add an optional, nullable `Deceased` to `CompleteChild` | M9 | S | Low |
| R10 | When drafting `Stage.data` (option E1), keep parent and carer name parts separate, note the `ConnectedPerson` mapping, and hold people as structured values, not strings | M10, M15, M16 | M | Low |
| R11 | Offer the standard's maintainers our date-accuracy encoding and the gaps found here, such as G9, G20, G21 and G25 | M12, M13 | S | Low |

### Needs manual validation

- ⚠️ **UNVERIFIED:** the value lists in `Gender` and `SexCode` (1 male, 2 female, 9 indeterminate, X not known) match the NHS Data Dictionary's person stated gender code and person phenotypic sex — *Basis:* the descriptions in `swagger.yaml`; there was no network access to check — *To verify:* the 2 NHS Data Dictionary pages linked from `CompleteChild`.
- ⚠️ **UNVERIFIED:** the AssetPlus v12 `GenderTypeCode` values mean what YJMIS documents (0 not known, 9 not specified) — *Basis:* YJMIS-CMS-Schema L226–228 documents the same 4 values for its own `Sex`, and the AssetPlus XSD has no labels — *To verify:* AP03's data dictionary, or YJB.
- ⚠️ **UNVERIFIED:** whether v12 `Sex` records stated gender or phenotypic sex — *Basis:* the element is named `Sex` but typed `GenderTypeCode`, next to separate gender questions [AssessmentTransfer L2249–2259] — *To verify:* YJB, or AssetPlus guidance for practitioners.
- ⚠️ **UNVERIFIED:** the numbers 1–19 in `EthnicCode` follow the ONS 2021 order, and `-8` means "Does not apply" — *Basis:* the spec links the ONS classification but gives no labels; the meaning of `-8` is from memory — *To verify:* the ONS page linked from `EthnicCode`.
- ⚠️ **UNVERIFIED:** OpenAPI tools ignore `format: float16` — *Basis:* OpenAPI 3.0 lists only `float` and `double` for numbers, from memory — *To verify:* the OpenAPI 3.0.4 specification, and the generators and validators the team uses.
- ~~⚠️ **UNVERIFIED:** UPRNs can have up to 12 digits.~~ **Verified on 24 December 2026:** Ordnance Survey's AddressBase technical specification gives the UPRN as an integer of size 12 (see M12).
- ⚠️ **UNVERIFIED:** the 3-letter day-month-year accuracy encoding matches FHIR UK Core's date accuracy extension — *Basis:* the spec says it "aligns with" that extension, but the link wasn't checked — *To verify:* the FHIR UK Core extension definition.
- ⚠️ **UNVERIFIED:** which version of person.json the `swagger.yaml` person model followed — *Basis:* the model mixes elements in a way that matches neither version (M17), and it arrived in one squashed commit, `36ab9e7` — *To verify:* Owen, or the history of PR #101.
- ⚠️ **UNVERIFIED:** every fact about the standard — *Basis:* taken from a reader agent's summary, not from the standard itself — *To verify:* the standard's repository at `8719d35`.

## Questions for Owen

- **Q1:** which version of person.json was the `swagger.yaml` person model written against, and should we pin it to version 0.3 at `8719d35` (M17)? **Answered:** pin it to version 0.3 at `8719d35` (M17 option O1) [User 2026-12-24].
- **Q2:** who should own Youth Justice identifier-system URIs: YJB, the MoJ or the standard's maintainers? Does MAIS or the standard's working group already have a register (M1)? **Answered:** we'll make sure YJB publishes the registers; it's now a request to YJB [User 2026-12-24; api-scope-and-options.md Q28].
- **Q3:** is the platform expected to supply `Person` records to Single View systems, to consume them, or neither? The answer decides how much M2, M9 and M10 matter. **Answered:** neither, for now [User 2026-12-24], so M2, M9 and M10 matter less until that changes.
- **Q4:** should the SUI be modelled as the NHS number system, or as its own system until the arrangements under the Children's Wellbeing and Schools Act 2026 settle what it is (M1)? **Answered:** treat the SUI as the NHS number now, as MAIS did, and record that in the project risk log [User 2026-12-24].
- **Q5:** who at YJB can confirm what v12 `Sex` codes 0 and 9 mean, and whether `Sex` is stated gender or phenotypic sex (M3)? **Answered:** not known yet; it's now a question for YJB [User 2026-12-24; api-scope-and-options.md Q29].
- **Q6:** from MAIS, how did Single View implementers use `matchedPersonRef` (confirmed matches only, or candidates too), and how did they refer to a `ConnectedPerson` with no identifier (M11, G12, G24)? **Closed as not applicable for now** [User 2026-12-24]. No YJB source uses `ConnectedPerson` or `matchedPersonRef`, or anything like them, outside Stage data: the v12 parent and carer groups and AP03's "Other persons involved in the stage" are Stage content [AssessmentTransfer L298, L1074–1135; AP03 shared strings], and `swagger.yaml` ignores `RelatedPerson` and `matchedPersonRef` [swagger.yaml `CompleteChild` description]. With Q3 and Q7 answered, there's nothing to act on.
- **Q7:** should connected people stay inside Stage data (option E1), or become person-level data with their own URIs (M10)? **Answered:** keep them inside Stage data (M10 option O1) [User 2026-12-24].
- **Q8:** is a person-level update route, struck out in `todo.md`, back on the table now that current details and history matter (M4)? **Answered:** no; the latest completed Stage wins (M4 option O2), and the route stays struck out [User 2026-12-24]. ⚠️ This leaves open duplicates draft gap 4 (no way to correct a child's details) and what "latest" means with partial Stages and caretaking reviews.
- **Q9:** should we send the standard's maintainers our date-accuracy encoding and the gaps found here, through your MAIS contacts (R11)? **Answered:** assume that our date-accuracy encoding will align, because it's based on the source that Owen believes MAIS will also use. For the other gaps, write a report for Owen to share with his MAIS contacts [User 2026-12-24]: `person-standard-feedback-for-mais-2026-12-24.md`.

## Sources

- **The standard:** "Person Data Standard (Identification)", a draft from the social care data standards work funded by DfE and DHSC, in the repository `github.com/SocialCareData/person-standard` at commit `8719d35` (13 May 2026). It wasn't read directly: every fact about it comes through a reader agent's summary, supplied with the brief for this report. Citations such as [person.json L183], [specification.md L23] and [README.md L46] are the summary's line references; [summary §N] cites the summary's own sections, and G1–G20 its section 8.
- **swagger.yaml:** `apps/api/docs/prototype/swagger.yaml` at `958a6c9` (version 0.0.3), cited by `operationId` or component path. It already includes patches 001–008.
- **Patches:** `claude-exploration/api-patch-001-recommended-changes.patch` to `api-patch-009-refused-put-saves-draft.patch`, cited as [patch NNN]. Each patch's header and hunks were read, and patches 004 and 009 in the parts that matter here.
- **proposed-transfer-api.yaml:** `claude-exploration/proposed-transfer-api.yaml`, cited by path and method or by component, because its operations have no `operationId`s [session-context.md L259].
- **Design context:** `session-context.md`, `api-scope-and-options.md` and `documents-list.md` in `claude-exploration/`, and `todo.md` and `data-sync-ui-summaries.md` in `apps/api/docs/prototype/`, cited by line. The **duplicates draft** is `claude-exploration/duplicate-records-mitigation-draft-2026-12-22.md`, cited by cause (S1–S10), gap or section. The **SUI lessons** are `claude-exploration/sui-matcher-lessons-for-child-matching-2026-12-23.md`, cited by line.
- **v12 XSDs (restricted documents):** `claude-exploration/restricted-documents/assetplus-schema-xsd/`, cited as [AssessmentTransfer L…], [SimpleTypes L…] and [YJMIS-CMS-Schema L…], as in `documents-list.md`. A search for "official" and "protective marking" found no classification marking. YJMIS is the management-information return, not the transfer schema [documents-list.md L33].
- **Decisions:** [User 2026-12-23] for the possibility of holding NHS numbers, as recorded in the SUI lessons [SUI lessons L101]. The aim of easy interoperation without being constrained by the standard is from the brief for this report (23 December 2026).
- **Commands:** `wc -l`, `grep`, `sed -n`, and `git log -S` for `EthnicCode` and `preferredName` on `swagger.yaml` (both give `36ab9e7`, 25 November 2026). Two evidence-collector runs indexed the files, and every citation that a finding depends on was re-read. No network access was used, so no outside code list or specification was checked.
