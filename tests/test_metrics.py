import numpy as np

from pulseguard.metrics import heart_rate_from_peaks, time_domain_variability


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
