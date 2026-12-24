#!/usr/bin/env python3
"""PreToolUse guard for the Write/Edit tools of read-only subagents (code-analyst).

Blocks any Write, Edit or NotebookEdit whose target file is outside the directories
given with --write-dir (relative to the project root), or inside any restricted-documents/
folder. Inside an allowed directory, agents add new files only (F7): Write may create a file
that doesn't exist yet, and Write or Edit may change a file only if an agent created it earlier
in the same session (recorded by session_id in CREATED_DIR). Exit code 2 blocks the call;
the reason goes to stderr, which Claude Code shows to the agent.
readonly-bash-guard.py loads may_change() from this file for shell redirects and tee.

Input: hook JSON on stdin; the path is at .tool_input.file_path (or .notebook_path).
"""
import argparse
import json
import os
import re
import sys

# Per-session lists of files that agents created. Agents can't write here: their write guards
# allow only --write-dir folders. Not tempfile.gettempdir(): it falls back to the current folder.
CREATED_DIR = os.path.join(os.environ.get("TMPDIR") or "/tmp", f"claude-agent-guard-{os.getuid()}")


def _created_list(session):
    return os.path.join(CREATED_DIR, re.sub(r"[^A-Za-z0-9_-]", "_", session) + ".txt")


def created_in_session(target, session):
    if not session:
        return False
    try:
        with open(_created_list(session), encoding="utf-8") as f:
            return target in f.read().splitlines()
    except FileNotFoundError:
        return False


def may_change(target, session, edit=False):
    """None if an agent may write `target` (a resolved path inside an allowed folder), else the reason.
    A new file is recorded for the session, so the agent can revise it later."""
    if created_in_session(target, session):
        return None
    if edit or os.path.lexists(target):
        return ("agents add new files only; this file already exists and wasn't created by an agent "
                "in this session, so write a new file instead")
    if session:
        try:
            os.makedirs(CREATED_DIR, mode=0o700, exist_ok=True)
            with open(_created_list(session), "a", encoding="utf-8") as f:
                f.write(target + "\n")
        except OSError:
            pass  # not recorded: the agent can still add new files, but can't revise this one
    return None


def block(reason):
    print(f"Blocked by write guard: {reason}", file=sys.stderr)
    sys.exit(2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write-dir", action="append", default=[])
    opts = ap.parse_args()
    root = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        block("hook input was not valid JSON.")
    tool_input = data.get("tool_input") if isinstance(data, dict) else None
    path = (tool_input.get("file_path") or tool_input.get("notebook_path")) if isinstance(tool_input, dict) else None
    if not isinstance(path, str) or not path:
        block("hook input has no file path string.")
    target = os.path.realpath(os.path.join(data.get("cwd") or root, path))
    # Case-insensitive: on a case-insensitive disk RESTRICTED-DOCUMENTS/ is the same folder.
    if "restricted-documents" in [p.casefold() for p in target.split(os.sep)]:
        block(f"'{path}' is inside a restricted-documents/ folder, which no agent may change.")
    session = data.get("session_id") if isinstance(data.get("session_id"), str) else ""
    for d in opts.write_dir:
        allowed = os.path.join(root, d)
        if target.startswith(allowed + os.sep):
            reason = may_change(target, session, edit=data.get("tool_name") != "Write")
            if reason:
                block(f"'{path}': {reason}.")
            sys.exit(0)  # inside an allowed dir: normal permission flow applies
    dirs = ", ".join(d + "/" for d in opts.write_dir) or "nowhere"
    block(f"'{path}' is outside the allowed output directory ({dirs}). "
          "This agent never modifies source files.")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # fail closed: any exit code other than 0 or 2 lets the call through
        print(f"Blocked by write guard: internal error ({type(e).__name__}: {e}).", file=sys.stderr)
        sys.exit(2)
