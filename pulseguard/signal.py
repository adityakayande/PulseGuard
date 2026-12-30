from __future__ import annotations

import numpy as np
from scipy.signal import butter, sosfiltfilt


def _interpolate_nonfinite(signal: np.ndarray) -> np.ndarray:
    x = np.asarray(signal, dtype=np.float64).reshape(-1)
    finite = np.isfinite(x)
    if finite.all():
        return x
    if finite.sum() < 2:
        raise ValueError("Signal must contain at least two finite samples.")
    return np.interp(np.arange(x.size), np.flatnonzero(finite), x[finite])


def bandpass_filter(
    signal: np.ndarray,
    fs: float,
    low_hz: float,
    high_hz: float,
    order: int = 3,
) -> np.ndarray:
    """Zero-phase Butterworth band-pass filter using second-order sections."""
    if fs <= 0 or low_hz <= 0 or high_hz <= low_hz or high_hz >= fs / 2:
        raise ValueError("Require 0 < low_hz < high_hz < Nyquist frequency.")
    x = _interpolate_nonfinite(signal)
    if x.size < max(15, 3 * (2 * order + 1)):
        raise ValueError("Signal is too short for the requested zero-phase filter.")
    sos = butter(order, [low_hz, high_hz], btype="bandpass", fs=fs, output="sos")
    return sosfiltfilt(sos, x)


def preprocess_ppg(signal: np.ndarray, fs: float = 64.0) -> np.ndarray:
    return bandpass_filter(signal, fs, low_hz=0.5, high_hz=min(8.0, fs * 0.40), order=3)


def preprocess_ecg(signal: np.ndarray, fs: float = 700.0) -> np.ndarray:
    return bandpass_filter(signal, fs, low_hz=5.0, high_hz=min(25.0, fs * 0.40), order=3)
