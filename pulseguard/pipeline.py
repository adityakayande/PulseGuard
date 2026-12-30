from __future__ import annotations

import numpy as np
import pandas as pd

from .detection import detect_ecg_rpeaks, detect_ppg_peaks
from .metrics import heart_rate_from_peaks, intervals_in_window, time_domain_from_interval_groups
from .quality import assess_segment_quality
from .signal import preprocess_ecg, preprocess_ppg
from .types import Recording


def _window_acc(recording: Recording, start_s: float, end_s: float) -> np.ndarray | None:
    if recording.acc is None:
        return None
    start = max(0, int(start_s * recording.fs_acc))
    end = min(recording.acc.shape[0], int(end_s * recording.fs_acc))
    return recording.acc[start:end]


def analyze_recording(
    recording: Recording,
    *,
    window_seconds: float = 8.0,
    quality_threshold: float = 0.70,
) -> dict[str, object]:
    """Run preprocessing, beat detection, segment SQI, HR estimation and evaluation."""
    if window_seconds < 3:
        raise ValueError("window_seconds must be at least 3 seconds.")
    if not 0.0 <= quality_threshold <= 1.0:
        raise ValueError("quality_threshold must be between 0 and 1.")

    ppg_filtered = preprocess_ppg(recording.ppg, recording.fs_ppg)
    ecg_filtered = preprocess_ecg(recording.ecg, recording.fs_ecg)
    ppg_peaks = detect_ppg_peaks(ppg_filtered, recording.fs_ppg)
    ecg_detected_peaks = detect_ecg_rpeaks(ecg_filtered, recording.fs_ecg)
    # Prefer PPG-DaLiA's supplied ECG R-peak annotations for reference evaluation.
    # For recordings without annotations, fall back to the ECG detector.
    has_reference_annotations = recording.reference_ecg_rpeaks is not None
    ecg_peaks = (
        recording.reference_ecg_rpeaks
        if has_reference_annotations
        else ecg_detected_peaks
    )

    duration = recording.duration_s
    rows: list[dict[str, object]] = []
    start_s = 0.0
    while start_s + 2.5 <= duration:
        end_s = min(start_s + window_seconds, duration)
        ppg_start = int(start_s * recording.fs_ppg)
        ppg_end = min(int(end_s * recording.fs_ppg), ppg_filtered.size)
        local_ppg = ppg_filtered[ppg_start:ppg_end]
        local_peak_mask = (ppg_peaks >= ppg_start) & (ppg_peaks < ppg_end)
        local_peaks_global = ppg_peaks[local_peak_mask]
        local_peaks = local_peaks_global - ppg_start

        quality = assess_segment_quality(
            local_ppg,
            local_peaks,
            recording.fs_ppg,
            _window_acc(recording, start_s, end_s),
            quality_threshold=quality_threshold,
        )
        ppg_hr = heart_rate_from_peaks(ppg_peaks, recording.fs_ppg, start_s, end_s)
        ecg_hr = heart_rate_from_peaks(ecg_peaks, recording.fs_ecg, start_s, end_s)
        accepted = bool(quality["quality_score"] >= quality_threshold)
        rows.append({
            "start_s": start_s,
            "end_s": end_s,
            "ppg_hr_bpm": ppg_hr,
            "ppg_hr_accepted_bpm": ppg_hr if accepted else np.nan,
            "ecg_reference_hr_bpm": ecg_hr,
            "quality_score": quality["quality_score"],
            "quality_label": "usable" if accepted else "review",
            "interval_plausibility": quality["interval_plausibility"],
            "interval_stability": quality["interval_stability"],
            "morphology_consistency": quality["morphology_consistency"],
            "motion_rms": quality["motion_rms"],
            "motion_score": quality["motion_score"],
            "n_ppg_peaks": quality["n_detected_peaks"],
        })
        start_s += window_seconds

    segments = pd.DataFrame(rows)
    summary = _build_summary(segments, ppg_peaks, ecg_peaks, recording, quality_threshold)
    return {
        "recording": recording,
        "ppg_filtered": ppg_filtered,
        "ecg_filtered": ecg_filtered,
        "ppg_peaks": ppg_peaks,
        "ecg_peaks": ecg_peaks,
        "ecg_detected_peaks": ecg_detected_peaks,
        "ecg_reference_source": (
            "PPG-DaLiA supplied R-peak annotations"
            if has_reference_annotations else "algorithm-detected ECG R-peaks"
        ),
        "segments": segments,
        "summary": summary,
    }


def _error_metrics(frame: pd.DataFrame, mask: pd.Series) -> dict[str, float | int | None]:
    valid = frame.loc[mask & frame["ppg_hr_bpm"].notna() & frame["ecg_reference_hr_bpm"].notna()]
    if valid.empty:
        return {"n_windows": 0, "mae_bpm": None, "rmse_bpm": None, "bias_bpm": None, "within_5_bpm_percent": None}
    error = (valid["ppg_hr_bpm"] - valid["ecg_reference_hr_bpm"]).to_numpy(dtype=float)
    return {
        "n_windows": int(error.size),
        "mae_bpm": float(np.mean(np.abs(error))),
        "rmse_bpm": float(np.sqrt(np.mean(error**2))),
        "bias_bpm": float(np.mean(error)),
        "within_5_bpm_percent": float(np.mean(np.abs(error) <= 5.0) * 100.0),
    }


def _build_summary(
    segments: pd.DataFrame,
    ppg_peaks: np.ndarray,
    ecg_peaks: np.ndarray,
    recording: Recording,
    quality_threshold: float,
) -> dict[str, object]:
    if segments.empty:
        all_mask = pd.Series(dtype=bool)
        usable_mask = pd.Series(dtype=bool)
        accepted_fraction = 0.0
    else:
        all_mask = pd.Series(True, index=segments.index)
        usable_mask = segments["quality_label"] == "usable"
        accepted_fraction = float(usable_mask.mean() * 100.0)
    return {
        "subject_id": recording.subject_id,
        "source": recording.source,
        "duration_s": recording.duration_s,
        "sampling_rates_hz": {"ppg": recording.fs_ppg, "ecg": recording.fs_ecg, "acc": recording.fs_acc if recording.acc is not None else None},
        "n_ppg_peaks": int(ppg_peaks.size),
        "n_ecg_rpeaks": int(ecg_peaks.size),
        "ecg_reference_source": (
            "PPG-DaLiA supplied R-peak annotations"
            if recording.reference_ecg_rpeaks is not None
            else "algorithm-detected ECG R-peaks (no annotations supplied)"
        ),
        "n_windows": int(len(segments)),
        "quality_threshold": float(quality_threshold),
        "usable_windows_percent": accepted_fraction,
        "heart_rate_evaluation_all": _error_metrics(segments, all_mask),
        "heart_rate_evaluation_usable_only": _error_metrics(segments, usable_mask),
        "ppg_prv_5min_clean_windows": time_domain_from_interval_groups(
            [intervals_in_window(ppg_peaks, recording.fs_ppg, float(row.start_s), float(row.end_s))
             for row in segments.itertuples() if row.quality_label == "usable"]
        ),
        "ecg_hrv_5min_matching_clean_windows": time_domain_from_interval_groups(
            [intervals_in_window(ecg_peaks, recording.fs_ecg, float(row.start_s), float(row.end_s))
             for row in segments.itertuples() if row.quality_label == "usable"]
        ),
        "variability_note": "PPG values are PRV; ECG values are HRV. Both are calculated only within windows accepted by the heuristic quality threshold.",
        "quality_score_note": "Heuristic engineering score; not clinically validated.",
    }
