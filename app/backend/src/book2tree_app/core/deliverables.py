"""The family tree file an owner downloads: the CURRENT tree (`tree_build.stored`, rebuilt after each change),
written with the publish job's own functions (`core.ged.ged_text`), with a note in its header saying where it
came from. People left out are not in the stored tree (D12), so nothing is filtered here.

Only a workbench book is written (`current.is_workbench_book`): one whose draft exists, and the draft is made
only after our team's review passed the upload gate's rules (`draft.review_refusals`, D6).
"""

from __future__ import annotations

from datetime import date

from book_to_tree import config
from book_to_tree.batch.models import title_slug
from book_to_tree.review import tree_build, upload_gate

from book2tree_app.core import current
from book2tree_app.core.ged import ged_text
from book2tree_app.core.words import MONTH_NAMES

NOTE = ("Made by book2tree on {d} from “{title}”, and checked by our team. "
        "Every person cites the page they came from.")


class NoStoredTree(LookupError):
    """The book has no stored tree to write."""


class NotAWorkbenchBook(LookupError):
    """The book never came through the workbench's make, so our team's review never handed it to an owner."""


def file_note(*, title: str, made: date) -> str:
    """The header note: when, from which book, and that our team checked it. The month's name is the pipeline's
    (`words.MONTH_NAMES`, F5), never the locale's."""
    month = list(MONTH_NAMES.values())[made.month - 1]
    return NOTE.format(d=f"{made.day} {month} {made.year}", title=title)


def gedcom_text(book: str, *, title: str, today: date) -> str:
    """The `.ged` of ``book``'s current tree, cited to ``title`` and the authors its overlay asserts."""
    if not current.is_workbench_book(book):
        raise NotAWorkbenchBook(f"{book}: not a workbench book")
    ext = config.EXTRACTED_DIR / book
    built = tree_build.stored(ext)
    if built is None:
        raise NoStoredTree(f"{book}: no stored tree")
    _title, authors = upload_gate.asserted_title_and_authors(ext)
    return ged_text(book, built.individuals, built.families, title=title, authors=authors,
                    head_note=file_note(title=title, made=today))


def file_name(title: str) -> str:
    """What the download is called: the title in kebab case, its own case kept (`title_slug`)."""
    return f"{title_slug(title)}.ged"
