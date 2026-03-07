import csv
from pathlib import Path

import h5py


DATASET_CANDIDATES = [
    "Acquisition/Raw[0]/RawData",
    "RawData",
]


def find_dataset(h5f: h5py.File) -> str:
    for dataset_path in DATASET_CANDIDATES:
        if dataset_path in h5f:
            return dataset_path
    raise KeyError(
        "未找到可识别的数据集路径。已尝试: " + ", ".join(DATASET_CANDIDATES)
    )


def convert_one_h5_to_csv(h5_path: Path, output_dir: Path) -> Path:
    with h5py.File(h5_path, "r") as h5f:
        dataset_path = find_dataset(h5f)
        data = h5f[dataset_path][:]

    csv_path = output_dir / f"{h5_path.stem}.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if data.ndim == 1:
            writer.writerow(["value"])
            for value in data:
                writer.writerow([value])
        elif data.ndim == 2:
            header = [f"ch_{i}" for i in range(data.shape[1])]
            writer.writerow(header)
            writer.writerows(data)
        else:
            raise ValueError(f"暂不支持 {data.ndim} 维数据导出为二维 CSV")

    return csv_path


def main() -> None:
    current_dir = Path.cwd()
    h5_files = sorted(current_dir.rglob("*.h5"))

    if not h5_files:
        print(f"未在 {current_dir} 下找到 .h5 文件")
        return

    print(f"找到 {len(h5_files)} 个 h5 文件，开始转换...")
    for h5_path in h5_files:
        try:
            csv_path = convert_one_h5_to_csv(h5_path, current_dir)
            print(f"转换成功: {h5_path} -> {csv_path}")
        except Exception as e:
            print(f"转换失败: {h5_path}，原因: {e}")


if __name__ == "__main__":
    main()
