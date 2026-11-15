
import numpy as np
import pandas as pd

from scipy.optimize import least_squares
from scipy.integrate import solve_ivp


class ParameterEstimator:
    """
    Estimates unknown spring-mass parameters using
    observed force and displacement measurements.

    Includes:
    - Parameter estimation
    - Uncertainty analysis
    - Parameter identifiability diagnostics
    - Parameter correlation analysis
    """

    def __init__(self, observations):
        self.time = observations["time"].to_numpy()
        self.force = observations["force"].to_numpy()
        self.displacement = observations["displacement"].to_numpy()

    def predict(self, parameters):
        mass, damping, stiffness = parameters

        def dynamics(t, state):
            x, velocity = state

            force = np.interp(
                t,
                self.time,
                self.force
            )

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

        if not result.success:
            raise RuntimeError(
                f"Parameter estimation failed: {result.message}"
            )

        mass, damping, stiffness = result.x

        parameter_names = [
            "mass",
            "damping",
            "stiffness"
        ]

        parameter_values = np.array([
            mass,
            damping,
            stiffness
        ])

        jacobian = result.jac

        # -----------------------------------------
        # 1. Uncertainty Analysis
        # -----------------------------------------

        number_of_observations = len(result.fun)
        number_of_parameters = len(result.x)

        degrees_of_freedom = (
            number_of_observations - number_of_parameters
        )

        if degrees_of_freedom <= 0:
            raise ValueError(
                "Not enough observations to estimate uncertainty."
            )

        residual_variance = (
            2 * result.cost / degrees_of_freedom
        )

        covariance = (
            residual_variance
            * np.linalg.pinv(jacobian.T @ jacobian)
        )

        standard_errors = np.sqrt(
            np.maximum(np.diag(covariance), 0)
        )

        confidence_intervals = {}

        for index, name in enumerate(parameter_names):

            margin = 1.96 * standard_errors[index]

            confidence_intervals[name] = {
                "lower": parameter_values[index] - margin,
                "upper": parameter_values[index] + margin
            }

        # -----------------------------------------
        # 2. Parameter Identifiability Analysis
        # -----------------------------------------

        # Scale Jacobian columns by parameter values
        # to examine relative parameter sensitivity.

        scaled_jacobian = jacobian * parameter_values

        singular_values = np.linalg.svd(
            scaled_jacobian,
            compute_uv=False
        )

        if singular_values[-1] > 0:
            condition_number = (
                singular_values[0] / singular_values[-1]
            )
        else:
            condition_number = np.inf

        # -----------------------------------------
        # 3. Parameter Correlation Analysis
        # -----------------------------------------

        standard_error_matrix = np.outer(
            standard_errors,
            standard_errors
        )

        parameter_correlation = np.divide(
            covariance,
            standard_error_matrix,
            out=np.zeros_like(covariance),
            where=standard_error_matrix > 0
        )

        # -----------------------------------------
        # Return all research results
        # -----------------------------------------

        return {
            "mass": mass,
            "damping": damping,
            "stiffness": stiffness,

            "residual_error": np.sqrt(
                np.mean(result.fun ** 2)
            ),

            "standard_errors": dict(
                zip(parameter_names, standard_errors)
            ),

            "confidence_intervals": confidence_intervals,

            "singular_values": singular_values,

            "condition_number": condition_number,

            "parameter_correlation": parameter_correlation,

            "success": result.success,
            "message": result.message,
            "evaluations": result.nfev,
            "optimality": result.optimality
        }


# =============================================
# OMNIS: Research Experiment Runner
# =============================================

if __name__ == "__main__":

    observations = pd.read_csv(
        "research_results/spring_mass_observations.csv"
    )

    estimator = ParameterEstimator(observations)

    result = estimator.estimate()

    print("\nOMNIS Parameter Estimation")
    print("--------------------------")

    print(f"Mass:       {result['mass']:.6f} kg")
    print(f"Damping:    {result['damping']:.6f} Ns/m")
    print(f"Stiffness:  {result['stiffness']:.6f} N/m")

    print(
        f"Residual RMSE: "
        f"{result['residual_error']:.8f}"
    )

    print(f"Optimisation success: {result['success']}")
    print(f"Function evaluations: {result['evaluations']}")

    # Uncertainty results

    print("\nOMNIS Uncertainty Analysis")
    print("--------------------------")

    for name, interval in result["confidence_intervals"].items():

        error = result["standard_errors"][name]

        print(
            f"{name}: "
            f"SE = {error:.8f}, "
            f"Approx. 95% CI = "
            f"[{interval['lower']:.6f}, "
            f"{interval['upper']:.6f}]"
        )

    # Identifiability results

    print("\nOMNIS Parameter Identifiability")
    print("--------------------------------")

    print(
        "Scaled Jacobian singular values:",
        np.array2string(
            result["singular_values"],
            precision=8
        )
    )

    print(
        f"Condition number: "
        f"{result['condition_number']:.6f}"
    )

    # Parameter correlation results

    print("\nOMNIS Parameter Correlation Matrix")
    print("----------------------------------")

    correlation_df = pd.DataFrame(
        result["parameter_correlation"],
        index=["Mass", "Damping", "Stiffness"],
        columns=["Mass", "Damping", "Stiffness"]
    )

    print(correlation_df.round(4))
