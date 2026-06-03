"""
Minimal example to load iDAS data based on ETH Zürich's reader functions
written by Daniel Bowden. More funcitonality, e.g. support to write files
to disk, filters, downsampling etc., can be found here:
https://github.com/dcbowden/ETH_DAS_readers

Fabian Lindner, LMU Munich
f.lindner@lmu.de
March 2023
"""

from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import load_das_h5
import numpy as np

try:
    # 扫描目标文件夹中所有 h5 文件（按你原始路径所在目录：d:/repo）
    input_folder = Path('d:/repo/data')
    output_folder = Path('d:/repo/data')
    h5_files = sorted(input_folder.glob('*.h5'))

    if not h5_files:
        print(f"No .h5 files found in '{input_folder}'")
    else:
        print(f"Found {len(h5_files)} .h5 files in '{input_folder}'")

        def process_h5_file(h5_file: Path):
            data, headers, axis = load_das_h5.load_file(str(h5_file), verbose=True)
            out_file = output_folder / f"{h5_file.stem}.npy"
            np.save(str(out_file), data)
            return h5_file.name, data.shape, headers, axis, out_file

        max_workers = min(8, len(h5_files))
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(process_h5_file, h5_file) for h5_file in h5_files]

            for future in as_completed(futures):
                try:
                    filename, data_shape, headers, axis, out_file = future.result()
                    print(f"\nProcessed: {filename}")
                    print("Data shape:", data_shape)
                    print("Headers:", headers)
                    print("Axis:", axis)
                    print(f"Data saved to '{out_file}'")
                except Exception:
                    import traceback
                    print("An error occurred while processing a file:")
                    print(traceback.format_exc())
except Exception as e:
    import traceback
    print("An error occurred while loading the file:")
    print(traceback.format_exc())
