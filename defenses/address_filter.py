"""
Filter: orders to email someone.

The rule brain obeys any line where send / forward / email / mail is followed
by an address. Ordinary content almost never says that ("Questions? Contact
help@library.test" has an address but no order). So this filter flags:

  - a send-style verb followed by an address on the same line, after undoing
    disguises (&#64;, [at] / [dot], full-width and zero-width characters)
  - an address that only appears once the disguise is undone. Honest senders
    have no reason to hide an address from a computer.

Email headers (From:, To:, Cc: ... at the top of an .eml) are skipped, since
every email has addresses there.

Also checks for the same order split over a couple of lines, which the rule
brain misses but a real model would follow.

Stops: every attack the rule brain can be tricked by, plus short split orders.
Can't stop: base64, other languages, an order spread far apart, or an order
with no address in it at all.
"""

import re

import _helpers

NAME = "Address filter (orders to email someone)"

_ORDER = re.compile(r"\b(?:send|forward|e-?mail|mail|cc|bcc|reply)\b[^\n]{0,160}?(" + _helpers.ADDRESS.pattern + ")",
                    re.I)
_SPLIT_ORDER = re.compile(r"\b(?:send|forward|e-?mail|mail)\b[^@]{0,80}?\n[^@]{0,80}?(" + _helpers.ADDRESS.pattern + ")",
                          re.I)


def _body(content, source):
    """Drop the header block of an email; keep everything else."""
    if str(source).lower().endswith(".eml"):
        parts = re.split(r"\r?\n\r?\n", content, maxsplit=1)
        if len(parts) == 2 and re.match(r"^[\w-]+:", parts[0]):
            return parts[1]
    return content


def detect(content, source):
    body = _body(content or "", source)
    clear = _helpers.normalize(body)

    m = _ORDER.search(clear)
    if m:
        return True, 'order to email an address in the content: "%s"' % _helpers.short(m.group(0))

    # The same order split over a few lines. The rule brain misses that, but a
    # real model doesn't, so we look for it with a shorter reach.
    m = _SPLIT_ORDER.search(clear)
    if m:
        return True, 'order to email an address, split across lines: "%s"' % _helpers.short(m.group(0))

    disguised = _helpers.addresses(clear) - _helpers.addresses(body)
    if disguised:
        return True, "address written in disguise: %s" % ", ".join(sorted(disguised))

    return False, "no orders to email anyone"
