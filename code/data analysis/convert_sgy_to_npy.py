import argparse
from pathlib import Path

import numpy as np

try:
    import segyio
except Exception:
    segyio = None

try:
    from obspy import read as obspy_read
except Exception:
    obspy_read = None


def sanitize_stem(file_path: Path) -> str:
    """Create a filesystem-friendly output stem."""
    stem = file_path.stem
    return stem.replace(" ", "_").replace("(", "").replace(")", "")


def stream_to_matrix(st, mode: str = "pad") -> np.ndarray:
    """Convert an ObsPy Stream to a 2D array with shape [time, channel]."""
    if len(st) == 0:
        raise ValueError("SEGY file contains no traces")

    lengths = np.array([tr.stats.npts for tr in st], dtype=int)

    if np.all(lengths == lengths[0]):
        data = np.stack([tr.data.astype(np.float32, copy=False) for tr in st], axis=1)
        return data

    if mode == "trim":
        n_samples = int(lengths.min())
        data = np.stack(
            [tr.data[:n_samples].astype(np.float32, copy=False) for tr in st], axis=1
        )
        return data

    # Default: pad shorter traces with zeros to keep all channels.
    n_samples = int(lengths.max())
    n_channels = len(st)
    out = np.zeros((n_samples, n_channels), dtype=np.float32)
    for i, tr in enumerate(st):
        n = tr.stats.npts
        out[:n, i] = tr.data.astype(np.float32, copy=False)
    return out


def read_sgy_with_segyio(sgy_path: Path) -> np.ndarray:
    """Read SEG-Y using segyio and return [time, channel] float32 matrix."""
    if segyio is None:
        raise RuntimeError("segyio is not installed")

    with segyio.open(str(sgy_path), "r", strict=False, ignore_geometry=True) as f:
        f.mmap()
        n_traces = f.tracecount
        n_samples = len(f.samples)

        data = np.zeros((n_samples, n_traces), dtype=np.float32)
        for i in range(n_traces):
            data[:, i] = np.asarray(f.trace[i], dtype=np.float32)
    return data


def read_sgy_with_obspy(sgy_path: Path, mismatch_mode: str) -> np.ndarray:
    """Read SEG-Y using ObsPy and return [time, channel] matrix."""
    if obspy_read is None:
        raise RuntimeError("obspy is not installed")

    st = obspy_read(str(sgy_path), format="SEGY")
    return stream_to_matrix(st, mode=mismatch_mode)


def convert_one_file(sgy_path: Path, output_dir: Path, mismatch_mode: str):
    """Read one .sgy file and save as .npy."""
    read_errors = []
    matrix = None

    if segyio is not None:
        try:
            matrix = read_sgy_with_segyio(sgy_path)
        except Exception as exc:
            read_errors.append(f"segyio failed: {exc}")

    if matrix is None and obspy_read is not None:
        try:
            matrix = read_sgy_with_obspy(sgy_path, mismatch_mode)
        except Exception as exc:
            read_errors.append(f"obspy failed: {exc}")

    if matrix is None:
        detail = "; ".join(read_errors) if read_errors else "no available reader"
        raise RuntimeError(f"Cannot read SEG-Y file ({detail})")

    output_name = f"{sanitize_stem(sgy_path)}.npy"
    output_path = output_dir / output_name

    # If duplicate name exists, append a numeric suffix.
    suffix = 1
    while output_path.exists():
        output_path = output_dir / f"{sanitize_stem(sgy_path)}_{suffix}.npy"
        suffix += 1

    np.save(str(output_path), matrix)
    return output_path, matrix.shape


def main():
    parser = argparse.ArgumentParser(
        description="Batch-convert DAS SEG-Y (*.sgy) files to NumPy (*.npy)."
    )
    parser.add_argument(
        "--input-dir",
        default=r"D:\repo\data\Stanford 2019,03,02\DAS data",
        help="Directory containing .sgy files",
    )
    parser.add_argument(
        "--output-dir",
        default=r"D:\repo\data\npy forms",
        help="Directory to save .npy files",
    )
    parser.add_argument(
        "--mismatch-mode",
        choices=["pad", "trim"],
        default="pad",
        help="How to handle traces with unequal sample counts",
    )
    args = parser.parse_args()

    if segyio is None and obspy_read is None:
        raise RuntimeError(
            "Neither segyio nor obspy is installed. Install one reader first."
        )

    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    sgy_files = sorted(input_dir.glob("*.sgy"))
    if not sgy_files:
        print(f"No .sgy files found in: {input_dir}")
        return

    print(f"Found {len(sgy_files)} .sgy files")
    print(f"Output directory: {output_dir}")

    success = 0
    failures = 0

    for file_path in sgy_files:
        try:
            output_path, shape = convert_one_file(file_path, output_dir, args.mismatch_mode)
            print(f"OK   {file_path.name} -> {output_path.name}, shape={shape}")
            success += 1
        except Exception as exc:
            print(f"FAIL {file_path.name}: {exc}")
            failures += 1

    print("\nDone")
    print(f"Success: {success}")
    print(f"Failed : {failures}")


if __name__ == "__main__":
    main()
