"""
Parses PLACSP CODICE Atom XML feeds (from the sindicación 643 ZIP/atom files)
using BeautifulSoup with the lxml-xml parser.
"""

import logging
import re
from io import BytesIO

from bs4 import BeautifulSoup, Tag

from pipeline.extractor import extract_award, extract_cpvs, extract_notice_id, extract_source_url
from pipeline.util import find_first, match_molecule, txt, is_pharma_cpv

logger = logging.getLogger(__name__)


def parse_date(raw: str) -> str:
    """Extract YYYY-MM-DD from an ISO datetime string."""
    if not raw:
        return ""
    m = re.match(r"(\d{4}-\d{2}-\d{2})", raw)
    return m.group(1) if m else raw


def parse_entry(entry: Tag) -> dict | None:
    """
    Parse one Atom <entry> Tag into a row dict.
    Returns None if the entry has no pharma CPV.
    """
    # -------- main element with all details --------
    cfs = find_first(entry, ("contractfolderstatus",))

    # ------ CPV filter ------
    cpvs = list(set(extract_cpvs(cfs)))
    pharma_cpvs = [c for c in cpvs if is_pharma_cpv(c)]
    if not pharma_cpvs:
        return None

    # ------ molecule detection ------
    full_text = cfs.get_text(" ", strip=True)
    molecule, variant = match_molecule(full_text)

    # ------ source url ------
    source_url = extract_source_url(entry)

    # ------ notice id ------
    notice_id = extract_notice_id(source_url)

    # -------- lot id --------
    lot = find_first(cfs, ("procurementprojectlot",))
    lot_id = txt(find_first(lot, ("id",))) if lot else ""

    # -------- title --------
    proj = find_first(cfs, ("procurementproject",))
    title = txt(find_first(proj, ("name",))) if proj else ""

    # -------- buyer --------
    buyer = ""
    for buyer_tag in ("contractingparty", "locatedcontractingparty"):
        cp = find_first(cfs, (buyer_tag,))
        if cp:
            buyer = txt(find_first(cp, ("name",)))
            if buyer:
                break

    # -------- award --------
    award_value, awarded_supplier = extract_award(cfs)

    # -------- publication date --------
    pub_date_raw = txt(entry.find("updated")) or txt(entry.find("published"))
    pub_date = parse_date(pub_date_raw)

    # -------- procedure --------
    tp = find_first(cfs, ("tenderingprocess",))
    procedure_type = txt(find_first(tp, ("procedurecode",))) if tp else ""

    return {
        "noticeId":         notice_id,
        "lotId":            lot_id,
        "title":            title,
        "country":          "ES",
        "buyer":            buyer,
        "productMolecule":  molecule or "",
        "moleculeDetected": molecule is not None,
        "moleculeVariant":  variant or "",
        "cpv":              "; ".join(pharma_cpvs),
        "awardValue":       award_value,
        "currency":         "EUR",
        "awardedSupplier":  awarded_supplier,
        "publicationDate":  pub_date,
        "procedureType":    procedure_type,
        "sourceUrl":        source_url,
    }


def parse_atom(source: BytesIO | str) -> list[dict]:
    """
    Parse a PLACSP Atom/XML file and return matching row dicts.
    """
    if isinstance(source, str):
        with open(source, "rb") as fh:
            raw = fh.read()
    else:
        raw = source.read()

    soup = BeautifulSoup(raw, "lxml-xml")

    entries = soup.find_all("entry")
    logger.info("Found %d entries in feed", len(entries))

    rows: list[dict] = []
    skipped_cpv = 0
    skipped_mol = 0

    for entry in entries:
        row = parse_entry(entry)
        if row is None:
            skipped_cpv += 1
            continue
        if not row["moleculeDetected"]:
            skipped_mol += 1
            continue
        rows.append(row)

    logger.info(
        "Kept %d rows  (dropped %d non-pharma CPV, %d no molecule match)",
        len(rows), skipped_cpv, skipped_mol,
    )
    return rows
