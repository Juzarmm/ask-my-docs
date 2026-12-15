"""Turn text into search terms."""

import re

_WORD_RE = re.compile(r"[a-z0-9]+")

STOPWORDS = frozenset(
    """
    a an and are as at be by can do does for from has have how i if in into is it
    its me my no not of on or our so than that the their them then there these
    they this to too us was we what when where which who why will with you your
    """.split()
)

# Words that must not lose their last letter (for example, "https" is not "http").
_NO_STEM = frozenset({"https", "always", "less", "plus", "thus"})


def _stem(word):
    """Remove a trailing "s" so that singular and plural forms match."""
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss") and word not in _NO_STEM:
        return word[:-1]
    return word


def tokenize(text):
    """Return the lowercase search terms of a text."""
    return [
        _stem(word)
        for word in _WORD_RE.findall(text.lower())
        if len(word) > 1 and word not in STOPWORDS
    ]
