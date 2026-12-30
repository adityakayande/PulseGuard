from pulseguard.demo import make_demo_recording
from pulseguard.pipeline import analyze_recording


def test_demo_pipeline_returns_expected_outputs():
    recording = make_demo_recording(duration_s=90, seed=12)
    result = analyze_recording(recording, window_seconds=8, quality_threshold=0.60)
    assert not result["segments"].empty
    assert len(result["ppg_peaks"]) > 50
    assert len(result["ecg_peaks"]) > 50
    assert result["segments"]["quality_score"].between(0, 1).all()
    assert "heart_rate_evaluation_all" in result["summary"]


def test_pipeline_prefers_supplied_ecg_reference_annotations():
    import numpy as np
    from dataclasses import replace

    recording = make_demo_recording(duration_s=90, seed=14)
    reference_peaks = np.arange(350, int(89 * recording.fs_ecg), int(0.82 * recording.fs_ecg))
    recording = replace(recording, reference_ecg_rpeaks=reference_peaks)
    result = analyze_recording(recording, window_seconds=8, quality_threshold=0.60)

    np.testing.assert_array_equal(result["ecg_peaks"], reference_peaks)
    assert result["summary"]["ecg_reference_source"] == "PPG-DaLiA supplied R-peak annotations"
    assert len(result["ecg_detected_peaks"]) > 0
