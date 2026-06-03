import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import signal

try:
    import segyio
except Exception:
    segyio = None

try:
    from obspy import read
    from obspy.io.segy.segy import _read_segy
except Exception:
    read = None
    _read_segy = None


def read_csv(csv_filename: Path):
    with open(csv_filename, newline="", encoding="utf-8") as csvfile:
        csv_reader = csv.reader(csvfile)
        csvlist = [row for row in csv_reader]
    return csvlist


def import_segy_data(filename: Path):
    """Return data in shape [channel, time], nch, nt, dt."""
    # 优先使用 segyio（对当前仓库的 .sgy 批处理更稳定）
    if segyio is not None:
        with segyio.open(str(filename), "r", strict=False, ignore_geometry=True) as f:
            f.mmap()
            nch = int(f.tracecount)
            nt = int(len(f.samples))
            interval_us = float(f.bin[segyio.BinField.Interval])
            if interval_us <= 0:
                raise RuntimeError("Invalid SEG-Y sample interval")
            dt = interval_us / 1e6

            data = np.zeros((nch, nt), dtype=np.float32)
            for i in range(nch):
                data[i, :] = np.asarray(f.trace[i], dtype=np.float32)
        return data, nch, nt, dt

    # 兜底路径：如果没有 segyio，则退回 ObsPy 的 SEG-Y 读取接口
    if _read_segy is None:
        raise RuntimeError("Neither segyio nor obspy SEG-Y reader is available.")

    data_stream = _read_segy(str(filename))
    trace_num = len(data_stream.traces)
    data = np.asarray([data_stream.traces[i].data for i in range(trace_num)], dtype=np.float32)
    nch, nt = data.shape
    stat_das = data_stream.traces[0].to_obspy_trace().stats
    dt = float(stat_das["delta"])
    return data, nch, nt, dt


def bpfilter(data, dt, bp_low, bp_high):
    sos = signal.butter(6, [bp_low, bp_high], btype="bandpass", fs=1 / dt, output="sos")
    return signal.sosfiltfilt(sos, data, axis=-1)


def das_preprocessing(data, dt, fl, fh):
    # data shape: [channel, time]
    # 先沿时间轴去趋势，再做通道中值参考消除共模噪声，最后带通滤波
    data = signal.detrend(data, axis=1)
    data = data - np.median(data, axis=0, keepdims=True)
    data = bpfilter(data, dt, fl, fh)
    return data


def plot_geometry(geometry_csv: Path, out_png: Path):
    csvtmp = read_csv(geometry_csv)
    lon = np.asarray([float(csvtmp[i][2]) for i in range(1, len(csvtmp))])
    lat = np.asarray([float(csvtmp[i][3]) for i in range(1, len(csvtmp))])
    ch_order = np.arange(len(lon))

    plt.figure(figsize=(9, 6))
    plt.scatter(lon, lat, marker="s", c=ch_order, cmap="jet", s=10)
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.title("Stanford DAS Geometry")
    plt.tight_layout()
    plt.savefig(out_png, dpi=160)
    plt.close()


def plot_das_waterfall(das_data, dt, out_png: Path):
    # das_data shape: [channel, time]
    nch, nt = das_data.shape
    clim = float(np.std(das_data) / 5e3)
    if clim <= 0:
        clim = 1.0

    extent = [0, nch, nt * dt, 0]
    plt.figure(figsize=(10, 7))
    plt.imshow(
        das_data.T,
        vmin=-clim,
        vmax=clim,
        cmap="Greys",
        aspect="auto",
        origin="upper",
        extent=extent,
    )
    plt.xlabel("Channel number")
    plt.ylabel("Time (s)")
    plt.title("DAS Waterfall")
    plt.tight_layout()
    plt.savefig(out_png, dpi=170)
    plt.close()


def plot_seismometer(mseed_file: Path, out_png: Path):
    if read is None:
        raise RuntimeError("obspy is not available to read mseed.")

    st = read(str(mseed_file))
    tr = st[0]
    t = np.arange(tr.stats.npts, dtype=np.float64) / float(tr.stats.sampling_rate)
    y = tr.data.astype(np.float64)

    plt.figure(figsize=(10, 3.5))
    plt.plot(t, y, linewidth=0.7, color="black")
    plt.xlabel("Time (s)")
    plt.ylabel("Amplitude")
    plt.title(str(tr.id))
    plt.tight_layout()
    plt.savefig(out_png, dpi=170)
    plt.close()


def main():
    parser = argparse.ArgumentParser(
        description="Standalone Stanford DAS example script aligned to current repo paths."
    )
    parser.add_argument(
        "--repo-root",
        default=r"D:\repo",
        help="Repository root path",
    )
    parser.add_argument(
        "--segy-file",
        default=r"D:\repo\data\Stanford 2019,03,02\DAS data\cbt_processed_20190302_000042.352+0000.sgy",
        help="One DAS SEG-Y file to read",
    )
    parser.add_argument(
        "--mseed-file",
        default=r"D:\repo\data\Stanford 2019,03,02\Earthquake data\NC.JSFB..EHZ__20190302T000000Z__20190303T000000Z.mseed",
        help="One seismometer mseed file",
    )
    parser.add_argument(
        "--geometry-csv",
        default=r"D:\repo\code\Stanford-1-Campus-geometry.csv",
        help="Geometry CSV path",
    )
    parser.add_argument(
        "--fmin",
        type=float,
        default=0.1,
        help="Bandpass low corner for DAS preprocessing",
    )
    parser.add_argument(
        "--fmax",
        type=float,
        default=20.0,
        help="Bandpass high corner for DAS preprocessing",
    )
    parser.add_argument(
        "--out-dir",
        default=r"D:\repo\figures\stanford_examples",
        help="Output directory for generated figures",
    )
    args = parser.parse_args()

    # 默认路径已对齐当前仓库；可通过命令行参数覆盖
    segy_file = Path(args.segy_file)
    mseed_file = Path(args.mseed_file)
    geometry_csv = Path(args.geometry_csv)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if not segy_file.exists():
        raise FileNotFoundError(f"SEG-Y file not found: {segy_file}")
    if not mseed_file.exists():
        raise FileNotFoundError(f"mseed file not found: {mseed_file}")
    if not geometry_csv.exists():
        raise FileNotFoundError(f"geometry csv not found: {geometry_csv}")

    plot_geometry(geometry_csv, out_dir / "geometry.png")

    # 读取并预处理 DAS 数据
    das_data, nch, nt, dt = import_segy_data(segy_file)
    das_data = das_preprocessing(das_data, dt, fl=args.fmin, fh=args.fmax)

    print(f"nch, nt = {nch}, {nt}")
    print(f"Sampling rate: {1.0 / dt:.2f} Hz")

    # 输出三类图：几何分布、DAS 瀑布图、地震台波形
    plot_das_waterfall(das_data, dt, out_dir / "das_waterfall.png")
    plot_seismometer(mseed_file, out_dir / "seismometer.png")

    print(f"Saved: {out_dir / 'geometry.png'}")
    print(f"Saved: {out_dir / 'das_waterfall.png'}")
    print(f"Saved: {out_dir / 'seismometer.png'}")


if __name__ == "__main__":
    main()
