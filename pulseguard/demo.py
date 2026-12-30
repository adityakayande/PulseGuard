from __future__ import annotations

import numpy as np

from .types import Recording


def make_demo_recording(duration_s: float = 360.0, seed: int = 7) -> Recording:
    """Create clearly labelled synthetic signals for smoke tests and UI demos only."""
    rng = np.random.default_rng(seed)
    fs_ppg, fs_ecg, fs_acc = 64.0, 700.0, 32.0
    beat_times = []
    t = 0.65
    while t < duration_s - 0.7:
        hr = 72.0 + 4.0 * np.sin(2 * np.pi * t / 110.0)
        t += 60.0 / hr
        beat_times.append(t)
    beat_times = np.asarray(beat_times)

    ppg_t = np.arange(int(duration_s * fs_ppg)) / fs_ppg
    ecg_t = np.arange(int(duration_s * fs_ecg)) / fs_ecg
    acc_t = np.arange(int(duration_s * fs_acc)) / fs_acc

    ppg = 0.015 * np.sin(2 * np.pi * 0.18 * ppg_t) + rng.normal(0, 0.012, ppg_t.size)
    for beat in beat_times:
        pulse_t = beat + 0.20
        ppg += 0.85 * np.exp(-0.5 * ((ppg_t - pulse_t) / 0.075) ** 2)
        ppg += 0.12 * np.exp(-0.5 * ((ppg_t - pulse_t - 0.22) / 0.11) ** 2)

    ecg = 0.008 * np.sin(2 * np.pi * 0.25 * ecg_t) + rng.normal(0, 0.018, ecg_t.size)
    for beat in beat_times:
        ecg += 1.0 * np.exp(-0.5 * ((ecg_t - beat) / 0.012) ** 2)
        ecg -= 0.16 * np.exp(-0.5 * ((ecg_t - beat - 0.025) / 0.012) ** 2)

    acc = np.column_stack([
        0.025 * np.sin(2 * np.pi * 0.3 * acc_t),
        0.020 * np.cos(2 * np.pi * 0.2 * acc_t),
        1.0 + 0.018 * np.sin(2 * np.pi * 0.17 * acc_t),
    ])
    # Simulate a movement interval by increasing accelerometer and optical noise.
    movement_start, movement_end = duration_s * 0.38, duration_s * 0.53
    moving = (acc_t >= movement_start) & (acc_t < movement_end)
    acc[moving] += rng.normal(0, 0.65, (int(moving.sum()), 3))
    moving_ppg = (ppg_t >= movement_start) & (ppg_t < movement_end)
    ppg[moving_ppg] += rng.normal(0, 0.35, int(moving_ppg.sum()))
    ppg[moving_ppg] += 0.10 * np.sin(2 * np.pi * 2.4 * ppg_t[moving_ppg])

    return Recording(
        subject_id="synthetic_demo",
        ppg=ppg,
        ecg=ecg,
        acc=acc,
        fs_ppg=fs_ppg,
        fs_ecg=fs_ecg,
        fs_acc=fs_acc,
        source="Synthetic demo (not human data)",
    )
