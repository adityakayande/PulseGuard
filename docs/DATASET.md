# Dataset guide: PPG-DaLiA

PulseGuard is designed for the official PPG-DaLiA subject pickle files.

## Official source

- UCI Machine Learning Repository: https://archive.ics.uci.edu/dataset/495/ppg+dalia
- DOI: https://doi.org/10.24432/C53890
- Citation: Reiss, A., Indlekofer, I., & Schmidt, P. (2019). PPG-DaLiA. UCI Machine Learning Repository.
- Dataset licence: CC BY 4.0; attribute the dataset creators and source when redistributing or publishing derived work.

## Signals and sampling rates

| Channel | Device location | Sampling rate |
|---|---|---:|
| BVP/PPG | Wrist (Empatica E4) | 64 Hz |
| ACC | Wrist (Empatica E4) | 32 Hz |
| ECG | Chest (RespiBAN) | 700 Hz |
| Chest ACC | Chest (RespiBAN) | 700 Hz |
| Respiration | Chest (RespiBAN) | 700 Hz |

The dataset contains recordings from 15 participants during activities of daily living. It is a motion-robust heart-rate estimation dataset, not a sleep dataset.

## Expected directory layout

```text
data/raw/PPG-DaLiA/
  S1/
    S1.pkl
  S2/
    S2.pkl
  ...
```

The loader reads the official nested structure:

- `payload["signal"]["wrist"]["BVP"]`
- `payload["signal"]["wrist"]["ACC"]`
- `payload["signal"]["chest"]["ECG"]`

## Download

Download `data.zip` from the official UCI page and extract it under `data/raw/PPG-DaLiA/`. The archive is approximately 2.7 GB. Do not commit raw dataset files to Git.

## Important security note

The official files are Python pickle files. Python pickle deserialization can execute arbitrary code. Only load the official dataset from UCI or a trusted copy. Do not load arbitrary pickle files from unknown sources.
