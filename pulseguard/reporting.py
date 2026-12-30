from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def _json_safe(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_json_safe(v) for v in value]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value) if np.isfinite(value) else None
    if isinstance(value, float) and not np.isfinite(value):
        return None
    return value


def save_report(result: dict[str, object], output_dir: str | Path, plot_seconds: float = 30.0) -> Path:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    segments: pd.DataFrame = result["segments"]  # type: ignore[assignment]
    segments.to_csv(out / "segment_metrics.csv", index=False)
    (out / "summary.json").write_text(json.dumps(_json_safe(result["summary"]), indent=2), encoding="utf-8")

    recording = result["recording"]
    ppg = recording.ppg
    ecg = recording.ecg
    ppg_f = result["ppg_filtered"]
    ecg_f = result["ecg_filtered"]
    ppg_peaks = result["ppg_peaks"]
    ecg_peaks = result["ecg_peaks"]
    seconds = min(float(plot_seconds), recording.duration_s)

    fig, axes = plt.subplots(2, 1, figsize=(13, 7), constrained_layout=True)
    n_ppg = int(seconds * recording.fs_ppg)
    t_ppg = np.arange(n_ppg) / recording.fs_ppg
    axes[0].plot(t_ppg, ppg[:n_ppg], alpha=0.45, linewidth=0.8, label="Raw PPG")
    axes[0].plot(t_ppg, ppg_f[:n_ppg], linewidth=1.0, label="Filtered PPG")
    visible_ppg_peaks = ppg_peaks[ppg_peaks < n_ppg]
    axes[0].scatter(visible_ppg_peaks / recording.fs_ppg, ppg_f[visible_ppg_peaks], s=18, label="Detected pulses")
    axes[0].set(title="PPG preprocessing and pulse detection", xlabel="Time (s)", ylabel="Amplitude")
    axes[0].legend(loc="upper right")

    n_ecg = int(seconds * recording.fs_ecg)
    t_ecg = np.arange(n_ecg) / recording.fs_ecg
    axes[1].plot(t_ecg, ecg_f[:n_ecg], linewidth=0.8, label="Filtered ECG")
    visible_ecg_peaks = ecg_peaks[ecg_peaks < n_ecg]
    axes[1].scatter(visible_ecg_peaks / recording.fs_ecg, ecg_f[visible_ecg_peaks], s=14, label="ECG R-peaks used for reference")
    axes[1].set(title="ECG reference beats", xlabel="Time (s)", ylabel="Amplitude")
    axes[1].legend(loc="upper right")
    fig.savefig(out / "signal_overview.png", dpi=150)
    plt.close(fig)

    if not segments.empty:
        fig, ax1 = plt.subplots(figsize=(13, 4), constrained_layout=True)
        ax1.plot(segments["start_s"], segments["quality_score"], label="Heuristic quality score")
        threshold = float(result["summary"].get("quality_threshold", 0.70))
        ax1.axhline(threshold, linestyle="--", label=f"Review threshold ({threshold:.2f})")
        ax1.set(xlabel="Time (s)", ylabel="Quality score", ylim=(-0.03, 1.03), title="Segment-level PPG quality assessment")
        ax1.legend(loc="upper right")
        fig.savefig(out / "quality_timeline.png", dpi=150)
        plt.close(fig)
    return out
