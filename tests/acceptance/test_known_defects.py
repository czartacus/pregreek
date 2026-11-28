"""Open red-team findings, kept as tests so they cannot be forgotten.

Each test states the property the harness SHOULD have and is marked as an
expected failure. When a finding is fixed its test starts passing, the strict
marker turns that into an error, and the marker must then be removed.

Only an AssertionError counts as the expected failure, so a broken import or
a crash still shows up as an error.

Source: redteam/R-001.md. Written by the coordinator.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "redteam"))

import r001_repro  # noqa: E402

LIMIT = 0.12  # generous upper bound for a nominal 0.05 test over 60 runs


@pytest.mark.slow
def test_contrast_stays_quiet_when_both_groups_vary_at_the_same_rate():
    # R-001 F1. Closed by the second contrast design (T-012, D-014) on 2026-11-28:
    # the expected-failure marker was removed when this started passing. It stays
    # here as a regression test, using the red team's own reproduction.
    out = r001_repro.F1_contrast_fires_on_equal_rates(n=60)
    assert len(out) == 3
    for label, result in out.items():
        assert result["rej"] / result["n"] <= LIMIT, (label, result)


@pytest.mark.slow
@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="R-001 F2: comparison rule sets are not distinct for narrow targets")
def test_specificity_stays_quiet_for_a_single_class_rule_set():
    out = r001_repro.F2_specificity_small_pool(n=60)
    result = out["rate"]
    assert result["rej"] / result["n"] <= LIMIT, result
    assert out["min_distinct"] == 19, out
