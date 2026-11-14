
import numpy as np
import pandas as pd

from scipy.optimize import least_squares
from scipy.integrate import solve_ivp


class ParameterEstimator:
    """
    Estimates unknown spring-mass parameters using
    observed force and displacement measurements.
    """

    def __init__(self, observations):
        self.time = observations["time"].to_numpy()
        self.force = observations["force"].to_numpy()
        self.displacement = observations["displacement"].to_numpy()

    def predict(self, parameters):
        mass, damping, stiffness = parameters

        def dynamics(t, state):
            x, velocity = state
            force = np.interp(t, self.time, self.force)

            acceleration = (
                force - damping * velocity - stiffness * x
            ) / mass

            return [velocity, acceleration]

        solution = solve_ivp(
            dynamics,
            (self.time[0], self.time[-1]),
            [self.displacement[0], 0.0],
            t_eval=self.time,
            method="RK45",
            rtol=1e-10,
            atol=1e-12
        )

        if not solution.success:
            raise RuntimeError(solution.message)

        return solution.y[0]

    def estimate(self):

        def residuals(parameters):
            predicted = self.predict(parameters)
            return predicted - self.displacement

        result = least_squares(
            residuals,
            x0=[1.5, 1.0, 15.0],
            bounds=(
                [0.1, 0.01, 0.1],
                [20.0, 20.0, 200.0]
            ),
            method="trf",
            jac="3-point",
            diff_step=1e-3,
            x_scale="jac",
            ftol=1e-10,
            xtol=1e-10,
            gtol=1e-10,
            max_nfev=1000
        )

        mass, damping, stiffness = result.x

        return {
            "mass": mass,
            "damping": damping,
            "stiffness": stiffness,
            "residual_error": np.sqrt(np.mean(result.fun ** 2)),
            "success": result.success,
            "message": result.message,
            "evaluations": result.nfev,
            "optimality": result.optimality
        }


if __name__ == "__main__":

    observations = pd.read_csv(
        "research_results/spring_mass_observations.csv"
    )

    estimator = ParameterEstimator(observations)
    result = estimator.estimate()

    print("\nOMNIS-Reason: Parameter estimation")
    print("----------------------------------")
    print(f"Mass estimate:       {result['mass']:.4f} kg")
    print(f"Damping estimate:    {result['damping']:.4f} Ns/m")
    print(f"Stiffness estimate:  {result['stiffness']:.4f} N/m")
    print(f"Residual RMSE:       {result['residual_error']:.8f}")
    print(f"Optimisation success: {result['success']}")
    print(f"Optimiser message:   {result['message']}")
    print(f"Function evaluations: {result['evaluations']}")
    print(f"Optimality:          {result['optimality']:.8e}")
