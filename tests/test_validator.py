
import numpy as np
import pytest
from types import SimpleNamespace

from core.validator import SystemValidator


@pytest.fixture
def validator():
    return SystemValidator({
        "mass": 2.0,
        "damping": 0.8,
        "stiffness": 20.0
    })


def test_validator_predicts_expected_initial_displacement(validator):
    time = np.linspace(0, 2, 201)
    force = np.zeros_like(time)
    initial_state = [0.05, 0.0]

    predicted = validator.predict(time, force, initial_state)

    assert predicted[0] == pytest.approx(0.05)


def test_validator_returns_finite_predictions(validator):
    time = np.linspace(0, 5, 501)
    force = np.sin(2 * np.pi * 0.5 * time)

    predicted = validator.predict(
        time,
        force,
        initial_state=[0.0, 0.0]
    )

    assert np.all(np.isfinite(predicted))


def test_validator_evaluates_perfect_predictions(validator):
    actual = np.array([0.1, 0.2, 0.3, 0.4])

    result = validator.evaluate(actual, actual)

    assert result["rmse"] == pytest.approx(0.0)
    assert result["mae"] == pytest.approx(0.0)


def test_validator_calculates_rmse_and_mae(validator):
    actual = np.array([1.0, 2.0, 3.0])
    predicted = np.array([1.0, 3.0, 5.0])

    result = validator.evaluate(predicted, actual)

    assert result["rmse"] == pytest.approx(np.sqrt(5 / 3))
    assert result["mae"] == pytest.approx(1.0)


def test_validator_raises_error_when_solver_fails(validator, monkeypatch):
    def mock_solve_ivp(*args, **kwargs):
        return SimpleNamespace(
            success=False,
            message="Synthetic solver failure"
        )

    monkeypatch.setattr(
        "core.validator.solve_ivp",
        mock_solve_ivp
    )

    time = np.linspace(0, 2, 201)
    force = np.zeros_like(time)

    with pytest.raises(
        RuntimeError,
        match="Synthetic solver failure"
    ):
        validator.predict(
            time,
            force,
            initial_state=[0.0, 0.0]
        )
