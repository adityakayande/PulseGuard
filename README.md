# PulseGuard

PulseGuard is a Python project for analysing wearable photoplethysmography (PPG) alongside ECG and wrist accelerometer data. It explores a practical wearable-sensing problem: movement can degrade wrist PPG, so estimating heart rate should include an assessment of signal quality.

## What it does

- Loads PPG-DaLiA recordings: wrist BVP/PPG, wrist accelerometer and chest ECG.
- Filters signals and detects PPG pulse peaks and ECG R-peaks.
- Estimates heart rate in 8-second windows with a 2-second step by default.
- Computes a transparent heuristic signal-quality score using pulse intervals, morphology and motion.
- Compares PPG heart-rate estimates with supplied ECG R-peak annotations when available.
- Calculates exploratory PPG pulse-rate variability (PRV) and ECG heart-rate variability (HRV) from unique intervals in accepted windows.
- Exports CSV/JSON reports and signal plots, with a Streamlit dashboard for inspection.

## Dataset

The project uses PPG-DaLiA, containing recordings from 15 participants during everyday activities. Download it from UCI and place a subject file at a path such as data/raw/PPG-DaLiA/S1/S1.pkl. Raw data is not included. Only load pickle files from the official dataset or another trusted source.

| Signal | Location | Sampling rate |
|---|---|---:|
| BVP / PPG | Wrist | 64 Hz |
| Accelerometer | Wrist | 32 Hz |
| ECG | Chest | 700 Hz |

Dataset: https://archive.ics.uci.edu/dataset/495/ppg+dalia

## Setup

Python 3.10 or newer is recommended.

```bash
python -m venv .venv

# Windows
.venv\\Scripts\\activate

# macOS / Linux
source .venv/bin/activate

python -m pip install -e ".[dev,dashboard]"
```

## Run

Synthetic demo (does not require the dataset):

```bash
python -m pulseguard.cli --demo --output results/demo
```

Analyse a complete PPG-DaLiA subject:

```bash
python -m pulseguard.cli --subject data/raw/PPG-DaLiA/S1/S1.pkl --output results/S1 --max-duration 0
```

The default analysis uses an 8-second window and 2-second step. Change these with --window-seconds and --step-seconds.

Launch the dashboard with streamlit run app.py. Run tests with pytest -q.

## Example evaluation: PPG-DaLiA subject S1

These results are from one complete S1 recording (9,212 seconds), using supplied ECG R-peak annotations as the reference. This is a single-subject engineering evaluation, not clinical validation.

| Item | Result |
|---|---:|
| Analysis windows | 4,605 |
| Window / step | 8 s / 2 s |
| Windows accepted by heuristic | 70.10% |
| HR MAE, all evaluated windows | 8.14 bpm |
| HR RMSE, all evaluated windows | 12.38 bpm |
| HR bias, all evaluated windows | +3.07 bpm |
| Estimates within 5 bpm, all windows | 51.76% |
| HR MAE, accepted windows | 6.52 bpm |
| HR RMSE, accepted windows | 10.86 bpm |
| Estimates within 5 bpm, accepted windows | 61.86% |

The quality filter reduced MAE on this recording, but accuracy remains imperfect. The score is a heuristic review aid, not a validated predictor of clinical accuracy.

### Exploratory variability summary

| Metric | PPG PRV | ECG HRV |
|---|---:|---:|
| Unique accepted intervals | 10,224 | 10,204 |
| Accepted interval duration | 8,179 s | 8,226 s |
| Mean interval | 800 ms | 806 ms |
| SDNN | 241 ms | 184 ms |
| RMSSD | 263 ms | 62 ms |
| pNN50 | 73.87% | 23.92% |

Intervals are deduplicated across overlapping accepted windows, and successive differences do not bridge rejected gaps. These values aggregate accepted intervals across the recording; they are not continuous conventional five-minute HRV/PRV measurements. The substantial PRV/HRV difference may reflect PPG pulse-detection errors and pulse-transit-time effects. Do not interpret these figures as clinical measurements.

## Output files

- segment_metrics.csv — per-window HR estimates and quality features.
- summary.json — recording metadata and evaluation summaries.
- signal_overview.png — filtered signals and detected beats.
- quality_timeline.png — quality score over time.

Images in examples/demo_output/ are from synthetic signals, not participant data.

## Limitations

- The quality score is a project-level heuristic and has not been clinically validated.
- Results shown above cover one participant only; they do not establish generalisation across subjects.
- PPG PRV and ECG HRV are different measurements and are not interchangeable.
- PPG peak detection remains a source of error, particularly during motion and signal degradation.
- Filters are offline, zero-phase filters; this implementation is not ready for real-time wearable deployment.
- PPG-DaLiA contains daily-activity recordings. PulseGuard does not perform sleep-stage classification or diagnose sleep disorders.

## References

- Reiss et al. (2019), PPG-DaLiA dataset: https://doi.org/10.24432/C53890
- PhysioView (Yamane et al., 2024) was used as a workflow reference; PulseGuard's implementation was developed independently. See THIRD_PARTY_NOTICES.md.
