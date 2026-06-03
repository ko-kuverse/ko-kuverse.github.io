import argparse
import csv
import re
from datetime import datetime, timezone
from pathlib import Path


# Matches names like:
# cbt_processed_20190302_000042.352+0000.sgy
# cbt_processed_20190302_000542.352+0000 (1).sgy
FILENAME_RE = re.compile(
    r".*_(\d{8})_(\d{6}\.\d{3})\+0000(?:\s*\(\d+\))?\.sgy$",
    re.IGNORECASE,
)


def parse_utc_from_sgy_name(file_name: str) -> datetime:
    """Extract UTC datetime from SEG-Y file name."""
    m = FILENAME_RE.match(file_name)
    if not m:
        raise ValueError(f"Cannot parse UTC timestamp from file name: {file_name}")

    date_part = m.group(1)
    time_part = m.group(2)
    dt = datetime.strptime(f"{date_part}_{time_part}", "%Y%m%d_%H%M%S.%f")
    return dt.replace(tzinfo=timezone.utc)


def scan_and_extract(input_dir: Path):
    """Scan *.sgy files and return parsed UTC timestamps."""
    sgy_files = sorted(input_dir.glob("*.sgy"))
    rows = []

    for path in sgy_files:
        try:
            utc_time = parse_utc_from_sgy_name(path.name)
            rows.append((path.name, utc_time.isoformat()))
        except ValueError:
            rows.append((path.name, "PARSE_FAILED"))

    return rows


def main():
    parser = argparse.ArgumentParser(
        description="Extract UTC timestamps from SEG-Y file names and print results."
    )
    parser.add_argument(
        "--input-dir",
        default=r"D:\repo\data\Stanford 2019,03,02\DAS data",
        help="Directory containing *.sgy files",
    )
    parser.add_argument(
        "--output-csv",
        default=r"D:\repo\output\das_sgy_utc_timestamps.csv",
        help="Output CSV path",
    )
    args = parser.parse_args()

    input_dir = Path(args.input_dir)
    if not input_dir.exists():
        raise FileNotFoundError(f"Input directory not found: {input_dir}")

    rows = scan_and_extract(input_dir)

    if not rows:
        print(f"No .sgy files found in: {input_dir}")
        return

    print(f"Found {len(rows)} .sgy files in: {input_dir}")
    print("file_name,utc_timestamp")
    for file_name, utc_str in rows:
        print(f"{file_name},{utc_str}")




if __name__ == "__main__":
    main()
