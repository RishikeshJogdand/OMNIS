
from pathlib import Path

import numpy as np
import pandas as pd

from scipy.stats import pearsonr
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.stattools import acf

from core.parameter_estimator import ParameterEstimator
from domains.physics.simulator import SpringMassSystem
from domains.physics.observer import PhysicsObserver


# --------------------------------------------------
# Configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATASET = (
    PROJECT_ROOT
    / "research_results"
    / "spring_mass_observations.csv"
)

EXPECTED_NOISE_STD = 0.0005
OBSERVER_SEED = 42

LJUNG_BOX_LAGS = [5, 10, 20, 30]
ESTIMATED_PARAMETER_COUNT = 3


# --------------------------------------------------
# Dataset verification
# --------------------------------------------------

def verify_dataset(saved, regenerated):
    required_columns = ["time", "force", "displacement"]

    missing = [
        column for column in required_columns
        if column not in saved.columns
    ]

    if missing:
        raise ValueError(
            f"Dataset is missing columns: {missing}"
        )

    for column in required_columns:
        saved_values = saved[column].to_numpy(dtype=float)
        regenerated_values = np.asarray(
            regenerated[column],
            dtype=float,
        )

        if len(saved_values) != len(regenerated_values):
            raise ValueError(
                f"Length mismatch in column: {column}"
            )

        if not np.allclose(
            saved_values,
            regenerated_values,
            rtol=0,
            atol=1e-12,
        ):
            raise RuntimeError(
                f"Dataset reproduction failed for column: {column}. "
                "Check simulator settings, observer seed, and data version."
            )

    print("Dataset reproduction: VERIFIED")


# --------------------------------------------------
# Statistical reporting
# --------------------------------------------------

def report_statistics(name, values, model_df=0):
    values = np.asarray(values, dtype=float)

    if values.ndim != 1 or len(values) < 31:
        raise ValueError(
            f"Insufficient or invalid data for analysis: {name}"
        )

    if not np.all(np.isfinite(values)):
        raise ValueError(
            f"Non-finite values found in: {name}"
        )

    standard_deviation = np.std(values, ddof=1)
    rmse = np.sqrt(np.mean(values ** 2))

    autocorrelation = acf(
        values,
        nlags=1,
        fft=True,
    )[1]

    print(f"\n{name}")
    print("-" * len(name))

    print(f"Observations: {len(values)}")
    print(f"Mean: {np.mean(values):.10f} m")
    print(f"Standard deviation: {standard_deviation:.10f} m")
    print(f"RMSE: {rmse:.10f} m")
    print(f"Lag-1 autocorrelation: {autocorrelation:.6f}")

    valid_lags = [
        lag for lag in LJUNG_BOX_LAGS
        if lag > model_df and lag < len(values)
    ]

    diagnostics = acorr_ljungbox(
        values,
        lags=valid_lags,
        model_df=model_df,
        return_df=True,
    )

    print("\nLjung-Box diagnostics:")
    print(diagnostics.to_string())

    return {
        "mean": float(np.mean(values)),
        "std": float(standard_deviation),
        "rmse": float(rmse),
        "lag1_acf": float(autocorrelation),
        "ljung_box": diagnostics,
    }


# --------------------------------------------------
# Main experiment
# --------------------------------------------------

def main():

    print("\nOMNIS - Measurement Noise vs Fitted Residuals")
    print("=" * 58)

    if not DATASET.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET}"
        )

    observations = pd.read_csv(DATASET)

    required_columns = [
        "time",
        "force",
        "displacement",
    ]

    if not all(
        column in observations.columns
        for column in required_columns
    ):
        raise ValueError(
            f"Dataset must contain: {required_columns}"
        )

    if not np.all(
        np.isfinite(
            observations[required_columns].to_numpy(dtype=float)
        )
    ):
        raise ValueError(
            "Dataset contains missing or non-finite values."
        )

    if len(observations) < 31:
        raise ValueError(
            "Not enough observations for statistical diagnostics."
        )

    # ----------------------------------------------
    # 1. Recreate the original clean system
    # ----------------------------------------------

    system = SpringMassSystem()

    clean_measurements = system.simulate(
        duration=10.0,
        sample_rate=100,
    )

    # ----------------------------------------------
    # 2. Recreate the original observation process
    # ----------------------------------------------

    observer = PhysicsObserver(
        noise_std=EXPECTED_NOISE_STD,
        seed=OBSERVER_SEED,
    )

    regenerated = observer.collect(
        clean_measurements
    )

    # ----------------------------------------------
    # 3. Verify exact dataset reproduction
    # ----------------------------------------------

    verify_dataset(
        observations,
        regenerated,
    )

    true_displacement = np.asarray(
        clean_measurements["displacement"],
        dtype=float,
    )

    measured_displacement = observations[
        "displacement"
    ].to_numpy(dtype=float)

    # Actual noise injected by the observer.
    injected_noise = (
        measured_displacement - true_displacement
    )

    # ----------------------------------------------
    # 4. Fit the existing OMNIS estimator
    # ----------------------------------------------

    estimator = ParameterEstimator(
        observations
    )

    result = estimator.estimate()

    estimated_parameters = [
        result["mass"],
        result["damping"],
        result["stiffness"],
    ]

    predicted_displacement = estimator.predict(
        estimated_parameters
    )

    fitted_residuals = (
        measured_displacement - predicted_displacement
    )

    # ----------------------------------------------
    # 5. Statistical analysis
    # ----------------------------------------------

    print("\nExperiment configuration")
    print("-" * 58)

    print(f"Dataset: {DATASET.name}")
    print(f"Observations: {len(observations)}")
    print(f"Observer noise STD: {EXPECTED_NOISE_STD} m")
    print(f"Random seed: {OBSERVER_SEED}")

    print("\nEstimated physical parameters")
    print("-" * 58)

    print(f"Mass: {result['mass']:.8f} kg")
    print(f"Damping: {result['damping']:.8f} Ns/m")
    print(f"Stiffness: {result['stiffness']:.8f} N/m")

    noise_stats = report_statistics(
        "Actual injected measurement noise",
        injected_noise,
        model_df=0,
    )

    residual_stats = report_statistics(
        "Fitted model residuals",
        fitted_residuals,
        model_df=ESTIMATED_PARAMETER_COUNT,
    )

    # ----------------------------------------------
    # 6. Compare noise and fitted residuals
    # ----------------------------------------------

    correlation, correlation_pvalue = pearsonr(
        injected_noise,
        fitted_residuals,
    )

    residual_to_noise_ratio = (
        residual_stats["rmse"] / noise_stats["std"]
    )

    print("\nNoise vs residual comparison")
    print("=" * 58)

    print(
        f"Noise standard deviation: "
        f"{noise_stats['std']:.10f} m"
    )

    print(
        f"Residual standard deviation: "
        f"{residual_stats['std']:.10f} m"
    )

    print(
        f"Noise-residual Pearson correlation: "
        f"{correlation:.6f}"
    )

    print(
        f"Pearson correlation p-value: "
        f"{correlation_pvalue:.8g}"
    )

    print(
        f"Residual RMSE / noise STD: "
        f"{residual_to_noise_ratio:.6f}"
    )

    print(
        f"Noise lag-1 ACF: "
        f"{noise_stats['lag1_acf']:.6f}"
    )

    print(
        f"Residual lag-1 ACF: "
        f"{residual_stats['lag1_acf']:.6f}"
    )

    # ----------------------------------------------
    # 7. Save statistical results
    # ----------------------------------------------

    output_path = (
        PROJECT_ROOT
        / "research_results"
        / "noise_vs_residuals_summary.csv"
    )

    summary = pd.DataFrame([
        {
            "signal": "Injected measurement noise",
            "mean": noise_stats["mean"],
            "std": noise_stats["std"],
            "rmse": noise_stats["rmse"],
            "lag1_acf": noise_stats["lag1_acf"],
        },
        {
            "signal": "Fitted model residuals",
            "mean": residual_stats["mean"],
            "std": residual_stats["std"],
            "rmse": residual_stats["rmse"],
            "lag1_acf": residual_stats["lag1_acf"],
        },
    ])

    summary.to_csv(
        output_path,
        index=False,
    )

    print("\nExperiment completed.")
    print(f"Statistical report saved: {output_path}")

    print(
        "\nScientific limitation: This is an in-sample analysis "
        "on a synthetic benchmark. Residual correlation and "
        "noise-residual correlation are diagnostic evidence, "
        "not proof of model correctness or causation."
    )


if __name__ == "__main__":
    main()
