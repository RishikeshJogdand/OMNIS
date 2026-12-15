from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.stattools import acf


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATASET = PROJECT_ROOT / "research_results/spring_mass_observations.csv"


def predict(time, force, parameters, initial_displacement, initial_velocity):
    mass, damping, stiffness = parameters

    def dynamics(t, state):
        displacement, velocity = state
        applied_force = np.interp(t, time, force)

        acceleration = (
            applied_force
            - damping * velocity
            - stiffness * displacement
        ) / mass

        return [velocity, acceleration]

    solution = solve_ivp(
        dynamics,
        (time[0], time[-1]),
        [initial_displacement, initial_velocity],
        t_eval=time,
        method="RK45",
        rtol=1e-10,
        atol=1e-12,
    )

    if not solution.success:
        raise RuntimeError(solution.message)

    return solution.y[0]


def fit_model(time, force, displacement, estimate_initial_velocity):
    def residuals(parameters):
        physical_parameters = parameters[:3]
        initial_velocity = parameters[3] if estimate_initial_velocity else 0.0

        predicted = predict(
            time,
            force,
            physical_parameters,
            displacement[0],
            initial_velocity,
        )

        return predicted - displacement

    if estimate_initial_velocity:
        initial_guess = [1.5, 1.0, 15.0, 0.0]
        lower_bounds = [0.1, 0.01, 0.1, -np.inf]
        upper_bounds = [20.0, 20.0, 200.0, np.inf]
    else:
        initial_guess = [1.5, 1.0, 15.0]
        lower_bounds = [0.1, 0.01, 0.1]
        upper_bounds = [20.0, 20.0, 200.0]

    result = least_squares(
        residuals,
        x0=initial_guess,
        bounds=(lower_bounds, upper_bounds),
        method="trf",
        jac="3-point",
        diff_step=1e-3,
        x_scale="jac",
        ftol=1e-10,
        xtol=1e-10,
        gtol=1e-10,
        max_nfev=1000,
    )

    if not result.success:
        raise RuntimeError(result.message)

    fitted_residuals = result.fun

    return {
        "mass": result.x[0],
        "damping": result.x[1],
        "stiffness": result.x[2],
        "initial_velocity": result.x[3] if estimate_initial_velocity else 0.0,
        "rmse": float(np.sqrt(np.mean(fitted_residuals ** 2))),
        "lag1_acf": float(acf(fitted_residuals, nlags=1, fft=True)[1]),
        "residuals": fitted_residuals,
        "evaluations": result.nfev,
    }


def main():
    if not DATASET.exists():
        raise FileNotFoundError(f"Dataset not found: {DATASET}")

    observations = pd.read_csv(DATASET)

    time = observations["time"].to_numpy()
    force = observations["force"].to_numpy()
    displacement = observations["displacement"].to_numpy()

    baseline = fit_model(
        time, force, displacement,
        estimate_initial_velocity=False,
    )

    experimental = fit_model(
        time, force, displacement,
        estimate_initial_velocity=True,
    )

    print("\nOMNIS - Initial Velocity Sensitivity Experiment")
    print("=" * 55)

    for name, result, parameter_count in [
        ("Baseline: velocity fixed at zero", baseline, 3),
        ("Experimental: velocity estimated", experimental, 4),
    ]:
        print(f"\n{name}")
        print("-" * len(name))
        print(f"Mass: {result['mass']:.8f} kg")
        print(f"Damping: {result['damping']:.8f} Ns/m")
        print(f"Stiffness: {result['stiffness']:.8f} N/m")
        print(f"Initial velocity: {result['initial_velocity']:.8f} m/s")
        print(f"Residual RMSE: {result['rmse']:.10f} m")
        print(f"Lag-1 autocorrelation: {result['lag1_acf']:.6f}")
        print(f"Function evaluations: {result['evaluations']}")

        diagnostics = acorr_ljungbox(
            result["residuals"],
            lags=[5, 10, 20, 30],
            model_df=parameter_count,
            return_df=True,
        )

        print("\nLjung-Box diagnostics:")
        print(diagnostics.to_string())

    print("\nComparison")
    print("-" * 55)
    print(
        "RMSE change (%): "
        f"{(experimental['rmse'] - baseline['rmse']) / baseline['rmse'] * 100:.4f}%"
    )
    print(
        "Lag-1 ACF change: "
        f"{experimental['lag1_acf'] - baseline['lag1_acf']:.6f}"
    )

    print(
        "\nInterpretation caution: Both fits use the same observations. "
        "The extra parameter may improve in-sample fit without improving "
        "independent predictive performance."
    )


if __name__ == "__main__":
    main()
