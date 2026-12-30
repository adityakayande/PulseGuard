# PulseGuard

**Motion-aware PPG signal quality assessment and cardiovascular analytics**

PulseGuard is a Python research/engineering project for processing synchronized wearable PPG, ECG and accelerometer recordings. It filters raw signals, detects pulse/heart beats, assigns an interpretable segment-level PPG quality score, estimates heart rate from PPG, and evaluates PPG-derived heart rate against simultaneous ECG-derived reference heart rate.

> **Scope:** This is an educational engineering project, not a medical device. Its heuristic quality score is not clinically validated. It does not diagnose sleep disorders, arrhythmias, stress, or any other condition.

## Why this project

Wearable PPG is affected by movement and signal artefacts. A downstream heart-rate or variability algorithm should know when the underlying waveform is unreliable. PulseGuard focuses on that signal-to-feature layer: data ingestion, filtering, beat detection, segment quality, feature extraction, reference evaluation, automated tests, and a small dashboard.

## Pipeline

```text
PPG-DaLiA subject pickle
        │
        ├── Wrist BVP / PPG (64 Hz) ── band-pass ── pulse detection ── PRV
        │                                    │
        ├── Wrist ACC (32 Hz) ────────────────┤
        │                                    └── segment quality heuristic
        │
        └── Chest ECG (700 Hz) ── band-pass ── R-peak detection ── reference HR/HRV
                                                           │
                                                           └── PPG-vs-ECG evaluation
```

## Features

- Official PPG-DaLiA subject-pickle loader with explicit channel sampling rates.
- Zero-phase Butterworth filtering using SciPy second-order sections.
- Adaptive-prominence PPG pulse and ECG R-peak baseline detectors.
- Window-level PPG quality heuristic with exposed components: interval plausibility, interval stability, pulse morphology consistency, motion score, and signal amplitude.
- Window-level PPG heart-rate estimate and matching ECG-derived reference estimate.
- Evaluation metrics: MAE, RMSE, bias and percentage of windows within 5 bpm.
- Five-minute guarded time-domain ECG HRV and PPG PRV summaries: SDNN, RMSSD and pNN50.
- CLI, CSV/JSON output, plots, tests and optional Streamlit dashboard.

## Quick start

Python 3.10–3.12 recommended.

```bash
git clone <your-repository-url>
cd PulseGuard
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -e ".[dev,dashboard]"
```

Run the self-contained synthetic demo (no external dataset required):

```bash
python -m pulseguard.cli --demo --output results/demo
```

The demo creates synthetic signals for software smoke-testing only. It is **not real participant data** and must never be described as a real-world experiment.

Run tests:

```bash
pytest
```

Launch the dashboard:

```bash
streamlit run app.py
```

Choose **Synthetic demo** in the sidebar to inspect the application immediately.

## Run on real PPG-DaLiA data

1. Download the official `data.zip` from the [UCI PPG-DaLiA page](https://archive.ics.uci.edu/dataset/495/ppg+dalia) (about 2.7 GB).
2. Extract it so that the subject pickle is available at a path such as `data/raw/PPG-DaLiA/S1/S1.pkl`.
3. Run a bounded first analysis:

```bash
python -m pulseguard.cli \
  --subject data/raw/PPG-DaLiA/S1/S1.pkl \
  --max-duration 600 \
  --window-seconds 8 \
  --quality-threshold 0.70 \
  --output results/S1
```

Use `--max-duration 0` to process the complete synchronized recording. This can require substantial memory and runtime. Raw subject files are excluded from Git.

The UCI dataset includes wrist BVP at 64 Hz, wrist accelerometry at 32 Hz, and chest ECG at 700 Hz. These streams let the project compare wrist-PPG heart rate with chest-ECG reference heart rate and investigate motion-associated degradation. The dataset contains daily-activity recordings, not overnight sleep recordings.

**Pickle warning:** only load PPG-DaLiA files downloaded from the official UCI source or another trusted source. Python pickle files can execute arbitrary code during deserialization.

## Output files

An analysis writes:

- `segment_metrics.csv` — one row per analysis window, including PPG HR, ECG reference HR, quality score and component metrics.
- `summary.json` — recording metadata, accepted-window percentage, HR evaluation and long-window HRV/PRV summaries.
- `signal_overview.png` — raw/filtered PPG, detected pulses, filtered ECG and detected R-peaks.
- `quality_timeline.png` — segment-level heuristic quality score over time.

## Interpretation notes

- PPG pulse-to-pulse intervals produce **PRV**. PRV can be related to ECG-derived HRV but should not be called equivalent without appropriate validation.
- HRV/PRV summaries require at least five minutes of detected beat intervals by default. Short windows are used for heart-rate estimation and quality assessment, not conventional short-term HRV reporting.
- The quality score is a transparent, hand-designed heuristic. PPG-DaLiA does not provide a definitive quality label for every window. The 0.70 threshold is configurable and is not clinically validated.
- ECG R-peak detection is a baseline detector, not a gold-standard clinical algorithm. Reference evaluation is only as reliable as its ECG detection and temporal alignment.
- The project reports measured results only after the real dataset is processed. Do not add unmeasured performance claims to a resume.

## Repository structure

```text
PulseGuard/
├── app.py
├── pulseguard/
│   ├── cli.py
│   ├── demo.py
│   ├── detection.py
│   ├── io.py
│   ├── metrics.py
│   ├── pipeline.py
│   ├── quality.py
│   ├── reporting.py
│   ├── signal.py
│   └── types.py
├── tests/
├── docs/
├── .github/workflows/tests.yml
├── THIRD_PARTY_NOTICES.md
├── LICENSE
└── pyproject.toml
```

## References

1. Reiss, A., Indlekofer, I., & Schmidt, P. (2019). [PPG-DaLiA dataset](https://doi.org/10.24432/C53890). UCI Machine Learning Repository. CC BY 4.0.
2. Yamane, N., Mishra, V., & Goodwin, M. S. (2024). [HeartView: An Extensible, Open-Source, Web-Based Signal Quality Assessment Pipeline for Ambulatory Cardiovascular Data](https://doi.org/10.1007/978-3-031-59717-6_8). PhysioView is the software continuation of HeartView; see [PhysioView documentation](https://physioview.readthedocs.io/en/latest/).
3. [SciPy Signal Processing](https://docs.scipy.org/doc/scipy/reference/signal.html).

## Acknowledgement

**Workflow reference:** PhysioView (Yamane et al., 2024) was consulted for established practices in wearable-signal quality assessment and pipeline design; PulseGuard's implementation was developed independently and does not include PhysioView source code. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for dataset and dependency notices.

## Example output (synthetic only)

The repository includes a small set of example report files under `examples/demo_output/`. These are generated from synthetic signals to illustrate the output schema and dashboard workflow. They are **not** measurements from PPG-DaLiA participants and must not be reported as real-world results.

![Synthetic demo signal overview](examples/demo_output/signal_overview.png)

![Synthetic demo quality timeline](examples/demo_output/quality_timeline.png)

For a clear explanation of design decisions and limitations, see [docs/ALGORITHMS.md](docs/ALGORITHMS.md) and [docs/INTERVIEW_WALKTHROUGH.md](docs/INTERVIEW_WALKTHROUGH.md).
