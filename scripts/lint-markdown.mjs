#!/usr/bin/env node
// Lint Markdown with the markdownlint library. Each file's config is built
// from every .markdownlint.jsonc between the repository root and the file's
// own folder, applied from the root downwards, so a subfolder's config amends
// the settings above it for that subfolder only. A config that sets "default"
// starts afresh (for example, { "default": false } turns every rule off).
//
// Usage: node scripts/lint-markdown.mjs [file ...]
//
// If no files are specified, all Markdown files in the repository are linted,
// except those in node_modules/, .git/, .claude/ and restricted-documents/
// folders.
//
// Written by Claude Opus 5.5 <noreply@anthropic.com>
import { lint } from "markdownlint/sync";
import { parse } from "jsonc-parser";
import fs from "node:fs";
import path from "node:path";

const root = path.resolve(import.meta.dirname, "..");
const skip = new Set(["node_modules", ".git", ".claude", "restricted-documents"]);

function findMarkdown(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const p = path.join(dir, entry.name);
    if (entry.isDirectory()) return skip.has(entry.name) ? [] : findMarkdown(p);
    return entry.name.endsWith(".md") ? [p] : [];
  });
}

const configs = new Map();
function readConfig(file) {
  if (!configs.has(file)) configs.set(file, parse(fs.readFileSync(file, "utf8")));
  return configs.get(file);
}

// Merge 2 configs: the child amends the parent.
// - A child that sets "default" starts afresh, so `{ "default": false }`
//   really turns every rule off, not just the ones the parent left on.
// - A rule set to an object in both is merged option by option; otherwise
//   the child's value wins.
// Rules are matched by key, so name rules by ID (MD013), not alias.
function merge(parent, child) {
  const base = "default" in child ? {} : { ...parent };
  for (const [rule, value] of Object.entries(child)) {
    const old = base[rule];
    const bothObjects =
      value && typeof value === "object" && old && typeof old === "object";
    base[rule] = bothObjects ? { ...old, ...value } : value;
  }
  return base;
}

function configFor(file) {
  // Collect folders from the file's own folder up to the repository root...
  const dirs = [];
  for (let dir = path.dirname(file); ; dir = path.dirname(dir)) {
    dirs.push(dir);
    if (dir === root || dir === path.dirname(dir)) break;
  }
  // ...then apply each folder's config from the root downwards.
  return dirs.reverse().reduce((config, dir) => {
    const candidate = path.join(dir, ".markdownlint.jsonc");
    return fs.existsSync(candidate) ? merge(config, readConfig(candidate)) : config;
  }, {});
}

const args = process.argv.slice(2);
const files = args.length ? args.map((a) => path.resolve(a)) : findMarkdown(root);
let problems = 0;
for (const file of files) {
  const errors = lint({ files: [file], config: configFor(file) })[file];
  for (const e of errors) {
    problems++;
    const detail = e.errorDetail ? ` [${e.errorDetail}]` : "";
    console.log(`${path.relative(root, file)}:${e.lineNumber} ${e.ruleNames.join("/")} ${e.ruleDescription}${detail}`);
  }
}
console.log(problems ? `${problems} problem(s) found` : `${files.length} file(s) clean`);
process.exit(problems ? 1 : 0);
