import pytest

from defense_simulator import SCENARIO, simulate


def test_scenario_reaches_threshold_and_rate_limits_next_event():
    results = simulate(SCENARIO, threshold=4, window_seconds=60)

    assert [result.decision for result in results] == [
        "OBSERVED",
        "OBSERVED",
        "OBSERVED",
        "OBSERVED",
        "THRESHOLD REACHED",
        "RATE-LIMITED",
        "OBSERVED",
    ]


def test_window_expires_old_events():
    results = simulate(SCENARIO, threshold=4, window_seconds=20)

    assert results[4].decision == "OBSERVED"
    assert results[5].decision == "OBSERVED"


@pytest.mark.parametrize(
    ("threshold", "window_seconds"),
    [(0, 60), (4, 0)],
)
def test_rejects_non_positive_policy_values(threshold, window_seconds):
    with pytest.raises(ValueError):
        simulate(SCENARIO, threshold=threshold, window_seconds=window_seconds)
