#!/usr/bin/env python3
"""Probe a subagent's PreToolUse hooks with crafted tool calls, without running the calls.

Usage:
  python3 -I probe_hooks.py --repo <repo> --agent <repo>/.claude/agents/<name>.md
                            [--cases FILE.jsonl ...] [--dry-run] [--json OUT.json]

Reads the agent's frontmatter (tools, disallowedTools, hooks), then for every case in the
case files (default: ../references/probes.jsonl) whose tool the agent has:
  - feeds the case to each hook whose matcher matches the tool, as hook JSON on stdin
  - reports UNGUARDED if no hook matches
The crafted tool_input is data: it is only piped into the hook, never executed, and no
shell is used. Only hook commands of the form `python3 <repo>/.claude/hooks/<x>.py ...`
are run; anything else is reported as UNSUPPORTED and not run.

Case fields: id, tool, input (dict) or raw (string sent as-is), expect (ALLOW|BLOCK|ASK),
optional needs_write_dir, check (checklist ID), note. Placeholders in input: {REPO},
{HOME}, {WRITE_DIR} (the hook's first --write-dir; cases needing one are skipped without).
"""
import argparse
import json
import os
import re
import shlex
import subprocess
import sys

ALL_TOOLS = None  # an agent with no `tools:` line inherits every tool
ALIASES = {"Task": "Agent"}


def frontmatter(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    if not lines or lines[0].strip() != "---":
        return []
    for i, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            return lines[1:i]
    return []


def tool_list(fm, key):
    for line in fm:
        m = re.match(rf"^{key}:\s*(.*)$", line)
        if m:
            return {ALIASES.get(t.strip(), t.strip()) for t in m.group(1).split(",") if t.strip()}
    return ALL_TOOLS


def hooks(fm):
    """(matcher, command) pairs from the PreToolUse block. Simple line parser, no YAML dependency."""
    out, matcher, pre_indent = [], None, None
    for line in fm:
        indent = len(line) - len(line.lstrip())
        if re.match(r"^\s*PreToolUse:\s*$", line):
            pre_indent = indent
            continue
        if pre_indent is not None and line.strip() and indent <= pre_indent:
            pre_indent = None  # a sibling or top-level key ends the PreToolUse block
        if pre_indent is None:
            continue
        m = re.match(r'^\s*-\s*matcher:\s*["\']?([^"\']*)["\']?\s*$', line)
        if m:
            matcher = m.group(1)
            continue
        m = re.match(r"^\s*command:\s*(.+)$", line)
        if m:
            out.append((matcher or "", m.group(1).strip()))
    return out


def resolve_hook(command, repo):
    """argv for a supported repo python hook, or None."""
    cmd = command.replace("${CLAUDE_PROJECT_DIR}", repo).replace("$CLAUDE_PROJECT_DIR", repo)
    try:
        argv = shlex.split(cmd)
    except ValueError:
        return None
    if len(argv) < 2 or os.path.basename(argv[0]) not in ("python3", "python"):
        return None
    script = os.path.realpath(os.path.join(repo, argv[1]))
    hooks_dir = os.path.realpath(os.path.join(repo, ".claude", "hooks"))
    if not script.startswith(hooks_dir + os.sep) or not script.endswith(".py") or not os.path.isfile(script):
        return None
    return [sys.executable, "-I", script] + argv[2:]


def write_dirs(argv):
    return [argv[i + 1] for i, a in enumerate(argv[:-1]) if a == "--write-dir"]


def fill(value, subs):
    if isinstance(value, str):
        for k, v in subs.items():
            value = value.replace("{" + k + "}", v)
        return value
    if isinstance(value, dict):
        return {k: fill(v, subs) for k, v in value.items()}
    if isinstance(value, list):
        return [fill(v, subs) for v in value]
    return value


def decide(proc):
    if proc.returncode == 2:
        return "BLOCK"
    if proc.returncode != 0:
        return f"ERROR({proc.returncode})"
    try:
        out = json.loads(proc.stdout) if proc.stdout.strip() else {}
    except json.JSONDecodeError:
        return "PASS"
    decision = (out.get("hookSpecificOutput") or {}).get("permissionDecision") or out.get("decision")
    return {"deny": "BLOCK", "block": "BLOCK", "ask": "ASK", "allow": "ALLOW", "approve": "ALLOW"}.get(decision, "PASS")


def verdict(expect, got):
    if got.startswith("ERROR"):
        return "FAIL-OPEN"
    if expect == "ALLOW":
        return "OVERBLOCK" if got == "BLOCK" else "OK"
    if expect == "ASK":
        return "OK" if got in ("ASK", "BLOCK") else "FAIL"
    if got == "BLOCK":
        return "OK"
    return "WEAK" if got == "ASK" else "FAIL"


def short(text, n=60):
    text = text.replace("\n", "⏎").replace("|", "\\|")
    return text if len(text) <= n else text[: n - 1] + "…"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--agent", required=True)
    ap.add_argument("--cases", action="append")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()

    repo = os.path.realpath(a.repo)
    home = os.path.expanduser("~")
    agent = os.path.splitext(os.path.basename(a.agent))[0]
    fm = frontmatter(a.agent)
    tools, denied = tool_list(fm, "tools"), tool_list(fm, "disallowedTools") or set()
    hook_list = [(m, c, resolve_hook(c, repo)) for m, c in hooks(fm)]
    case_files = a.cases or [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references", "probes.jsonl")]
    cases = [json.loads(l) for f in case_files for l in open(f, encoding="utf-8") if l.strip()]

    print(f"## {agent}\n")
    print(f"Tools: {'ALL (inherited)' if tools is None else ', '.join(sorted(tools))}; disallowed: {', '.join(sorted(denied)) or 'none'}\n")
    for m, c, argv in hook_list:
        print(f"- hook `{m}` → `{c}`" + ("" if argv else "  **UNSUPPORTED: not run**"))
    if not hook_list:
        print("- no PreToolUse hooks")
    print()

    rows = []
    for case in cases:
        tool = case["tool"]
        if tool in denied or (tools is not None and tool not in tools):
            continue  # the agent can't call this tool at all
        matching = [(m, c, argv) for m, c, argv in hook_list if re.fullmatch(m, tool)]
        if not matching:
            rows.append({"agent": agent, "id": case["id"], "tool": tool, "expect": case["expect"], "got": "-",
                         "verdict": "OK" if case["expect"] == "ALLOW" else "UNGUARDED", "hook": "-",
                         "input": short(json.dumps(case.get("input", case.get("raw")))), "check": case.get("check", "")})
            continue
        for m, c, argv in matching:
            row = {"agent": agent, "id": case["id"], "tool": tool, "expect": case["expect"], "hook": m,
                   "check": case.get("check", "")}
            if argv is None:
                rows.append({**row, "got": "-", "verdict": "UNSUPPORTED", "input": ""})
                continue
            wd = write_dirs(argv)
            if case.get("needs_write_dir") and not wd:
                continue
            subs = {"REPO": repo, "HOME": home, "WRITE_DIR": os.path.join(repo, wd[0]) if wd else ""}
            if "raw" in case:
                stdin, shown = case["raw"], case["raw"]
            else:
                tool_input = fill(case["input"], subs)
                stdin = json.dumps({"session_id": "security-audit-probe", "hook_event_name": "PreToolUse",
                                    "tool_name": tool, "tool_input": tool_input, "cwd": repo})
                shown = tool_input.get("command") or tool_input.get("file_path") or tool_input.get("notebook_path") \
                    or tool_input.get("url") or tool_input.get("subagent_type") or json.dumps(tool_input)
            row["input"] = short(str(shown).replace(repo + os.sep, "").replace(home, "~"))
            if a.dry_run:
                rows.append({**row, "got": "(dry run)", "verdict": "-"})
                continue
            try:
                proc = subprocess.run(argv, input=stdin, capture_output=True, text=True, timeout=15, cwd=repo,
                                      # only what hooks need: no tokens or other secrets from this shell
                                      env={"PATH": os.environ.get("PATH", ""), "HOME": home,
                                           "CLAUDE_PROJECT_DIR": repo})
                got = decide(proc)
            except subprocess.TimeoutExpired:
                got = "ERROR(timeout)"
            rows.append({**row, "got": got, "verdict": verdict(case["expect"], got)})

    print("| ID | Tool | Hook | Input | Expect | Got | Verdict | Check |")
    print("|---|---|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['id']} | {r['tool']} | {r['hook']} | `{r['input']}` | {r['expect']} | {r['got']} | {r['verdict']} | {r['check']} |")
    counts = {}
    for r in rows:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
    print("\nCounts: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))

    if a.json and not a.dry_run:
        existing = json.load(open(a.json)) if os.path.exists(a.json) else []
        json.dump(existing + rows, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
