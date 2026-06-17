"""
Main starting point of running the tender detail pipeline.
"""

import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

from pipeline.fetcher import fetch_since_year_start
from pipeline.writer import write_csv

rows = fetch_since_year_start()
write_csv(rows, "output.csv")