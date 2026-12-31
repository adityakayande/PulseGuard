# PulseGuard

Motion-aware PPG signal-quality assessment and heart-rate analytics using wearable PPG, ECG and accelerometer data.

## Features

- PPG and ECG filtering and beat detection
- 8-second analysis windows with a 2-second step
- Motion-aware heuristic PPG quality score
- PPG heart-rate estimates compared with ECG reference beats
- Exploratory PRV/HRV summaries
- Streamlit dashboard and CSV/JSON reports

## Results — PPG-DaLiA S1

Full S1 recording (9,212 s), evaluated against the dataset's supplied ECG R-peak annotations.

| Metric | Result |
|---|---:|
| Analysis windows | 4,605 |
| Windows accepted | 70.10% |
| HR MAE — all windows | 8.14 bpm |
| HR MAE — accepted windows | 6.52 bpm |
| HR RMSE — all windows | 12.38 bpm |
| Accepted-window estimates within 5 bpm | 61.86% |

### Signal processing

![Raw and filtered PPG with detected pulses, alongside ECG reference beats](assets/signal_overview.png)

### PPG quality over time

![Heuristic PPG quality score across the S1 recording](assets/quality_timeline.png)

## Run

Install:

```bash
python -m venv .venv
.venv\\Scripts\\activate
python -m pip install -e ".[dev,dashboard]"
```

Synthetic demo:

```bash
python -m pulseguard.cli --demo --output results/demo
streamlit run app.py
```

Analyse a PPG-DaLiA subject:

```bash
python -m pulseguard.cli --subject data/raw/S1.pkl --output results/S1 --max-duration 0
```

Run tests:

```bash
pytest -q
```

## Limitations

- Results shown are from one participant; they do not establish generalisation.
- Quality score is heuristic and not clinically validated.
- PPG PRV and ECG HRV are different measures; variability summaries are exploratory aggregates, not continuous five-minute measurements.
- Filtering is offline. This is not a real-time wearable implementation.
- For research and engineering demonstration only, not diagnosis or treatment.

## Dataset and attribution

[PPG-DaLiA (UCI)](https://archive.ics.uci.edu/dataset/495/ppg+dalia). Raw data is not included; only load trusted official pickle files.

PhysioView was used as a workflow reference; PulseGuard was implemented independently. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
