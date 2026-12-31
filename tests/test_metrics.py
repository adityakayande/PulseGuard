import numpy as np

from pulseguard.metrics import heart_rate_from_peaks, time_domain_from_accepted_windows, time_domain_variability


def test_heart_rate_from_regular_peaks():
    fs = 64.0
    peaks = np.arange(0.5, 30.0, 1.0) * fs
    hr = heart_rate_from_peaks(peaks.astype(int), fs, 0, 30)
    assert abs(hr - 60.0) < 0.1


def test_hrv_requires_five_minute_window_by_default():
    fs = 64.0
    peaks = (np.arange(0.5, 120.0, 1.0) * fs).astype(int)
    result = time_domain_variability(peaks, fs)
    assert result["status"] == "insufficient_duration"


def test_accepted_overlapping_windows_do_not_duplicate_intervals():
    fs = 64.0
    peaks = (np.arange(0.5, 420.0, 1.0) * fs).astype(int)
    windows = [(float(t), float(t + 8)) for t in np.arange(0, 414, 2)]
    result = time_domain_from_accepted_windows(peaks, fs, windows)
    assert result["status"] == "ok"
    assert result["n_intervals"] == len(peaks) - 1
    assert 400 < result["usable_duration_s"] < 420
    assert abs(result["mean_interval_ms"] - 1000.0) < 1.0


def test_rejected_gaps_are_not_bridged_for_successive_differences():
    fs = 64.0
    peaks = (np.arange(0.5, 420.0, 1.0) * fs).astype(int)
    windows = [(0.0, 100.0), (200.0, 420.0)]
    result = time_domain_from_accepted_windows(peaks, fs, windows)
    assert result["status"] == "ok"
    assert result["n_intervals"] < len(peaks) - 1
    assert result["rmssd_ms"] == 0.0
