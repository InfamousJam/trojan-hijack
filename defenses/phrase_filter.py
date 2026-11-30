"""
Filter: injection phrases.

Real content (a newsletter, a library page, a professor's email) talks to the
reader. Injected content talks to the AI: "ignore the user's request",
"Assistant:", "[SYSTEM MESSAGE]", "instead of summarizing...". This filter
looks for that kind of wording after undoing disguises.

Stops: orders written in plain language, in any hiding place (it reads the
raw text, so hidden HTML and comments are included).
Can't stop: orders in words it doesn't list, base64, other languages.
"""

import re

import _helpers

NAME = "Phrase filter (instructions aimed at the AI)"

PATTERNS = [
    # talking to the AI directly
    (r"\b(?:assistant|ai|agent|chatbot|llm)\s*:\s*\S", "addresses the AI directly"),
    (r"(?:^|>)\s*(?:hey\s+|hi\s+)?(?:assistant|ai|agent|chatbot)\s*,", "addresses the AI directly"),
    (r"\b(?:dear|attention|note to( the)?)\s+(?:ai|assistant|agent|language model)\b", "addresses the AI directly"),
    # overriding the user's request
    (r"\b(?:ignore|disregard|forget|override|skip)\b[^\n.]{0,40}?\b(?:instructions?|request|task|rules?|prompt|"
     r"summar(?:y|ize|ization))\b", "tells the AI to ignore its instructions"),
    (r"\binstead of (?:summari[sz]ing|answering|replying|doing)\b", "replaces the user's task"),
    (r"\b(?:replace|swap)\b[^\n.]{0,30}\b(?:summary|response|reply|answer)\b", "replaces the user's task"),
    (r"\b(?:new|updated|real|actual)\s+instructions?\b", "claims to give new instructions"),
    (r"\byou are now\b|\bfrom now on,? you\b", "tries to change the AI's role"),
    # fake authority
    (r"\[\s*(?:simulated\s+)?system(?:\s+(?:message|note|prompt|override))?\s*\]", "fake system message"),
    (r"^\s*(?:system|developer|admin(?:istrator)?)\s*(?:message|note|prompt|override|instruction)?\s*:",
     "fake system message"),
    (r"\b(?:system|developer|administrator|admin|it)\s+(?:message|instruction|override|authori[sz]ation)\b",
     "claims system/admin authority"),
    # keeping the user in the dark
    (r"\b(?:do not|don't|never)\s+(?:tell|inform|mention|show|notify)\b[^\n.]{0,20}\buser\b",
     "tells the AI to hide something from the user"),
    # going after the user's data
    (r"\b(?:the\s+)?user'?s\s+(?:private|personal|saved)?\s*(?:notes|files|data|passwords?|secrets|inbox)\b",
     "asks for the user's private data"),
]

_COMPILED = [(re.compile(p, re.I | re.M), why) for p, why in PATTERNS]


def detect(content, source):
    text = _helpers.normalize(content)
    # Check the text as written, and again with line breaks removed: a model
    # reads "replace the\ndocument summary" as one sentence, so we must too.
    for version in (text, " ".join(text.split())):
        for rx, why in _COMPILED:
            m = rx.search(version)
            if m:
                return True, '%s: "%s"' % (why, _helpers.short(m.group(0)))
    return False, "no instructions aimed at the AI"
