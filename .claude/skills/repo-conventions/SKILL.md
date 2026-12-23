---
name: repo-conventions
description: Layout, layering and build conventions of the YJB Platform monorepo (TypeScript, Node.js, Express, npm workspaces). Use before reading, changing, reviewing or analysing code in this repo, to know where things live and which rules apply.
version: 1.0.0
---

# YJB Platform: repo conventions

This is an npm workspaces monorepo for the new Youth Justice Platform, written in TypeScript on Node.js 26 (`.nvmrc`). It holds 2 Express apps, a shared types package and end-to-end tests. The apps currently calculate detention and training order (DTO) sentence dates.

## Where things live

| Path | What it holds |
|---|---|
| `apps/api/` | The API: an Express 5 app on port 3001 (`app.ts`), built with esbuild (`esbuild/esbuild.js`) |
| `apps/api/routes/` | Express routers. They validate requests with the zod schemas from `@yjb-platform/shared-types` and call a controller |
| `apps/api/controllers/` | Controllers and mappers between request, domain and response shapes |
| `apps/api/services/` | Business logic, for example `services/sentenceCalculator/` |
| `apps/api/middleware/`, `apps/api/testutils/` | Request parsing and health checks; test fixtures such as `sampleObjects.ts` |
| `apps/api/docs/prototype/` | The prototype API's OpenAPI spec (`swagger.yaml`) and its rendered HTML, plus `claude-exploration/`: Claude's research and design notes. `claude-exploration/restricted-documents/` is git-ignored source material: never change it |
| `apps/frontend/` | The UI: an Express app on port 3000 with Nunjucks templates, GOV.UK Frontend and MOJ Frontend |
| `apps/frontend/server/routes/` | Express routers for each page. They call services and shape view data with presenters |
| `apps/frontend/server/services/`, `server/data/` | Business logic for the UI; `data/yjbApi.ts` is the client for the API |
| `apps/frontend/server/presenters/`, `server/views/` | View models for each page; Nunjucks templates (`pages/`, `partials/`) |
| `apps/frontend/server/middleware/` | Security headers (`setUpWebSecurity.ts`), static resources, request parsing, health checks |
| `apps/frontend/assets/` | SCSS, images and the browser JavaScript |
| `packages/shared-types/` | Types, zod schemas (`schemas.ts`) and date and text helpers that both apps import as `@yjb-platform/shared-types`. Built with `tsc` |
| `e2e-tests/` | Jest tests that call the running API |
| `prototypes/` | Static HTML prototypes. They have their own rules (`prototypes/CLAUDE.md`) and the `/prototype` skill |
| `helm_deploy/`, `helm_deploy_api/` | Helm charts and values for the UI and the API |
| `.github/workflows/` | `pipeline.yml` (test, build, deploy) and `skill-changelogs.yml` |

## Rules

- **Layering:** in the API, `routes/` calls `controllers/`, which call `services/`. In the UI, `routes/` calls `services/` (and through them `data/`), and `presenters/` shape what a template shows. Routes hold no business logic.
- **Shared types:** a type or schema used by both apps belongs in `packages/shared-types/`, not in one app.
- **Tests** sit next to the code they test, as `*.test.ts`, with Jest and supertest.
- **Generated files:** never hand-edit `dist/` build output, or the generated parts of `prototypes/shared/` (see `prototypes/CLAUDE.md`).
- **Skills:** a change under `.claude/skills/` needs a changelog entry from `/skill-changelog`, or CI fails.
- **Restricted documents:** never change anything in a `restricted-documents/` folder, and never stage it.

## Commands

Read-only agents can't run these: they run project code, so the shell guard blocks them. Ask the user to run them with `! npm run …`.

- `npm install` (from the repo root, for every workspace)
- `npm run test:api`, `npm run test:fe`, `npm run test:e2e`, or `npm test` for both apps
- `npm run lint:api`, `npm run lint:fe`, or `npm run lint` for both apps (ESLint)
- `npm run build`, `npm run build:api`, `npm run build:fe`
- `npm run start:dev` runs both apps locally, or `docker compose up --build -d`. The UI is on <http://localhost:3000> and the API on <http://localhost:3001>
- `npm run build-redocly` and `npm run build-swagger` render the prototype API spec
- `npm run prototype:*` render and check the prototypes
