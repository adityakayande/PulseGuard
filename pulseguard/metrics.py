from __future__ import annotations

import numpy as np

from .detection import intervals_seconds


def intervals_in_window(peaks: np.ndarray, fs: float, start_s: float, end_s: float) -> np.ndarray:
    starts, intervals = intervals_seconds(peaks, fs)
    ends = starts + intervals
    mask = (starts >= start_s) & (ends <= end_s)
    values = intervals[mask]
    return values[(values >= 0.30) & (values <= 2.0)]


def heart_rate_from_peaks(
    peaks: np.ndarray,
    fs: float,
    start_s: float = 0.0,
    end_s: float | None = None,
) -> float:
    if end_s is None:
        end_s = np.inf
    intervals = intervals_in_window(peaks, fs, start_s, end_s)
    if intervals.size == 0:
        return float("nan")
    return float(60.0 / np.median(intervals))


def time_domain_variability(
    peaks: np.ndarray,
    fs: float,
    *,
    minimum_duration_s: float = 300.0,
) -> dict[str, float | int | str]:
    """Compute exploratory time-domain variability from clean beat intervals.

    The default five-minute minimum avoids presenting short windows as
    conventional short-term HRV/PRV measurements.
    """
    peak_times = np.asarray(peaks, dtype=float) / fs
    if peak_times.size < 2:
        return {"status": "insufficient_beats", "n_intervals": 0}
    duration = float(peak_times[-1] - peak_times[0])
    raw = np.diff(peak_times)
    valid = raw[(raw >= 0.30) & (raw <= 2.0)]
    if duration < minimum_duration_s:
        return {
            "status": "insufficient_duration",
            "duration_s": duration,
            "n_intervals": int(valid.size),
            "minimum_duration_s": float(minimum_duration_s),
        }
    if valid.size < 30:
        return {"status": "insufficient_intervals", "duration_s": duration, "n_intervals": int(valid.size)}
    # NN interval terminology is standard for ECG; for PPG these are pulse intervals.
    diffs = np.diff(valid)
    return {
        "status": "ok",
        "duration_s": duration,
        "n_intervals": int(valid.size),
        "mean_interval_ms": float(np.mean(valid) * 1000.0),
        "sdnn_ms": float(np.std(valid, ddof=1) * 1000.0),
        "rmssd_ms": float(np.sqrt(np.mean(diffs**2)) * 1000.0) if diffs.size else float("nan"),
        "pnn50_percent": float(np.mean(np.abs(diffs) > 0.050) * 100.0) if diffs.size else float("nan"),
        "mean_rate_bpm": float(60.0 / np.mean(valid)),
    }


def time_domain_from_interval_groups(
    interval_groups: list[np.ndarray],
    *,
    minimum_duration_s: float = 300.0,
) -> dict[str, float | int | str]:
    """Compute variability from intervals grouped by accepted signal windows.

    Differences are calculated within each contiguous window only, preventing
    an artificial interval jump across rejected/missing windows.
    """
    groups = [
        np.asarray(group, dtype=float)[
            (np.asarray(group, dtype=float) >= 0.30) & (np.asarray(group, dtype=float) <= 2.0)
        ]
        for group in interval_groups
    ]
    groups = [group for group in groups if group.size > 0]
    if not groups:
        return {"status": "insufficient_clean_intervals", "n_intervals": 0}
    coverage = float(sum(np.sum(group) for group in groups))
    all_intervals = np.concatenate(groups)
    if coverage < minimum_duration_s:
        return {
            "status": "insufficient_usable_duration",
            "usable_duration_s": coverage,
            "n_intervals": int(all_intervals.size),
            "minimum_duration_s": float(minimum_duration_s),
        }
    successive_differences = [np.diff(group) for group in groups if group.size >= 2]
    diffs = np.concatenate(successive_differences) if successive_differences else np.array([], dtype=float)
    return {
        "status": "ok",
        "usable_duration_s": coverage,
        "n_intervals": int(all_intervals.size),
        "mean_interval_ms": float(np.mean(all_intervals) * 1000.0),
        "sdnn_ms": float(np.std(all_intervals, ddof=1) * 1000.0) if all_intervals.size > 1 else float("nan"),
        "rmssd_ms": float(np.sqrt(np.mean(diffs**2)) * 1000.0) if diffs.size else float("nan"),
        "pnn50_percent": float(np.mean(np.abs(diffs) > 0.050) * 100.0) if diffs.size else float("nan"),
        "mean_rate_bpm": float(60.0 / np.mean(all_intervals)),
    }
