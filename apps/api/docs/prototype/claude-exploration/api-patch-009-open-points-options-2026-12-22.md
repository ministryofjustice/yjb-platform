# api-patch-009: options for the open points

Options for 6 open points in `api-patch-009-refused-put-saves-draft.patch`, written unattended on 22 December 2026 for Owen Blacker to decide. Nothing here changes the patch or `swagger.yaml`. Where spec wording is proposed, it is shown inline.

The patch encodes this decision: when `completeStage` (`PUT …/stages/{stageid}`) is refused with `422` because another organisation's completed Stage hasn't been taken in, the platform treats the `PUT` like an equivalent `PATCH` (`updateStage`). It saves the body as a partial update to the draft, without completing it [User 2026-12-22]. The patch also has the `422` return the new `ETag` [api-patch-009, description and second and third hunks].

RFC references in this document were checked against the published RFC text, and the `Idempotency-Key` draft against its datatracker page, on 23 December 2026.

## Summary

| Point | Recommended | Closest to REST | Same? |
| --- | --- | --- | --- |
| 1. "Removed" wording, and whether "like a `PATCH`" is sound | 1A: merge, as decided, and scope the "removed" sentence to a `PUT` that completes | 1C: a `4xx` applies nothing, and the CMS saves with its own `PATCH` | No: 1C reverses the decision of 22 December 2026 |
| 2. `If-Match` (`412`) or taken-in rule (`422`) first | 2C: precondition first, and the `412` body warns that the taken-in rule will also apply | 2A: precondition first, no warning | No, but 2C only adds a body field to 2A |
| 3. Does the `422` body say the save happened? | 3B: add `draft_saved`, `etag` and `blocking_stages` to the `422` body | 3C: RFC 9457 problem details with the same extension members | No: 3C changes the error format across the whole spec |
| 4. Idempotent retry of the refused `PUT` | 4B: say that a retry replays the original `422` and `ETag`, and that a resend after taking in needs a new key | 4B | Yes |
| 5. May the CMS unlock the Stage after the `422`? | 5A: yes, and it must clear the sign-off | No REST distinction: HTTP has no view on client-side locks | Not applicable |
| 6. Rule ID for this `422` | 6B: 2 API-owned codes, one for "review pending" and one for "not rebased", outside AP02's numbering | 6C: problem `type` URIs, with the same 2 codes | No: 6C depends on taking 3C |

## 1. The "removed" wording, and whether "like a `PATCH`" is sound

### Point 1: what the sources say

- **The "removed" sentence:** `completeStage` says a `PUT` "will replace the existing Stage with the new data", and properties not in the body "will be removed from the Stage" [swagger.yaml `completeStage`]. The patch leaves this sentence unchanged, but adds that, for the refused `PUT`, "properties that aren't in the body are kept, not removed" [api-patch-009, second hunk]. The patch description says so: "Not changed by this patch: the `PUT` paragraph saying that properties not in the body are removed".
- **An older inconsistency:** the same description also says "The request body must include all properties of the Stage" [swagger.yaml `completeStage`]. If every property must be present, no property can be missing, so the "removed" sentence never applies. The spec doesn't say whether a body that leaves properties out gets `400` or is accepted and those properties removed. This predates the patch.
- **HTTP meaning of `PUT`:** `PUT` "requests that the state of the target resource be created or replaced with the state defined by the representation enclosed in the request message content" [RFC 9110 §9.3.4]. §9.3.4 doesn't mention `PATCH`. Its only partial update is a "partial PUT" using `Content-Range` [RFC 9110 §9.3.4, §14.5]. `PATCH` is defined separately [RFC 5789, not checked]. So treating a `PUT` as a partial update departs from `PUT`'s defined meaning, though RFC 9110 doesn't name another method for it.
- **HTTP meaning of `4xx`:** a `4xx` status is for cases where the client "seems to have erred" [RFC 9110 §15.5]. `422` means the server understood the content but couldn't process the instructions in it [RFC 9110 §15.5.21]. §15.5.21 says nothing about side effects, so the reading that a `422` has none comes from common practice, not from the RFC. Saving part of the request while returning `422` is still unusual, whichever option is chosen.
- **Caches:** a cache MUST invalidate stored responses for the target URI when it receives a "non-error" response to an unsafe method such as `PUT`, and a non-error response is a `2xx` or `3xx` [RFC 9111 §4.4]. So a `422` that changes the Stage could leave cached `GET` responses for it out of date. This is a cost of 1A and 1B, and a further reason for the 1C label.

### Point 1: is “treated like a `PATCH`” sound?

⚠️ Inferred: for a body that carries every property, as a completing `PUT` must, "save as `PATCH`" and "save as full replacement" should give the same draft. They differ only for a property the body leaves out. This assumes a simple top-level merge: `updateStage` takes plain `application/json`, not a JSON merge patch, and the spec doesn't define how `PATCH` merges nested properties such as `data` [swagger.yaml `updateStage`; `Stage`]. So the difference is small in practice, but the merge rule needs stating clearly.

The bigger effect of "like a `PATCH`" is on concurrency. `updateStage` rebases a stale `PATCH` silently when no field clashes, and applies it with a new `ETag` [swagger.yaml `updateStage`] (⚠️ inferred in the spec, not confirmed). `completeStage` instead returns `412` with `outcome: rebased` [swagger.yaml `completeStage`; `PreconditionFailed`]. Which one applies to the refused `PUT` is point 2.

### Point 1: options

- **1A. Merge, as decided, and scope the "removed" sentence (Recommended):** the refused `PUT` is saved as a `PATCH` would save it, and the "removed" sentence is reworded to apply only to a `PUT` that completes the Stage. This keeps the decision of 22 December 2026 [User 2026-12-22]. It also leaves the "must include all properties" inconsistency to be settled separately (see question 2).
- **1B. Save as a full replacement, but don't complete:** the draft becomes exactly the body of the refused `PUT`, and properties not in the body are removed, as for any `PUT`. This keeps one meaning for `PUT` and matches the CMS's local copy exactly, since "the CMS saves first, then pushes" [session-context.md L51]. It departs from the wording of the decision, though the effect is the same for a full body.
- **1C. Apply nothing on `422`; the CMS saves with its own `PATCH` (Closest to REST):** a `4xx` leaves the Stage unchanged, and the CMS sends a `PATCH` to save the draft. This is standard HTTP and needs no new rules for points 2–4. It reverses the decision of 22 December 2026, and costs an extra call.

Proposed wording for 1A, replacing the "As might be expected" sentence in `completeStage`:

> When the platform completes the Stage, the body replaces the existing Stage, and any properties not included in the body are removed from it, whether or not they were sent in an earlier `PATCH`. When the platform refuses the `PUT` with `422` because another organisation's completed Stage hasn't been taken in, it saves the body as `PATCH` would instead: see "Other organisations' completed Stages".

### Point 1: why the labels differ

1C is the only option in which a `4xx` changes nothing, which is what HTTP clients and intermediaries expect. 1A is recommended because it is the decision, it saves a round trip, and it means a CMS that ignores the new behaviour loses nothing.

## 2. Which check comes first: `If-Match` or the taken-in rule

### Point 2: what the sources say

- **Stale `ETag` on `PUT`:** a field changed on both sides gives `412` with `outcome: conflict`, and nothing is applied. Otherwise the platform rebases the change, doesn't complete the Stage, and returns `412` with `outcome: rebased`, the rebased Stage and its new `ETag` [swagger.yaml `completeStage`; `PreconditionFailed`].
- **Gap: is the `412` `rebased` Stage stored?** `PreconditionFailed` gives "the rebased Stage and its new `ETag`, ready for a new sign-off", which implies the platform stored it, but doesn't say so. If it is stored, a stale refused `PUT` is already saved as a draft by the `412` path.
- **Order of evaluation in HTTP:** a server evaluates preconditions such as `If-Match` before it carries out the method. It "MUST ignore all received preconditions" if its response without them, "prior to processing the request content", would have been a status other than `2xx` or `412` [RFC 9110 §13.2.1]. Without the save, the "review pending" half of the taken-in rule arguably fell into that case, because it doesn't depend on the content. With api-patch-009, the `422` saves the body, so it no longer fails before the content is processed, and the exception arguably doesn't apply to either half.
- **Who can make the `ETag` stale:** see "Other knock-on effects and inconsistencies", item 1. In short, ⚠️ it is probably only the same organisation, or the platform's own rebase of a partial Stage, so the case where both checks apply should be rare.

### Point 2: options

- **2A. Precondition first, no warning (Closest to REST):** a stale `If-Match` gives `412` as today, and the taken-in rule is checked only when the `ETag` is current. On `412` `rebased`, the Stage stays partial, and the rebased draft is kept if it is stored (⚠️ see the gap above). The `422` comes on the next `PUT`. This follows the usual order, but the user may get a new two-person sign-off after the `412`, only to hit the `422` and need a third.
- **2B. Taken-in rule first:** if the rule fails, the body is saved through `updateStage`'s logic, which rebases silently when no field clashes [swagger.yaml `updateStage`] (⚠️ inferred in the spec, not confirmed). The response is `422` with the new `ETag` if the save worked, or `412` `conflict` with nothing saved. This saves a wasted sign-off, but reverses the usual order and makes a `412` from `PUT` mean 2 different things.
- **2C. Precondition first, and the `412` warns about the taken-in rule (Recommended):** as 2A, but when the taken-in rule would also fail, the `412` body says so, for example with the `blocking_stages` field from 3B. The CMS can then take in the other Stages before asking for a new sign-off. The status codes and order stay standard.
- **2D. Precondition first, but the "review pending" half overrides it:** the "review pending" check runs before `If-Match`, and the "not rebased" check runs after it. This is a literal reading of RFC 9110 §13.2.1 as it would apply without the save, but it splits one business rule across 2 places in the order. The save then needs 2B's rebase logic for a stale `ETag`, so 2D shares 2B's problem of a `412` with 2 meanings.

Proposed wording for 2C, added to `completeStage` after the "Concurrency" bullets:

> The platform checks `If-Match` before it checks that other organisations' completed Stages have been taken in. If both apply, it returns the `412`, and the body's `blocking_stages` lists the Stages still to be taken in. The `422` is returned only when the `ETag` is current.

Proposed addition to `PreconditionFailed`, whichever of 2A–2D is chosen, to close the gap:

> For `rebased`, the platform has stored the rebased Stage as a draft. ⚠️ Inferred, not confirmed.

### Point 2: why the labels differ

2A is the plain RFC order with nothing added. Because the `422` now saves the body, the RFC 9110 §13.2.1 exception arguably no longer applies, which supports 2A over 2D. 2C keeps that order and only adds information to the `412` body, so it is still standard HTTP, but it needs the new body field from point 3.

## 3. Whether the `422` body should say the save happened

### Point 3: what the sources say

- **Today's body:** the `422` uses `RuleViolation`, which is `ErrorResponse` (a human-readable `error` string) plus `rule` [swagger.yaml `RuleViolation`; `ErrorResponse`]. Only the new `ETag` header shows that something was saved [api-patch-009, third hunk].
- **Precedent for a body that reports an outcome:** the `412` body (`StageOutcome`) carries `outcome`, the rebased `stage` and `etag` [swagger.yaml `StageOutcome`]. `PreconditionFailed` declares no `ETag` header, so the `412` gives the `ETag` in the body only. The patch puts the `ETag` only in the header of the `422`, so the 2 refusals differ (see knock-on item 11).
- **What the CMS needs at step 31:** the `422` doesn't say which Stage is blocking, so the CMS can't link the user to the SE update without another call. This is why the step 31 row in `data-sync-ui-summaries.md` was changed to say only that the user's Stage is saved and an incoming Stage needs taking in [data-sync-ui-summaries.md L46; User 2026-12-22].
- **`409 Conflict`:** "not rebased" arguably fits `409`, which is for a request that conflicts with the current state of the resource [RFC 9110 §15.5.10]. But the spec keeps `409` for identifier mismatches [swagger.yaml `StageIdentifierConflict`; `PreconditionFailed`], so using it here would need a separate decision.
- **Problem details:** RFC 9457 defines `application/problem+json` [RFC 9457 §3], with the members `type`, `status`, `title`, `detail` and `instance` [RFC 9457 §3.1.1–3.1.5]. Problem types may add extension members, and clients "MUST ignore any such extensions that they don't recognize" [RFC 9457 §3.2]. RFC 9457 replaces RFC 7807 [RFC 9457 Abstract].

### Point 3: options

- **3A. Leave the body as it is:** the `ETag` header and the response description are the only signal. This needs no schema change. But a CMS that reads only the body, or a log or support tool, can't tell this `422` from one that saved nothing.
- **3B. Add fields to the `422` body (Recommended):** a new schema, for example `StageNotTakenIn`, extends `RuleViolation` with `draft_saved` (always `true` here), `etag`, and `blocking_stages` (the `stageid`s of the completed Stages still to be reviewed or taken in). This mirrors `StageOutcome`, and gives the CMS what it needs for a link at step 31, though this would reopen the step 31 wording Owen chose on 22 December 2026 [User 2026-12-22]. Other `422`s keep the plain `RuleViolation`.
- **3C. Move errors to RFC 9457 problem details (Closest to REST):** the `422` becomes `application/problem+json`, with a `type` URI for this rule and the same extension members as 3B. This is the standard format for HTTP API errors. It is a spec-wide change, because every error today uses `ErrorResponse`.
- **3D. Use a `2xx` instead of `422`:** for example `200` with `StageStatusResponse` and `status: in_progress`, since the save worked. This is honest about the save, but the spec tells the CMS to treat `200` as completion [swagger.yaml `completeStage`], so existing CMS logic would mark the Stage complete wrongly. It also drops the `422` that the patch keeps, and changes step 31 of `data-sync-sequence.md`; not recommended.

Proposed schema for 3B:

```yaml
StageNotTakenIn:
  description: Body of the `422` from `completeStage` when another organisation's completed Stage hasn't been taken in.
  allOf:
    - $ref: "#/components/schemas/RuleViolation"
    - type: object
      properties:
        draft_saved:
          type: boolean
          description: Always `true`. The platform saved the body as a partial update to the draft, as `PATCH` would.
        etag:
          type: string
          description: The Stage's new `ETag`, the same as the `ETag` header.
        blocking_stages:
          type: array
          items:
            $ref: "#/components/schemas/StageId"
          description: The completed Stages that this Stage still has to review or take in, oldest first.
      required:
        - draft_saved
        - etag
        - blocking_stages
```

⚠️ Speculation: `blocking_stages` only lists completed Stages, which every organisation can already see: `listStages` returns "all signed-off Stages for the child" [swagger.yaml `listStages`], so it reveals nothing new. This should be checked against option G (authorisation), which is still open [session-context.md L251].

### Point 3: why the labels differ

3C is the standard error format, but adopting it for one response would leave the spec with 2 error formats. 3B gives the same information now, and can move to 3C later if the whole spec does.

## 4. Idempotent retry of the refused `PUT`

### Point 4: what the sources say

- **The general rule:** "Send an `Idempotency-Key` header, and reuse it on every retry of the same change. The platform returns the original result for a key it has already processed" [swagger.yaml `completeStage`; `idempotencyKeyHeaderParameter`]. How long keys are kept is still open [api-scope-and-options.md L399 Q18].
- **Why a replay matters here:** the first attempt changes the `ETag`. If a retry after a lost response were run again, its `If-Match` would be stale, and it would get a `412` against its own earlier write. `updateStage` says this is what the key prevents [swagger.yaml `updateStage`].
- **The IETF draft:** the `Idempotency-Key` header is defined in an IETF HTTPAPI working group draft, not an RFC. The latest version is -09, dated 21 November 2026. It's an active working group document aimed at the Standards Track, and hasn't yet gone to the IESG [draft-ietf-httpapi-idempotency-key-header-09, datatracker page, checked 2026-12-23].
  - It says a server SHOULD reply `422` when a key is reused with a different body, `409` while the first request is still being processed, and `400` when a required key is missing [draft -09 §2.7]. Its `422` would clash with this API's `422`, which always means a business rule.
  - It doesn't require the original response to be replayed. For a retry after the first request completes, it says only that the server "SHOULD respond with a response consistent with the request being completed according to the user's intent", and it says nothing about replaying error responses [draft -09 §2.6]. So replaying the original `422` (4B) is this API's own rule, not the draft's.
  - The server SHOULD publish how long it keeps keys, and the draft sets no period [draft -09 §2.3], which fits Q18 being open.

### Point 4: options

- **4A. Say nothing more:** the general sentence already covers it. But a reader may not realise that a `422` is a "result" that is replayed, or that the replayed `ETag` is the original one.
- **4B. Spell out the replay, and when to use a new key (Recommended, Closest to REST):** a retry with the same key returns the original `422`, body and `ETag`, and doesn't save again. Once the CMS has taken in the other Stages and has a new sign-off, the next `PUT` is a new change and needs a new key. Without that, the CMS would get the old `422` replayed, or a key-reuse error, for as long as the key is kept.
- **4C. Replay the status and body, but with the current `ETag`:** this saves the CMS a `GET` if something changed after the first attempt. But it breaks "the original result", and the body and header could then disagree if 3B is taken.
- **4D. Don't replay `4xx` results:** a retry is run again. This is simpler for the platform, but the retry would then fail with `412` against its own write, which is exactly what the key is meant to prevent. Not recommended.

Proposed wording for 4B, added to `completeStage` after the `Idempotency-Key` sentence:

> This includes a `422` for other organisations' completed Stages: a retry with the same key gets the original `422` and the original `ETag`, and the body isn't saved again. Once the CMS has taken in those Stages and has a new sign-off, the `PUT` is a new change: send it with a new `Idempotency-Key`.

## 5. Whether the CMS may unlock the Stage after the `422`

### Point 5: what the sources say

- **The lock:** "Once a CMS has sent a `PUT`, it should lock the Stage against further edits until it has a response" [swagger.yaml `completeStage`]. "The CMS locks a stage once it sends the `PUT`. Any fix or rebase needs a new sign-off" [session-context.md L53].
- **Gap:** the spec doesn't say what the CMS does with the lock after any response other than `200`. This applies to `412` and `422` alike, not only to this patch.
- **The UI flow:** after step 31, the YJS update is "still saved as a draft" (step 35), and after the rebase at step 43 the user sees it "as a draft, ready for them to edit" [data-sync-ui-summaries.md, steps 35 and 43; User 2026-12-22].
- **The countersignatures:** the patch says they're saved with the draft but need a new sign-off once rebased, marked "⚠️ Inferred, not confirmed" [api-patch-009, second and third hunks].

### Point 5: options

- **5A. Unlock, and clear the sign-off (Recommended):** after a `412` or `422`, the Stage is still partial and can be edited again, using the `ETag` from that response (in the body for `412`, in the header for `422`), and the sign-off no longer counts. After other errors, the CMS fixes the request and sends it again. After no response, it retries with the same `Idempotency-Key`. HTTP has no view on client-side locks, so no option is closer to REST than another.
- **5B. Unlock, but steer the user to take in the other Stages first:** as 5A, but the CMS shows the YJS update as read-only until it has been rebased (step 43), so that no work is done on a draft that is about to change. This is a CMS design choice that the API could suggest but not enforce.
- **5C. Leave it to the CMS supplier:** the spec says only that the lock ends with the response. This is the least wording, but suppliers may differ on whether the sign-off survives, which affects what reaches the platform.

Proposed wording for 5A, replacing the lock sentence in `completeStage`:

> Once a CMS has sent a `PUT`, it should lock the Stage against further edits until it has a response. After a `412` or `422`, the Stage is still partial and can be edited again, using the `ETag` from that response: in the body for a `412`, and in the header for a `422`. The sign-off no longer counts: the Stage needs a new sign-off before the next `PUT`. After any other error, fix the request and send it again. If there is no response, retry with the same `Idempotency-Key`.

⚠️ Speculation: "the sign-off no longer counts" goes further than the patch, which says only that a new sign-off is needed once the Stage has been rebased. For a `412` `conflict`, nothing has changed on the platform, so a CMS could argue the sign-off still holds once the conflict is resolved. Resolving the conflict changes the content, though, so a new sign-off seems needed either way.

## 6. The rule ID for this `422`

### Point 6: what the sources say

- **How `rule` is used:** `RuleViolation.rule` is "The ID of the rule that was broken, for example `GE034`" [swagger.yaml `RuleViolation`], and the API conventions say `rule` "gives the broken requirement ID" [session-context.md L232]. Every rule ID used so far is an AP02 requirement ID: `GE034` on `createStage` [swagger.yaml `createStage`], and `SE001`, `SE002` / `YY003` and others in the transfer draft [proposed-transfer-api.yaml `POST /children/{ypid}/transfers` description].
- **The AP02 scheme:** requirement IDs are a 2-letter area code and a 3-digit number, such as GE (general), SE ("YOT to SE") and YY ("YOT to YOT transfer") [AP02 L520 GE034, L874 SE001, L846 YY003]. The highest numbers in AP02 v5.0 are GE073, SE027 and YY032 [AP02, requirement tables].
- **The nearest AP02 requirements:** SE005 and YY009 say the YJS must be able to accept or reject an update from the other party, and be reminded until it does [AP02 L886 SE005, L863 YY009]. SE002 and YY003 allow a transfer only if the last Stage is complete and none is in progress [AP02 L876 SE002, L846 YY003]. None of these blocks completion until the other party's Stages are taken in. The `422` description says so: "no existing requirement covers it" [swagger.yaml `completeStage` `422`].
- **Precedent for a pair of IDs:** the transfer draft gives one rule as `SE002` / `YY003`, because AP02 states it twice, once for each kind of transfer [proposed-transfer-api.yaml `POST /children/{ypid}/transfers` description]. The taken-in rule also applies to the YJS and the SE, and to YJSs in a caretaking arrangement [swagger.yaml `completeStage`; session-context.md L122].
- **2 conditions, one `422`:** the description and the diagram give "review … pending" and "not yet rebased" as 2 causes [swagger.yaml `completeStage` `422`; data-sync-sequence.md L112]. The CMS's next step differs: a review needs a decision and a Review Stage, but a rebase needs only a `PATCH` [data-sync-sequence.md L114–145].

### Point 6: options

- **6A. Take the next number in an AP02 series:** for example the next GE number after GE073. This keeps `rule` as "a requirement ID". But it would look official when it isn't, and could clash with a future AP02 revision. Not recommended.
- **6B. 2 API-owned codes, outside AP02's numbering (Recommended):** for example `API-REVIEW-PENDING` and `API-NOT-REBASED`, with a prefix that AP02 doesn't use, so they can't be mistaken for requirement IDs. The CMS can then tell the user which step comes next. The `rule` description would change to "a requirement ID, or an API rule code where no requirement covers the rule", and the codes would be listed in one place in the spec.
- **6C. Problem `type` URIs (Closest to REST):** with 3C, each condition gets a `type` URI, for example `…/problems/review-pending`, and `rule` keeps only AP02 IDs. This is how RFC 9457 identifies problem types [RFC 9457 §3.1.1]. If `type` is missing, it is taken to be `about:blank` [RFC 9457 §3.1.1]. It only makes sense if 3C is taken.
- **6D. One code, and ask YJB for a requirement:** use one placeholder code for both conditions, and ask YJB to add a requirement to the next AP02 version, then use its ID. This keeps one meaning for `rule` in the long run. The CMS would still need `blocking_stages` (3B) or a `GET /reviews` to tell the 2 conditions apart.

A `409 Conflict` for the "not rebased" condition is another possibility (see point 3), but the spec keeps `409` for identifier mismatches, so it would need a separate decision.

The example codes in 6B and 6C are placeholders. None is an official ID, and none should be used as one until Owen or YJB agrees it.

### Point 6: why the labels differ

6C is the standard way to name problem types, but it depends on 3C. 6B gives the same 2 codes in today's `RuleViolation` shape, and they could become the last part of the 6C URIs later.

## Other knock-on effects and inconsistencies

These are pointed out, not fixed.

1. **Who makes a partial Stage's `ETag` stale?** `updateStage`, `completeStage` and `PreconditionFailed` say the `ETag` is out of date "because another organisation's change reached the platform first". But partial Stages are shown only to the organisation that created them [swagger.yaml `getStage`], and another organisation's change to the Stage gets `403` [swagger.yaml `StageNotEditable`]. ⚠️ Speculation: in practice only another user or session in the same organisation can make the `ETag` stale. Another explanation: `listStages` says the owner of a partial Stage receives it "rebased" onto another organisation's updated Stage [swagger.yaml `listStages`], which suggests the platform may rebase partial Stages itself, changing the `ETag`.
2. **"Any other response, or no response, means the Stage is still partial."** The patch keeps this and adds that it includes the `422` [api-patch-009, first hunk]. With 5A, the same paragraph could also say that the Stage can then be edited again, so the 2 statements sit together. The sentence is right as it stands.
3. **The completing-`PUT` body rules.** "Must include all properties" and "properties not included … will be removed" contradict each other (point 1). The spec also doesn't say whether a `PUT` without countersignatures gets `400` or `422`, or which comes first when the taken-in rule also fails. If the body is invalid, it's unclear whether the refused-`PUT` save still happens.
4. **Notifications.** A save through the refused `PUT` is a save of this organisation's partial Stage, so the other organisation will be told about it on its next `PATCH` [swagger.yaml `updateStage` "Notifications"]. But "`PUT` responses carry no notification" [swagger.yaml `updateStage`], so the `422` won't tell this organisation about the other's partial Stage, unlike a `PATCH` that saved the same body. ⚠️ Speculation: this is probably fine, because the CMS's next `PATCH` will carry it.
5. **`data-sync-sequence.md` step 30.** The arrow text is "PUT …/stages/YJSUpdate (based_on: InitialYJS)", without "(countersignatures …)", unlike the other completing `PUT`s [data-sync-sequence.md L61, L103, L111, L143]. The refused `PUT` would carry countersignatures, and they would now be saved. Step 31's text ("422 rule: review of SE update pending, and YJS update not yet rebased onto it") is unaffected, but the diagram could add a note that the draft is saved, to match the UI summary [data-sync-ui-summaries.md L46].
6. **`data-sync-sequence.md` header note.** It says "every response gives the new `ETag`" [data-sync-sequence.md L21]. Before the patch, the `422` didn't; with the patch, it does. Its line-number citations of swagger.yaml will also drift as patches are applied.
7. **`data-sync-sequence.md` "How this differs from the slide", item 3.** It says a CMS would probably check `GET /reviews` first and not send the refused `PUT` [data-sync-sequence.md L152]. With the save in place, sending the `PUT` costs less, so a CMS has less reason to check first. That doesn't change the diagram, but it makes UI summaries gap 3 ("Step 31 may never be seen") less likely [data-sync-ui-summaries.md L65].
8. **UI summaries gap 7.** It says the spec "doesn't say this yet" and the `422` "would also need to give the Stage's new `ETag`" [data-sync-ui-summaries.md L69]. Once the patch is applied, both clauses are out of date, and the gap could cite `api-patch-009` instead. If 3B is taken, the step 31 row could offer the link to the SE update again, but this would reopen the step 31 wording Owen chose on 22 December 2026 [User 2026-12-22].
9. **UI summaries gap 6 (a different practitioner).** With the save, the user who sent the refused `PUT` can leave the draft safely while someone else reviews the SE update [data-sync-ui-summaries.md L68]. `blocking_stages` (3B) would help a CMS route the review to that person.
10. **The countersignature inference appears in 4 places, marked in only 2.** The `412` `rebased` wording in `PreconditionFailed` and in the `completeStage` "Concurrency" bullet states it as fact, without ⚠️ [swagger.yaml `PreconditionFailed`; `completeStage`]. The patch adds it twice, each time marked "⚠️ Inferred, not confirmed" [api-patch-009, second and third hunks], and its description says it's marked "in both places", which can be read as including `PreconditionFailed`, where it isn't marked. Confirming the inference once would settle all 4.
11. **The `412` and `422` give the new `ETag` in different places.** After the patch, the `422` gives it in an `ETag` header only [api-patch-009, third hunk], and the `412` in the body only (`StageOutcome.etag`), since `PreconditionFailed` declares no header [swagger.yaml `PreconditionFailed`; `StageOutcome`]. A CMS has to look in 2 places for the same thing.

## Questions for Owen

1. Point 1: keep the merge rule (1A), or save the refused `PUT` as a full replacement (1B)? The effect differs only for a body that leaves properties out.
2. Should a completing `PUT` that leaves properties out get `400`, or be accepted with those properties removed? Today the spec says both.
3. Point 2: `If-Match` first, with or without the warning in the `412` body (2C or 2A)? Or the taken-in rule first (2B), to save a sign-off?
4. Is the rebased Stage in a `412` `outcome: rebased` stored as the draft?
5. Point 3: extend `RuleViolation` for this `422` (3B), or move the spec's errors to RFC 9457 problem details (3C)?
6. Point 4: is the wording in 4B right, including the need for a new key after taking in the other Stages?
7. Point 5: does a `412` `conflict` also void the sign-off, or only a rebase?
8. Point 6: one code or 2? An API-owned code (6B), or a request to YJB for a new AP02 requirement (6D)?
9. Who can make a partial Stage's `ETag` stale, if not another organisation: the same organisation, or the platform's own rebase described in `listStages`? Should the "another organisation's change" wording change?
