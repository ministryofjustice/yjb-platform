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
| 19 | YJS | "201 stageid YJSUpdate, ETag" | A new YJS update Stage is open for the user to fill in. |

## Both organisations edit their draft Stages

These steps are new behaviour, shown in a shaded band on the diagram. A notification says that the other organisation's Stage exists or has changed, never what is in it [swagger.yaml `updateStage`].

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
| 33 | YJS | "200 SE update, and what changed" | The SE update, with the changes it makes to the child's AssetPlus highlighted. |
| 35 | YJS | "201 stageid YJSReview, ETag". Note: "Holds both open Stages, YJS update and YJS Review, in the central store." | A new YJS Review Stage is open for the user to fill in. The user's YJS update is still saved as a draft. |
| 37 | YJS | "204 No Content" | The user's changes to the YJS Review have been saved. |
| 39 | YJS | "201 Review". Note: "SE update becomes completed" | The user has accepted the SE update. |
| 41 | YJS | "200 status: completed_shared". Note: "YJS Review appended to AssetPlus. Pending review created for the SE" | The YJS Review is complete, has been added to the child's AssetPlus record, and has been sent to the secure establishment to review. |

## The YJS finishes its own update

| Step | User | Diagram text | What the user sees |
| --- | --- | --- | --- |
| 43 | YJS | "200 [InitialYJS, SEUpdate, YJSReview]". Note: "Rebases open YJS update onto SE update and YJS Review" | Nothing yet: the CMS rebases the draft quietly [User 2026-12-18]. Next, the user sees the YJS update as a draft, ready for them to edit. They might also see that the SE update is now in the child's history, and perhaps the changes it made, in case they need to change their draft to reflect them [User 2026-12-22]. |
| 45 | YJS | "204 No Content" | The user's changes to the YJS update have been saved [User 2026-12-22]. |
| 47 | YJS | "200 status: completed_shared". Note: "YJS update appended to AssetPlus. Pending review created for the SE" | The YJS update is complete, has been added to the child's AssetPlus record, and has been sent to the secure establishment to review. |

## Gaps and questions

1. **Step 4 returns `200`, not `201`.** Creating a child is shown as "200 ypid", which matches `createChild` [swagger.yaml `createChild` `200` response]. But creating a Stage returns `201 Created` (steps 6, 15, 19 and 35) [swagger.yaml `createStage` `201` response]. `201` with a `Location` header would be closer to REST for `createChild` too. This doesn't change what the user sees.
2. **What a match looks like at step 2 isn't shown.** The diagram covers only "no match". When a possible match is found, the YJS user would need to choose between the existing record and a new one. This links to the summary on reducing duplicate child records.
3. **Step 31 may never be seen.** The diagram notes that a CMS would probably check `GET /reviews` first and not send the refused `PUT` [data-sync-sequence.md, "How this differs from the slide", item 3]. If so, the user sees the prompt to review the SE update before trying to complete their own Stage.
4. ~~**Whether to show the user a rebase at step 43** is open. A CMS could rebase quietly, or ask the user to check the merged draft before it's saved at step 45.~~ **Resolved 18 December 2026:** the CMS rebases quietly [User 2026-12-18]. The user next sees the YJS update as a draft, ready to edit. They might also see that the SE update is in the history, and the changes it made [User 2026-12-22].
5. ~~**Step 39 depends on the open question about accept and reject.** If incoming Stages don't need to be accepted or rejected, steps 38–39 go, and so does this message.~~ **Withdrawn 22 December 2026:** this document assumes that accept and reject are kept, until we decide otherwise [User 2026-12-22].
6. **The incoming Stage may need a different practitioner.** At step 31, the user who was working on the draft YJS update may not be the right person to review the SE update. How should the CMS and the API handle passing the review to someone else? [User 2026-12-22]
7. ~~**The spec doesn't say whether a refused `PUT` is saved.** At step 31, the user's Stage is still partial [swagger.yaml `completeStage`], and their changes up to step 24 are saved. But the spec doesn't say whether anything sent only in the refused `PUT` is kept, such as the countersignatures [swagger.yaml `completeStage` and its `422` response]. The countersignatures would need redoing after the rebase anyway, because the countersignatories haven't seen the merged content [swagger.yaml `completeStage`].~~ **Resolved 22 December 2026:** at steps 30–31, the platform treats the refused `PUT` like an equivalent `PATCH`: a partial update to the draft Stage, without trying to complete it [User 2026-12-22]. The spec doesn't say this yet [swagger.yaml `completeStage`]. Its `422` response would also need to give the Stage's new `ETag`, as the `updateStage` responses do. The countersignatures would still need redoing after the rebase, because the countersignatories won't have seen the merged content [swagger.yaml `completeStage`].
