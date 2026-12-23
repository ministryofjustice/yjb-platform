#!/usr/bin/env python3
"""PreToolUse guard for the Write/Edit tools of read-only subagents (code-analyst).

Blocks any Write, Edit or NotebookEdit whose target file is outside the directories
given with --write-dir (relative to the project root), or inside any restricted-documents/
folder. Exit code 2 blocks the call;
the reason goes to stderr, which Claude Code shows to the agent.

Input: hook JSON on stdin; the path is at .tool_input.file_path (or .notebook_path).
"""
import argparse
import json
import os
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write-dir", action="append", default=[])
    opts = ap.parse_args()
    root = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        print("Blocked by write guard: hook input was not valid JSON.", file=sys.stderr)
        sys.exit(2)
    tool_input = data.get("tool_input") if isinstance(data, dict) else None
    path = (tool_input.get("file_path") or tool_input.get("notebook_path")) if isinstance(tool_input, dict) else None
    if not isinstance(path, str) or not path:
        print("Blocked by write guard: hook input has no file path string.", file=sys.stderr)
        sys.exit(2)
    target = os.path.realpath(os.path.join(data.get("cwd") or root, path))
    # Case-insensitive: on a case-insensitive disk RESTRICTED-DOCUMENTS/ is the same folder.
    if "restricted-documents" in [p.casefold() for p in target.split(os.sep)]:
        print(f"Blocked by write guard: '{path}' is inside a restricted-documents/ folder, "
              "which no agent may change.", file=sys.stderr)
        sys.exit(2)
    for d in opts.write_dir:
        allowed = os.path.join(root, d)
        if target.startswith(allowed + os.sep):
            sys.exit(0)  # inside an allowed dir: normal permission flow applies
    dirs = ", ".join(d + "/" for d in opts.write_dir) or "nowhere"
    print(f"Blocked by write guard: '{path}' is outside the allowed output directory ({dirs}). "
          "This agent never modifies source files.", file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # fail closed: any exit code other than 0 or 2 lets the call through
        print(f"Blocked by write guard: internal error ({type(e).__name__}: {e}).", file=sys.stderr)
        sys.exit(2)
