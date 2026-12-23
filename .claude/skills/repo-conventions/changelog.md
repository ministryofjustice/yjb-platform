# Changelog: repo-conventions

Newest first. Each branch adds one entry covering its changes compared with main. Entries are never edited once they reach main.

## 1.0.0 · 2026-12-23 · api-footprint-prototypes
<!-- skill-hash: 2a3a4f4a0157d73d0050cfdaee935e7f3d3880f0 -->

### Added

- A map of the YJB Platform monorepo: the API, the UI, `shared-types`, the e2e tests, the prototypes, the Helm charts and the workflows, and where the prototype API spec and `claude-exploration/` live.
- Rules for layering, shared types, test placement and generated files. Skill changes need a changelog entry, and restricted documents must never be changed or staged.
- The npm commands for installing, testing, linting, building, running and rendering the spec. Read-only agents ask the user to run them.
