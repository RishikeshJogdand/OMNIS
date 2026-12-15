
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

from domains.physics.simulator import SpringMassSystem
from domains.physics.observer import PhysicsObserver


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "research_results" / "known_initial_state_test.csv"

TRIALS = 20
SEEDS = range(100, 100 + TRIALS)

TRUE_PARAMETERS = np.array([2.0, 0.8, 20.0])


def predict(time, force, parameters, initial_displacement):
    mass, damping, stiffness = parameters

    def dynamics(t, state):
        x, velocity = state
        applied_force = np.interp(t, time, force)

        acceleration = (
            applied_force - damping * velocity - stiffness * x
        ) / mass

        return [velocity, acceleration]

    solution = solve_ivp(
        dynamics,
        (time[0], time[-1]),
        [initial_displacement, 0.0],
        t_eval=time,
        method="RK45",
        rtol=1e-10,
        atol=1e-12,
    )

    if not solution.success:
        raise RuntimeError(solution.message)

    return solution.y[0]


def fit_model(time, force, measured, initial_displacement):
    def residuals(parameters):
        predicted = predict(
            time,
            force,
            parameters,
            initial_displacement,
        )
        return predicted - measured

    result = least_squares(
        residuals,
        x0=[1.5, 1.0, 15.0],
        bounds=(
            [0.1, 0.01, 0.1],
            [20.0, 20.0, 200.0],
        ),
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

    return result


def rmse(values):
    return float(np.sqrt(np.mean(np.asarray(values) ** 2)))


def lag1_acf(values):
    values = np.asarray(values, dtype=float)

    if np.std(values[:-1]) == 0 or np.std(values[1:]) == 0:
        return float("nan")

    return float(np.corrcoef(values[:-1], values[1:])[0, 1])


def main():
    print("\nOMNIS - Known Initial State Experiment")
    print("=" * 65)

    system = SpringMassSystem()
    clean = system.simulate(duration=10.0, sample_rate=100)

    time = np.asarray(clean["time"], dtype=float)
    force = np.asarray(clean["force"], dtype=float)
    true_displacement = np.asarray(
        clean["displacement"], dtype=float
    )

    records = []

    for trial, seed in enumerate(SEEDS, start=1):
        print(f"\nTrial {trial}/{TRIALS} | Seed: {seed}")

        observer = PhysicsObserver(
            noise_std=0.0005,
            seed=seed,
        )

        observations = observer.collect(clean)
        measured = observations["displacement"].to_numpy()

        # A: Existing initialization uses first noisy observation.
        initial_a = float(measured[0])

        # B: Controlled initialization uses known simulator value.
        initial_b = 0.0

        result_a = fit_model(time, force, measured, initial_a)
        result_b = fit_model(time, force, measured, initial_b)

        predicted_a = predict(
            time, force, result_a.x, initial_a
        )

        predicted_b = predict(
            time, force, result_b.x, initial_b
        )

        error_a = predicted_a - true_displacement
        error_b = predicted_b - true_displacement

        record = {
            "trial": trial,
            "seed": seed,

            "A_mass": result_a.x[0],
            "A_damping": result_a.x[1],
            "A_stiffness": result_a.x[2],
            "A_fit_rmse": rmse(predicted_a - measured),
            "A_true_prediction_rmse": rmse(error_a),
            "A_prediction_lag1_acf": lag1_acf(error_a),

            "B_mass": result_b.x[0],
            "B_damping": result_b.x[1],
            "B_stiffness": result_b.x[2],
            "B_fit_rmse": rmse(predicted_b - measured),
            "B_true_prediction_rmse": rmse(error_b),
            "B_prediction_lag1_acf": lag1_acf(error_b),

            "A_mass_error_pct": abs(
                result_a.x[0] - TRUE_PARAMETERS[0]
            ) / TRUE_PARAMETERS[0] * 100,

            "B_mass_error_pct": abs(
                result_b.x[0] - TRUE_PARAMETERS[0]
            ) / TRUE_PARAMETERS[0] * 100,

            "A_damping_error_pct": abs(
                result_a.x[1] - TRUE_PARAMETERS[1]
            ) / TRUE_PARAMETERS[1] * 100,

            "B_damping_error_pct": abs(
                result_b.x[1] - TRUE_PARAMETERS[1]
            ) / TRUE_PARAMETERS[1] * 100,

            "A_stiffness_error_pct": abs(
                result_a.x[2] - TRUE_PARAMETERS[2]
            ) / TRUE_PARAMETERS[2] * 100,

            "B_stiffness_error_pct": abs(
                result_b.x[2] - TRUE_PARAMETERS[2]
            ) / TRUE_PARAMETERS[2] * 100,
        }

        records.append(record)

        print(
            f"A parameter estimates: "
            f"m={result_a.x[0]:.6f}, "
            f"c={result_a.x[1]:.6f}, "
            f"k={result_a.x[2]:.6f}"
        )

        print(
            f"B parameter estimates: "
            f"m={result_b.x[0]:.6f}, "
            f"c={result_b.x[1]:.6f}, "
            f"k={result_b.x[2]:.6f}"
        )

        print(
            f"A true prediction RMSE: "
            f"{record['A_true_prediction_rmse']:.10f} m"
        )

        print(
            f"B true prediction RMSE: "
            f"{record['B_true_prediction_rmse']:.10f} m"
        )

    results = pd.DataFrame(records)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUTPUT, index=False)

    summary_columns = [
        "A_mass_error_pct",
        "B_mass_error_pct",
        "A_damping_error_pct",
        "B_damping_error_pct",
        "A_stiffness_error_pct",
        "B_stiffness_error_pct",
        "A_fit_rmse",
        "B_fit_rmse",
        "A_true_prediction_rmse",
        "B_true_prediction_rmse",
        "A_prediction_lag1_acf",
        "B_prediction_lag1_acf",
    ]

    print("\nSUMMARY: MEAN ACROSS TRIALS")
    print("=" * 65)
    print(results[summary_columns].mean().to_string())

    print("\nSUMMARY: STANDARD DEVIATION")
    print("=" * 65)
    print(results[summary_columns].std().to_string())

    print(f"\nSuccessful trials: {len(results)}/{TRIALS}")
    print(f"Results saved to: {OUTPUT}")

    print(
        "\nResearch limitation: Both conditions use the same "
        "synthetic system and in-sample force measurements. "
        "This experiment isolates the initial displacement "
        "assumption, not real-world generalization."
    )


if __name__ == "__main__":
    main()
