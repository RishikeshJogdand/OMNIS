
import numpy as np
import pandas as pd

from domains.physics.simulator import SpringMassSystem
from domains.physics.observer import PhysicsObserver
from core.parameter_estimator import ParameterEstimator


# ---------------------------------------------
# Experiment configuration
# ---------------------------------------------

TRIAL_SEEDS = range(100, 120)

GROUND_TRUTH = {
    "mass": 2.0,
    "damping": 0.8,
    "stiffness": 20.0
}

EXPERIMENTS = {
    "A": {
        "name": "Baseline",
        "force_components": [
            (1.0, 0.5),
            (0.5, 1.3)
        ]
    },
    "B": {
        "name": "Multi-frequency",
        "force_components": [
            (0.56, 0.2),
            (0.56, 0.45),
            (0.56, 0.9),
            (0.56, 1.5)
        ]
    }
}


def generate_clean_measurements(force_components):

    system = SpringMassSystem(
        mass=2.0,
        damping=0.8,
        stiffness=20.0,
        force_components=force_components
    )

    return system.simulate(
        duration=10.0,
        sample_rate=100
    )


def run_trial(experiment_id, measurements, seed):

    observer = PhysicsObserver(
        noise_std=0.0005,
        seed=seed
    )

    observations = observer.collect(measurements)

    estimator = ParameterEstimator(observations)

    result = estimator.estimate()

    record = {
        "experiment": experiment_id,
        "seed": seed,
        "condition_number": result["condition_number"],
        "residual_rmse": result["residual_error"],
        "optimisation_success": result["success"]
    }

    for parameter, actual in GROUND_TRUTH.items():

        estimated = result[parameter]

        signed_error = (
            (estimated - actual) / actual
        ) * 100

        interval = result["confidence_intervals"][parameter]

        record[f"{parameter}_estimate"] = estimated

        record[f"{parameter}_signed_pct_error"] = signed_error

        record[f"{parameter}_abs_pct_error"] = abs(
            signed_error
        )

        record[f"{parameter}_ci_covered"] = (
            interval["lower"] <= actual <= interval["upper"]
        )

    return record


def main():

    print("\nOMNIS — Repeated Experiment Robustness")
    print("======================================")

    print("Number of paired trials:", len(TRIAL_SEEDS))

    # Generate deterministic, noise-free measurements.
    # The same physical system is used for both experiments.

    clean_measurements = {}

    for experiment_id, config in EXPERIMENTS.items():

        clean_measurements[experiment_id] = (
            generate_clean_measurements(
                config["force_components"]
            )
        )

    records = []

    # -----------------------------------------
    # Run paired experiments
    # -----------------------------------------

    for seed in TRIAL_SEEDS:

        print(f"\nRunning paired trial with seed {seed}...")

        for experiment_id in ["A", "B"]:

            record = run_trial(
                experiment_id,
                clean_measurements[experiment_id],
                seed
            )

            records.append(record)

    trials = pd.DataFrame(records)

    # -----------------------------------------
    # Save individual trial results
    # -----------------------------------------

    output_path = (
        "research_results/"
        "robustness_trials.csv"
    )

    trials.to_csv(output_path, index=False)

    print("\nIndividual trial results saved to:")
    print(output_path)

    # -----------------------------------------
    # Aggregate results
    # -----------------------------------------

    print("\nOMNIS — Robustness Summary")
    print("==========================")

    for experiment_id in ["A", "B"]:

        subset = trials[
            trials["experiment"] == experiment_id
        ]

        print(
            f"\nExperiment {experiment_id}: "
            f"{EXPERIMENTS[experiment_id]['name']}"
        )

        print("-" * 48)

        print(
            f"Successful trials: "
            f"{subset['optimisation_success'].sum()}"
            f"/{len(subset)}"
        )

        print(
            f"Mean condition number: "
            f"{subset['condition_number'].mean():.6f}"
        )

        print(
            f"Mean residual RMSE: "
            f"{subset['residual_rmse'].mean():.8f}"
        )

        print("\nParameter error statistics:")

        for parameter in GROUND_TRUTH:

            mean_error = subset[
                f"{parameter}_abs_pct_error"
            ].mean()

            error_std = subset[
                f"{parameter}_signed_pct_error"
            ].std(ddof=1)

            coverage = subset[
                f"{parameter}_ci_covered"
            ].mean() * 100

            print(
                f"{parameter}: "
                f"Mean absolute error = {mean_error:.6f}%, "
                f"Error SD = {error_std:.6f}%, "
                f"CI coverage = {coverage:.1f}%"
            )

    # -----------------------------------------
    # Paired comparison
    # -----------------------------------------

    trials["mean_parameter_error"] = trials[
        [
            "mass_abs_pct_error",
            "damping_abs_pct_error",
            "stiffness_abs_pct_error"
        ]
    ].mean(axis=1)

    paired = trials.pivot(
        index="seed",
        columns="experiment",
        values="mean_parameter_error"
    )

    b_wins = (paired["B"] < paired["A"]).sum()
    a_wins = (paired["A"] < paired["B"]).sum()
    ties = (paired["A"] == paired["B"]).sum()

    print("\nPaired Comparison")
    print("-----------------")

    print(f"Experiment B wins: {b_wins}/{len(paired)}")
    print(f"Experiment A wins: {a_wins}/{len(paired)}")
    print(f"Ties: {ties}/{len(paired)}")

    print("\nOMNIS robustness analysis completed.")


if __name__ == "__main__":
    main()
