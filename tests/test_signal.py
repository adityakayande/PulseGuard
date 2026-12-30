import numpy as np

from pulseguard.signal import bandpass_filter


def test_bandpass_removes_out_of_band_component():
    fs = 100.0
    t = np.arange(0, 10, 1 / fs)
    clean = np.sin(2 * np.pi * 2.0 * t)
    noisy = clean + 0.7 * np.sin(2 * np.pi * 25.0 * t)
    filtered = bandpass_filter(noisy, fs, 0.5, 5.0)
    assert np.std(filtered - clean) < 0.10


def test_bandpass_rejects_invalid_cutoffs():
    with np.testing.assert_raises(ValueError):
        bandpass_filter(np.ones(100), 100, 1, 60)
