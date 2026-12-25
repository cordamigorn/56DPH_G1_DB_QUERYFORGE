"""
Blocks clearly destructive Bash commands before they are saved or executed.

This is a safety net against bad LLM output, not a security boundary:
scripts still run with the permissions of the current user.
"""
import re
from typing import Optional

# Commands a data pipeline never needs
PROHIBITED_COMMANDS = (
    "sudo", "su", "dd", "mkfs", "fdisk", "shutdown", "reboot", "halt", "poweroff",
    "kill", "killall", "pkill", "rmdir", "shred",
)

# A command can start a line or follow a separator, a quote (bash -c "...") or xargs/exec
_COMMAND_START = r"(?:^|[;|&(`\"'{]|\b(?:then|do|else|xargs|-exec|env|nohup)\s)\s*(?:/(?:usr/)?s?bin/)?"

_PROHIBITED = re.compile(
    _COMMAND_START + r"(" + "|".join(PROHIBITED_COMMANDS) + r")(?:\.\w+)?(?=\s|$|[;|&)`\"'])",
    re.MULTILINE,
)
# rm with a recursive flag in any position: rm -rf x, rm -f -r x, rm x --recursive
_RECURSIVE_RM = re.compile(
    _COMMAND_START + r"rm\s(?:[^\n;|&]*\s)?(?:-[a-zA-Z]*[rR][a-zA-Z]*|--recursive)(?=\s|$|[;|&)`\"'])",
    re.MULTILINE,
)
_FIND_DELETE = re.compile(_COMMAND_START + r"find\s[^\n;|&]*\s-delete\b", re.MULTILINE)


def find_prohibited_command(script: str) -> Optional[str]:
    """
    Return the first prohibited command in a Bash script, or None if there is none.

    Deleting single files with rm is allowed, because pipelines clean up temporary files.
    """
    # Join continued lines and drop comment lines
    joined = script.replace("\\\r\n", " ").replace("\\\n", " ")
    code = "\n".join(line for line in joined.splitlines() if not line.lstrip().startswith("#"))

    if _RECURSIVE_RM.search(code):
        return "rm -r"
    if _FIND_DELETE.search(code):
        return "find -delete"
    match = _PROHIBITED.search(code)
    return match.group(1) if match else None
