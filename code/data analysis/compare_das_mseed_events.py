import argparse
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from obspy import Trace, UTCDateTime, read
from obspy.signal.trigger import classic_sta_lta, trigger_onset

import load_das_h5


def _to_utc_datetime(value: datetime) -> UTCDateTime:
    """Convert Python datetime to ObsPy UTCDateTime."""
    return UTCDateTime(value.isoformat())


def build_das_proxy(
    das_data: np.ndarray,
    channel_start: int,
    channel_end: int,
) -> np.ndarray:
    """Build a 1D DAS proxy using RMS over a channel window."""
    n_channels = das_data.shape[1]
    c0 = max(0, channel_start)
    c1 = min(n_channels, channel_end)
    if c0 >= c1:
        raise ValueError(f"Invalid channel window: [{channel_start}, {channel_end})")

    window = das_data[:, c0:c1]
    proxy = np.sqrt(np.mean(window**2, axis=1))
    return proxy


def detect_events(
    signal: np.ndarray,
    fs: float,
    sta_sec: float,
    lta_sec: float,
    thr_on: float,
    thr_off: float,
):
    """Run STA/LTA trigger detection and return trigger sample indices."""
    nsta = max(1, int(sta_sec * fs))
    nlta = max(nsta + 1, int(lta_sec * fs))
    cft = classic_sta_lta(signal, nsta, nlta)
    triggers = trigger_onset(cft, thr_on, thr_off)
    return cft, triggers


def sample_to_times(start_utc: UTCDateTime, fs: float, sample_idx: np.ndarray):
    """Convert sample indices to UTCDateTime list."""
    return [start_utc + (int(i) / fs) for i in sample_idx]


def match_events(seis_times, das_times, max_delta_sec: float):
    """Match seismic and DAS event times by nearest-neighbor within tolerance."""
    matches = []
    das_used = set()

    for st in seis_times:
        best_idx = None
        best_delta = None
        for i, dt in enumerate(das_times):
            if i in das_used:
                continue
            delta = abs(dt - st)
            if best_delta is None or delta < best_delta:
                best_delta = delta
                best_idx = i

        if best_idx is not None and best_delta is not None and best_delta <= max_delta_sec:
            das_used.add(best_idx)
            matches.append((st, das_times[best_idx], best_delta))
        else:
            matches.append((st, None, None))

    return matches


def main():
    parser = argparse.ArgumentParser(
        description="Compare DAS and mseed data, then mark likely microseismic events."
    )
    parser.add_argument("--das-h5", required=True, help="Path to DAS .h5 file")
    parser.add_argument("--mseed", required=True, help="Path to seismic .mseed file")
    parser.add_argument("--output-dir", default="d:/repo/output", help="Output folder")
    parser.add_argument("--channel-start", type=int, default=0, help="DAS start channel")
    parser.add_argument("--channel-end", type=int, default=400, help="DAS end channel (exclusive)")
    parser.add_argument("--fmin", type=float, default=2.0, help="Bandpass low corner (Hz)")
    parser.add_argument("--fmax", type=float, default=20.0, help="Bandpass high corner (Hz)")
    parser.add_argument("--sta", type=float, default=0.2, help="STA window length in seconds")
    parser.add_argument("--lta", type=float, default=2.0, help="LTA window length in seconds")
    parser.add_argument("--thr-on", type=float, default=3.0, help="Trigger on threshold")
    parser.add_argument("--thr-off", type=float, default=1.5, help="Trigger off threshold")
    parser.add_argument("--max-delta", type=float, default=2.0, help="Match tolerance in seconds")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"[1/5] Loading DAS file: {args.das_h5}")
    das_data, das_headers, _ = load_das_h5.load_file(args.das_h5, return_axis=False)
    das_fs = float(das_headers["fs"])
    das_t0 = _to_utc_datetime(das_headers["t0"])
    das_t1 = das_t0 + ((das_data.shape[0] - 1) / das_fs)

    print(f"[2/5] Loading mseed file: {args.mseed}")
    st = read(args.mseed)
    st.merge(method=1, fill_value="interpolate")
    tr = st[0]

    overlap_start = max(tr.stats.starttime, das_t0)
    overlap_end = min(tr.stats.endtime, das_t1)
    if overlap_end <= overlap_start:
        raise RuntimeError(
            "No time overlap found between selected DAS file and mseed trace."
        )

    print(
        f"Overlap window: {overlap_start.isoformat()} to {overlap_end.isoformat()} "
        f"({overlap_end - overlap_start:.2f}s)"
    )

    tr_proc = tr.copy().trim(overlap_start, overlap_end, nearest_sample=False)
    tr_proc.detrend("demean")
    tr_proc.detrend("linear")
    tr_proc.taper(max_percentage=0.02)
    tr_proc.filter("bandpass", freqmin=args.fmin, freqmax=args.fmax, corners=4, zerophase=True)

    das_offset_start = int(max(0, np.floor((overlap_start - das_t0) * das_fs)))
    das_offset_end = int(min(das_data.shape[0], np.ceil((overlap_end - das_t0) * das_fs)))
    das_cut = das_data[das_offset_start:das_offset_end, :]

    das_proxy = build_das_proxy(das_cut, args.channel_start, args.channel_end)
    das_trace = Trace(data=das_proxy.astype(np.float32))
    das_trace.stats.sampling_rate = das_fs
    das_trace.stats.starttime = overlap_start
    das_trace.detrend("demean")
    das_trace.taper(max_percentage=0.02)
    das_trace.filter("bandpass", freqmin=args.fmin, freqmax=args.fmax, corners=4, zerophase=True)

    print("[3/5] Detecting events with STA/LTA")
    seis_cft, seis_triggers = detect_events(
        tr_proc.data, tr_proc.stats.sampling_rate, args.sta, args.lta, args.thr_on, args.thr_off
    )
    das_cft, das_triggers = detect_events(
        das_trace.data, das_trace.stats.sampling_rate, args.sta, args.lta, args.thr_on, args.thr_off
    )

    seis_event_times = sample_to_times(
        tr_proc.stats.starttime,
        tr_proc.stats.sampling_rate,
        seis_triggers[:, 0] if len(seis_triggers) else np.array([], dtype=int),
    )
    das_event_times = sample_to_times(
        das_trace.stats.starttime,
        das_trace.stats.sampling_rate,
        das_triggers[:, 0] if len(das_triggers) else np.array([], dtype=int),
    )

    matches = match_events(seis_event_times, das_event_times, args.max_delta)

    print(
        f"Detected events: seismic={len(seis_event_times)}, das={len(das_event_times)}, "
        f"matched={sum(1 for _, dt, _ in matches if dt is not None)}"
    )

    print("[4/5] Writing event table")
    csv_path = output_dir / "microseismic_event_matches.csv"
    with csv_path.open("w", encoding="utf-8") as f:
        f.write("seismic_time_utc,das_time_utc,delta_sec,matched\n")
        for stime, dtime, delta in matches:
            s_text = stime.isoformat()
            d_text = dtime.isoformat() if dtime is not None else ""
            delta_text = f"{delta:.3f}" if delta is not None else ""
            matched_text = "1" if dtime is not None else "0"
            f.write(f"{s_text},{d_text},{delta_text},{matched_text}\n")

    print("[5/5] Creating comparison figure")
    t_seis = np.arange(tr_proc.stats.npts) / tr_proc.stats.sampling_rate
    t_das = np.arange(das_trace.stats.npts) / das_trace.stats.sampling_rate

    vmax = np.percentile(np.abs(das_cut), 95)

    fig, axes = plt.subplots(3, 1, figsize=(14, 10), sharex=True)

    axes[0].plot(t_seis, tr_proc.data, color="black", linewidth=0.8)
    axes[0].set_title("Traditional Seismic Waveform (mseed)")
    axes[0].set_ylabel("Amplitude")
    for stime in seis_event_times:
        axes[0].axvline(stime - overlap_start, color="red", alpha=0.5, linewidth=1.0)

    axes[1].plot(t_das, das_trace.data, color="tab:blue", linewidth=0.8)
    axes[1].set_title("DAS Proxy Trace (RMS over channel window)")
    axes[1].set_ylabel("Amplitude")
    for dtime in das_event_times:
        axes[1].axvline(dtime - overlap_start, color="orange", alpha=0.5, linewidth=1.0)

    im = axes[2].imshow(
        das_cut.T,
        aspect="auto",
        cmap="seismic",
        origin="lower",
        extent=[0, t_das[-1] if len(t_das) > 1 else 0, 0, das_cut.shape[1]],
        vmin=-vmax,
        vmax=vmax,
    )
    axes[2].set_title("DAS Waterfall (overlap window)")
    axes[2].set_ylabel("Channel")
    axes[2].set_xlabel("Time since overlap start (s)")
    for stime, dtime, _ in matches:
        axes[2].axvline(stime - overlap_start, color="red", alpha=0.5, linewidth=1.0)
        if dtime is not None:
            axes[2].axvline(dtime - overlap_start, color="limegreen", alpha=0.8, linewidth=1.0, linestyle="--")

    fig.colorbar(im, ax=axes[2], label="DAS amplitude")
    fig.tight_layout()

    fig_path = output_dir / "das_mseed_microseismic_compare.png"
    fig.savefig(fig_path, dpi=180)
    plt.close(fig)

    print(f"Saved: {csv_path}")
    print(f"Saved: {fig_path}")


if __name__ == "__main__":
    main()
