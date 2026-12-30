# PulseGuard

A Python project for analysing wearable PPG signals alongside ECG and accelerometer data. I built it to explore a practical problem in wearable devices: movement can affect wrist PPG, so signal quality matters when estimating heart rate.

## What it does

- Loads PPG-DaLiA recordings (wrist BVP, wrist accelerometer and chest ECG).
- Filters the signals and detects PPG pulse peaks and ECG R-peaks.
- Estimates heart rate in short windows.
- Calculates ECG-derived HRV and PPG-derived PRV summaries when enough clean data is available.
- Assigns each PPG window a transparent, heuristic quality score.
- Compares PPG heart-rate estimates with ECG R-peak annotations supplied by PPG-DaLiA (when available).
- Exports CSV/JSON reports and signal plots.

A small Streamlit dashboard is included to inspect recordings and results.

## Dataset

The project uses [PPG-DaLiA](https://archive.ics.uci.edu/dataset/495/ppg+dalia), which contains recordings from 15 participants during everyday activities.

| Signal | Location | Sampling rate |
|---|---|---:|
| BVP / PPG | Wrist | 64 Hz |
| Accelerometer | Wrist | 32 Hz |
| ECG | Chest | 700 Hz |

Download the dataset from UCI and place a subject file at a path such as `data/raw/PPG-DaLiA/S1/S1.pkl`. The raw dataset is not included in this repository. Only load pickle files from the official dataset or another trusted source.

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

Try the demo first. It uses synthetic signals and does not need the dataset:

```bash
python -m pulseguard.cli --demo --output results/demo
```

Run the pipeline on a downloaded PPG-DaLiA subject:

```bash
python -m pulseguard.cli --subject data/raw/PPG-DaLiA/S1/S1.pkl --output results/S1
```

Launch the dashboard:

```bash
streamlit run app.py
```

Run the tests:

```bash
pytest
```

## Results

The pipeline writes:

- `segment_metrics.csv` — heart-rate estimates and quality scores for each window.
- `summary.json` — recording summary and comparison metrics.
- `signal_overview.png` — filtered signals and detected beats.
- `quality_timeline.png` — quality score over time.

The images in `examples/demo_output/` are from the synthetic demo, not real participant recordings.

## Notes

- The quality score is a project-level heuristic, not a clinically validated signal-quality index.
- PPG pulse intervals are reported as PRV; ECG R-R intervals are reported as HRV. PPG-DaLiA reference R-peak annotations are preferred over re-detecting ECG peaks.
- The filters are offline, zero-phase filters and are not ready for real-time wearable deployment.
- PPG-DaLiA contains daily-activity recordings. This project does not perform sleep-stage classification or diagnose sleep disorders.

## References

- Reiss et al. (2019), [PPG-DaLiA dataset](https://doi.org/10.24432/C53890).
- PhysioView (Yamane et al., 2024) was used as a workflow reference; PulseGuard's implementation was developed independently. See [third-party notices](THIRD_PARTY_NOTICES.md).

