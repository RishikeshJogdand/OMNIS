
import numpy as np
import pandas as pd

from domains.physics.simulator import SpringMassSystem
from core.parameter_estimator import ParameterEstimator
from core.validator import SystemValidator


# Experiment A: Estimate parameters from training observations
training_data = pd.read_csv(
    "research_results/spring_mass_observations.csv"
)

estimator = ParameterEstimator(training_data)
estimated_parameters = estimator.estimate()

print("Estimated parameters:", estimated_parameters)


# Experiment B: Generate a separate test experiment
# Different frequencies and a different initial condition.
test_time = np.linspace(0, 10, 1001)

test_system = SpringMassSystem()

def new_force(t):
    return (
        0.8 * np.sin(2 * np.pi * 0.7 * t)
        + 0.3 * np.sin(2 * np.pi * 1.1 * t)
    )

def test_dynamics(t, state):
    x, velocity = state

    acceleration = (
        new_force(t)
        - test_system._damping * velocity
        - test_system._stiffness * x
    ) / test_system._mass

    return [velocity, acceleration]


from scipy.integrate import solve_ivp

test_solution = solve_ivp(
    test_dynamics,
    (0, 10),
    [0.02, 0.0],
    t_eval=test_time,
    method="RK45",
    rtol=1e-10,
    atol=1e-12
)

if not test_solution.success:
    raise RuntimeError(test_solution.message)

true_displacement = test_solution.y[0]

# Add independent measurement noise
rng = np.random.default_rng(123)
observed_displacement = (
    true_displacement + rng.normal(0, 0.0005, len(test_time))
)

test_force = np.array([new_force(t) for t in test_time])


# Validate using only estimated parameters
validator = SystemValidator(estimated_parameters)

predicted_displacement = validator.predict(
    test_time,
    test_force,
    [0.02, 0.0]
)

metrics = validator.evaluate(
    predicted_displacement,
    observed_displacement
)

print("\nOMNIS-Validate: Independent test results")
print("-----------------------------------------")
print(f"Test observations: {len(test_time)}")
print(f"Prediction RMSE:   {metrics['rmse']:.8f} metres")
print(f"Prediction MAE:    {metrics['mae']:.8f} metres")

