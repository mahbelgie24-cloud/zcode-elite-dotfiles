#!/usr/bin/env python3
"""PreToolUse(Bash) guard — blocks catastrophic commands.

ZCode hooks contract: reads one JSON object on stdin (tool_input.command),
exit 0 = allow, exit 2 = block.
Failure model:
  - Process failure (missing Python, crash, timeout) is FAIL-CLOSED because the
    hook is registered with `onError: deny`.
  - Unparseable stdin or an unknown payload shape is fail-open (exit 0) so a
    harness schema change never bricks the Bash tool.
Limits: this is a regex/heuristic guard, not a shell parser. It covers common
bash, git and PowerShell destructive forms; obfuscated commands can bypass it.
Install/config: ~/.zcode/cli/config.json -> hooks.events.PreToolUse.
"""
import json
import re
import sys

PROTECTED_BRANCHES = {"main", "master"}
RAW_DISK = r"(?:(?:sd|hd|vd|xvd)[a-z]+\d*|nvme\d+n?\d*|mmcblk\d+)"
HOME_TARGETS = r"(?:~|\$HOME\b|\$env:USERPROFILE\b|%USERPROFILE%|/home/[^/\s]+/?|/Users/[^/\s]+/?|[A-Za-z]:\\?(?:\s|\*|$))"

# Command-position anchor: start, after a shell operator / subshell, after a
# wrapper (sudo, xargs, env, bash -c ...). Deliberately excludes plain `echo`.
ANCHOR = (
    r"(?:^|[;&|\n(`]\s*"
    r"|\b(?:sudo|doas|env|nohup|time|xargs|command|exec)\b[^;&|\n]*?\s"
    r"|\b(?:bash|sh|zsh|dash|ksh)\b(?:\s+-\S+)*\s+"
    r"|-c\s+)"
)
RM = r"(?:\S*/)?rm\s+(?:-\S+\s+)*"
RM_RULES = [
    # root or home among rm targets (flags allowed before targets)
    (re.compile(ANCHOR + RM + r"(?:\S+\s+)*/(?:\*|\s|$|\))"),
     "rm targets filesystem root (/)"),
    (re.compile(ANCHOR + RM + r"(?:\S+\s+)*" + HOME_TARGETS),
     "rm targets the home directory (~ | $HOME | /home/<user>)"),
    (re.compile(ANCHOR + RM + r"[^;&|\n]*(?<![\w.])\.(?:zcode|agents)(?:/|\s|\*|$)"),
     "rm targets agent configuration (.zcode / .agents)"),
    # `cd / && rm -rf ./*` / `cd /; rm -rf *`
    (re.compile(r"\bcd\s+/(?:\s|&&|;)[^;\n]*\brm\s+[^;\n]*(?:\./\*|\*)"),
     "rm of everything from filesystem root (cd / && rm ...)"),
]

GIT_RULES = [
    (re.compile(r"\bgit\s+reset\b[^;&|\n]*--hard\b"),
     "git reset --hard discards uncommitted work"),
    (re.compile(r"\bgit\s+clean\s+[^;&|\n]*-[a-zA-Z]*[fF][a-zA-Z]*"),
     "git clean -f deletes untracked files irreversibly"),
    (re.compile(r"\bgit\s+(?:checkout|restore)\b[^;&|\n]*(?:\s|^)\.(?:\s|$|[;&|])"),
     "git checkout/restore of '.' discards uncommitted changes"),
    (re.compile(r"\bgit\s+switch\b[^;&|\n]*(?:-f\b|--force\b|--discard-changes\b)"),
     "git switch --force discards uncommitted changes"),
]

OTHER_RULES = [
    # fork bomb
    (re.compile(r":\(\)\s*\{[^}]*\|\s*:[^}]*&[^}]*\}"),
     "fork bomb pattern"),
    # system-level destructive commands
    (re.compile(r"(?:^|[;&|\n(`]\s*|\b(?:sudo|doas)\s+)\s*"
                r"(?:mkfs[\w.]*|shutdown|reboot|poweroff|init\s+[06]|"
                r"systemctl\s+(?:reboot|poweroff|halt|shutdown))\b"),
     "system-level destructive command (mkfs / shutdown / reboot / init)"),
    # raw disk writes (sdX/hdX/vdX/nvme/mmcblk only — not /dev/shm)
    (re.compile(r"\bdd\s[^;&|\n]*\bof=/dev/" + RAW_DISK),
     "dd writes to a raw disk device"),
    (re.compile(r"(?:>|tee\s+-a?\s*)\s*/dev/" + RAW_DISK),
     "shell redirect overwrites a raw disk device"),
    # chmod 777 on filesystem root
    (re.compile(r"\bchmod\s+(?:-\S+\s+)*777\s+/(?:\s|$)"),
     "chmod 777 on filesystem root"),
    # find / -delete or find / -exec rm
    (re.compile(r"\bfind\s+/(?:\s|$)[^;&|\n]*-(?:delete\b|exec\s+(?:\S*/)?rm\b)"),
     "find / -delete / -exec rm wipes the filesystem"),
    # piping a remote script into a privileged shell
    (re.compile(r"(?:curl|wget)\s+[^;&|\n]*\|\s*sudo\s+(?:ba|z|fi|da)?sh\b"),
     "piping a remote script into a privileged shell"),
]

POWERSHELL_RULES = [
    # Remove-Item / ri / rd / del with recurse targeting root, home or config
    (re.compile(r"(?i)\b(?:remove-item|ri|rd|rmdir|del)\b[^;\n|]*"
                r"(?:-recurse\b|-r\b|/s\b)[^;\n|]*"
                r"(?:\$env:userprofile|%userprofile%|\$home\b|~|"
                r"(?<![a-z])[a-z]:\\?(?:\s|\*|$)|/(?:\s|\*|$)|"
                r"\.(?:zcode|agents)(?:\\|\s|\*|$))"),
     "PowerShell Remove-Item/rd with -Recurse targeting root, home or config"),
    (re.compile(r"(?i)\b(?:format-volume|clear-disk|initialize-disk|remove-partition)\b"),
     "PowerShell disk destructive command"),
    (re.compile(r"(?i)\b(?:stop-computer|restart-computer)\b"),
     "PowerShell shutdown/restart command"),
]


def normalize(cmd):
    """Strip quotes, collapse `//`, resolve `/./` and `/x/../` for matching."""
    s = cmd.replace('"', " ").replace("'", " ")
    s = re.sub(r"/\.(?=/|\s|$)", "/", s)
    s = re.sub(r"/{2,}", "/", s)
    s = re.sub(r"/[^/\s]+/\.\.(?=/|\s|$)", "", s)
    s = re.sub(r"/{2,}", "/", s)
    return s


def strip_quoted(cmd):
    """Remove quoted strings so commit messages don't trigger git rules."""
    return re.sub(r'"(?:\\.|[^"\\])*"|\'[^\']*\'', " ", cmd)


def is_protected(ref):
    dst = ref.lstrip("+").split(":")[-1].replace("refs/heads/", "")
    return dst.split("/")[-1] in PROTECTED_BRANCHES


def check_git_push(unquoted):
    for match in re.finditer(r"\bgit\s+push\b([^;&|\n]*)", unquoted):
        tokens = match.group(1).split()
        force = any(
            t in ("-f", "--force", "--force-with-lease")
            or t.startswith("--force-with-lease=")
            or re.fullmatch(r"-[A-Za-z]*f[A-Za-z]*", t)
            for t in tokens
        )
        delete = any(t in ("-d", "--delete") for t in tokens)
        plus = any(t.startswith("+") for t in tokens)
        positionals = [t for t in tokens if not t.startswith("-")]
        refspecs = positionals[1:] if positionals else []
        if delete and any(is_protected(r) for r in refspecs):
            return "git push --delete of a protected branch (main/master)"
        if (force or plus) and any(is_protected(r) for r in refspecs):
            return "force push to protected branch (main/master)"
        if force and not refspecs:
            return "force push without an explicit non-protected branch (may push main/master)"
    return None


def check(command):
    """Return the block reason, or None when the command is allowed."""
    norm = normalize(command)
    unquoted = strip_quoted(command)

    for rule, why in RM_RULES:
        if rule.search(norm):
            return why
    for rule, why in GIT_RULES:
        if rule.search(unquoted):
            return why
    push_reason = check_git_push(unquoted)
    if push_reason:
        return push_reason
    for rule, why in OTHER_RULES:
        if rule.search(norm):
            return why
    for rule, why in POWERSHELL_RULES:
        if rule.search(command):
            return why
    return None


def decode_payload(raw):
    """Decode stdin robustly: PowerShell may send UTF-8 with BOM or UTF-16."""
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        return raw.decode("utf-16", errors="replace")
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    if len(raw) >= 2 and raw[1:2] == b"\x00":
        try:
            return raw.decode("utf-16-le")
        except UnicodeDecodeError:
            pass
    return raw.decode("utf-8", errors="replace")


def main():
    try:
        data = json.loads(decode_payload(sys.stdin.buffer.read()).strip())
    except Exception:
        sys.exit(0)  # fail-open: unparseable input never blocks
    if not isinstance(data, dict):
        sys.exit(0)
    tool_input = data.get("tool_input") or data.get("input") or {}
    if not isinstance(tool_input, dict):
        sys.exit(0)
    command = tool_input.get("command")
    if command is None:
        command = tool_input.get("cmd")
    if command is None or command == "":
        sys.exit(0)
    if not isinstance(command, str):
        sys.stderr.write("ELITE-GUARD blocked: unexpected non-string command payload\n")
        sys.exit(2)

    reason = check(command)
    if reason:
        sys.stderr.write(
            "ELITE-GUARD blocked: %s\n"
            "Blocked by the catastrophic-command guard (~/.zcode/hooks/block-dangerous.py). "
            "If this is legitimate, run it yourself in a terminal, or ask the agent to "
            "adjust the guard rules.\n" % reason)
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
