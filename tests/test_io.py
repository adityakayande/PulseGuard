import pickle

import numpy as np

from pulseguard.io import load_ppgdalia_subject


def test_ppgdalia_loader_reads_official_nested_structure(tmp_path):
    payload = {
        "signal": {
            "wrist": {"BVP": np.ones((640, 1)), "ACC": np.ones((320, 3))},
            "chest": {"ECG": np.ones((7000, 1))},
        },
        "subject": 1,
    }
    path = tmp_path / "S1.pkl"
    with path.open("wb") as handle:
        pickle.dump(payload, handle)
    recording = load_ppgdalia_subject(path)
    assert recording.ppg.size == 640
    assert recording.ecg.size == 7000
    assert recording.acc.shape == (320, 3)
    assert recording.fs_ppg == 64.0
