# Person Data Standard: feedback from youth justice

Feedback on the Person Data Standard (Identification), from the team designing a prototype API for children's records in youth justice for the Youth Justice Board (YJB). Owen Blacker, who worked on MAIS, is sharing it with the standard's maintainers. It's working feedback from the design team, not a formal YJB position.

We compared the standard with our draft API to see how easily the two could work together. This note lists the gaps and inconsistencies we found in the standard itself. It's based on version 0.3 of `person.json` and version 0.2 of the README and `specification.md`, at commit `8719d35` of 13 May 2026. References such as [person.json L123] are to line numbers at that commit.

## Summary

- **Children in youth justice often have incomplete details.** The standard requires an address, a gender, an ethnicity and a deceased status for every `Person`, but has no way to say "not known" or "no fixed abode" (items 8–13).
- **Identifiers need a register.** Every identifier needs a `system` URI, but only the NHS number's is named. We'll ask YJB to publish URIs for youth justice identifiers. A shared register, and a way to mark retired identifiers, would help every agency (items 4–6).
- **Only one name can be sent.** Aliases and previous names matter for matching children across agencies, but `Name` is 1..1 (items 14–15).
- **The files disagree.** The README, `specification.md` and `person.json` give different versions, statuses and cardinalities, so it's hard to say which version a system conforms to (items 1–3).
- **Connected people and matches are hard to use.** Relationships have no structure, connected people need no identifier, and `matchedPersonRef` doesn't say how sure a match is (items 21–24).

We haven't included the date-of-birth accuracy indicator. Our encoding comes from the same source that we expect MAIS to use, so we expect the 2 to align.

## Versions and conformance

| № | What the standard says | Why it matters | Suggestion |
| --- | --- | --- | --- |
| 1 | The README gives version 0.2, "ready for testing", effective 11 September 2025 [README.md L5–7]. `person.json` gives version 0.3, "draft", effective 1 April 2026 [person.json L4–6]. | A system can't say which version it conforms to. | Give one version and status in every file, or say which file is authoritative. |
| 2 | `specification.md` calls its example "the complete data model for a Person record" [specification.md L70], but it doesn't have `Deceased`, `EthnicCode`, `RelatedPerson`, `primaryContactProfessional`, `matchedPersonRef`, `Address.use` or `ConnectedPerson`, which `person.json` has. | Whether `Deceased` and `EthnicCode` are required depends on which file is right. | Bring `specification.md` into line with `person.json`, or generate it from it. |
| 3 | There's no machine-readable schema. `.gitignore` names a `validator` folder, which isn't in the repository [.gitignore L1–2]. The README's conformance example names fields by display label ("`Family Name`, `Given Name(s)`, and `Date of Birth`") rather than path [README.md L46]. | Suppliers can't test their records automatically, and may read the conformance rule differently. | Publish a JSON Schema, or similar, and name fields by path in conformance rules. |

## Identifiers

| № | What the standard says | Why it matters | Suggestion |
| --- | --- | --- | --- |
| 4 | Every identifier needs a `value` and a `system` URI [person.json L15–32], but the only system named is the NHS number, `https://fhir.nhs.uk/Id/nhs-number` [person.json L31]. | Youth justice uses several local and national identifiers. Without agreed URIs, each system will make up its own, and matching will fail on spelling alone. We'll ask YJB to publish URIs for youth justice identifiers. | Keep a register of identifier systems, or link to registers kept by their owners. |
| 5 | An identifier has no period, status, type or "primary" flag. | When 2 records for a child are merged, one identifier is retired. NHS numbers can also be superseded. Neither can be shown. | Add an optional period or status, as FHIR's `Identifier` has. |
| 6 | ⚠️ Our inference: links (`ref`, `matchedPersonRef`) are URIs with no rule on how they're built [person.json L219–222, L251–254], so a system could build them from identifiers such as NHS numbers. The privacy-by-design principle [README.md L59, L65] isn't turned into a rule. | URIs end up in logs and browser histories, so identifiers in URIs leak personal data. | Say that link URIs mustn't contain personal identifiers. |

## Required fields and unknown values

| № | What the standard says | Why it matters | Suggestion |
| --- | --- | --- | --- |
| 7 | `Address` is "0, Many (SHOULD)" in `specification.md` [specification.md L16] but `1..*` in `person.json` [person.json L123]. | Decides whether a child with no known address can conform. | Agree one cardinality. |
| 8 | There's no way to say "no fixed abode" or "address not known", although `person.json` needs at least one address [person.json L121–125]. | Some children in youth justice have no fixed abode, or an address that isn't known. As it stands, their records can't conform. | Add a way to record no fixed abode and address not known, or make `Address` optional. |
| 9 | `Gender`, `EthnicCode` and `Deceased` are 1..1 on `Person` [person.json L99–103, L181–190, L203–211], with no guidance on "not known" or "not stated". | A system that doesn't hold a value must either leave the field out, and not conform, or invent one, such as `deceasedStatus: false`. | Say how to record "not known" and "not stated" for each, or make them 0..1. |
| 10 | The `Gender` row in `specification.md` has no cardinality: the code-list name is in that column [specification.md L23]. `person.json` says 1..1 [person.json L183]. | It's unclear whether `Gender` must always be sent. | Fix the row. |
| 11 | `DateOfBirth` is 1..1, but its `date` is 0..1 [person.json L79, L86], while the README says a conformant record "MUST include" a date of birth [README.md L46]. | It's unclear whether a record with an unknown date of birth conforms. | Say whether `DateOfBirth` with only an accuracy indicator is enough. |
| 12 | `DateOfBirth.date` must be a full `YYYY-MM-DD` date [person.json L87]. | A partly known date needs a placeholder day or month. A receiver that ignores the accuracy indicator will then match on the placeholder. | Allow a year or year-and-month form, or warn receivers that they must read the indicator. |
| 13 | `ConnectedPerson` needs a `Name` [person.json L285–287]. | A parent or carer known only by role can't be recorded. | Allow a name to be missing where it's not known, with a reason. |

## Names

| № | What the standard says | Why it matters | Suggestion |
| --- | --- | --- | --- |
| 14 | `Name` is 1..1 [person.json L37–40], so aliases and previous names can't be sent, and `use` on the only name adds little [person.json L63–73]. | Aliases and previous names are common in youth justice, and matter for matching a child across agencies. | Make `Name` 1..* with `use`, as FHIR's `HumanName` does. |
| 15 | `familyName` is 1..* in the tables [person.json L43–47; specification.md L9], but a single string in the example [specification.md L48]. | Systems may disagree on whether it's a list. | Pick one, and make the example match. |

## Addresses and contact details

| № | What the standard says | Why it matters | Suggestion |
| --- | --- | --- | --- |
| 16 | `UPRN` and `USRN` are `Float16` [person.json L155–166; specification.md L21–22]. A 16-bit float holds numbers only up to 65,504, so it can't hold a UPRN, which Ordnance Survey defines as an integer of up to 12 digits; a USRN has up to 8 [OS AddressBase; OS AddressBase Premium]. | Any system that follows the type literally will reject or corrupt property references; a 32-bit float rounds a 12-digit UPRN to a different number. Our draft API copied the type, and we've proposed changing it. | Make them numeric strings of up to 12 and 8 digits, as we're doing: for example, a pattern of `^[0-9]{1,12}$` for UPRN, which may have leading zeros, and `^[1-9][0-9]{0,7}$` for USRN, which never does. A padded and an unpadded UPRN are the same, as the OS Places API's integer `uprn` parameter implies [OS Places API], so UPRNs should be compared by value; the standard could say so. 64-bit integers would also work. |
| 17 | `postcode` has no format or normalisation rule [person.json L149–153]. | Postcodes must be normalised, for example for spaces and case, before records can be matched across systems. | Give a format, or point to one. |
| 18 | Contact details (`PersonalContact`) are on `ConnectedPerson` only [person.json L418–436], and `Address.use` is on `Person` only [person.json L167–177]. | A child's own phone number has nowhere to go, and a connected person's address can't say how it's used. | Put both on both entities, or say why not. |

## Code lists

| № | What the standard says | Why it matters | Suggestion |
| --- | --- | --- | --- |
| 19 | Code-list names differ between the files: `NameUseCode` and `PersonNameUseCode` [person.json L70; specification.md L12], and `PersonPhenotypicSex` and `PersonSexCode` [person.json L198; specification.md L24]. | Suppliers can't tell whether these are the same list. | Use one name for each list. |
| 20 | No code values are listed; every list points to an outside page [person.json L69–72, L173–176, L186–189, L197–200, L207–210, L229–232]. Some of those are FHIR's continuous-build pages (`build.fhir.org`), which change without notice. | Systems can't check their values against the standard, and the lists may change under them. | List the values, or point to versioned, published lists. |

## Connected people and matches

| № | What the standard says | Why it matters | Suggestion |
| --- | --- | --- | --- |
| 21 | `RelatedPerson.relationship` is an `Object` with no structure, pointing to a separate specification [person.json L224–233]. | Systems can't plan how to code relationships yet. | Publish the relationship model, or give an interim code list. |
| 22 | `Link`, `Telephone Number` and `Professional` aren't defined [person.json L220, L244–246, L431], and `ConnectedPerson`'s `Identifier` is 0..* [person.json L265]. | With no identifier, it's unclear what a `RelatedPerson.ref` to a `ConnectedPerson` should point to. | Define these types, and say how to refer to a connected person with no identifier. |
| 23 | `ConnectedPerson` is described as having "different cardinalities for all data fields" [person.json L260], but many are the same as on `Person`, such as `Name` and its parts. | A small source of confusion. | Reword the description. |
| 24 | `matchedPersonRef` is 0..1, "if a match has been identified" [person.json L251–254, L437–441]. It doesn't say who identified the match, how confident it is, or whether a candidate counts. | A wrong match exposes one child's data to people working with another. Receivers need to know whether a link has been confirmed. | Say that it's for confirmed matches only, or add confidence and who confirmed it. |

## Time and provenance

| № | What the standard says | Why it matters | Suggestion |
| --- | --- | --- | --- |
| 25 | There's one current set of details, with no effective dates, history or record of which organisation supplied each detail. | When several agencies hold different details for a child, a Single View system needs to know which is newer and where each came from. | Add optional effective dates and a source organisation, or say that this is out of scope. |

## Scope and typos

| № | What the standard says | Why it matters | Suggestion |
| --- | --- | --- | --- |
| 26 | The scope is children's and adult social care, "focussing initially" on identifying fields [README.md L12, L17], with no exclusions. The effective dates in item 1 apply to versions, and nothing says when systems must conform. Youth justice isn't mentioned. | We can't tell whether youth justice systems are expected to supply records, consume them or neither. | Say whether youth justice is in scope, and when. |
| 27 | `Deceased.date` is described as "ISO8601 formatted date of birth" [person.json L115]. `specification.md` has "Person.Addres.UPRN" [L21] and "dat of birth" [L14]. | `Deceased.date` could be misread. | Fix the typos. |

## Sources

- **The standard:** "Person Data Standard (Identification)", `github.com/SocialCareData/person-standard`, at commit `8719d35` (13 May 2026). Its files were read in full on 24 December 2026.
- **OS AddressBase:** Ordnance Survey, AddressBase technical specification, Address feature type, "UPRN": `https://docs.os.uk/os-downloads/addressing-and-location/addressbase/addressbase-technical-specification/feature-types/address`, read on 24 December 2026.
- **OS AddressBase Premium:** Ordnance Survey, AddressBase Premium technical specification, Street (Type 11 Record), "USRN": `https://docs.os.uk/os-downloads/products/addresses-and-names-portfolio/addressbase-premium/addressbase-premium-technical-specification/feature-types/street-type-11-record`, read on 24 December 2026.
- **OS Places API:** Ordnance Survey, OS Places API technical specification, "UPRN": `https://docs.os.uk/os-apis/accessing-os-apis/os-places-api/technical-specification/uprn`, read on 24 December 2026. It takes `uprn` as an integer and returns `UPRN` as a string.
- **Our comparison:** the YJB platform team's alignment report of 23 December 2026, which isn't published. Items 6 and 25 rest partly on our reading of the standard's intent, and are marked where they're inferred.
