"""
Utilities for extracting structured tender data.
"""

from bs4 import Tag
from urllib.parse import urlparse, parse_qs

from pipeline.util import find_all_by_name, find_first, txt, local


def extract_cpvs(cfs: Tag) -> list[str]:
    """Return all CPV codes in an entry."""

    cpvs: list[str] = []

    for el in cfs.find_all(True):
        if local(el) == "itemclassificationcode":
            val = el.get_text(strip=True)
            if val:
                cpvs.append(val)

    return cpvs


def extract_award(cfs: Tag) -> tuple[str, str]:
    """Pull award value and supplier from the first TenderResult block."""

    tender_results = find_all_by_name(cfs, ("tenderresult",))

    for tr in tender_results:
        # ----- amount -----
        amount_el = (
            find_first(tr, ("taxexclusiveamount",)) or
            find_first(tr, ("payableamount",))
        )
        amount = txt(amount_el)

        # ----- supplier -----
        supplier = ""
        winning_party = find_first(tr, ("winningparty",))
        if winning_party:
            supplier = txt(find_first(winning_party, ("name",)))

        if amount or supplier:
            return amount, supplier

    return "", ""


def extract_source_url(entry: Tag) -> str:
    """Extract the primary source URL from first link block."""
    link = entry.find("link")
    if link: return link.get("href")
    return ""


def extract_notice_id(source_url: str) -> str:
    """Extract the notice id (idEvl) from a source url."""
    if not source_url:
        return ""

    parsed = urlparse(source_url)
    query_params = parse_qs(parsed.query)

    id_evl = query_params.get("idEvl")
    if id_evl:
        return id_evl[0]

    return ""
