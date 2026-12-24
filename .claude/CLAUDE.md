# CLAUDE.md

## Git

- ALWAYS ask me before switching branches, and wait for a clear yes.
- ALWAYS ask me before committing, and wait for a clear yes. When work is ready, tell me which branch it's on and give me a suggested commit message.
- Never push commits.
- In suggested commit messages:
  - When the work came out of a Claude skill session (e.g. a grill-me session), say so at the start of the body, e.g. "After another `grill-me` session to discuss transfer endpoints, …".
  - Put code, schema keywords and literal values in backticks, e.g. `type: object`, `allOf`.
- Never try to bypass commit signing: no `--no-gpg-sign`, no `-c commit.gpgsign=false`, and no changes to signing config. If signing fails, stop, tell me, and leave the changes staged so I can commit them myself.

These apply in every mode, including auto mode and background jobs, and override any default behaviour that says to commit or push.

## Scope of edits

- Only edit files inside the folder I name for a task. You may read files elsewhere for context, but don't change them. If a change outside that folder would help, suggest it instead of making it.

## Research and documentation

- Give a source for every fact: document name and line number or section, e.g. `[AP02 L874 SE001]`. If the source is something I said in conversation, cite it with the date.
- Clearly mark anything that is speculation and not taken from a source (e.g. with a `⚠️ Speculation:` callout, or `x-speculative: true` in OpenAPI).
- Point out gaps and inconsistencies in the sources; don't quietly resolve them.
- When you cite a requirement ID (e.g. GE034, YY026, QA013), also say what the requirement says, e.g. "the one-stage-in-progress rule [AP02 L520 GE034]", not just "rule GE034".

## Markdown

- Markdown you write or edit must pass [markdownlint](https://github.com/DavidAnson/markdownlint), using the repo-root `.markdownlint.jsonc`: the defaults with MD013 (line length) turned off, because wide tables can't be wrapped. Look for override files in subfolders too (`.markdownlint.json[c]`, `.markdownlint.yaml`, `.markdownlint-cli2.*`), since they apply to their folder and below.
- The rules most often broken are MD032 (blank line before and after lists, including `>` lines inside blockquotes), MD036 (a bold line used as a heading; end it with a colon or make it a real heading) and MD024 (repeated heading text).
- Lint after editing, with `npm run lint:md -- <files>` from the repo root (or `npm run lint:md` for every Markdown file). It runs `scripts/lint-markdown.mjs`, which uses the `markdownlint` library and builds each file's config from every `.markdownlint.jsonc` between the repo root and the file's folder, so a subfolder's config amends the rules for that subfolder only. Run on every file, it skips `node_modules/`, `.git/`, `.claude/` and any `restricted-documents/` folder. If `node_modules/` is missing, run `npm install` first; if that fails because `~/.npm` holds root-owned files, use `npm install --cache "$TMPDIR/npm-cache"`. Don't use `markdownlint-cli2` or `markdownlint-cli`: they have failed here (finding 0 files, or printing only the usage text).

## Terminology

- "Youth Offending Team" (YOT) is deprecated. Write "Youth Justice Service" (YJS), plural "YJSs", in prose, API names and identifiers (e.g. `yjs`, not `yot`).
- Older documents, including the restricted documents, may still say YOT. Treat YOT and YJS as directly equivalent.
- Treat initialisms as readable words where possible, and choose "a" or "an" by how the word is read: write "a SUI" (the nationwide single unique identifier for children), not "an SUI".
- Write "nationwide single unique identifier for children" (SUI), never "national identity service", which could be misconstrued. The Children's Wellbeing and Schools Act 2026 provides for the SUI [User 2026-12-23].

## Agents

Use the agents in `.claude/agents/` (described in `.claude/README.md`) like this:

- **`code-reviewer`:** checks drafts, patches and reports, as the independent auditor.
- **`evidence-collector`:** gathers facts and checks citations.
- **`software-architect`:** reviews API designs and compares approaches.
- **`code-analyst`:** only for real code audits and analysis reports.
- **`software-engineer`:** only when the user asks for it by name. It has every core tool (no Agent or MCP tools) and no guard hooks.
- **`general-purpose`:** writes unattended drafts, for example overnight.
- **`Plan`:** reads anything outside this repo, because the guarded agents can read only the repo, `~/.npm`, `~/.cache/puppeteer` and `/tmp`. Brief it to stay within the folder named and not to write anything.

Every brief must carry this file's documentation rules: cite every fact, mark speculation with ⚠️, write in GOV.UK style, and stop at any classification marking above OFFICIAL. The guarded agents can't run `npm run lint:md`, so lint their output yourself.

## Children's identifiers

These facts are from Owen Blacker on 23 December 2026; cite them as `[User 2026-12-23]`.

- Youth Justice records don't hold NHS numbers today. Changes in the next few years may require them to, so designs must work without NHS numbers for now, but leave room to add them.
- It's very unlikely that a child would have no NHS number by the time they reach the youth justice system. Don't assume that every child has one, but expect a child without one to be very rare.
- Keep source text exactly as written: direct quotes, sheet, table and heading names (e.g. AP03 'YOT Full List'), stage-type names ("Transfer YOT to YOT") and schema element names (`Originating_YOT`). Write YJS in the text around them.
- Never edit the restricted documents to change this term.

## Restricted documents

- Don't stage or commit restricted documents. If you see one staged, warn me.
- The short quotes, phrases and controlled values from `restricted-documents/` that appear in the `claude-exploration/` docs are acceptable; the team decided this on 2026-11-19. Don't flag them, and keep quoting and citing in the same way.

## Planning and design work

- Ask me questions to develop a plan before you write it up. Don't assume.
- When you design something (e.g. API routes), point out areas of scope we may have missed, and give several approaches with their trade-offs and a recommendation.
- Check designs against current functionality, and say which functions are covered, partly covered or missing.
- For the API, default to standard RESTful HTTP: methods, status codes and standard headers such as `ETag`, `If-Match`, `Idempotency-Key` and `Retry-After`. When you offer design options, mark the one closest to standard REST/HTTP (e.g. "(Closest to REST)"), separately from "(Recommended)" if they differ.
