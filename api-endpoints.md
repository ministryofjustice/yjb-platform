# API endpoints

What goes in and out of the backend (`apps/api`), as of 27 November 2026.

## Summary

- The API serves 6 endpoints. Only `POST /calculations` does real work.
- It makes **no outbound calls**: no database, no other services, no third-party APIs. Every calculation runs in-process in `apps/api/services/sentenceCalculator/`.
- Its only caller is the frontend server, through `YjbApiClient` (`apps/frontend/server/data/yjbApi.ts`), which reads the base URL from `API_URL` (default `http://localhost:3001`).
- None of the endpoints check authentication. The frontend client sends an empty token.

## Inbound: endpoints the API serves

| Method and path | What it does | Parameters | Response |
|---|---|---|---|
| `POST /calculations` | Works out the dates for a Detention and Training Order (DTO) sentence. The only business endpoint. Defined in `apps/api/routes/sentenceCalculator.ts`. | JSON body, see below | `200` with the calculation result, or `400` with `{ "errors": [...] }` if validation fails |
| `GET /health` | Health check from `@ministryofjustice/hmpps-monitoring`. No dependent services are registered, so it only reports the app itself. | none | JSON health status |
| `GET /ping` | Liveness check | none | Basic "up" response |
| `GET /info` | Build information: `applicationName`, `buildNumber`, `gitRef`, `productId` and `branchName`, read from the environment variables `BUILD_NUMBER`, `GIT_REF`, `PRODUCT_ID` and `GIT_BRANCH` | none | JSON |
| `GET /` | Placeholder root | none | Text: `This is the main router` |
| `GET /test-api` | Test stub for checking the frontend can reach the API | none | `{ "name": "test-name" }` |

`/health`, `/ping` and `/info` are set up in `apps/api/middleware/setUpHealthChecks.ts`. `GET /` and `GET /test-api` are in `apps/api/routes/index.ts`.

### `POST /calculations` request body

Validated against `inputSentencesSchema` in `packages/shared-types/schemas.ts`.

| Field | Type | Required | Notes |
|---|---|---|---|
| `offenderName` | string | yes | The frontend doesn't currently fill this in meaningfully |
| `erdEligible` | boolean | yes | Whether the child is eligible for early release |
| `inputIndividualSentences` | array, at least 1 item | yes | One item per sentence (term) |
| `inputIndividualSentences[].from` | date | yes | Sentence start date. Any value that converts to a date is accepted. The frontend sends `YYYY-MM-DD`. |
| `inputIndividualSentences[].durationMonths` | positive integer | yes | The API only checks that it's positive. The 4 to 24 month limit is checked in the frontend form, not here. |
| `remandAdjustment` | object | no | `{ "name": "remand", "startDate": <date> }` |
| `taggedBailAdjustment` | object | no | `{ "name": "taggedBail", "days": <integer of 0 or more> }` |

### `POST /calculations` response

Typed as `OutputCalculation` in `packages/shared-types/index.ts`. Dates come back as `YYYY-MM-DD` strings.

| Field | Contents |
|---|---|
| `calculatedTerms[]` | For each sentence: the input sentence, `totalDaysInTerm`, `totalDaysMTD`, and `sled` and `mtd` dates, each with its day of the week and an explanation |
| `effectiveDates` | The final `sled` and `mtd`, each with a status (`no-adjustments-applied`, `applied`, `collapsed` or `collapsed-unused`), plus `totalNumberOfRemandAndTaggedBailDays` and `TUSED` |
| `effectiveDatesPastAdjustments[]` | A record of each adjustment applied (remand or tagged bail), with the dates as they were before it |
| `etd`, `ltd`, `erd` | Early transfer, late transfer and early release dates. Each has a status: `1_month`, `2_months`, `not_eligible` or `not_calculated`. `erd` is `0` with `not_eligible` if the child isn't eligible for early release. |
| `unusedAdjustmentDays`, `remandPeriodDays` | Numbers of days |

## Outbound: calls the API makes

None.

## Calls into the API, all from the frontend server

| Frontend method | Calls | Triggered by |
|---|---|---|
| `calculateDtoSentence(payload)` | `POST /calculations` | Submitting the calculation form (`POST /calculate` in the frontend), through `DtoService` |
| `getTestApiData()` | `GET /test-api` | The frontend's `GET /api-test-proxy` test route |

## Worth tidying

- **Test leftovers.** `GET /`, `GET /test-api` and the frontend's `/api-test-proxy` route look like scaffolding.
- **No authentication.** None of the endpoints check it. This will matter once the API is reachable from anywhere other than the frontend's private network.
