"""
Downloads the PLACSP sindicación 643 monthly ZIP for the previous calendar
month, extracts the Atom XML files it contains, and processes them one by one
through the parser.
"""

import io
import logging
import zipfile
from datetime import date

import requests

from pipeline.parser import parse_atom

logger = logging.getLogger(__name__)


BASE_URL = (
    "https://contrataciondelsectorpublico.gob.es"
    "/sindicacion/sindicacion_643"
    "/licitacionesPerfilesContratanteCompleto3_{year}{month:02d}.zip"
)

USER_AGENT = (
    "pharma-tender-pipeline/1.0 "
    "(personal research; contact: tonieserban@yahoo.ro)"
)

MIN_ROWS: int = 20

def _months_this_year() -> list[tuple[int, int]]:
    """Return (year, month) tuples from the current month back to January."""
    today = date.today()
    return [(today.year, m) for m in range(today.month, 0, -1)]



def build_url(year: int, month: int) -> str:
    return BASE_URL.format(year=year, month=month)


def download_zip(url: str, session: requests.Session) -> bytes:
    """Download the ZIP and return raw bytes."""
    logger.info("Downloading %s", url)
    response = session.get(url, stream=True)

    chunks: list[bytes] = []
    total = 0
    for chunk in response.iter_content(chunk_size=1024 * 256):  # 256 KB
        chunks.append(chunk)
        total += len(chunk)

    logger.info("Downloaded %.1f MB", total / 1024 / 1024)
    return b"".join(chunks)


def _atom_files(zf: zipfile.ZipFile) -> list[str]:
    """Return names of all .atom files inside the ZIP, sorted."""
    names = [n for n in zf.namelist() if n.lower().endswith(".atom")]
    logger.info("ZIP contains %d .atom file(s)", len(names))
    return sorted(names)
 
 
def process_zip(
    zip_bytes: bytes,
    all_rows: list[dict],
) -> bool:
    """
    Parse every Atom file in *zip_bytes*, appending results to *all_rows*.
 
    Returns True if the MIN_ROWS threshold was crossed during processing
    (so the caller can stop fetching further ZIPs).
    """
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        atom_names = _atom_files(zf)
 
        for i, name in enumerate(atom_names, start=1):
            logger.info("Parsing file %d/%d: %s", i, len(atom_names), name)
 
            with zf.open(name) as fh:
                raw = fh.read()
 
            rows = parse_atom(io.BytesIO(raw))
            logger.info("  -> %d matching rows (running total: %d)", len(rows), len(all_rows) + len(rows))
            all_rows.extend(rows)
 
            if len(all_rows) >= MIN_ROWS:
                logger.info("Reached %d rows — stopping early", len(all_rows))
                return True  # threshold crossed
 
    return False  # threshold not yet reached 
 

def fetch_since_year_start() -> list[dict]:
    """
    Fetch PLACSP monthly ZIPs from the current month back to January,
    stopping early once more than 20 matching rows are collected.
 
    Returns combined list of row dicts from all processed Atom files.
    """
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
 
    all_rows: list[dict] = []
    months = _months_this_year()
    logger.info("Will check up to %d month(s): %s", len(months), months)
 
    for year, month in months:
        url = build_url(year, month)
        logger.info("--- Period %d-%02d ---", year, month)
 
        try:
            zip_bytes = download_zip(url, session)
        except requests.HTTPError as exc:
            # The current month's ZIP may not be published yet
            logger.warning("Could not download %s: %s — skipping", url, exc)
            continue
 
        done = process_zip(zip_bytes, all_rows)
        if done:
            break
 
    logger.info("Finished. Total rows collected: %d", len(all_rows))
    return all_rows
