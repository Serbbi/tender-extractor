"""
pipeline/writer.py

Writes parsed tender rows to a CSV file using pandas.
"""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

COLUMNS: list[str] = [
    "noticeId",
    "lotId",
    "title",
    "country",
    "buyer",
    "productMolecule",
    "moleculeDetected",
    "moleculeVariant",
    "cpv",
    "awardValue",
    "currency",
    "awardedSupplier",
    "publicationDate",
    "procedureType",
    "sourceUrl",
]


def write_csv(rows: list[dict], path: str | Path = "output.csv") -> Path:
    """
    Write a list of tender row dicts to a CSV file.

    Parameters
    ----------
    rows
        Output of parser.parse_atom() — list of dicts with keys matching COLUMNS.
    path
        Destination file path (default: output.csv in the current directory).

    Returns
    -------
    The resolved Path of the written file.
    """
    path = Path(path)

    if not rows:
        logger.warning("No rows to write — creating empty CSV at %s", path)

    df = pd.DataFrame(rows, columns=COLUMNS)

    df.to_csv(path, index=False, encoding="utf-8-sig")
    logger.info("Wrote %d rows to %s", len(df), path.resolve())

    return path.resolve()