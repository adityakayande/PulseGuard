from __future__ import annotations

import numpy as np
from scipy.signal import find_peaks


def detect_ppg_peaks(filtered_ppg: np.ndarray, fs: float) -> np.ndarray:
    """Detect systolic peaks in filtered wrist BVP/PPG using adaptive prominence."""
    x = np.asarray(filtered_ppg, dtype=np.float64).reshape(-1)
    if x.size < int(fs * 2):
        return np.array([], dtype=int)
    dynamic_range = float(np.nanpercentile(x, 95) - np.nanpercentile(x, 5))
    prominence = max(0.08 * dynamic_range, 0.20 * float(np.nanstd(x)), 1e-8)
    peaks, _ = find_peaks(x, distance=max(1, int(0.33 * fs)), prominence=prominence)
    return peaks.astype(int)


def detect_ecg_rpeaks(filtered_ecg: np.ndarray, fs: float) -> np.ndarray:
    """Detect dominant QRS peaks after band-pass filtering.

    Polarity is selected from the larger absolute tail so recordings with an
    inverted lead can still be processed.
    """
    x = np.asarray(filtered_ecg, dtype=np.float64).reshape(-1)
    if x.size < int(fs * 2):
        return np.array([], dtype=int)
    polarity = 1.0 if abs(np.nanpercentile(x, 99)) >= abs(np.nanpercentile(x, 1)) else -1.0
    y = x * polarity
    robust_scale = 1.4826 * float(np.median(np.abs(y - np.median(y))))
    prominence = max(2.0 * robust_scale, 0.45 * float(np.nanstd(y)), 1e-4)
    peaks, _ = find_peaks(y, distance=max(1, int(0.28 * fs)), prominence=prominence)
    return peaks.astype(int)


def intervals_seconds(peaks: np.ndarray, fs: float) -> tuple[np.ndarray, np.ndarray]:
    """Return interval start times and durations for consecutive detected peaks."""
    peak_times = np.asarray(peaks, dtype=float) / fs
    if peak_times.size < 2:
        return np.array([], dtype=float), np.array([], dtype=float)
    return peak_times[:-1], np.diff(peak_times)
