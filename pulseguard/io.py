from __future__ import annotations

import pickle
from pathlib import Path
from typing import BinaryIO

import numpy as np
import pandas as pd

from .types import Recording, _get_nested


def _as_signal(value: object, name: str) -> np.ndarray:
    arr = np.asarray(value, dtype=np.float64).squeeze()
    if arr.ndim != 1:
        raise ValueError(f"Expected {name} to be a single channel; got shape {arr.shape}.")
    if arr.size == 0:
        raise ValueError(f"{name} is empty.")
    if not np.isfinite(arr).all():
        finite = np.isfinite(arr)
        if finite.sum() < 2:
            raise ValueError(f"{name} has fewer than two finite samples.")
        indices = np.arange(arr.size)
        arr = np.interp(indices, indices[finite], arr[finite])
    return arr


def load_ppgdalia_subject(source: str | Path | BinaryIO, subject_id: str | None = None) -> Recording:
    """Load one official PPG-DaLiA subject pickle.

    Only load pickle files obtained from the official PPG-DaLiA distribution or
    another trusted source: Python pickle deserialization can execute code.
    The official data uses the nested ``signal/wrist|chest`` structure.
    """
    if hasattr(source, "read"):
        payload = pickle.load(source, encoding="latin1")  # nosec: trusted dataset only
        label = subject_id or "uploaded_subject"
    else:
        path = Path(source)
        with path.open("rb") as handle:
            payload = pickle.load(handle, encoding="latin1")  # nosec: trusted dataset only
        label = subject_id or path.stem

    if not isinstance(payload, dict):
        raise ValueError("Unexpected PPG-DaLiA pickle structure: expected a dictionary.")

    ppg = _as_signal(_get_nested(payload, "signal", "wrist", "BVP"), "wrist BVP")
    ecg = _as_signal(_get_nested(payload, "signal", "chest", "ECG"), "chest ECG")
    acc_raw = _get_nested(payload, "signal", "wrist", "ACC")
    acc = np.asarray(acc_raw, dtype=np.float64)
    if acc.ndim != 2 or acc.shape[1] != 3:
        raise ValueError(f"Expected wrist ACC shape (n, 3); got {acc.shape}.")
    if not np.isfinite(acc).all():
        for column in range(acc.shape[1]):
            finite = np.isfinite(acc[:, column])
            if finite.sum() < 2:
                raise ValueError("ACC channel has fewer than two finite samples.")
            acc[:, column] = np.interp(np.arange(len(acc)), np.flatnonzero(finite), acc[finite, column])

    reference_rpeaks = payload.get("rpeaks")
    if reference_rpeaks is not None:
        reference_rpeaks = np.asarray(reference_rpeaks).squeeze()
        if reference_rpeaks.ndim != 1:
            raise ValueError("Expected PPG-DaLiA rpeaks to be a one-dimensional array.")

    return Recording(
        subject_id=str(label),
        ppg=ppg,
        ecg=ecg,
        acc=acc,
        fs_ppg=64.0,
        fs_ecg=700.0,
        fs_acc=32.0,
        source="PPG-DaLiA",
        reference_ecg_rpeaks=reference_rpeaks,
    )


def load_csv_recording(
    path: str | Path,
    *,
    fs_ppg: float = 64.0,
    fs_ecg: float = 700.0,
    fs_acc: float = 32.0,
) -> Recording:
    """Load a synchronized CSV with ppg, ecg and optional acc_x/acc_y/acc_z columns."""
    frame = pd.read_csv(path)
    required = {"ppg", "ecg"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")
    acc = None
    acc_columns = ["acc_x", "acc_y", "acc_z"]
    if all(column in frame.columns for column in acc_columns):
        acc = frame[acc_columns].to_numpy(dtype=np.float64)
    return Recording(
        subject_id=Path(path).stem,
        ppg=_as_signal(frame["ppg"].to_numpy(), "ppg"),
        ecg=_as_signal(frame["ecg"].to_numpy(), "ecg"),
        acc=acc,
        fs_ppg=fs_ppg,
        fs_ecg=fs_ecg,
        fs_acc=fs_acc,
        source="CSV",
    )
