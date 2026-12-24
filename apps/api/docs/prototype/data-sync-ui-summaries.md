# Data-sync user flow: what users see in their UI

What the YJS user and the SE user might see in their case management system (CMS) each time it gets a response from the new YJP. Each row gives the step number from `data-sync-sequence.md`, the text on that step's arrow, and any note next to it [User 2026-12-18].

Written 2026-12-18.

> ⚠️ Speculation: the sentences in the "What the user sees" column are draft wording. No source says what a CMS shows. They follow from what the API returns [swagger.yaml `updateStage`, `completeStage`, `Notification`, `StageStatus`], but each CMS supplier will decide its own screens.

The Placement user isn't covered, because they work in the new YJP's web interface and make no API calls in the diagram (step 11).

## Creating the child's record and the first Stage

| Step | User | Diagram text | What the user sees |
| --- | --- | --- | --- |
| 2 | YJS | "200 [ ] (no match)" | No existing AssetPlus record matches this child's name, date of birth and postcode, so the user can go on to create one. |
| 4 | YJS | "200 ypid". Note before it: "Creates AssetPlus record in central store, including de-doop process" | The child's AssetPlus record has been created, and the CMS shows it is now linked to the national record. |
| 6 | YJS | "201 stageid InitialYJS, ETag" | A new Initial YJS Stage is open for the user to fill in. |
| 8 | YJS | "204 No Content", in the loop "As data is saved or entered" | The user's changes to the Initial YJS Stage have been saved. |
| 10 | YJS | "200 status: completed". Note: "Initial YJS Stage appended to AssetPlus" | The Initial YJS Stage is complete and has been added to the child's AssetPlus record. The CMS shows it as complete only now, not when the user signed it off [swagger.yaml `completeStage`]. |

## The SE and the YJS both start Stages

| Step | User | Diagram text | What the user sees |
| --- | --- | --- | --- |
| 13 | SE | "200 full AssetPlus data packet" | The child's full AssetPlus record, including the completed Initial YJS Stage. |
| 15 | SE | "201 stageid SEUpdate, ETag" | A new SE update Stage is open for the user to fill in. |
| 17 | SE | "204 No Content (no other partial Stage)" | The user's changes to the SE update have been saved. |
| 19 | YJS | "201 stageid YJSUpdate, ETag" | A new YJS update Stage is open for the user to fill in. If the response includes a notification, the CMS can also tell the user straight away that the secure establishment has started an update (gap 11). Otherwise, they find out when they first save (step 21). |

## Both organisations edit their draft Stages

These steps are new behaviour, shown in a shaded band on the diagram. A notification says that the other organisation's Stage exists or has changed, never what is in it [swagger.yaml `updateStage`]. Each notification has a human-readable `message` and a `contact` email address [swagger.yaml `Notification`]. The CMS could show the message as it is, and offer the address so that the user can get in touch with the other organisation [User 2026-12-24]. Whose address it is, such as the practitioner's or a team mailbox, is for implementers to decide [User 2026-12-24].

| Step | User | Diagram text | What the user sees |
| --- | --- | --- | --- |
| 21 | YJS | "200 Notification: the SE has a partial Stage open". Note: "YJS user is notified that a partial Stage has been created by the SE user" | The user's changes have been saved. A message says the secure establishment has also started updating this child's AssetPlus. |
| 23 | SE | "200 Notification: the YJS has a partial Stage open". Note: "SE user is notified that a partial Stage has been created by the YJS user" | The user's changes have been saved. A message says the YJS has also started updating this child's AssetPlus. |
| 25 | YJS | "200 Notification: the SE has saved changes since you were last told". Note: "YJS user is notified that edits have been made by the SE user" | The user's changes have been saved. A message says the secure establishment has saved more changes to its update since the user was last told. |
| 27 | SE | "200 Notification: the YJS has saved changes since you were last told". Note: "SE user is notified that edits have been made by the YJS user" | The user's changes have been saved. A message says the YJS has saved more changes to its update since the user was last told. |
| 29 | SE | "200 status: completed_shared". Note: "SE update appended to AssetPlus. Pending review created for the YJS" | The SE update is complete, has been added to the child's AssetPlus record, and has been sent to the YJS to review. |

## The YJS takes in the SE update

| Step | User | Diagram text | What the user sees |
| --- | --- | --- | --- |
| 31 | YJS | "422 rule: review of SE update pending, and YJS update not yet rebased onto it". Note before it: "Goes to finish YJS update. Required to accept the incoming Stage first." | The YJS update can't be completed yet. The CMS tells the user that their Stage has been saved, and that they need to take in an incoming Stage from the secure establishment first [User 2026-12-22]. |
| 33 | YJS | "200 SE update, and what changed". Answers both `GET`s at step 32 | The SE update, with the changes it makes to the child's AssetPlus since the previous completed Stage, the Initial YJS Stage, highlighted. The user can also print the changes, or save them as a PDF [AP02 L888 SE006; proposed-transfer-api.yaml `/children/{ypid}/assetplus/stages/{stageid}/changes`]. |
| 35 | YJS | "201 stageid YJSReview, ETag". Note: "Holds both open Stages, YJS update and YJS Review, in the central store." | A new YJS Review Stage is open for the user to fill in. The user's YJS update is still saved as a draft. |
| 37 | YJS | "204 No Content" | The user's changes to the YJS Review have been saved. |
| 39 | YJS | "201 Review". Note: "SE update becomes completed" | The user has accepted the SE update. It's no longer waiting for review, and the secure establishment will be told that it was accepted (gap 10) [proposed-transfer-api.yaml `POST /children/{ypid}/assetplus/stages/{stageid}/reviews`]. |
| 41 | YJS | "200 status: completed_shared". Note: "YJS Review appended to AssetPlus. Pending review created for the SE" | The YJS Review is complete, has been added to the child's AssetPlus record, and has been sent to the secure establishment to review. |

## The YJS finishes its own update

| Step | User | Diagram text | What the user sees |
| --- | --- | --- | --- |
| 43 | YJS | "200 [InitialYJS, SEUpdate, YJSReview]". Note: "Rebases open YJS update onto SE update and YJS Review" | Nothing yet, unless a field was changed on both sides: the CMS rebases the draft quietly [User 2026-12-18]. If the SE update or the YJS Review changed any of the same fields as the draft, the CMS first shows the user both values and asks which to keep (gap 9) [User 2026-12-24]. Next, the user sees the YJS update as a draft, ready for them to edit. They might also see that the SE update is now in the child's history, and perhaps the changes it made, in case they need to change their draft to reflect them [User 2026-12-22]. |
| 45 | YJS | "204 No Content" | The user's changes to the YJS update have been saved [User 2026-12-22]. |
| 47 | YJS | "200 status: completed_shared". Note: "YJS update appended to AssetPlus. Pending review created for the SE" | The YJS update is complete, has been added to the child's AssetPlus record, and has been sent to the secure establishment to review. |

## Gaps and questions

1. **Step 4 returns `200`, not `201`.** Creating a child is shown as "200 ypid", which matches `createChild` [swagger.yaml `createChild` `200` response]. But creating a Stage returns `201 Created` (steps 6, 15, 19 and 35) [swagger.yaml `createStage` `201` response]. `201` with a `Location` header would be closer to REST for `createChild` too. This doesn't change what the user sees.
2. **What a match looks like at step 2 isn't shown.** The diagram covers only "no match". When a possible match is found, the YJS user would need to choose between the existing record and a new one. This links to the summary on reducing duplicate child records.
3. **Step 31 may never be seen.** The diagram notes that a CMS would probably check `GET /reviews` first and not send the refused `PUT` [data-sync-sequence.md, "How this differs from the slide", item 3]. If so, the user sees the prompt to review the SE update before trying to complete their own Stage.
4. ~~**Whether to show the user a rebase at step 43** is open. A CMS could rebase quietly, or ask the user to check the merged draft before it's saved at step 45.~~ **Resolved 18 December 2026:** the CMS rebases quietly [User 2026-12-18]. The user next sees the YJS update as a draft, ready to edit. They might also see that the SE update is in the history, and the changes it made [User 2026-12-22]. For fields changed on both sides, see gap 9.
5. ~~**Step 39 depends on the open question about accept and reject.** If incoming Stages don't need to be accepted or rejected, steps 38–39 go, and so does this message.~~ **Withdrawn 22 December 2026:** this document assumes that accept and reject are kept, until we decide otherwise [User 2026-12-22].
6. **The incoming Stage may need a different practitioner.** At step 31, the user who was working on the draft YJS update may not be the right person to review the SE update. How should the CMS and the API handle passing the review to someone else? [User 2026-12-22]
7. ~~**The spec doesn't say whether a refused `PUT` is saved.** At step 31, the user's Stage is still partial [swagger.yaml `completeStage`], and their changes up to step 24 are saved. But the spec doesn't say whether anything sent only in the refused `PUT` is kept, such as the countersignatures [swagger.yaml `completeStage` and its `422` response]. The countersignatures would need redoing after the rebase anyway, because the countersignatories haven't seen the merged content [swagger.yaml `completeStage`].~~ **Resolved 22 December 2026:** at steps 30–31, the platform treats the refused `PUT` like an equivalent `PATCH`: a partial update to the draft Stage, without trying to complete it [User 2026-12-22]. ~~The spec doesn't say this yet [swagger.yaml `completeStage`]. Its `422` response would also need to give the Stage's new `ETag`, as the `updateStage` responses do.~~ Patch 009, applied on 24 December 2026, puts this in the spec, with the new `ETag` on the `422` [swagger.yaml `completeStage`; api-patch-009-refused-put-saves-draft.patch]. The countersignatures would still need redoing after the rebase, because the countersignatories won't have seen the merged content [swagger.yaml `completeStage`].
8. **What the user sees when a call fails isn't covered yet.** Deferred to 4 January 2027: this document covers only the happy path for now [User 2026-12-24]. The proposal is review item R6 in `claude-exploration/ui-summaries-r6-r12-proposals-2026-12-22.md`.
9. **A quiet rebase isn't always possible at step 43.** If the SE update or the YJS Review changed a field that the draft YJS update also changed, someone has to choose which value to keep. The CMS asks the user, and rebases quietly only where no field overlaps [User 2026-12-24]. The sources also disagree on who rebases: the diagram says the CMS [data-sync-sequence.md, step 43 note], but `listStages` says the platform returns a "rebased" Stage [swagger.yaml `listStages`].
10. **The diagram doesn't show how each organisation hears about the other's completed Stages.** Between steps 29 and 30, nothing tells the YJS user that the SE has completed its update: `PATCH` notifications cover only partial Stages, and `PUT` responses carry none [swagger.yaml `updateStage`]. Nor is the SE told that its update was accepted (step 39), which AP02 requires: "The system must automatically notify the Secure Establishment once an update is accepted" [AP02 L887 SE014]. The SE isn't told either that the YJS Review and YJS update await its review (steps 41 and 47). The design covers these with the `GET /reviews` inbox and the optional `stage.shared` and `review.accepted` webhooks [proposed-transfer-api.yaml `/reviews`, `/subscriptions`; User 2026-11-23 Q38], which the diagram leaves out for now [data-sync-sequence.md, "How this differs from the slide", items 4 and 6].
11. **The YJS user may learn of the SE's draft only when they first save.** `createStage` returned only the new `stageid`, its `ETag` and a `Location` header, so the user may have entered data before step 21 tells them. Patch 011, applied on 24 December 2026, lets the `201` optionally include a `notification`, under the same rule as `PATCH`, using "MAY" as RFC 2119 defines it [swagger.yaml `createStage`; api-patch-011-create-stage-notification.patch; User 2026-12-24]. If the platform includes it, step 21's notification moves to step 19, and step 21 may return `204` unless the SE has saved again in between.
12. **Not added: whose address a notification's `contact` is.** Proposed for review item R10, but left as a decision for implementers [User 2026-12-24].
