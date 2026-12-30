from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np


@dataclass(slots=True)
class Recording:
    """Synchronized multimodal recording with explicit channel sample rates."""

    subject_id: str
    ppg: np.ndarray
    ecg: np.ndarray
    acc: np.ndarray | None = None
    fs_ppg: float = 64.0
    fs_ecg: float = 700.0
    fs_acc: float = 32.0
    source: str = "unknown"
    reference_ecg_rpeaks: np.ndarray | None = None

    def __post_init__(self) -> None:
        self.ppg = np.asarray(self.ppg, dtype=np.float64).reshape(-1)
        self.ecg = np.asarray(self.ecg, dtype=np.float64).reshape(-1)
        if self.acc is not None:
            acc = np.asarray(self.acc, dtype=np.float64)
            if acc.ndim == 1:
                acc = acc.reshape(-1, 1)
            if acc.ndim != 2:
                raise ValueError("ACC must be a 1D or 2D array.")
            self.acc = acc
        for name, value in (("PPG", self.ppg), ("ECG", self.ecg)):
            if value.size < 10:
                raise ValueError(f"{name} signal is too short (need at least 10 samples).")
            if not np.isfinite(value).any():
                raise ValueError(f"{name} signal contains no finite samples.")
        if self.reference_ecg_rpeaks is not None:
            peaks = np.asarray(self.reference_ecg_rpeaks).reshape(-1)
            if peaks.size == 0:
                self.reference_ecg_rpeaks = np.array([], dtype=np.int64)
            else:
                if not np.isfinite(peaks.astype(float)).all():
                    raise ValueError("Reference ECG R-peaks must contain finite sample indices.")
                rounded = np.rint(peaks.astype(float)).astype(np.int64)
                if not np.array_equal(peaks.astype(float), rounded.astype(float)):
                    raise ValueError("Reference ECG R-peaks must be integer sample indices.")
                if np.any(rounded < 0) or np.any(rounded >= self.ecg.size):
                    raise ValueError("Reference ECG R-peaks must fall within the ECG signal.")
                if np.any(np.diff(rounded) <= 0):
                    raise ValueError("Reference ECG R-peaks must be strictly increasing.")
                self.reference_ecg_rpeaks = rounded
        for name, rate in (("PPG", self.fs_ppg), ("ECG", self.fs_ecg), ("ACC", self.fs_acc)):
            if rate <= 0:
                raise ValueError(f"{name} sampling rate must be positive.")

    @property
    def duration_s(self) -> float:
        durations = [self.ppg.size / self.fs_ppg, self.ecg.size / self.fs_ecg]
        if self.acc is not None:
            durations.append(self.acc.shape[0] / self.fs_acc)
        return float(min(durations))

    def truncate(self, duration_s: float | None) -> "Recording":
        if duration_s is None or duration_s <= 0 or duration_s >= self.duration_s:
            return self
        ppg_n = int(duration_s * self.fs_ppg)
        ecg_n = int(duration_s * self.fs_ecg)
        acc = None if self.acc is None else self.acc[: int(duration_s * self.fs_acc)]
        return Recording(
            subject_id=self.subject_id,
            ppg=self.ppg[:ppg_n],
            ecg=self.ecg[:ecg_n],
            acc=acc,
            fs_ppg=self.fs_ppg,
            fs_ecg=self.fs_ecg,
            fs_acc=self.fs_acc,
            source=self.source,
            reference_ecg_rpeaks=(
                None if self.reference_ecg_rpeaks is None
                else self.reference_ecg_rpeaks[self.reference_ecg_rpeaks < ecg_n]
            ),
        )


def _get_nested(mapping: dict[str, Any], *keys: str) -> Any:
    value: Any = mapping
    for key in keys:
        if not isinstance(value, dict) or key not in value:
            raise KeyError(f"Missing expected PPG-DaLiA field: {' -> '.join(keys)}")
        value = value[key]
    return value
