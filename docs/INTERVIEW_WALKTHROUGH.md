# PulseGuard: interview walkthrough

## 60-second project explanation

"I built PulseGuard to study a practical wearable-biosignal problem: wrist PPG is sensitive to motion, so heart-rate estimates should be accompanied by a transparent assessment of signal reliability. The pipeline loads synchronized wrist BVP, wrist accelerometer and chest ECG from PPG-DaLiA, filters each signal at its own sampling rate, detects pulse and R peaks, estimates PPG heart rate in short windows, and compares it with simultaneous ECG-derived reference heart rate. It also calculates a segment-level heuristic quality score from interval plausibility, interval stability, pulse morphology consistency, motion and amplitude. The report compares error across all windows and the subset accepted by the quality threshold."

## Walk through one segment

1. Convert segment boundaries in seconds to sample indices separately for PPG (64 Hz), ECG (700 Hz) and accelerometer (32 Hz).
2. Take PPG pulses whose consecutive intervals fall within the broad 0.30–2.00 s physiological guardrail used by this project.
3. Calculate the median pulse interval and convert it to bpm as `60 / median(interval)`.
4. Calculate the ECG reference heart rate using the same time window.
5. Compute the quality components and weighted score.
6. Mark the segment as `usable` or `review` using the configurable threshold.
7. Include the segment in the accepted-only error metrics only when marked usable.

## Why separate sampling rates matter

The channels are acquired at different rates. Applying a sample index from one channel directly to another is incorrect. PulseGuard converts time boundaries to sample indices independently using each channel's sampling frequency.

## Why zero-phase filtering is used

The pipeline uses Butterworth SOS filters and `sosfiltfilt`. Second-order sections improve numerical stability compared with high-order transfer-function coefficients. Forward-backward filtering avoids phase shift, which is useful for offline beat-timing analysis. It is non-causal and therefore not suitable as-is for real-time embedded processing; a real-time implementation would need a causal filter and delay-aware validation.

## Why the score is called a heuristic

The score's components and weights are explicit and inspectable, but the threshold and weights are not trained or clinically calibrated. PPG-DaLiA is primarily a motion-robust heart-rate dataset; it does not supply definitive PPG-quality labels for every segment. The project's `usable`/`review` output is therefore an engineering triage heuristic, not a validated SQI and not a medical judgment.

## HRV versus PRV

ECG R–R intervals support ECG-derived HRV metrics. PPG peak-to-peak intervals produce PRV. PRV can approximate HRV in some conditions, but differences in pulse transit time, motion and measurement artefacts mean the terms should not be used interchangeably. PulseGuard reports them separately.

## What the current evaluation does and does not prove

It reports window-level PPG HR error against simultaneous ECG-derived HR in the same time windows. It reports MAE, RMSE, bias and percentage within 5 bpm. A lower error on accepted windows would show that this heuristic can filter some poor windows on the evaluated recordings; it does not establish clinical validity or generalisation to unseen people. Proper validation should use the full cohort, participant-level splits where model calibration is introduced, reviewed annotations, and pre-specified performance criteria.

## Current limitations to state openly

- The demo signals are synthetic and only smoke-test software functionality.
- Real PPG-DaLiA evaluation still needs to be run on downloaded official subject data.
- The peak detectors are transparent baseline implementations, not replacements for a validated clinical detector.
- The quality-score threshold is a configurable heuristic.
- Offline zero-phase filtering cannot be deployed unchanged in a real-time wearable.
- PPG-DaLiA covers daily activities, not sleep staging or sleep-disorder diagnosis.
