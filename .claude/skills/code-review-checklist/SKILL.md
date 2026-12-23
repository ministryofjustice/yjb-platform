---
name: code-review-checklist
description: Checklist and findings format for reviewing a git diff, branch or PR in this repo - bugs, security, data, style and tests, with a verdict and severity-ranked findings. Use when reviewing code changes or self-reviewing before handing work back.
version: 1.0.0
---

# Code review checklist

## 1. Set the scope

By default, review the current branch against `main`:
- `git diff main...HEAD` for what the branch adds
- `git diff` and `git diff --cached` for uncommitted work

If you're given a PR, branch or path, review that instead.

Read the code around each change, not just the diff lines: the callers, the tests and the related config.

## 2. Check

- **Bugs:**
  - wrong logic, and `null` and `undefined` handling
  - date and period arithmetic, including off-by-one errors and time zones (`date-fns`, `@date-fns/utc`)
  - missed branches, or a `switch` with no case for a new value
  - promises that aren't awaited, and errors that aren't handled or are swallowed
  - Express handlers that send no response, or more than one
- **Security:**
  - request input that isn't validated against a zod schema
  - changes that weaken the UI's security headers (`setUpWebSecurity.ts`)
  - unescaped output in Nunjucks templates (`| safe`)
  - personal data (names, dates of birth, case details) or secrets in logs
  - SSRF in calls from the UI to the API (`data/yjbApi.ts`)
- **Contract:**
  - a change to the API that isn't reflected in `packages/shared-types/`, or in the prototype spec where it applies
  - a change that breaks the UI's client for the API
- **Style:**
  - layering (API: `routes/` → `controllers/` → `services/`; UI: `routes/` → `services/`, with `presenters/` for views)
  - TypeScript idioms and naming, and types that use `any`
  - ESLint (`npm run lint:api`, `npm run lint:fe`; read-only agents can't run them, so ask the user to run them with `!`)
- **Tests:**
  - changed behaviour without a test
  - tests that don't assert anything meaningful

Report only real, specific problems. Don't present matters of taste as defects.

## 3. Report

1. **Verdict** in one line: approve, approve with comments, or request changes.
2. **Findings**, most severe first. Each one has:
   - its severity: **critical**, **high**, **medium**, **low** or **nit**
   - its category: bug, security, data, style or tests
   - its location, as `path:line`
   - what's wrong, and the concrete scenario that triggers it
   - the suggested fix, in words
3. **Commands run**, with their results: tests and lint.
4. **Needs manual validation:** anything you couldn't confirm.
