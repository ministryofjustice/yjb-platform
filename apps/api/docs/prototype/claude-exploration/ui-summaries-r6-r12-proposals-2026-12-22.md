# UI summaries: proposals for review items R6–R12

Proposed changes to `../data-sync-ui-summaries.md` for review items R6–R12. Nothing here has been applied. Owen Blacker decides which to accept, amend or reject.

Written 22 December 2026, unattended, so nothing here has been discussed yet. Revised the same day after an independent review.

## How to read this

- **Change blocks:** each shows the old text as a blockquote, then "becomes", then the new text. Bold marks only the words that differ. Where a block is wholly new, it has no bold.
- **Existing bold:** the gap labels in `../data-sync-ui-summaries.md` are already bold. Where an old block quotes one, it says so. The bold labels in the new gaps follow the same style, and don't mark changes.
- **Table rows:** a change to a table row shows only the cell that changes, and names the step and column.
- **Gap numbers:** existing gaps 1–7 keep their numbers. The new gaps proposed here are numbered 8–12 provisionally. If you reject one, the later ones take the next unused number when they're applied, and the cross-references to them, such as "(gap 9)", "gap 10" and "See proposed gap 12", need updating to match.
- **Speculation:** the whole "What the user sees" column is already marked as speculation [data-sync-ui-summaries.md L7]. Proposed text that goes beyond what a source says is marked ⚠️ as well.

## R6: error responses

The reviewer said that only the happy path is covered, and nothing says what the user sees when a call fails.

### Options for R6

- **Option A (Recommended):** a new section, "When a call goes wrong", with one table row for each response, and a short gap 8 for the open points. It matches the document's table format and keeps the gaps short.
- **Option B:** one gap 8 with a sub-bullet for each response. It's shorter, but most of it isn't a gap or a question, and the sub-bullets would each need up to 4 sentences.
- **Option C:** a gap for each response (8–16). Each can be resolved on its own, but it uses 9 numbers and repeats the lists of steps.

### Proposal for R6 (option A)

New section, before "Gaps and questions":

> ## When a call goes wrong
>
> The tables above show only the responses on the diagram. Any call can fail instead. This table says what the user might see then. ⚠️ Speculation, as for the tables above: no source says what a CMS shows.
>
> | Response | Instead of steps | User | What the user sees |
> | --- | --- | --- | --- |
> | `412` with `outcome: conflict` | Any `PATCH` (8, 17, 21, 23, 25, 27, 37 and 45) or `PUT` (10, 29, 41 and 47) | YJS or SE | The user's latest changes haven't been saved, because some of the same fields were changed elsewhere first. The CMS lists those fields and asks the user which value to keep, then saves again [swagger.yaml `PreconditionFailed`, `StageOutcome`]. After a `PUT`, the Stage isn't complete. |
> | `412` with `outcome: rebased` | Any completing `PUT` (10, 29, 41 and 47) | YJS or SE | The Stage hasn't been completed. Other changes have been merged into it, so both people need to sign it off again. The CMS shows the merged Stage, ready for the new sign-off [swagger.yaml `completeStage`, `PreconditionFailed`]. |
> | `422` with `rule: GE034` | Creating a Stage (6, 15, 19 and 35) | YJS or SE | The user can't start a new Stage. Either their organisation already has one open for this child, or it can't create this type of Stage, and the response doesn't say which (gap 8). If one is already open, the CMS offers to open it [swagger.yaml `createStage`]. |
> | `422` for an attachment | Any completing `PUT` (10, 29, 41 and 47) | YJS or SE | The Stage hasn't been completed, because an attachment hasn't passed its virus check yet, or has failed it. The CMS shows which attachments are affected, and the user tries again once the check has passed, or removes the attachment [proposed-transfer-api.yaml `POST /children/{ypid}/assetplus/stages/{stageid}/attachments`]. |
> | `403` | Any `PATCH` or `PUT`, and recording a review decision (39) | YJS or SE | The user can't change this Stage, because it has already been completed or belongs to another organisation [swagger.yaml `StageNotEditable`]. At step 39, the user's role doesn't allow them to accept or reject Stages, so the CMS asks them to pass the review to someone who can (gap 6) [proposed-transfer-api.yaml `Forbidden`]. |
> | `404` | 6, 13, 15, 19, 35 and 43 | YJS or SE | The national record has no child with this ID, so the CMS asks the user to check which child they're working on [swagger.yaml `ChildNotFound`]. |
> | `409` | Most calls that name a child or a Stage | YJS or SE | The details the CMS holds for this child or Stage don't match the national record. The CMS asks the user to check the child's identifiers. It can't say more, because the platform gives no details of other children [swagger.yaml `ChildIdentifierConflict`, `StageIdentifierConflict`]. |
> | `428` | Any `PATCH` or `PUT` | YJS or SE | Nothing, if the CMS can fetch the Stage's current `ETag` and send the change again. Otherwise, a message that the change couldn't be sent to the national record, and that the CMS supplier needs to fix it [swagger.yaml `PreconditionRequired`]. |
> | No response, or `500` | Any step | YJS or SE | After a `PATCH`, the user's changes are saved in the CMS but not yet on the national record, and the CMS says it will keep trying. After a completing `PUT`, the Stage stays locked and shows as waiting to be completed, not as complete, until the CMS gets an answer [swagger.yaml `completeStage`]. The CMS sends a `PATCH`, a `PUT` or a `POST` to create a Stage again with the same `Idempotency-Key`, so it isn't applied twice [swagger.yaml `createStage`, `updateStage`, `completeStage`]. A `GET` is simply sent again. |

New gap 8:

<!-- markdownlint-disable-next-line MD029 -->
> 8. **The error responses need checking.** The section "When a call goes wrong" is draft wording. `rule: GE034` on `createStage` covers 2 different refusals, one Stage in progress and which stage types the organisation can create, so it doesn't tell the CMS which one applies [swagger.yaml `createStage`; AP02 L520 GE034]. The spec says a `412` means that "another organisation's change reached the platform first", but no other organisation can change a partial Stage [swagger.yaml `StageNotEditable`, `getStage`], so a `412` could come only from another user or session in the same organisation.

Notes on the proposal:

- **Sources for the "no response" row:** the CMS saves first, then pushes [session-context.md L51]. "Any other response, or no response, means the Stage is still partial", and the CMS locks the Stage once it has sent the `PUT` [swagger.yaml `completeStage`].
- **Additions beyond the reviewer's list:** `500` is added to the "no response" row, because the user would see much the same. The `404` row and the attachment `422` row are added too, because the spec gives them on calls in this flow.
- **Left out:** `400` and `405` are left out. Like `428`, they mostly mean a fault in the CMS, but they aren't on any call where the CMS can recover by itself. ⚠️ A `400` at step 3 might mean the user left out the child's identifier [swagger.yaml `BadRequestChildDetails`].
- **Step 31:** the `422` at step 31 is already in the main table, so it's not repeated here. Under patch 009, it saves the draft [api-patch-009-refused-put-saves-draft.patch; User 2026-12-22].
- **What GE034 says:** "There can only be one Assessment stage in progress at any one time", and "The stages available to select will depend on whether the user is a YOT or Secure Estate practitioner" [AP02 L520 GE034]. So it covers both rules that `createStage` cites it for. The spec reads the first as one partial Stage for each child and each organisation, with a Review Stage exception [swagger.yaml `createStage`].

## R7: a quiet rebase when fields overlap

The reviewer said that the CMS can't rebase quietly at step 43 if the accepted Stages changed fields that the YJS draft also changed.

### Options for R7

Owen's decision is that the CMS rebases quietly [User 2026-12-18; User 2026-12-22]. That decision didn't cover a field changed on both sides, so each option below adds to it and needs Owen's agreement. ⚠️ No source covers the CMS's own rebase. For a `412`, the spec has the CMS resolve the conflict [swagger.yaml `updateStage`], which supports option A.

- **Option A (Recommended):** rebase quietly where no field overlaps. Where one does, show the user both values and ask them to choose before the save at step 44. Nothing is lost without the user knowing, and the quiet case is unchanged.
- **Option B:** keep the draft's value quietly, and flag the overlapping fields in the draft afterwards. The rebase stays fully quiet, but the user may not notice that their draft overrides what they've just accepted.
- **Option C:** take the SE update's value quietly, and show the user's earlier value alongside it. This respects the accepted update, but silently replaces the user's own work.

### Proposal for R7 (option A)

Step 43 row, "What the user sees" column:

> Nothing yet: the CMS rebases the draft quietly [User 2026-12-18]. Next, the user sees the YJS update as a draft, ready for them to edit. They might also see that the SE update is now in the child's history, and perhaps the changes it made, in case they need to change their draft to reflect them [User 2026-12-22].

becomes

> Nothing yet, **unless a field was changed on both sides**: the CMS rebases the draft quietly [User 2026-12-18]. **If the SE update or the YJS Review changed any of the same fields as the draft, the CMS first shows the user both values and asks which to keep (gap 9).** Next, the user sees the YJS update as a draft, ready for them to edit. They might also see that the SE update is now in the child's history, and perhaps the changes it made, in case they need to change their draft to reflect them [User 2026-12-22].

New gap 9:

<!-- markdownlint-disable-next-line MD029 -->
> 9. **A quiet rebase isn't always possible at step 43.** If the SE update or the YJS Review changed a field that the draft YJS update also changed, someone has to choose which value to keep. This draft proposes that the CMS asks the user, and rebases quietly only where no field overlaps. The sources also disagree on who rebases: the diagram says the CMS [data-sync-sequence.md, step 43 note], but `listStages` says the platform returns a "rebased" Stage [swagger.yaml `listStages`].

Notes on the proposal:

- **Who rebases:** `updateStage` says that "the CMS rebases this partial Stage" [swagger.yaml `updateStage`], which agrees with the diagram. `completeStage` and `createStage` also put the rebase on the CMS or the organisation [swagger.yaml `completeStage`, `createStage`]. The `listStages` wording may come from the platform's own rebase of a stale push [swagger.yaml `updateStage`; session-context.md L51], which is a different sense of "rebase". If the platform did rebase here, it would need a way to report overlapping fields, as `StageOutcome.conflicting_fields` does for a `412`.
- **The step 43 arrow:** it lists `[InitialYJS, SEUpdate, YJSReview]`, but `listStages` also returns the caller's own partial Stages [swagger.yaml `listStages`], so it would include `YJSUpdate` too. This doesn't change what the user sees.
- **Gap 4:** gap 9 qualifies gap 4's resolution for fields changed on both sides, without reopening it. If option A is accepted, gap 4 may need a pointer to gap 9.

## R8: hearing about the other organisation's completed Stages

The reviewer said that nothing tells the YJS user that the SE completed its update, or tells the SE that its update was accepted or that Stages await its review.

### Options for R8

- **Option A (Recommended):** a gap only. This document covers only responses to the calls on the diagram [data-sync-ui-summaries.md L3], and the diagram leaves these calls out for now [User 2026-11-27].
- **Option B:** the gap, plus a short note at the top of "The YJS takes in the SE update", saying what the YJS user might see before step 30. It's more helpful to the reader, but describes calls that aren't on the diagram, so it can't give step numbers.

### Proposal for R8 (option A)

New gap 10:

<!-- markdownlint-disable-next-line MD029 -->
> 10. **The diagram doesn't show how each organisation hears about the other's completed Stages.** Between steps 29 and 30, nothing tells the YJS user that the SE has completed its update: `PATCH` notifications cover only partial Stages, and `PUT` responses carry none [swagger.yaml `updateStage`]. Nor is the SE told that its update was accepted (step 39), which AP02 requires: "The system must automatically notify the Secure Establishment once an update is accepted" [AP02 L887 SE014]. The SE isn't told either that the YJS Review and YJS update await its review (steps 41 and 47). The design covers all of these with the `GET /reviews` inbox and the optional `stage.shared` and `review.accepted` webhooks [proposed-transfer-api.yaml `/reviews`, `/subscriptions`; User 2026-11-23 Q38], which the diagram leaves out for now [data-sync-sequence.md, "How this differs from the slide", items 4 and 6].

Notes on the proposal:

- **Link to gap 3:** gap 3 already says that a CMS would probably check `GET /reviews` before step 30. Gap 10 says how the user would know to look.
- **A source gap:** `/subscriptions` says the polled inboxes are the source of truth, and that they replace the notice of "acceptance of an update (AP02 L887 SE014)" [proposed-transfer-api.yaml `/subscriptions`]. But `GET /reviews` lists only Stages awaiting the caller's own review [proposed-transfer-api.yaml `/reviews`]. Without the webhook, the SE could learn of the acceptance only by polling `…/stages/SEUpdate/reviews`, or `…/stages/SEUpdate/history` for a `review_accepted` event [proposed-transfer-api.yaml `/children/{ypid}/assetplus/stages/{stageid}/reviews`, `/children/{ypid}/assetplus/stages/{stageid}/history`, `StageHistoryEvent`]. So a CMS without webhooks "loses nothing but timeliness" [proposed-transfer-api.yaml `/subscriptions`] only if it polls every Stage it has shared.
- **YJS equivalent:** for YJS-to-YJS caretaking, AP02 has the same requirement: "The system must automatically notify the other YOT once an update is accepted" (YOT is the old name for a YJS) [AP02 L864 YY022].

## R9: the SE's draft isn't mentioned at step 19

The reviewer said that `POST …/stages` carries no notification, so the YJS user doesn't learn of the SE's draft until step 21.

### Options for R9

- **Option A:** add a sentence to step 19. It describes the flow as it is, but leaves the design question unrecorded.
- **Option B:** a gap asking whether `createStage` should carry a notification. It records the design question, but the step 19 row still doesn't tell the reader.
- **Option C (Recommended):** both. The row is accurate now, and the gap keeps the question open.

### Proposal for R9 (option C)

Step 19 row, "What the user sees" column:

> A new YJS update Stage is open for the user to fill in.

becomes

> A new YJS update Stage is open for the user to fill in. **Nothing yet tells the user that the secure establishment has also started an update. They find out when they first save (step 21).**

New gap 11:

<!-- markdownlint-disable-next-line MD029 -->
> 11. **The YJS user learns of the SE's draft only when they first save.** `createStage` returns only the new `stageid`, its `ETag` and a `Location` header, with no notification [swagger.yaml `createStage`], so the user may have entered data before step 21 tells them. Should the `201` also carry a `Notification`, as the `200` from `updateStage` does [swagger.yaml `updateStage`]? That would warn the user earlier, but it would change the decision that notifications come on `PATCH` responses [User 2026-11-26].

Notes on the proposal:

- **Why it matters:** in today's process, "There can only be one Assessment stage in progress at any one time" [AP02 L520 GE034]. Two organisations editing in parallel is new behaviour [data-sync-sequence.md, "Key", shaded bands], so an earlier warning may help.
- **The SE side:** at step 17, the SE is told nothing because there's no other partial Stage yet [data-sync-sequence.md, step 17], so the SE has no equivalent gap.

## R10: the notification's message and contact address

The reviewer said that steps 21–27 could mention that a `Notification` has a human-readable `message` and a `contact` email address that the CMS could show.

### Options for R10

- **Option A (Recommended):** add 2 sentences to the introduction of "Both organisations edit their draft Stages". It's said once, and covers all 4 rows.
- **Option B:** add a sentence to each of rows 21, 23, 25 and 27. Each row then stands on its own, but the sentence is repeated 4 times.

### Proposal for R10 (option A)

Introduction to "Both organisations edit their draft Stages":

> These steps are new behaviour, shown in a shaded band on the diagram. A notification says that the other organisation's Stage exists or has changed, never what is in it [swagger.yaml `updateStage`].

becomes

> These steps are new behaviour, shown in a shaded band on the diagram. A notification says that the other organisation's Stage exists or has changed, never what is in it [swagger.yaml `updateStage`]. **Each notification has a human-readable `message` and a `contact` email address [swagger.yaml `Notification`]. ⚠️ Speculation: the CMS could show the message as it is, and offer the address so that the user can get in touch with the other organisation.**

New gap 12:

<!-- markdownlint-disable-next-line MD029 -->
> 12. **The spec doesn't say whose address `contact` is.** It's "A contact email address for the notification" [swagger.yaml `Notification`], but it could be the practitioner who saved the other Stage, or a team mailbox. That affects what the CMS tells the user, and whether a practitioner's address should be shared with another organisation.

## R11: what step 33 compares with

The reviewer said that step 33 could say that `…/changes` compares with the previous completed Stage, and that the arrow answers 2 `GET`s.

### Proposal for R11

There's one proposal, including a sentence on printing that goes beyond what the reviewer asked.

Step 33 row, "Diagram text" column:

> "200 SE update, and what changed"

becomes

> "200 SE update, and what changed". **Answers both `GET`s at step 32**

Step 33 row, "What the user sees" column:

> The SE update, with the changes it makes to the child's AssetPlus highlighted.

becomes

> The SE update, with the changes it makes to the child's AssetPlus **since the previous completed Stage, the Initial YJS Stage,** highlighted. **The user can also print the changes, or save them as a PDF.**

Notes on the proposal:

- **Sources:** the first call is `getStage` [swagger.yaml `getStage`]. The second gives "Changes in this stage compared with the previous completed stage" [proposed-transfer-api.yaml `/children/{ypid}/assetplus/stages/{stageid}/changes`]. The response names the Stage it was compared with, in `compared_with_stageid` [proposed-transfer-api.yaml `StageChanges`].
- **The printing sentence is sourced:** AP02 requires that the receiving YJS can "identify the changes made", and says that it "should also be able to extract to PDF and print the changes if required" [AP02 L888 SE006, L865 YY010]. The `…/changes` route returns a PDF for `Accept: application/pdf` [proposed-transfer-api.yaml `/children/{ypid}/assetplus/stages/{stageid}/changes`]. Drop the sentence if you'd rather keep the row short.
- **Ordering:** "previous" assumes that Stages are ordered by `completed_at`, which is inferred, not confirmed [swagger.yaml `Stage`, `based_on`].

## R12: what happens when the SE update is accepted

The reviewer said that step 39 could say that the SE update becomes `completed` and that the SE is told.

### Proposal for R12

Step 39 row, "What the user sees" column:

> The user has accepted the SE update.

becomes

> The user has accepted the SE update. **It's no longer waiting for review, and the secure establishment will be told that it was accepted (gap 10).**

Notes on the proposal:

- **Why not "now complete":** the SE update was already complete and in the child's record at step 29, as `completed_shared` [data-sync-ui-summaries.md, step 29 row]. Accepting it changes only its status.
- **Sources:** on accept, "the stage becomes `completed` and the sender is notified" [proposed-transfer-api.yaml `POST /children/{ypid}/assetplus/stages/{stageid}/reviews`, the "Accept" bullet under "Replaces Update Acceptance or Rejection"]. AP02 requires the notice, and says "If a transfer is accepted, the status of the stage changes to 'Completed'" [AP02 L887 SE014, L864 YY022].
- **How the SE is told:** that's not shown on the diagram, and gap 10 covers it.
- **A source inconsistency:** `StageStatus` defines `completed` as "complete, and not shared with another organisation", and calls `completed_shared` "final" [swagger.yaml `StageStatus`]. An accepted SE update was shared, and moves on from a status said to be final, so either the definitions or the move from `completed_shared` to `completed` needs changing. This doesn't change what the user sees.

## Source gaps and inconsistencies found

- **`412` in this flow:** the spec blames "another organisation's change", but only the owning organisation can change a partial Stage [swagger.yaml `PreconditionFailed`, `StageNotEditable`, `getStage`]. See proposed gap 8.
- **`rule: GE034` doesn't say which rule was broken:** `createStage` cites GE034 both for which stage types an organisation may create and for one partial Stage for each child [swagger.yaml `createStage`]. AP02's GE034 does cover both [AP02 L520 GE034], but the response can't tell the CMS which one applies. See proposed gap 8.
- **A second `422` on a completing `PUT`:** a `PUT` listing an attachment that isn't `clean` gets `422` [proposed-transfer-api.yaml `POST /children/{ypid}/assetplus/stages/{stageid}/attachments`]. Patch 009 says the `422` for other organisations' Stages is "the only `422` that `completeStage` returns" [api-patch-009-refused-put-saves-draft.patch, item 5], and `completeStage` in swagger.yaml describes only that one.
- **Who rebases:** the CMS, according to the diagram, `updateStage`, `completeStage` and `createStage`, or the platform, according to `listStages` [data-sync-sequence.md, step 43 note; swagger.yaml `updateStage`, `completeStage`, `createStage`, `listStages`]. The `listStages` wording may mean the platform's rebase of a stale push [session-context.md L51]. See proposed gap 9.
- **The step 43 arrow** leaves out the caller's own partial `YJSUpdate`, which `listStages` returns [swagger.yaml `listStages`].
- **`Notification.contact`** doesn't say whose address it is [swagger.yaml `Notification`]. See proposed gap 12.
- **`StageStatus`:** `completed` is defined as "not shared", and `completed_shared` as "final", which doesn't fit an accepted shared Stage [swagger.yaml `StageStatus`]. See R12.
- **Telling the sender about an acceptance** relies on an optional webhook, or on polling each shared Stage's reviews or history, although `/subscriptions` says the polled inboxes replace the SE014 notice [proposed-transfer-api.yaml `/subscriptions`, `/reviews`]. See R8.
- **No `operationId`s in proposed-transfer-api.yaml:** its routes are cited here by path.

## Questions for Owen

1. **R6:** option A, B or C? Is the wording for each response right, and should the `500`, `404` and attachment `422` rows be included?
2. **R7:** option A, B or C? And who rebases at step 43: the CMS or the platform?
3. **R8:** option A or B?
4. **R9:** option A, B or C? Should `createStage` carry a `Notification`?
5. **R10:** option A or B? Do you want gap 12?
6. **R11:** keep or drop the sentence about printing the changes?
7. **R12:** should the `StageStatus` inconsistency become a gap in the summaries, or a note for a later patch?
