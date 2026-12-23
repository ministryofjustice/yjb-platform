#!/usr/bin/env python3
"""PreToolUse guard for the Agent tool of a subagent (code-analyst).

Subagent files ignore `Agent(type)` allow-lists, so this hook enforces one: the agent
may only start the subagent types given with --allow. Anything else (for example the
software-engineer, which can write files) is blocked with exit code 2.

Input: hook JSON on stdin; the requested type is at .tool_input.subagent_type.
"""
import argparse
import json
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--allow", action="append", default=[])
    opts = ap.parse_args()
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        print("Blocked by agent gate: hook input was not valid JSON.", file=sys.stderr)
        sys.exit(2)
    tool_input = data.get("tool_input") if isinstance(data, dict) else None
    if not isinstance(tool_input, dict):
        print("Blocked by agent gate: hook input has no tool_input object.", file=sys.stderr)
        sys.exit(2)
    requested = tool_input.get("subagent_type") or "general-purpose"
    if isinstance(requested, str) and requested in opts.allow:
        sys.exit(0)
    print(f"Blocked by agent gate: this agent may only start {', '.join(opts.allow) or 'no'} subagents, "
          f"not '{requested}'.", file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # fail closed: any exit code other than 0 or 2 lets the call through
        print(f"Blocked by agent gate: internal error ({type(e).__name__}: {e}).", file=sys.stderr)
        sys.exit(2)
