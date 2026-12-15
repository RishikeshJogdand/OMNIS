
import numpy as np
import pandas as pd
import pytest

from domains.physics.observer import PhysicsObserver


@pytest.fixture
def measurements():
    return {
        "time": np.array([0.0, 0.1, 0.2, 0.3]),
        "force": np.array([1.0, 2.0, 3.0, 4.0]),
        "displacement": np.array([0.0, 0.1, 0.2, 0.3])
    }


def test_observer_returns_dataframe(measurements):
    observer = PhysicsObserver(noise_std=0.0)

    result = observer.collect(measurements)

    assert isinstance(result, pd.DataFrame)


def test_observer_returns_expected_columns(measurements):
    observer = PhysicsObserver(noise_std=0.0)

    result = observer.collect(measurements)

    assert list(result.columns) == [
        "time",
        "force",
        "displacement"
    ]


def test_observer_preserves_time_and_force(measurements):
    observer = PhysicsObserver(noise_std=0.0)

    result = observer.collect(measurements)

    assert np.array_equal(result["time"], measurements["time"])
    assert np.array_equal(result["force"], measurements["force"])


def test_observer_noise_is_reproducible(measurements):
    observer1 = PhysicsObserver(noise_std=0.0005, seed=42)
    observer2 = PhysicsObserver(noise_std=0.0005, seed=42)

    result1 = observer1.collect(measurements)
    result2 = observer2.collect(measurements)

    assert np.allclose(
        result1["displacement"],
        result2["displacement"]
    )


def test_zero_noise_preserves_displacement(measurements):
    observer = PhysicsObserver(noise_std=0.0)

    result = observer.collect(measurements)

    assert np.allclose(
        result["displacement"],
        measurements["displacement"]
    )


def test_observer_saves_observations_to_csv(tmp_path, measurements):
    observer = PhysicsObserver(noise_std=0.0)

    observations = observer.collect(measurements)
    filepath = tmp_path / "observations.csv"

    observer.save(observations, filepath)

    assert filepath.exists()

    saved_data = pd.read_csv(filepath)

    assert list(saved_data.columns) == [
        "time",
        "force",
        "displacement"
    ]

    assert len(saved_data) == len(measurements["time"])

    assert np.allclose(
        saved_data["displacement"],
        measurements["displacement"]
    )
