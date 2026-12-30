from __future__ import annotations

import numpy as np


def _morphology_consistency(ppg: np.ndarray, peaks_local: np.ndarray, fs: float) -> float:
    before = int(0.15 * fs)
    after = int(0.45 * fs)
    templates = []
    for peak in peaks_local:
        left, right = int(peak) - before, int(peak) + after
        if left >= 0 and right <= ppg.size:
            beat = ppg[left:right].astype(float)
            scale = np.std(beat)
            if scale > 1e-10:
                templates.append((beat - np.mean(beat)) / scale)
    if len(templates) < 3:
        return 0.5  # neutral score when too few beats exist for a stable template
    matrix = np.vstack(templates)
    template = np.median(matrix, axis=0)
    template_std = np.std(template)
    if template_std < 1e-10:
        return 0.0
    correlations = []
    for beat in matrix:
        corr = np.corrcoef(beat, template)[0, 1]
        if np.isfinite(corr):
            correlations.append(float(corr))
    return float(np.clip((np.median(correlations) + 1.0) / 2.0, 0.0, 1.0)) if correlations else 0.0


def _motion_rms(acc: np.ndarray | None) -> float | None:
    if acc is None or acc.size == 0:
        return None
    axes = np.asarray(acc, dtype=float)
    if axes.ndim == 1:
        axes = axes[:, None]
    # Remove per-axis static gravity / offset before measuring dynamic acceleration.
    dynamic = axes - np.median(axes, axis=0, keepdims=True)
    magnitude = np.sqrt(np.sum(dynamic**2, axis=1))
    return float(np.sqrt(np.mean(magnitude**2)))


def assess_segment_quality(
    ppg_segment: np.ndarray,
    peak_samples_local: np.ndarray,
    fs_ppg: float,
    acc_segment: np.ndarray | None = None,
    quality_threshold: float = 0.70,
) -> dict[str, float | int | str | None]:
    """Calculate a transparent heuristic PPG segment quality score.

    This is an engineering heuristic, not a clinically validated SQI. The
    components are exposed so users can inspect why a segment scored poorly.
    """
    if not 0.0 <= quality_threshold <= 1.0:
        raise ValueError("quality_threshold must be between 0 and 1.")
    ppg = np.asarray(ppg_segment, dtype=float).reshape(-1)
    peaks = np.asarray(peak_samples_local, dtype=int)
    intervals = np.diff(peaks) / fs_ppg if peaks.size >= 2 else np.array([], dtype=float)
    plausible = (intervals >= 0.30) & (intervals <= 2.0)
    interval_plausibility = float(np.mean(plausible)) if intervals.size else 0.0
    valid_intervals = intervals[plausible]
    if valid_intervals.size >= 3:
        cv = float(np.std(valid_intervals) / max(np.mean(valid_intervals), 1e-9))
        interval_stability = float(np.clip(1.0 - cv / 0.50, 0.0, 1.0))
    else:
        interval_stability = 0.0
    morphology = _morphology_consistency(ppg, peaks, fs_ppg)
    motion = _motion_rms(acc_segment)
    motion_score = 0.5 if motion is None else float(np.exp(-motion / 0.35))
    amplitude = float(np.percentile(ppg, 95) - np.percentile(ppg, 5)) if ppg.size else 0.0
    amplitude_score = float(np.clip(amplitude / 0.15, 0.0, 1.0))
    score = (
        0.30 * interval_plausibility
        + 0.25 * interval_stability
        + 0.25 * morphology
        + 0.15 * motion_score
        + 0.05 * amplitude_score
    )
    return {
        "quality_score": float(np.clip(score, 0.0, 1.0)),
        "interval_plausibility": interval_plausibility,
        "interval_stability": interval_stability,
        "morphology_consistency": morphology,
        "motion_rms": motion,
        "motion_score": motion_score,
        "amplitude_score": amplitude_score,
        "n_detected_peaks": int(peaks.size),
        "quality_label": "usable" if score >= quality_threshold else "review",
    }
