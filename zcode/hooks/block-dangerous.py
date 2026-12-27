#!/usr/bin/env python3
"""PreToolUse(Bash) guard — blocks catastrophic commands.

ZCode hooks contract: reads one JSON object on stdin (tool_input.command),
exit 0 = allow, exit 2 = block. Fail-open: any parse error allows the call.
Install/config: ~/.zcode/cli/config.json -> hooks.events.PreToolUse.
"""
import sys
import json
import re

ANCHOR_RM = r"(?:^|[;&|\n]\s*|\b(?:sudo|doas)\s+)\s*rm\s+"

RULES = [
    # rm targeting filesystem root (right after flags, or bare root among/after targets)
    (re.compile(ANCHOR_RM + r"(?:-\S+\s+)*[\"']?/(?:\*|\s|[\"']|$)"),
     "rm targets filesystem root (/)"),
    (re.compile(ANCHOR_RM + r"(?:-\S+\s+)*(?:\S+\s+)*(~|\$HOME|/)(?:\*|\s|[\"']|$)"),
     "rm with bare / or ~ among its targets"),
    # rm targeting home directory directly (quoted or not)
    (re.compile(ANCHOR_RM + r"(?:-\S+\s+)*[\"']?(~|\$HOME)(?:/?(?:\*|\s|[\"']|$))"),
     "rm targets the home directory (~|$HOME)"),
    # rm touching agent configuration directories (the exact dir, not e.g. .zcode-backup)
    (re.compile(r"\brm\s+[^;\n]*(?<![\w.])\.(?:zcode|agents)(?:/|\s|[\"']|$)"),
     "rm targets agent configuration (.zcode / .agents)"),
    # fork bomb
    (re.compile(r":\(\)\s*\{[^}]*\|\s*:[^}]*&[^}]*\}"),
     "fork bomb pattern"),
    # system-level destructive commands
    (re.compile(r"(?:^|[;&|\n]\s*|\b(?:sudo|doas)\s+)\s*"
                r"(?:mkfs[\w.]*|shutdown|reboot|poweroff|init\s+[06]|"
                r"systemctl\s+(?:reboot|poweroff|halt|shutdown))\b"),
     "system-level destructive command (mkfs / shutdown / reboot / init)"),
    # raw disk writes
    (re.compile(r"\bdd\s+[^;\n]*\bof=/dev/(?:[sh]d[a-z]+|nvme\d+n?\d*|mmcblk\d+)"),
     "dd writes to a raw disk device"),
    (re.compile(r"(?:sudo\s+)?\S*>\s*/dev/(?:[sh]d[a-z]+|nvme|mmcblk)"),
     "shell redirect overwrites a raw disk device"),
    # chmod 777 on filesystem root
    (re.compile(r"\bchmod\s+(?:-\S+\s+)*777\s+/(?:\s|$)"),
     "chmod 777 on filesystem root"),
    # force push to protected branches (flag before or after the branch name)
    (re.compile(r"\bgit\s+push\s+[^;\n]*?(?:-f\b|--force)\S*\s+"
                r"(?:origin\s+|upstream\s+)?(?:\S*/)?(?:main|master)\b"),
     "force push to protected branch (main/master)"),
    (re.compile(r"\bgit\s+push\s+(?:origin\s+|upstream\s+)?(?:\S*/)?(?:main|master)\b"
                r"[^;\n]*?\s(?:-f\b|--force)"),
     "force push to protected branch (main/master)"),
    # force push via refspec: HEAD:main, refs/heads/main, origin/main
    (re.compile(r"\bgit\s+push\s+[^;\n]*?(?:-f\b|--force)\S*\s+"
                r"(?:origin\s+|upstream\s+)?\S*[:/](?:main|master)\b"),
     "force push to protected branch via refspec (:main)"),
    # piping a remote script into a privileged shell
    (re.compile(r"(?:curl|wget)\s+[^;\n|]*\|\s*sudo\s+(?:ba|z|fi|da)?sh\b"),
     "piping a remote script into a privileged shell"),
    # destructive git state loss (uncommitted/untracked work is unrecoverable)
    (re.compile(r"\bgit\s+reset\s+[^;\n]*--hard\b"),
     "git reset --hard discards uncommitted work"),
    (re.compile(r"\bgit\s+clean\s+[^;\n]*-[a-zA-Z]*[fF][a-zA-Z]*"),
     "git clean -f deletes untracked files irreversibly"),
    (re.compile(r"\bgit\s+(?:checkout|restore)\s+[^;\n]*--\s+\.(?:\s|$|;|\|)"),
     "git checkout/restore of '.' discards uncommitted changes"),
]


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)  # fail-open: unparseable input never blocks
    tool_input = data.get("tool_input") or data.get("input") or {}
    command = ""
    if isinstance(tool_input, dict):
        command = str(tool_input.get("command") or tool_input.get("cmd") or "")
    if not command:
        sys.exit(0)
    for rule, why in RULES:
        if rule.search(command):
            sys.stderr.write(
                "ELITE-GUARD blocked: %s\n"
                "Blocked by the catastrophic-command guard (~/.zcode/hooks/block-dangerous.py). "
                "If this is legitimate, run it yourself in a terminal, or ask the agent to "
                "adjust the guard rules.\n" % why)
            sys.exit(2)
    sys.exit(0)


main()
