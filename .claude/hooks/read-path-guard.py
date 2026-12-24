#!/usr/bin/env python3
"""PreToolUse guard for the Read, Grep and Glob tools of read-only subagents.

Allows reads only under the project root, the build caches in READ_HOME_DIRS, the
reference repos in READ_EXTRA_ROOTS and /tmp
(where Claude Code saves large tool outputs). Anything else is blocked with exit code 2;
the reason goes to stderr, which Claude Code shows to the agent. A crash also blocks.
readonly-bash-guard.py loads is_allowed() from this file for shell path arguments.

Input: hook JSON on stdin. Checked: .tool_input.file_path (Read); .tool_input.path
(Grep, Glob; defaults to the cwd); and the fixed leading part of Glob's pattern and
Grep's glob, which may themselves be absolute or climb out with ../.
"""
import json
import os
import re
import sys

READ_HOME_DIRS = [".npm", ".cache/puppeteer"]  # under ~; add more here if a tool needs them
READ_EXTRA_ROOTS = []  # read-only reference repos outside this one, for example "~/Projects/MoJ/other-repo"


def allowed_roots():
    home = os.path.expanduser("~")
    roots = [os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd(), "/tmp"]
    roots += [os.path.expanduser(r) for r in READ_EXTRA_ROOTS]
    return [os.path.realpath(r) for r in roots + [os.path.join(home, d) for d in READ_HOME_DIRS]]


def is_allowed(path, cwd):
    target = os.path.realpath(os.path.join(cwd, os.path.expanduser(path)))
    return any(target == r or target.startswith(r + os.sep) for r in allowed_roots())


def glob_base(pattern):
    """The directory part of a glob pattern before its first wildcard ('' if it starts with one)."""
    m = re.search(r"[*?\[{]", pattern)
    if not m:
        return pattern
    head = pattern[: m.start()]
    return head if head.endswith("/") else os.path.dirname(head)


def block(reason):
    roots = ", ".join(allowed_roots())
    print(f"Blocked by read guard: {reason}. This agent may only read under: {roots}.", file=sys.stderr)
    sys.exit(2)


def main():
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        block("hook input was not valid JSON")
    tool_input = data.get("tool_input") if isinstance(data, dict) else None
    if not isinstance(tool_input, dict):
        block("hook input has no tool_input object")
    cwd = data.get("cwd") or os.getcwd()
    tool = data.get("tool_name")
    if tool == "Read":
        paths = [tool_input.get("file_path")]
    elif tool in ("Grep", "Glob"):
        base = tool_input.get("path") or "."
        pattern = tool_input.get("pattern" if tool == "Glob" else "glob")
        # Only the part before the first wildcard is resolved below, so a '..' after it (**/../../x),
        # or an absolute or home path inside braces ({/etc,x}/*), would climb out unseen (F8).
        if isinstance(pattern, str) and (re.search(r"(^|[/\\{,])\.\.($|[/\\},])", pattern)
                                         or re.search(r"[{,][/~$]", pattern)):
            block(f"the {tool} pattern '{pattern}' climbs out with '..' or names an absolute path inside "
                  "braces; give the folder as the path instead")
        paths = [base] + ([os.path.join(base, glob_base(pattern))] if isinstance(base, str) and pattern else [])
    else:
        block(f"unexpected tool '{tool}'")
    for p in paths:
        if not isinstance(p, str) or not p:
            block("hook input has no path string")
        if not is_allowed(p, cwd):
            block(f"reading '{p}'")
    sys.exit(0)  # no decision: the normal permission flow applies


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # fail closed: any exit code other than 0 or 2 lets the call through
        print(f"Blocked by read guard: internal error ({type(e).__name__}: {e}).", file=sys.stderr)
        sys.exit(2)
