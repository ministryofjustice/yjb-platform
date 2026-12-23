# Overnight briefing, 23 December 2026

This briefing covers the overnight batch that started on 22 December 2026. You chose 3 tasks before leaving [User 2026-12-22].

For each task, a `general-purpose` agent wrote one new file, then a read-only `Plan` agent audited it against the sources. This repo has no `code-reviewer` agent type, so `Plan` stood in. I spot-checked each audit's main evidence and sent the fixes back to the writer, then linted each file again. All 3 files pass markdownlint. No agent changed any other file, staged anything or went online. No agent hit a rate limit.

You committed the UI summaries and api-patch-009 as `9b32e6a` while the batch was running. The content didn't change, so every output refers to that version.

## Outputs

All 3 files are in `claude-exploration/` and are untracked.

| Output | What it is | Audit verdict | Fixes applied |
| --- | --- | --- | --- |
| `duplicate-records-mitigation-draft-2026-12-22.md` | Task 2: how to reduce the risk of duplicate child records. It has 10 causes (S1–S10), the controls already in the design, options A–D, a placeholder for MAIS's thoughts with 9 questions, and 21 gaps | Approve with required edits | 9 required, 11 suggestions |
| `ui-summaries-r6-r12-proposals-2026-12-22.md` | Proposed wording for review items R6–R12 on `data-sync-ui-summaries.md`, as rendered change blocks, with options and 7 questions for you. New gaps are numbered 8–12 | Approve with required edits | 9 required, 15 suggestions |
| `api-patch-009-open-points-options-2026-12-22.md` | Options for the patch's 6 open points, each marked (Recommended) and (Closest to REST), with knock-on effects and 9 questions for you | Approve with required edits | 9 required, 7 suggestions |

## Validation and corrections

- **Duplicates summary:**
  - The draft cited AP06 L239 for Episode IDs. L239 is about Offence and ASB IDs, and Episode IDs are AP06 L380.
  - It said v12 requires a date of birth for every Stage. In fact the young person's details are optional in a Stage, but where they're given, the date of birth is required.
  - It misread a walkthrough remark: the participant meant more than one AssetPlus record for the same child, not several search results. That remark is now cited as first-hand evidence that duplicates exist today.
  - Option B3 proposed `409` for a probable match. It now uses `422`, because `409` keeps its single meaning of an identifier mismatch (Q21).
- **R6–R12 proposals:**
  - The R12 wording said the SE update became complete at step 39, which contradicted step 29. It now says the update is no longer waiting for review.
  - The draft said AP02's GE034 covers only one rule. It covers both of the rules `createStage` cites it for, so the real problem is that `rule: GE034` doesn't say which was broken.
  - R7 is now framed as an addition to your quiet-rebase decision, not as part of it. It needs your agreement.
  - The error table gained a `404` row and a `422` row for attachments that aren't `clean`.
- **Patch-009 options:**
  - The `412` gives the new `ETag` in the body only, not in a header, so the patched `422` (header) and the `412` (body) are inconsistent. This is now a knock-on item.
  - Several inferences are now marked ⚠️, including one the spec itself marks in `updateStage`.
  - The point 2 analysis adds that once the `422` saves the body, the precondition exception in RFC 9110 §13.2.1 arguably no longer applies.

## Things for your attention

1. **MAIS's thoughts:** there's no written source on disk, so the duplicates draft has a marked placeholder. The agent also drew on the restricted transcript of the 11 December 2026 walkthrough, which has a long exchange about duplication. It names no participant except you, and doesn't link anyone to MAIS. You may want to check whether one participant's questions are MAIS's.
2. **An error in an existing document:** `api-scope-and-options.md` L138 (§2 item 15) includes episode IDs in a list cited to AP06 L239, L662 and L670, but none of those lines covers episodes. The episode rule is AP06 L380. I didn't change it.
3. **Patch 009's header note:** it says the countersignature inference is marked ⚠️ "in both places". Because it comes straight after a mention of `PreconditionFailed`, where the wording isn't marked, it's easy to misread.
4. **Patch 009 and attachments:** the patch says its `422` is the only one `completeStage` returns. But `proposed-transfer-api.yaml` gives a completing `PUT` a `422` for an attachment that isn't `clean`.
5. **Task 1:** the R6–R12 proposals are ready to go through together, then apply to `data-sync-ui-summaries.md`. R13–R16 are still to go through after that.

## Checks the guardrails held back

- **No internet:**
  - The RFC 9110, 9111 and 9457 section numbers and wording are from memory, and each is marked as unchecked.
  - So is the IETF `Idempotency-Key` draft's status and behaviour.
- **Not read:** the AP03 workbook, the prototype spreadsheet and the meeting recording.
- **Classified markings:** none were found in AP02, AP06, the v12 XSDs or the walkthrough transcript. No quote from a restricted document is longer than 2 sentences.
