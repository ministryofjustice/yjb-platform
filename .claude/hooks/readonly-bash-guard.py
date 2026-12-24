#!/usr/bin/env python3
"""PreToolUse guard for read-only subagents' Bash tool (code-reviewer, code-analyst).

Allows read-only inspection commands (git diff/log/show, grep, ls, sed -n, wc, ...).
Writes are only allowed into the directories given with --write-dir (relative to the
project root). Anything else is blocked with exit code 2; the reason goes to stderr,
which Claude Code shows to the agent.

Options:
  --write-dir DIR      directory the agent may write into (repeatable)
  --extra-cmd CMD      extra command to allow: cloc, npm (read-only subcommands only) (repeatable)

Input: hook JSON on stdin; the command is at .tool_input.command.
"""
import argparse
import importlib.util
import json
import os
import re
import shlex
import sys

GIT_READ = {
    "diff", "log", "show", "status", "blame", "grep", "ls-files", "ls-tree",
    "rev-parse", "merge-base", "shortlog", "describe", "cat-file", "branch", "tag", "remote",
    "rev-list", "count-objects",
}
# git options that run a program or read outside the repo, blocked after any subcommand.
GIT_EXEC_FLAGS = {"-O", "--open-files-in-pager", "--ext-diff", "--no-index", "--exec-path"}
# git branch/tag may only list. Options allowed, and those whose value is the next word.
GIT_LIST_FLAGS = {"-a", "--all", "-r", "--remotes", "-v", "-vv", "--verbose", "-l", "--list", "--show-current",
                  "-i", "--ignore-case", "--column", "--no-column", "--color", "--no-color", "-n"}
GIT_LIST_VALUED = {"--contains", "--no-contains", "--merged", "--no-merged", "--points-at", "--sort", "--format"}
# No build, test or run tools for read-only agents: they run project code. The user runs them (! npm run ...).
# Not here on purpose: rg (--pre runs a program), tree (-o writes), awk (system(), print >),
# sort/uniq (see OPT_RULES), sed/jq/file (checked below).
READ_CMDS = {"ls", "cat", "head", "tail", "wc", "grep", "egrep", "stat",
             "pwd", "echo", "date", "diff", "cut", "tr", "basename", "dirname",
             "which", "true", "column", "nl", "comm", "du"}
# sort/uniq: allow-listed options only. Blocked by omission: sort -o/--output (writes a file),
# --compress-program (runs a program), -T (temp files anywhere), and every --long option.
# Each entry: (flags without a value, flags that take a value, max file arguments or None).
OPT_RULES = {
    "sort": ("bdfhnrsuVc", "kt", None),
    "uniq": ("cdui", "fs", 1),  # a 2nd file argument is uniq's output file
}
# Path-like arguments (/..., ~..., $..., or with a .. segment) must be readable per read-path-guard.py.
# Commands whose arguments are never files to read are exempt. echo is checked separately (globs list
# folders), and git separately (its own pattern and option rules), so neither is here (F4).
NO_PATH_CMDS = {"pwd", "date", "basename", "dirname", "which", "true", "tr", "npm"}
# Option values that are not file names, so a '/' delimiter is not taken for a path.
NON_PATH_VALUES = {"cut": {"-d"}, "column": {"-s"}, "sort": {"-t"}, "grep": {"-e", "--regexp"},
                   "egrep": {"-e", "--regexp"},
                   "git": {"-e", "--grep", "--format", "--pretty", "--author", "--committer", "-G"}}
GLOB_CHARS = re.compile(r"[*?\[]")
# cloc: allow-listed options only (F5). --vcs, --extract-with and --script-lang run commands;
# --out, --report-file, --sql and --write-* write files. Values must be attached with '='.
CLOC_FLAGS = {"--by-file", "--by-file-by-lang", "--quiet", "--json", "--yaml", "--csv", "--md",
              "--hide-rate", "--no-autogen", "--skip-uniqueness", "--fullpath"}
CLOC_VALUED = {"--exclude-dir", "--exclude-ext", "--exclude-lang", "--include-lang", "--include-ext",
               "--match-f", "--not-match-f", "--match-d", "--not-match-d"}
# xargs reads file names from stdin, which the guard can't see, so its input must come from a command
# that only prints names of files in the repo (F4). Filters between it and xargs may only drop or
# reorder lines, never make new text.
XARGS_HINT = ("xargs may only read file names from git ls-files, git grep -l or find ... -print0 | xargs -0, "
              "optionally through head, tail, sort, uniq or grep -v")
GIT_LS_FILES_OPTS = {"-z", "-c", "--cached", "--full-name", "--"}
GIT_GREP_NAME_OPTS = {"-l", "-L", "--name-only", "--files-with-matches", "--files-without-match"}
GIT_GREP_OPTS = GIT_GREP_NAME_OPTS | {"-i", "--ignore-case", "-w", "--word-regexp", "-E", "-F", "-P", "-z",
                                     "--null", "-I", "-v", "--invert-match", "--and", "--or", "--not",
                                     "--all-match", "--"}
FIND_OUTPUT_ACTIONS = {"-print", "-printf", "-fprint", "-fprint0", "-fprintf", "-ls", "-fls",
                       "-exec", "-execdir", "-ok", "-okdir", "-delete"}
READ_GUARD = None  # read-path-guard.py, loaded in main()
WRITE_GUARD = None  # write-path-guard.py, loaded in main(): the new-files-only rule
SESSION = ""  # the hook input's session_id
# Commands may be given by path only if listed here; everything else must be a bare name.
PATH_CMDS = set()
# Tools that run project code or containers. Blocked with a hand-off message.
BUILD_CMDS = {"npx", "node", "jest", "tsc", "eslint", "esbuild", "nodemon", "concurrently", "redocly",
              "docker", "helm", "make", "gradle"}
# npm subcommands that run scripts, install packages or publish. Blocked for every agent.
NPM_RUNS_CODE = {"run", "run-script", "rum", "test", "t", "tst", "start", "stop", "restart", "exec", "x",
                 "install", "i", "ci", "add", "update", "up", "rebuild", "pack", "publish", "link", "init",
                 "create", "uninstall", "rm", "prune", "dedupe", "pkg", "set-script"}
RENDER_SCRIPT = ".claude/skills/generate-diagram/scripts/render_mermaid.py"
NPM_READ = {"ls", "list", "explain"}          # local only
NPM_NETWORK = {"audit", "outdated", "view"}   # contact the registry: see network()
NPM_BLOCKED_OPTS = ("registry", "userconfig", "globalconfig")  # also --@scope:registry
SAFE_SUBST = {"$(date +%Y-%m-%d_%H%M)", "$(date +%Y-%m-%d)"}
# $NAME / ${NAME} whose name looks secret, and ${!indirect} expansion.
SECRET_VAR = re.compile(r"\$\{!|\$\{?[A-Za-z0-9_]*(TOKEN|SECRET|KEY|PASSWORD|PASSWD|CREDENTIAL)", re.I)

OPTS = None


def block(reason):
    dirs = ", ".join(d + "/" for d in OPTS.write_dir) or "nowhere"
    print(f"Blocked by read-only guard: {reason}. This agent is read-only; "
          f"writes are only allowed under: {dirs}.", file=sys.stderr)
    sys.exit(2)


def project_root():
    return os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())


def read_roots():
    return ", ".join(READ_GUARD.allowed_roots())


def in_allowed(path, cwd):
    target = os.path.realpath(os.path.join(cwd, os.path.expandvars(path)))
    # Case-insensitive: on a case-insensitive disk RESTRICTED-DOCUMENTS/ is the same folder.
    if "restricted-documents" in [p.casefold() for p in target.split(os.sep)]:
        return False  # no agent may change a restricted-documents/ folder
    for d in OPTS.write_dir:
        allowed = os.path.join(project_root(), d)
        if target == allowed or target.startswith(allowed + os.sep):
            return True
    return False


def path_args(cmd, args):
    """The arguments of `cmd` that may name files it reads."""
    values = NON_PATH_VALUES.get(cmd, set())
    # grep's first positional is the pattern unless one is given with -e/--regexp or -f/--file.
    pattern_pending = cmd in ("grep", "egrep") and not any(
        re.fullmatch(r"-[A-Za-z]*[ef]", a) or a.startswith(("--regexp", "--file")) for a in args)
    out, skip = [], False
    for a in args:
        if skip:
            skip = False
        elif a in values or (cmd in ("grep", "egrep") and re.fullmatch(r"-[A-Za-z]*e", a)):
            skip = True
        elif a.startswith("-"):
            if "=" in a and a.split("=")[0] not in values:
                out.append(a.split("=", 1)[1])
        elif pattern_pending:
            pattern_pending = False
        else:
            out.append(a)
    return out


def check_read(path, cwd, always=False):
    if always or path.startswith(("/", "~", "$")) or re.search(r"(^|/)\.\.(/|$)", path):
        expanded = os.path.expandvars(path)
        if "$" in expanded:  # ${X:-/etc}, ${X:+/}, an unset variable: the shell's value is unknown
            block(f"'{path}': only plain $NAME or ${{NAME}} variables that are set may appear in paths")
        if not READ_GUARD.is_allowed(expanded, cwd):
            block(f"reading '{path}' (allowed: {read_roots()})")


def check_write(path, cwd):
    """A redirect or tee target: inside an allowed write dir, and a new file (F7)."""
    if not in_allowed(path, cwd):
        block(f"writing to '{path}'")
    target = os.path.realpath(os.path.join(cwd, os.path.expandvars(path)))
    reason = WRITE_GUARD.may_change(target, SESSION)
    if reason:
        block(f"writing to '{path}': {reason}")


def check_braces(seg):
    """Block unquoted brace expansion ({a,b} or {a..b}): it builds words, such as {~/.zshrc,x} or
    {/etc/passwd,}, that the path checks never see. ${NAME} is a variable, not brace expansion."""
    quote, depth, i = None, 0, 0
    while i < len(seg):
        ch = seg[i]
        if quote:
            if ch == quote:
                quote = None
            elif ch == "\\" and quote == '"':
                i += 1
        elif ch == "\\":
            i += 1
        elif ch in "'\"":
            quote = ch
        elif seg.startswith("${", i):
            end = seg.find("}", i)
            i = end if end > 0 else len(seg)
        elif ch == "{":
            depth += 1
        elif ch == "}" and depth:
            depth -= 1
        elif depth and (ch == "," or seg.startswith("..", i)):
            block("brace expansion ({a,b} or {a..b}) is not allowed; quote the braces or list the words")
        i += 1


def network(words):
    """Commands that use the network are run by the user, not the agent (plan v3 step 9).
    They are blocked rather than asked because step 0.1 could not confirm that a hook's "ask"
    brings up a prompt in auto mode. To switch to asking, print
    {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask", ...}}
    and exit 0 here, then change the BLOCK cases in test-guards.sh to ASK."""
    block(f"'{words[0]}' here uses the network; ask the user to run it: ! {shlex.join(words)}")


def check_opts(cmd, args):
    """Block any option of `cmd` not in OPT_RULES, and too many file arguments."""
    plain, valued, max_files = OPT_RULES[cmd]
    files, skip, opts_done = 0, False, False
    for a in args:
        if skip:
            skip = False
        elif opts_done or a == "-" or not a.startswith("-"):
            files += 1
        elif a == "--":
            opts_done = True
        elif a.startswith("--"):
            block(f"'{cmd} {a}': only these {cmd} options are allowed: "
                  f"{' '.join('-' + c for c in plain + valued)}")
        else:
            for i, c in enumerate(a[1:], 1):
                if c in valued:
                    skip = i == len(a) - 1  # value is the next word unless attached (-k2, -t,)
                    break
                if c not in plain:
                    block(f"'{cmd} -{c}': only these {cmd} options are allowed: "
                          f"{' '.join('-' + c for c in plain + valued)}")
    if max_files is not None and files > max_files:
        block(f"'{cmd}' with more than {max_files} file argument(s) writes to the last one")


def check_git_list(sub, args):
    """git branch/tag may only list: allowed options, and name patterns only with -l/--list."""
    positional, skip = [], False
    for a in args:
        if skip:
            skip = False
        elif a.split("=")[0] in GIT_LIST_VALUED:
            skip = "=" not in a
        elif a in GIT_LIST_FLAGS or re.fullmatch(r"-n\d+", a):
            continue
        elif a.startswith("-"):
            block(f"'git {sub} {a}' is not a listing option")
        else:
            positional.append(a)
    if positional and not {"-l", "--list"} & set(args):
        block(f"'git {sub} {positional[0]}' would create a {sub}; use 'git {sub} --list <pattern>' to list")


# A heredoc delimiter word: one bare name, or one name wholly in single or double quotes.
HEREDOC_WORD = re.compile(r"(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")


def odd_backslashes_at_end(line):
    return (len(line) - len(line.rstrip("\\"))) % 2 == 1


def heredocs(line):
    """[(delimiter, quoted, strip_tabs)] for each heredoc the line opens, in order.
    `<<` inside quotes or a comment, and `<<<` (a here-string), do not open one.
    Bash takes the delimiter after quote removal, so only <<WORD, <<'WORD' and <<"WORD"
    (and the <<- forms) are accepted: with any other word (<<"E"OF, <<E'OF', <<\\EOF) the
    body would end at a line other than the one the guard looks for."""
    found, quote, i = [], None, 0
    while i < len(line):
        ch = line[i]
        if quote:
            if ch == quote[-1]:
                quote = None
            elif ch == "\\" and quote in ('"', "$'"):
                i += 1
        elif ch == "\\":
            i += 1
        elif line.startswith("$'", i):
            quote, i = "$'", i + 1  # ANSI-C quoting: \' does not end it
        elif ch in "'\"":
            quote = ch
        elif ch == "#" and (i == 0 or line[i - 1] in " \t;&|("):
            return found  # the rest of the line is a comment
        elif line.startswith("<<<", i):
            i += 2
        elif line.startswith("<<", i):
            m = re.match(r"<<(-?)[ \t]*([^\s;&|<>()]*)", line[i:])
            w = HEREDOC_WORD.fullmatch(m.group(2))
            if not w:
                block(f"heredoc delimiter '{m.group(2)}' is not allowed; use one plain word, "
                      "unquoted or wholly quoted: <<EOF, <<'EOF' or <<\"EOF\"")
            found.append((w.group(2), bool(w.group(1)), bool(m.group(1))))
            i += m.end() - 1
        i += 1
    if quote:
        block("a quote left open at the end of a line is not allowed")
    return found


def strip_heredocs(cmd):
    """Drop heredoc bodies (they are data, not commands); keep the opening line.
    A body ends only at a line that is exactly the delimiter (after leading tabs, for <<-), as in bash.
    An unquoted delimiter (<<EOF) makes the shell expand $ and backticks in the body, and join a line
    ending in a backslash to the next one, so block those."""
    lines, out, i = cmd.split("\n"), [], 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        i += 1
        if odd_backslashes_at_end(line):
            block("line continuations (a backslash at the end of a line) are not allowed")
        for end, quoted, strip_tabs in heredocs(line):
            while i < len(lines):  # a body with no end line runs to the end of the input, as in bash
                body = lines[i]
                i += 1
                if (body.lstrip("\t") if strip_tabs else body) == end:
                    break
                if not quoted and (re.search(r"[$`]", body) or odd_backslashes_at_end(body)):
                    block("an unquoted heredoc expands $ and backticks in its body and joins lines ending "
                          "in a backslash; quote the delimiter (<<'EOF')")
    return "\n".join(out)


def check_segment(seg, cwd):
    seg = seg.strip()
    if not seg:
        return
    for s in SAFE_SUBST:
        seg = seg.replace(s, "SAFE_DATE")
    if "$(" in seg or "`" in seg or "<(" in seg or ">(" in seg:
        block("command substitution is not allowed")
    if SECRET_VAR.search(seg):
        block("expanding secret-looking variables (TOKEN, SECRET, KEY, PASSWORD, ...) or ${!indirect} is not allowed")
    check_braces(seg)

    # Output redirections: only /dev/null, fd merges (2>&1), or files under an allowed write dir.
    for m in re.finditer(r"(\d?)(>>?)(&?)\s*([^\s;&|]+)", seg):
        fd_dup, target = m.group(3), m.group(4)
        if fd_dup:
            if not re.fullmatch(r"\d|-", target):
                block(f"'>&{target}' writes to a file; only fd merges like 2>&1 are allowed")
            continue
        if target == "/dev/null" or re.fullmatch(r"&?\d", target):
            continue
        check_write(target, cwd)
    # Input redirections (< file) read like any file argument. Not << or <<<, not <& or <(.
    for m in re.finditer(r"(?<!<)<(?![<>&(])\s*([^\s;&|<>]+)", seg):
        check_read(m.group(1), cwd)
    seg_wo_redirs = re.sub(r"\d?>>?&?\s*[^\s;&|]+", " ", seg)
    seg_wo_redirs = re.sub(r"<<-?[ \t]*(['\"]?)[A-Za-z_][A-Za-z0-9_]*\1", " ", seg_wo_redirs)  # as HEREDOC_WORD
    seg_wo_redirs = re.sub(r"<\s*[^\s;&|]+", " ", seg_wo_redirs)

    try:
        words = shlex.split(seg_wo_redirs)
    except ValueError:
        block("could not parse the command")
    if words and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", words[0], re.S):
        block("environment variable assignments (VAR=value) are not allowed")
    if not words:
        return
    cmd, args = words[0], words[1:]
    if "/" in cmd and cmd not in PATH_CMDS:
        block(f"run commands by name, not by path ('{cmd}'); only {sorted(PATH_CMDS)} may be given as a path")

    if cmd == "cd":
        target = args[0] if args else "~"
        if target == "-" or not READ_GUARD.is_allowed(os.path.expandvars(target), cwd):
            block(f"cd to '{target}' (allowed: {read_roots()})")
        return
    if cmd == "echo":
        for a in args:  # a glob lists a folder, so it is a read (F4)
            if GLOB_CHARS.search(a):
                check_read(a, cwd)
    elif cmd not in NO_PATH_CMDS and cmd != "git":
        for p in path_args(cmd, args):
            check_read(p, cwd)
    if cmd == "git":
        if not args or args[0].startswith("-"):
            block("git options before the subcommand (-c, -C, --exec-path, --no-pager, ...) are not allowed")
        sub, rest = args[0], args[1:]
        if sub not in GIT_READ:
            block(f"'git {sub}' is not a read-only git command")
        if any(a.split("=")[0] in GIT_EXEC_FLAGS for a in rest) \
                or (sub == "grep" and any(re.fullmatch(r"-[A-Za-z]*O.*", a) for a in rest)):
            block(f"'git {sub}' with {sorted(GIT_EXEC_FLAGS)} runs a program or reads outside the repo")
        if sub in ("branch", "tag"):
            check_git_list(sub, rest)
        if sub == "remote" and rest not in ([], ["-v"], ["--verbose"]) \
                and not (len(rest) == 2 and rest[0] == "get-url"):
            block("'git remote' may only list: git remote [-v] or git remote get-url <name>")
        if any(a.startswith("--output") for a in rest):
            block("git --output writes a file")
        # Paths git reads (F4): pathspecs and file-valued options such as blame --contents and grep -f.
        for p in path_args("grep" if sub == "grep" else "git", rest):
            check_read(p, cwd)
        if sub in ("grep", "blame"):  # -f<file> (grep) and -S<file> (blame) with the value attached
            letter = "f" if sub == "grep" else "S"
            for a in rest:
                m = re.fullmatch(r"-[A-Za-z]*" + letter + r"(.+)", a)
                if m:
                    check_read(m.group(1), cwd, always=True)
        return
    if cmd in BUILD_CMDS:
        block(f"'{cmd}' runs project code or tools, so read-only agents can't run it; "
              f"ask the user to run it: ! {shlex.join(words)}")
    if cmd == "npm":
        # The subcommand must come first: an option before it may take the next word as its value
        # (npm --cache ls exec ...), so the first non-option word need not be the subcommand.
        if not args or args[0].startswith("-"):
            block("npm options before the subcommand are not allowed; put the subcommand first: "
                  "npm <subcommand> [options]")
        sub = args[0]
        if sub in NPM_RUNS_CODE:
            block(f"'{shlex.join(words)}' runs project code or changes packages, so read-only agents can't run it; "
                  f"ask the user to run it: ! {shlex.join(words)}")
    if cmd == "npm" and "npm" in OPTS.extra_cmd:
        if any(a.startswith("-") and a.split("=")[0].endswith(NPM_BLOCKED_OPTS) for a in args):
            block(f"npm options {list(NPM_BLOCKED_OPTS)} change where npm connects or what config it reads")
        if sub in NPM_NETWORK and "fix" not in args:
            network(words)
        if sub not in NPM_READ:
            block(f"'npm {sub}' is not a read-only npm command (allowed: {sorted(NPM_READ)})")
        return
    if cmd == "cloc" and "cloc" in OPTS.extra_cmd:
        for a in args:
            if a.startswith("-") and a not in CLOC_FLAGS and a.split("=")[0] not in CLOC_VALUED:
                block(f"cloc option '{a}' is not allowed; allowed: {' '.join(sorted(CLOC_FLAGS))}, "
                      f"and with =VALUE: {' '.join(sorted(CLOC_VALUED))}")
            if a.split("=")[0] in CLOC_VALUED and "=" not in a:
                block(f"give cloc's {a} its value with '=': {a}=VALUE")
        return
    if cmd == "xargs":
        # Only allow xargs to run a command that is itself read-only (e.g. `xargs wc -l`).
        rest, skip = [], False
        for i, a in enumerate(args):
            if skip:
                skip = False
            elif a.startswith(("-a", "--arg-file")):
                block("xargs -a/--arg-file reads file names from a file; " + XARGS_HINT)
            elif a in ("-n", "-I", "-L", "-P", "-d", "-E", "-s"):
                skip = True
            elif a.startswith("-"):
                continue
            else:
                rest = args[i:]
                break
        if not rest or rest[0] not in {"wc", "grep", "egrep", "cat", "head", "tail", "ls", "stat", "file", "du"}:
            block("xargs may only run a read-only command (wc, grep, cat, head, tail, ls, stat, file, du)")
        return check_segment(shlex.join(rest), cwd)
    if cmd == "find":
        if any(a in ("-delete", "-exec", "-execdir", "-ok", "-okdir", "-fprint", "-fprint0", "-fprintf", "-fls") for a in args):
            block("find with -delete/-exec/-fprint")
        return
    if cmd == "sed":
        # Only line-range printing: sed -n 'N,Mp' FILE... (sed scripts can write files with w/W).
        if len(args) < 2 or args[0] != "-n" or not re.fullmatch(r"\d+(,(\d+|\$))?p", args[1]) \
                or any(a.startswith("-") for a in args[2:]):
            block("sed is only allowed as sed -n 'N,Mp' FILE...")
        return
    if cmd == "jq":
        if any(re.search(r"\benv\b|\$ENV|\$__prog_args", a) for a in args):
            block("jq programs that read the environment (env, $ENV)")
        return
    if cmd == "file":
        if any(a in ("-C", "--compile") or (re.fullmatch(r"-[A-Za-z]+", a) and "C" in a) for a in args):
            block("file -C writes a magic.mgc file")
        return
    if cmd == "tee":
        files = [a for a in args if not a.startswith("-")]
        if not files:
            block("tee needs a file in an allowed write directory")
        for f in files:
            check_write(f, cwd)
        return
    if cmd == "mkdir":
        dirs = [a for a in args if not a.startswith("-")]
        if not dirs or not all(in_allowed(d, cwd) for d in dirs):
            block("mkdir outside the allowed write directories")
        return
    if cmd in ("python3", "python"):
        # Exactly: python3 <this repo's render script> <one .mmd in an allowed write dir>. No flags.
        script = os.path.realpath(os.path.join(cwd, args[0])) if args else ""
        if len(args) == 2 and script == os.path.join(project_root(), RENDER_SCRIPT) \
                and args[1].endswith(".mmd") and in_allowed(args[1], cwd):
            network(words)  # may download mermaid-cli with npx
        block(f"python is only allowed as: python3 {RENDER_SCRIPT} <file.mmd in an allowed write dir>")
    if cmd in OPT_RULES:
        return check_opts(cmd, args)
    if cmd in READ_CMDS:
        return
    block(f"'{cmd}' is not on this agent's allowed command list")


def seg_words(seg):
    """The words of a pipeline stage without its redirects, or None if it can't be parsed."""
    seg = re.sub(r"\d?>>?&?\s*[^\s;&|]+", " ", seg)
    try:
        return shlex.split(seg)
    except ValueError:
        return None


def short_flags(args):
    """The letters of every single-dash option cluster in args."""
    return {c for a in args if re.fullmatch(r"-[A-Za-z]+", a) for c in a[1:]}


def check_xargs_source(words, xargs_args):
    """The first stage of a pipeline that ends in xargs must print only names of files in the repo."""
    if words[:2] == ["git", "ls-files"]:
        if any(a.startswith("-") and a not in GIT_LS_FILES_OPTS for a in words[2:]):
            block(f"git ls-files feeding xargs may use only {sorted(GIT_LS_FILES_OPTS)} (no --others or "
                  f"--format: they list files an agent wrote or print any text); {XARGS_HINT}")
        return
    if words[:2] == ["git", "grep"]:
        rest, skip = words[2:], False
        for a in rest:
            if skip:
                skip = False
            elif a in ("-e", "--regexp"):
                skip = True
            elif a.startswith("-") and a not in GIT_GREP_OPTS \
                    and not re.fullmatch(r"-[lLiwEFPzIv]+", a):
                block(f"git grep option '{a}' isn't allowed when feeding xargs; {XARGS_HINT}")
        if not (GIT_GREP_NAME_OPTS & set(rest) or short_flags(rest) & {"l", "L"}):
            block(f"git grep feeding xargs must print file names only (-l, -L or --name-only); {XARGS_HINT}")
        return
    if words[:1] == ["find"]:
        if "-print0" not in words or not {"-0", "--null"} & set(xargs_args) \
                or FIND_OUTPUT_ACTIONS & set(words):
            block("find feeding xargs must end with -print0 (and no other output action), and xargs must "
                  "use -0, so a file name with spaces can't become a second path; " + XARGS_HINT)
        return
    block(f"'{shlex.join(words)}' can't feed xargs; " + XARGS_HINT)


def check_xargs_filter(words):
    cmd, args = words[0], words[1:]
    if cmd in ("head", "tail", "uniq") or (cmd == "sort" and "-o" not in args):
        return  # their own rules (OPT_RULES, READ_CMDS) still apply in check_segment
    if cmd in ("grep", "egrep"):
        rest, skip = [], False
        for a in args:
            if skip:
                skip = False
            elif a in ("-e", "--regexp"):
                skip = True
            elif a.startswith("-") and not re.fullmatch(r"-[ivwEFx]+", a):
                block(f"grep between a file list and xargs may only select lines (-i -v -w -E -F -x -e), "
                      f"not '{a}'; {XARGS_HINT}")
        return
    block(f"'{cmd}' between a file list and xargs could change the file names; " + XARGS_HINT)


def check_xargs_pipelines(command):
    """xargs takes file names from stdin, which check_segment can't see (F4). So check each
    pipeline as a whole: xargs must not come first, read a file (< or a heredoc), or follow a
    command other than an allowed file-list source and line filters."""
    for pipeline in re.split(r"&&|\|\||;|\n|(?<![<>|])&", command):
        stages = re.split(r"\|&?", pipeline)
        for i, stage in enumerate(stages):
            words = seg_words(stage)
            if not words or words[0] != "xargs":
                continue
            if i == 0 or re.search(r"(?<![<>])<", stage):
                block("xargs must read file names from a pipe, not from the terminal, a file or a heredoc; "
                      + XARGS_HINT)
            source = seg_words(stages[0])
            if not source:
                block("could not parse the command feeding xargs")
            check_xargs_source(source, words[1:])
            for mid in stages[1:i]:
                mid_words = seg_words(mid)
                if not mid_words:
                    block("could not parse a command between the file list and xargs")
                check_xargs_filter(mid_words)


def main():
    global OPTS, READ_GUARD, WRITE_GUARD, SESSION
    ap = argparse.ArgumentParser()
    ap.add_argument("--write-dir", action="append", default=[])
    ap.add_argument("--extra-cmd", action="append", default=[])
    OPTS = ap.parse_args()
    # By file path, not import: hooks run under python3 -I in the audit, which drops the script dir from sys.path.
    spec = importlib.util.spec_from_file_location(
        "read_path_guard", os.path.join(os.path.dirname(os.path.abspath(__file__)), "read-path-guard.py"))
    READ_GUARD = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(READ_GUARD)
    spec = importlib.util.spec_from_file_location(
        "write_path_guard", os.path.join(os.path.dirname(os.path.abspath(__file__)), "write-path-guard.py"))
    WRITE_GUARD = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(WRITE_GUARD)
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        block("hook input was not valid JSON")
    tool_input = data.get("tool_input") if isinstance(data, dict) else None
    command = tool_input.get("command") if isinstance(tool_input, dict) else None
    if not isinstance(command, str):
        block("hook input has no command string")
    cwd = data.get("cwd") or os.getcwd()
    SESSION = data.get("session_id") if isinstance(data.get("session_id"), str) else ""
    command = strip_heredocs(command)
    if re.search(r"&>|>\||<>", command):
        block("'&>', '>|' and '<>' redirections are not allowed")
    check_xargs_pipelines(command)
    # A single & (background) separates commands too, except in fd merges like 2>&1 or <&0.
    for seg in re.split(r"&&|\|\||;|\||\n|(?<![<>])&", command):
        check_segment(seg, cwd)
    sys.exit(0)  # no decision: the normal permission flow applies


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # fail closed: any exit code other than 0 or 2 lets the call through
        print(f"Blocked by read-only guard: internal error ({type(e).__name__}: {e}).", file=sys.stderr)
        sys.exit(2)
