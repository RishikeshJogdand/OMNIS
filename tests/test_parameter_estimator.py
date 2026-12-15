
import numpy as np
import pandas as pd
import pytest

from types import SimpleNamespace

from domains.physics.simulator import SpringMassSystem
from domains.physics.observer import PhysicsObserver
from core.parameter_estimator import ParameterEstimator


@pytest.fixture
def observations():
    system = SpringMassSystem(
        mass=2.0,
        damping=0.8,
        stiffness=20.0
    )

    measurements = system.simulate(
        duration=10.0,
        sample_rate=100
    )

    observer = PhysicsObserver(
        noise_std=0.0005,
        seed=42
    )

    return observer.collect(measurements)


@pytest.fixture
def estimation_result(observations):
    estimator = ParameterEstimator(observations)
    return estimator.estimate()


# =============================================
# 1. Successful Parameter Estimation
# =============================================

def test_estimator_returns_successful_result(estimation_result):
    assert estimation_result["success"] is True


def test_estimator_recovers_mass(estimation_result):
    assert estimation_result["mass"] == pytest.approx(
        2.0, abs=0.05
    )


def test_estimator_recovers_damping(estimation_result):
    assert estimation_result["damping"] == pytest.approx(
        0.8, abs=0.05
    )


def test_estimator_recovers_stiffness(estimation_result):
    assert estimation_result["stiffness"] == pytest.approx(
        20.0, abs=0.5
    )


# =============================================
# 2. Uncertainty and Diagnostic Analysis
# =============================================

def test_estimator_returns_uncertainty_diagnostics(
    estimation_result
):
    assert set(estimation_result["standard_errors"]) == {
        "mass",
        "damping",
        "stiffness"
    }

    assert set(estimation_result["confidence_intervals"]) == {
        "mass",
        "damping",
        "stiffness"
    }


def test_estimator_returns_finite_diagnostics(
    estimation_result
):
    assert np.isfinite(estimation_result["residual_error"])
    assert np.all(np.isfinite(estimation_result["singular_values"]))
    assert np.isfinite(estimation_result["condition_number"])


def test_estimator_returns_parameter_correlation_matrix(
    estimation_result
):
    correlation = estimation_result["parameter_correlation"]

    assert correlation.shape == (3, 3)
    assert np.all(np.isfinite(correlation))
    assert np.allclose(correlation, correlation.T)


# =============================================
# 3. Numerical Solver Failure
# =============================================

def test_predict_raises_when_solver_fails(
    observations, monkeypatch
):
    estimator = ParameterEstimator(observations)

    failed_solution = SimpleNamespace(
        success=False,
        message="Synthetic solver failure"
    )

    monkeypatch.setattr(
        "core.parameter_estimator.solve_ivp",
        lambda *args, **kwargs: failed_solution
    )

    with pytest.raises(
        RuntimeError,
        match="Synthetic solver failure"
    ):
        estimator.predict([2.0, 0.8, 20.0])


# =============================================
# 4. Optimization Failure
# =============================================

def test_estimate_raises_when_optimizer_fails(
    observations, monkeypatch
):
    estimator = ParameterEstimator(observations)

    failed_result = SimpleNamespace(
        success=False,
        message="Synthetic optimizer failure"
    )

    monkeypatch.setattr(
        "core.parameter_estimator.least_squares",
        lambda *args, **kwargs: failed_result
    )

    with pytest.raises(
        RuntimeError,
        match="Parameter estimation failed"
    ):
        estimator.estimate()


# =============================================
# 5. Insufficient Observations
# =============================================

def test_estimate_rejects_insufficient_observations(
    observations, monkeypatch
):
    estimator = ParameterEstimator(
        observations.iloc[:3].copy()
    )

    fake_result = SimpleNamespace(
        success=True,
        x=np.array([2.0, 0.8, 20.0]),
        fun=np.zeros(3),
        cost=0.0,
        jac=np.eye(3),
        message="Synthetic successful optimization",
        nfev=1,
        optimality=0.0
    )

    monkeypatch.setattr(
        "core.parameter_estimator.least_squares",
        lambda *args, **kwargs: fake_result
    )

    with pytest.raises(
        ValueError,
        match="Not enough observations"
    ):
        estimator.estimate()


# =============================================
# 6. Parameter Identifiability Edge Case
# =============================================

def test_estimate_reports_infinite_condition_number(
    observations, monkeypatch
):
    estimator = ParameterEstimator(observations)

    fake_result = SimpleNamespace(
        success=True,
        x=np.array([2.0, 0.8, 20.0]),
        fun=np.zeros(len(observations)),
        cost=0.0,
        jac=np.diag([1.0, 1.0, 0.0]),
        message="Synthetic rank-deficient optimization",
        nfev=1,
        optimality=0.0
    )

    monkeypatch.setattr(
        "core.parameter_estimator.least_squares",
        lambda *args, **kwargs: fake_result
    )

    result = estimator.estimate()

    assert np.isinf(result["condition_number"])
