from pulseguard.demo import make_demo_recording
from pulseguard.pipeline import analyze_recording


def test_motion_corrupted_demo_windows_are_flagged_for_review():
    recording = make_demo_recording(duration_s=180, seed=21)
    result = analyze_recording(recording, window_seconds=8, quality_threshold=0.70)
    segments = result["segments"]
    motion_windows = segments[(segments["start_s"] >= 68) & (segments["start_s"] <= 96)]
    quiet_windows = segments[(segments["start_s"] < 60) | (segments["start_s"] > 110)]
    assert not motion_windows.empty
    assert motion_windows["quality_score"].mean() < quiet_windows["quality_score"].mean()
    assert (motion_windows["quality_label"] == "review").any()
