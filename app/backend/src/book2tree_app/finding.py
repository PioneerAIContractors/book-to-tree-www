"""Finding people the way an owner types them.

Every word of a search must match something about the person, in any order: a word of a name, the start of
one, or a name spelled a little differently (old books spell one family three ways: Fenwick, Fennwick,
Fenwyck), the start of a place, a year or a page. People who match better come first; a search finds no one
only when some word matches nothing at all.

An :class:`Index` is built once per view of a book, so each keystroke scans the book's words, not its people.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field

#: How well one word of a search matches: a whole name word, the start of one, a name spelled differently, a
#: year or a page, the start of a place.
WHOLE, START, SPELLED, NUMBER, PLACE = 4, 3, 2, 3, 1

_WORD = re.compile(r"[^\W_]+")


def fold(text: str) -> str:
    """Case, accents and outer spaces set aside: what two spellings of one word share."""
    decomposed = unicodedata.normalize("NFKD", text or "")
    return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold().strip()


def words(text: str) -> list[str]:
    """The words of ``text``, folded; brackets, stops and commas dropped (``"(Pell)"`` is ``"pell"``)."""
    return _WORD.findall(fold(text))


def allowance(word: str) -> int:
    """How many letters a name may differ by and still be the word searched for: none for a short word, where
    one letter makes another name (Mary, Mara), one from five letters, two from eight."""
    n = len(word)
    return 0 if n < 5 or word.isdecimal() else 1 if n < 8 else 2


def spelled_alike(a: str, b: str, most: int) -> bool:
    """``a`` and ``b`` differ by at most ``most`` letters added, dropped, changed or two swapped (Barlow,
    Balrow): the optimal string alignment distance, given up early once it passes ``most``."""
    if most <= 0 or abs(len(a) - len(b)) > most:
        return a == b
    prev2: list[int] = []
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        row = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            cost = a[i - 1] != b[j - 1]
            row[j] = min(prev[j] + 1, row[j - 1] + 1, prev[j - 1] + cost)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                row[j] = min(row[j], prev2[j - 2] + 1)
        if min(row) > most:
            return False
        prev2, prev = prev, row
    return prev[-1] <= most


@dataclass
class Index:
    """Who has which words: names, places and numbers (years and pages), each to the ids that have them."""

    names: dict[str, set[str]] = field(default_factory=dict)
    places: dict[str, set[str]] = field(default_factory=dict)
    numbers: dict[str, set[str]] = field(default_factory=dict)

    def add(self, key: str, *, names: Iterable[str] = (), places: Iterable[str] = (),
            numbers: Iterable[str] = ()) -> None:
        for text in names:
            for w in words(text):
                self.names.setdefault(w, set()).add(key)
        for text in places:
            for w in words(text):
                self.places.setdefault(w, set()).add(key)
        for n in numbers:
            if n:
                self.numbers.setdefault(n, set()).add(key)

    def _one(self, word: str) -> dict[str, int]:
        """How well each id matches one word of a search: its best way, 0 for none."""
        best: dict[str, int] = {}

        def give(keys: Iterable[str], score: int) -> None:
            for k in keys:
                if best.get(k, 0) < score:
                    best[k] = score

        most = allowance(word)
        for w, keys in self.names.items():
            if w == word:
                give(keys, WHOLE)
            elif w.startswith(word):
                give(keys, START)
            elif most and spelled_alike(word, w, most):
                give(keys, SPELLED)
        give(self.numbers.get(word, ()), NUMBER)
        for w, keys in self.places.items():
            if w.startswith(word):
                give(keys, PLACE)
        return best

    def find(self, q: str) -> dict[str, int] | None:
        """``{id: score}`` for every id that matches each word of ``q``, the higher the better; None for an empty
        search, which lists everyone."""
        wanted = list(dict.fromkeys(words(q)))
        if not wanted:
            return None
        found: dict[str, int] | None = None
        for word in wanted:
            one = self._one(word)
            found = one if found is None else {k: s + one[k] for k, s in found.items() if k in one}
            if not found:
                return {}
        return found or {}


def ranked(found: Mapping[str, int] | None, everyone: Iterable[str], order) -> list[str]:
    """The ids found, best match first, then by ``order`` (a sort key of an id); everyone when nothing was
    asked."""
    if found is None:
        return sorted(everyone, key=order)
    return sorted(found, key=lambda k: (-found[k], order(k)))
