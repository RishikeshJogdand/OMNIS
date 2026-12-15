from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

from core.parameter_estimator import ParameterEstimator
from core.validator import SystemValidator


# Explicit benchmark parameters.
# These are known only to the synthetic data generator,
# not supplied to the parameter estimator.
GROUND_TRUTH = {
    "mass": 2.0,
    "damping": 0.8,
    "stiffness": 20.0,
}


def generate_test_experiment():
    """Generate a separate synthetic test experiment."""

    test_time = np.linspace(0.0, 10.0, 1001)

    def new_force(t):
        return (
            0.8 * np.sin(2 * np.pi * 0.7 * t)
            + 0.3 * np.sin(2 * np.pi * 1.1 * t)
        )

    def test_dynamics(t, state):
        displacement, velocity = state

        acceleration = (
            new_force(t)
            - GROUND_TRUTH["damping"] * velocity
            - GROUND_TRUTH["stiffness"] * displacement
        ) / GROUND_TRUTH["mass"]

        return [velocity, acceleration]

    initial_state = [0.02, 0.0]

    solution = solve_ivp(
        test_dynamics,
        (test_time[0], test_time[-1]),
        initial_state,
        t_eval=test_time,
        method="RK45",
        rtol=1e-10,
        atol=1e-12,
    )

    if not solution.success:
        raise RuntimeError(
            f"Test experiment simulation failed: {solution.message}"
        )

    true_displacement = solution.y[0]

    rng = np.random.default_rng(123)
    observed_displacement = (
        true_displacement
        + rng.normal(0.0, 0.0005, len(test_time))
    )

    test_force = new_force(test_time)

    return test_time, test_force, observed_displacement, initial_state


def main():
    training_path = Path(
        "research_results/spring_mass_observations.csv"
    )

    if not training_path.exists():
        raise FileNotFoundError(
            f"Training observations not found: {training_path}. "
            "Run collect_data.py first."
        )

    training_data = pd.read_csv(training_path)

    estimator = ParameterEstimator(training_data)
    estimated_parameters = estimator.estimate()

    print("\nEstimated parameters:")
    for parameter in ("mass", "damping", "stiffness"):
        print(
            f"{parameter}: "
            f"{estimated_parameters[parameter]:.6f}"
        )

    (
        test_time,
        test_force,
        observed_displacement,
        initial_state,
    ) = generate_test_experiment()

    validator = SystemValidator(estimated_parameters)

    predicted_displacement = validator.predict(
        test_time,
        test_force,
        initial_state,
    )

    metrics = validator.evaluate(
        predicted_displacement,
        observed_displacement,
    )

    print("\nOMNIS-Validate: Synthetic test results")
    print("---------------------------------------")
    print("Test observations:", len(test_time))
    print(
        f"Prediction RMSE: {metrics['rmse']:.8f} metres"
    )
    print(
        f"Prediction MAE:  {metrics['mae']:.8f} metres"
    )

    print("\nValidation scope:")
    print("- Different excitation frequencies")
    print("- Different initial displacement")
    print("- Independent measurement-noise seed")
    print("- Same underlying synthetic benchmark parameters")


if __name__ == "__main__":
    main()
