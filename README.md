# PulseGuard

Motion-aware PPG signal-quality assessment and heart-rate analytics using wearable PPG, ECG and accelerometer data.

## Features

- PPG and ECG filtering and beat detection
- 8-second analysis windows with a 2-second step
- Motion-aware heuristic PPG quality score
- PPG heart-rate estimates compared with ECG reference beats
- Exploratory PRV/HRV summaries
- Streamlit dashboard and CSV/JSON reports

## Demo

Run the synthetic demo:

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

## S1 evaluation

Full PPG-DaLiA S1 recording (9,212 s), using supplied ECG R-peak annotations as reference.

| Metric | Result |
|---|---:|
| Analysis windows | 4,605 |
| Windows accepted | 70.10% |
| HR MAE — all windows | 8.14 bpm |
| HR MAE — accepted windows | 6.52 bpm |
| HR RMSE — all windows | 12.38 bpm |
| Accepted-window estimates within 5 bpm | 61.86% |

The quality filter reduced HR error on this subject. Results are from one participant and do not establish generalisation.

## Notes and limitations

- The quality score is heuristic and not clinically validated.
- PPG PRV and ECG HRV are different measures. The reported values are exploratory aggregates across unique accepted intervals, not continuous five-minute measurements.
- PPG pulse-detection errors can affect PRV and heart-rate estimates.
- Filtering is offline; this is not a real-time wearable implementation.
- This project is for research and engineering demonstration, not diagnosis or treatment.

## Dataset and attribution

Dataset: [PPG-DaLiA (UCI)](https://archive.ics.uci.edu/dataset/495/ppg+dalia). Raw dataset files are not included. Only load trusted official pickle files.

PhysioView was used as a workflow reference; PulseGuard was implemented independently. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
