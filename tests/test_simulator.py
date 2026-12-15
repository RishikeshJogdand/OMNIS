
import numpy as np
import pytest
from types import SimpleNamespace

from domains.physics.simulator import SpringMassSystem


def test_simulation_returns_expected_structure():
    system = SpringMassSystem()
    result = system.simulate(duration=2.0, sample_rate=100)

    assert set(result.keys()) == {
        "time",
        "displacement",
        "force"
    }
    assert len(result["time"]) == 201
    assert len(result["displacement"]) == 201
    assert len(result["force"]) == 201


def test_simulation_starts_at_zero():
    system = SpringMassSystem()
    result = system.simulate(duration=2.0, sample_rate=100)

    assert result["time"][0] == 0.0
    assert result["displacement"][0] == 0.0


def test_simulation_produces_finite_values():
    system = SpringMassSystem()
    result = system.simulate(duration=5.0, sample_rate=100)

    assert np.all(np.isfinite(result["time"]))
    assert np.all(np.isfinite(result["displacement"]))
    assert np.all(np.isfinite(result["force"]))


def test_external_force_uses_multiple_frequencies():
    system = SpringMassSystem(
        force_components=[
            (1.0, 0.5),
            (0.5, 1.3)
        ]
    )

    expected = (
        np.sin(2 * np.pi * 0.5 * 0.25)
        + 0.5 * np.sin(2 * np.pi * 1.3 * 0.25)
    )

    assert system.external_force(0.25) == pytest.approx(expected)


def test_zero_force_produces_zero_displacement():
    system = SpringMassSystem(force_components=[])
    result = system.simulate(duration=2.0, sample_rate=100)

    assert np.allclose(result["displacement"], 0.0)


def test_simulation_raises_error_when_solver_fails(monkeypatch):
    def mock_solve_ivp(*args, **kwargs):
        return SimpleNamespace(
            success=False,
            message="Synthetic solver failure"
        )

    monkeypatch.setattr(
        "domains.physics.simulator.solve_ivp",
        mock_solve_ivp
    )

    system = SpringMassSystem()

    with pytest.raises(
        RuntimeError,
        match="Synthetic solver failure"
    ):
        system.simulate(duration=2.0, sample_rate=100)
