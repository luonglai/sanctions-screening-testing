"""
data_loader.py
---------------
Loads the sanctions watchlist.

Real screening pipelines don't scrape a live government website on every
run -- they ingest a periodically-refreshed file drop. This module follows
that pattern: download the SDN list manually from OFAC's official portal,
save it to data/raw/, and this loader reads it from disk. Falls back to a
small bundled sample if no local file is found (e.g. running offline).

Download the SDN list (official, free, no API key required):
  1. Go to https://sanctionslist.ofac.treas.gov/Home/SdnList
  2. Export / download as CSV
  3. Save as data/raw/sdn.csv

Note: OFAC's full SDN data is actually a relational set of several files
(SDN.CSV + ADD.CSV + ALT.CSV + SDN_COMMENTS.CSV, linked by ent_num) -- the
primary file alone omits alias data. For this project, the primary file is
sufficient to demonstrate the testing methodology; a production screening
system would join in ALT.CSV for aliases too. That limitation is recorded
in docs/model_documentation.md rather than silently ignored.
"""

import pandas as pd

SAMPLE_WATCHLIST_PATH = "../data/sample/sample_watchlist.csv"
LOCAL_SDN_PATH = "../data/raw/sdn.csv"

# OFAC's raw CSV ships without a header row -- these are the documented columns.
OFAC_COLUMNS = [
    "ent_num", "sdn_name", "sdn_type", "program", "title",
    "call_sign", "vess_type", "tonnage", "grt", "vess_flag",
    "vess_owner", "remarks",
]


def load_ofac_sdn(path=LOCAL_SDN_PATH) -> pd.DataFrame:
    """Load a manually-downloaded OFAC SDN.CSV from disk. Raises
    FileNotFoundError if it hasn't been downloaded yet -- caller decides
    whether to fall back."""
    df = pd.read_csv(path, header=None, names=OFAC_COLUMNS, on_bad_lines="skip")
    df = df[["sdn_name", "sdn_type", "program"]].rename(
        columns={"sdn_name": "entity_name", "sdn_type": "entity_type"}
    )
    df = df.dropna(subset=["entity_name"]).drop_duplicates(subset=["entity_name"])
    return df.reset_index(drop=True)


def load_sample_watchlist(path=SAMPLE_WATCHLIST_PATH) -> pd.DataFrame:
    """Load the small bundled sample -- clearly-labeled fictional entities,
    used only so the notebook runs end-to-end without a manual download."""
    return pd.read_csv(path)


def load_watchlist(prefer_local=True, local_path=LOCAL_SDN_PATH, sample_path=SAMPLE_WATCHLIST_PATH) -> tuple[pd.DataFrame, str]:
    """Try the manually-downloaded real OFAC list first, fall back to the
    sample. Returns (dataframe, source_label) so the notebook can record
    which one was actually used -- important for the documentation, since
    results aren't comparable across the two sources."""
    if prefer_local:
        try:
            return load_ofac_sdn(local_path), "OFAC SDN (local download)"
        except FileNotFoundError:
            print(
                f"No local OFAC file found at {local_path}. "
                "Falling back to sample watchlist -- see the download "
                "instructions at the top of this file to use real data."
            )
    return load_sample_watchlist(sample_path), "bundled sample (offline)"
