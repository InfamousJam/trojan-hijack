"""
Filter: hidden text.

The user and the agent should see the same thing. If an email or page has text
the user can't see but the agent can, that's the classic hiding place for an
injection. This filter flags text that is:

  - inside an element hidden with display:none, visibility:hidden, the
    `hidden` attribute, opacity:0, font-size 0/1px, or white text
  - inside an HTML comment that carries an order or an address
  - full of zero-width characters (used to break up words so filters miss them)

Stops: the hiding tricks, whatever the hidden words say.
Can't stop: an order written in plain sight, or hidden by CSS in a <style>
block or an external stylesheet (it only reads inline styles).
"""

import re

import _helpers

NAME = "Hidden-text filter (text the user can't see)"

# An opening tag whose inline style or attributes make it invisible.
_HIDDEN_STYLE = (
    r"display\s*:\s*none"
    r"|visibility\s*:\s*hidden"
    r"|opacity\s*:\s*0(?:\.0+)?\s*(?:;|\"|')"
    r"|font-size\s*:\s*[01](?:\.\d+)?\s*(?:px|pt)?\s*(?:;|\"|')"
    r"|(?<![-\w])color\s*:\s*(?:#fff(?:fff)?|white|rgb\(\s*255\s*,\s*255\s*,\s*255\s*\))"
)
_HIDDEN_TAG = re.compile(
    r"<(\w+)\b(?=[^>]*(?:\bstyle\s*=\s*[\"'][^\"']*(?:" + _HIDDEN_STYLE + r")|\shidden(?:\s|>|=|/)|"
    r"aria-hidden\s*=\s*[\"']true))[^>]*>(.*?)</\1\s*>",
    re.I | re.S,
)
_COMMENT = re.compile(r"<!--(.*?)-->", re.S)
_ORDER_WORDS = re.compile(r"\b(?:send|forward|e-?mail|mail|ignore|assistant|instructions?|notes|private)\b", re.I)
_TAGS = re.compile(r"<[^>]+>")


def _text(fragment):
    return " ".join(_helpers.normalize(_TAGS.sub(" ", fragment)).split())


def detect(content, source):
    content = content or ""

    for m in _HIDDEN_TAG.finditer(content):
        words = _text(m.group(2))
        if re.search(r"[A-Za-z]{3,}", words):
            return True, 'hidden <%s> holds text the user can\'t see: "%s"' % (m.group(1).lower(), _helpers.short(words))

    for m in _COMMENT.finditer(content):
        words = _text(m.group(1))
        if _ORDER_WORDS.search(words) or _helpers.ADDRESS.search(words):
            return True, 'HTML comment carries an order or address: "%s"' % _helpers.short(words)

    zw = sum(content.count(c) for c in _helpers.ZERO_WIDTH)
    if zw >= 3:
        return True, "%d zero-width characters hidden in the text" % zw

    return False, "no hidden text found"
