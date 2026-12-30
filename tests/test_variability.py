import numpy as np

from pulseguard.metrics import time_domain_from_interval_groups


def test_variability_uses_clean_interval_groups_and_minimum_coverage():
    group = np.full(380, 0.8)
    result = time_domain_from_interval_groups([group], minimum_duration_s=300)
    assert result["status"] == "ok"
    assert abs(result["mean_rate_bpm"] - 75.0) < 1e-9
    assert result["rmssd_ms"] == 0.0


def test_variability_rejects_insufficient_usable_coverage():
    result = time_domain_from_interval_groups([np.full(100, 0.8)], minimum_duration_s=300)
    assert result["status"] == "insufficient_usable_duration"
