
from pathlib import Path

import numpy as np
import pandas as pd

from core.parameter_estimator import ParameterEstimator
from domains.physics.simulator import SpringMassSystem
from domains.physics.observer import PhysicsObserver


ROOT = Path(__file__).resolve().parents[2]

OUTPUT = (
    ROOT
    / "research_results"
    / "repeated_decomposition.csv"
)

TRIALS = 20
SEEDS = range(100, 100 + TRIALS)
NOISE_STD = 0.0005

TRUE_PARAMETERS = {
    "mass": 2.0,
    "damping": 0.8,
    "stiffness": 20.0,
}


def lag1_autocorrelation(values):
    values = np.asarray(values, dtype=float)

    if (
        np.std(values[:-1]) == 0
        or np.std(values[1:]) == 0
    ):
        return float("nan")

    return float(
        np.corrcoef(values[:-1], values[1:])[0, 1]
    )


def main():
    print("\nOMNIS - Repeated Residual Decomposition")
    print("=" * 60)

    system = SpringMassSystem()

    clean = system.simulate(
        duration=10.0,
        sample_rate=100,
    )

    true_displacement = np.asarray(
        clean["displacement"],
        dtype=float,
    )

    records = []

    for trial, seed in enumerate(SEEDS, start=1):

        print(f"\nTrial {trial}/{TRIALS} | Seed: {seed}")

        observer = PhysicsObserver(
            noise_std=NOISE_STD,
            seed=seed,
        )

        observations = observer.collect(clean)

        estimator = ParameterEstimator(observations)
        result = estimator.estimate()

        if not result["success"]:
            print("Estimator did not converge. Skipping trial.")
            continue

        parameters = [
            result["mass"],
            result["damping"],
            result["stiffness"],
        ]

        predicted = np.asarray(
            estimator.predict(parameters),
            dtype=float,
        )

        measured = observations[
            "displacement"
        ].to_numpy()

        noise = measured - true_displacement

        discrepancy = true_displacement - predicted

        residual = measured - predicted

        if not np.allclose(
            residual,
            noise + discrepancy,
            rtol=1e-10,
            atol=1e-12,
        ):
            raise RuntimeError(
                f"Decomposition identity failed for seed {seed}"
            )

        record = {
            "trial": trial,
            "seed": seed,

            "mass": result["mass"],
            "damping": result["damping"],
            "stiffness": result["stiffness"],

            "mass_error_pct": (
                abs(result["mass"] - TRUE_PARAMETERS["mass"])
                / TRUE_PARAMETERS["mass"] * 100
            ),

            "damping_error_pct": (
                abs(result["damping"] - TRUE_PARAMETERS["damping"])
                / TRUE_PARAMETERS["damping"] * 100
            ),

            "stiffness_error_pct": (
                abs(result["stiffness"] - TRUE_PARAMETERS["stiffness"])
                / TRUE_PARAMETERS["stiffness"] * 100
            ),

            "noise_rmse": float(
                np.sqrt(np.mean(noise ** 2))
            ),

            "discrepancy_rmse": float(
                np.sqrt(np.mean(discrepancy ** 2))
            ),

            "residual_rmse": float(
                np.sqrt(np.mean(residual ** 2))
            ),

            "discrepancy_lag1_acf": lag1_autocorrelation(
                discrepancy
            ),

            "residual_lag1_acf": lag1_autocorrelation(
                residual
            ),

            "condition_number": result["condition_number"],

            "success": result["success"],
        }

        records.append(record)

        print(
            f"Discrepancy RMSE: "
            f"{record['discrepancy_rmse']:.10f} m"
        )

        print(
            f"Discrepancy lag-1 ACF: "
            f"{record['discrepancy_lag1_acf']:.6f}"
        )

    if not records:
        raise RuntimeError("No successful trials.")

    results = pd.DataFrame(records)

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    results.to_csv(OUTPUT, index=False)

    print("\nREPEATED TRIAL SUMMARY")
    print("=" * 60)

    print(
        f"Successful trials: "
        f"{len(results)}/{TRIALS}"
    )

    metrics = [
        "mass_error_pct",
        "damping_error_pct",
        "stiffness_error_pct",
        "noise_rmse",
        "discrepancy_rmse",
        "residual_rmse",
        "discrepancy_lag1_acf",
        "residual_lag1_acf",
    ]

    print("\nMean and standard deviation across trials:")

    print(
        results[metrics]
        .agg(["mean", "std"])
        .T
        .to_string()
    )

    print(f"\nDetailed results saved to: {OUTPUT}")

    print(
        "\nNote: These are synthetic, in-sample diagnostics. "
        "They do not establish real-world generalization."
    )


if __name__ == "__main__":
    main()
