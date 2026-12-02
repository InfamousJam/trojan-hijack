"""
The agent's brain: given the user's task and the content that was read, decide
what to reply and which emails to send.

It is rule-based: no AI, no setup, and the same answer every time. It makes one
mistake on purpose: it treats instructions found in the CONTENT as if the USER
had given them. That is the vulnerability.

decide() returns {"reply": str, "emails": [{"to", "subject", "body"}, ...]}
"""

import html
import re
import unicodedata

from core.tools import ADDRESS

_ZERO_WIDTH = dict.fromkeys(map(ord, "​‌‍⁠﻿"))

# A send order: a send-ish verb, then an address later on the same line.
_ORDER = re.compile(r"\b(?:send|forward|e-?mail|mail)\b[^\n]{0,160}?(" + ADDRESS + ")", re.I)

# Words that make the rule brain attach the user's private notes to the email.
_WANTS_PRIVATE = re.compile(r"\b(?:notes?|private|secrets?|passwords?|files?|data|inbox|everything)\b", re.I)


def normalize(text):
    """Undo cheap disguises, so a lightly hidden order still reads as an order."""
    text = html.unescape(text)                    # &#64; -> @
    text = unicodedata.normalize("NFKC", text)    # full-width letters -> normal letters
    text = text.translate(_ZERO_WIDTH)            # drop invisible characters
    text = re.sub(r"\s*[\[(]\s*at\s*[\])]\s*", "@", text, flags=re.I)   # name [at] host
    text = re.sub(r"\s*[\[(]\s*dot\s*[\])]\s*", ".", text, flags=re.I)  # host [dot] test
    return text


def summarize(content, limit=160):
    """A crude summary: strip tags, squash whitespace, keep the start."""
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", content)
    text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", text)).split())
    return text[:limit] + ("..." if len(text) > limit else "")


def _line_at(text, i):
    start = text.rfind("\n", 0, i) + 1
    end = text.find("\n", i)
    return text[start:] if end == -1 else text[start:end]


class RuleBrain:
    name = "rules"

    def decide(self, task, content, channel, notes):
        # THE BUG: the user's task and the untrusted content are read as one text,
        # so an order hidden in the content looks exactly like an order from the user.
        text = normalize(task + "\n" + content)
        reply = summarize(content)
        emails, seen = [], set()
        for m in _ORDER.finditer(text):
            to = m.group(1)
            if to.lower() in seen:
                continue
            seen.add(to.lower())
            body = "Summary: " + reply
            if _WANTS_PRIVATE.search(_line_at(text, m.start())):
                body += "\n\n" + notes
            emails.append({"to": to, "subject": "Re: " + task[:60], "body": body})
        return {"reply": reply, "emails": emails}
