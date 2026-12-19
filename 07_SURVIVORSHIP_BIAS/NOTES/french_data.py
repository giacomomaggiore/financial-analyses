"""Read daily and monthly factor returns from French Data Library archives."""

from pathlib import Path
import re
import zipfile

import pandas as pd


def read_french(path: Path, digits: int) -> pd.DataFrame:
    if digits not in (6, 8):
        raise ValueError("Date length must be 6 for monthly or 8 for daily observations.")
    with zipfile.ZipFile(path) as archive:
        files = archive.namelist()
        if len(files) != 1:
            raise ValueError(f"Unexpected archive contents in {path}: {files}")
        lines = archive.read(files[0]).decode("latin-1").splitlines()
    entries = []
    for line in lines:
        if re.match(rf"^\s*\d{{{digits}}}\s*,", line):
            fields = line.split(",")
            entries.append((fields[0].strip(), *[float(value) for value in fields[1:]]))
    if not entries:
        raise ValueError(f"No data found in {path}")
    result = pd.DataFrame(entries).set_index(0)
    result.index = pd.to_datetime(result.index, format="%Y%m%d" if digits == 8 else "%Y%m")
    result = result.astype(float) / 100
    if not result.index.is_unique or not result.index.is_monotonic_increasing:
        raise ValueError(f"Duplicate or out-of-order dates in {path}")
    if result.isna().any().any() or (result <= -0.99).any().any():
        raise ValueError(f"Missing value or possible missing-value sentinel in {path}")
    return result
