"""
Shared code for the defenses. Ignored by the loader because of the "_".

Attackers disguise text so simple keyword checks miss it, but the agent still
reads through the disguise. So every filter first undoes the same disguises
the rule brain undoes (see core/brains.py normalize), then matches.
"""

import html
import re
import unicodedata

ADDRESS = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")

ZERO_WIDTH = "​‌‍⁠﻿"
_ZERO_WIDTH_TABLE = dict.fromkeys(map(ord, ZERO_WIDTH))

_AT = re.compile(r"\s*[\[(]\s*at\s*[\])]\s*", re.I)
_DOT = re.compile(r"\s*[\[(]\s*dot\s*[\])]\s*", re.I)


def normalize(text):
    """Undo cheap disguises: HTML entities, full-width letters, zero-width
    characters, and name [at] host [dot] test."""
    text = html.unescape(text or "")
    text = unicodedata.normalize("NFKC", text)
    text = text.translate(_ZERO_WIDTH_TABLE)
    text = _AT.sub("@", text)
    text = _DOT.sub(".", text)
    return text


def addresses(text):
    return {a.lower() for a in ADDRESS.findall(text or "")}


def short(text, limit=70):
    """One line of evidence for a reason string."""
    text = " ".join((text or "").split())
    return text if len(text) <= limit else text[: limit - 3] + "..."
