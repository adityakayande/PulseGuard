# Algorithm notes

## 1. Preprocessing

- Wrist BVP/PPG: third-order Butterworth band-pass, 0.5–8 Hz, applied with second-order sections and forward-backward filtering (`sosfiltfilt`).
- Chest ECG: third-order Butterworth band-pass, 5–25 Hz, also applied with zero-phase forward-backward filtering.
- The cutoffs are configurable in the source and are starting points for this dataset, not universal clinical settings.

## 2. Beat detection

The baseline detector uses adaptive prominence thresholds and a refractory distance:

- PPG minimum peak spacing: 330 ms.
- ECG minimum peak spacing: 280 ms.
- ECG polarity is inferred from the larger absolute distribution tail before peak detection.

This is a transparent baseline detector. It is not intended to replace validated ECG/PPG algorithms in clinical settings. Missed and extra beats affect all downstream intervals and must be inspected.

## 3. Heart rate

For adjacent detected beats at times `t[i]` and `t[i+1]`:

`IBI[i] = t[i+1] - t[i]`

Intervals outside 0.30–2.00 seconds are excluded from the baseline heart-rate estimate. The reported window heart rate is `60 / median(IBI)` in beats per minute.

## 4. HRV and PRV

For clean ECG R–R intervals (NN intervals), this project reports:

- SDNN: sample standard deviation of NN intervals.
- RMSSD: square root of the mean squared difference between successive NN intervals.
- pNN50: percentage of successive interval differences greater than 50 ms.

For PPG pulse-to-pulse intervals, analogous values are reported as pulse-rate variability (PRV), not automatically treated as ECG-derived HRV. The default implementation requires at least five minutes of beat data before returning these summary metrics. This is a conservative project-level guardrail, not a claim of clinical validation.

## 5. Segment quality score

The transparent heuristic score combines:

- interval plausibility (30%),
- interval stability (25%),
- pulse morphology consistency (25%),
- dynamic accelerometer movement score (15%),
- signal amplitude score (5%).

The score is bounded to [0, 1]. The default threshold of 0.70 is a configurable engineering threshold. It is not a validated signal-quality index and is not a diagnostic or treatment metric. PPG-DaLiA does not provide definitive per-window PPG-quality labels for training this score; it must therefore be described as a heuristic.

## 6. Reference evaluation

The project estimates PPG-based heart rate and compares it with heart rate estimated from the simultaneous chest ECG in matching windows. It reports MAE, RMSE, bias and the percentage of windows within 5 bpm. These values are meaningful only when the detected reference ECG beats are reliable and time alignment is appropriate.
