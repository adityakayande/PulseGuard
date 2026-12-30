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
