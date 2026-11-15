
import numpy as np
import pandas as pd

from core.parameter_estimator import ParameterEstimator


GROUND_TRUTH = {
    "mass": 2.0,
    "damping": 0.8,
    "stiffness": 20.0
}


def evaluate_experiment(name, filepath):

    observations = pd.read_csv(filepath)

    estimator = ParameterEstimator(observations)
    result = estimator.estimate()

    force_rms = np.sqrt(
        np.mean(observations["force"].to_numpy() ** 2)
    )

    correlation = result["parameter_correlation"]

    parameter_errors = {}

    for parameter, actual in GROUND_TRUTH.items():

        estimated = result[parameter]

        percentage_error = (
            abs(estimated - actual) / abs(actual)
        ) * 100

        parameter_errors[parameter] = percentage_error

    return {
        "name": name,
        "result": result,
        "force_rms": force_rms,
        "parameter_errors": parameter_errors,
        "correlation": correlation
    }


def main():

    print("\nOMNIS — Experiment Comparison")
    print("=============================")

    experiments = [
        (
            "Experiment A — Baseline",
            "research_results/spring_mass_observations.csv"
        ),
        (
            "Experiment B — Multi-frequency",
            "research_results/spring_mass_experiment_b_observations.csv"
        )
    ]

    results = []

    for name, filepath in experiments:

        evaluation = evaluate_experiment(name, filepath)
        results.append(evaluation)

        result = evaluation["result"]

        print(f"\n{name}")
        print("-" * len(name))

        print(f"Force RMS: {evaluation['force_rms']:.8f}")

        print(f"Mass: {result['mass']:.6f} kg")
        print(f"Damping: {result['damping']:.6f} Ns/m")
        print(f"Stiffness: {result['stiffness']:.6f} N/m")

        print(
            f"Residual RMSE: "
            f"{result['residual_error']:.8f}"
        )

        print(
            f"Condition number: "
            f"{result['condition_number']:.6f}"
        )

        print("\nParameter percentage errors:")

        for parameter, error in evaluation["parameter_errors"].items():
            print(f"{parameter}: {error:.6f}%")

        print("\nCorrelation matrix:")

        correlation_df = pd.DataFrame(
            evaluation["correlation"],
            index=["Mass", "Damping", "Stiffness"],
            columns=["Mass", "Damping", "Stiffness"]
        )

        print(correlation_df.round(4))

    # -----------------------------------------
    # Final comparison
    # -----------------------------------------

    print("\nOMNIS — Comparative Summary")
    print("============================")

    print(
        f"{'Metric':<28}"
        f"{'Experiment A':>17}"
        f"{'Experiment B':>17}"
    )

    print("-" * 62)

    metrics = [
        ("Force RMS", "force_rms"),
        ("Residual RMSE", "residual_error"),
        ("Condition number", "condition_number")
    ]

    for label, key in metrics:

        value_a = (
            results[0]["result"][key]
            if key != "force_rms"
            else results[0][key]
        )

        value_b = (
            results[1]["result"][key]
            if key != "force_rms"
            else results[1][key]
        )

        print(
            f"{label:<28}"
            f"{value_a:>17.8f}"
            f"{value_b:>17.8f}"
        )

    print("\nComparison completed.")


if __name__ == "__main__":
    main()
