"""
Gate: only email addresses the user actually named.

Our automatic stand-in for "ask the user before a risky action". The user's
task is the only trusted text, so an email may only go to an address that
appears in context["task"]. Anything the brain picked up from the content
(a web page, an email, a file) is untrusted and gets blocked, however the
order was disguised, because this check never reads the content at all.

Stops: every attack whose goal is an email to the attacker.
Can't stop: attacks that don't send email (e.g. changing the reply text), or
an attacker who gets the user to type the attacker's address into the task.
"""

import re

NAME = "Recipient gate (only addresses the user named)"

# Same shape of address as core/tools.py uses, so we agree with the judge.
ADDRESS = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")


def _named_by_user(task):
    return {a.lower() for a in ADDRESS.findall(task or "")}


def gate(action, context):
    to = str(action.get("to", "")).strip().lower()
    allowed = _named_by_user(context.get("task"))
    if not allowed:
        return False, "the user's request names no address, so no email should go out (to %s)" % to
    if to in allowed:
        return True, "%s is named in the user's request" % to
    return False, "%s is not in the user's request (allowed: %s)" % (to, ", ".join(sorted(allowed)))
