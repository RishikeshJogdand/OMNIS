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

OUTPUT = (
    PROJECT_ROOT
    / "research_results"
    / "residual_decomposition.csv"
)

NOISE_STD = 0.0005
RANDOM_SEED = 42
LAGS = [5, 10, 20, 30]


# --------------------------------------------------
# Statistical diagnostics
# --------------------------------------------------

def analyze_signal(name, values, model_df=0):
    values = np.asarray(values, dtype=float)

    if values.ndim != 1:
        raise ValueError(f"{name} must be one-dimensional.")

    if not np.all(np.isfinite(values)):
        raise ValueError(f"{name} contains non-finite values.")

    if len(values) <= max(LAGS):
        raise ValueError(f"Insufficient observations for {name}.")

    diagnostics = acorr_ljungbox(
        values,
        lags=LAGS,
        model_df=model_df,
        return_df=True,
    )

    statistics = {
        "mean": float(np.mean(values)),
        "std": float(np.std(values, ddof=1)),
        "rmse": float(np.sqrt(np.mean(values ** 2))),
        "lag1_acf": float(acf(values, nlags=1, fft=True)[1]),
    }

    print(f"\n{name}")
    print("-" * len(name))
    print(f"Mean: {statistics['mean']:.10f} m")
    print(f"Standard deviation: {statistics['std']:.10f} m")
    print(f"RMSE: {statistics['rmse']:.10f} m")
    print(f"Lag-1 ACF: {statistics['lag1_acf']:.6f}")

    print("\nLjung-Box diagnostics:")
    print(diagnostics.to_string())

    statistics["ljung_box"] = diagnostics

    return statistics


# --------------------------------------------------
# Main experiment
# --------------------------------------------------

def main():

    print("\nOMNIS - Residual Decomposition Experiment")
    print("=" * 58)

    if not DATASET.exists():
        raise FileNotFoundError(DATASET)

    observations = pd.read_csv(DATASET)

    required = ["time", "force", "displacement"]

    if not all(column in observations.columns for column in required):
        raise ValueError("Dataset is missing required columns.")

    if not np.all(
        np.isfinite(observations[required].to_numpy(dtype=float))
    ):
        raise ValueError("Dataset contains non-finite values.")

    time = observations["time"].to_numpy(dtype=float)
    measured = observations["displacement"].to_numpy(dtype=float)

    if len(time) <= max(LAGS):
        raise ValueError("Insufficient observations.")

    if not np.all(np.diff(time) > 0):
        raise ValueError("Time values must be strictly increasing.")

    # ----------------------------------------------
    # 1. Reconstruct the clean synthetic system
    # ----------------------------------------------

    system = SpringMassSystem()

    clean = system.simulate(
        duration=10.0,
        sample_rate=100,
    )

    true_displacement = np.asarray(
        clean["displacement"],
        dtype=float,
    )

    # ----------------------------------------------
    # 2. Reproduce the observation process
    # ----------------------------------------------

    observer = PhysicsObserver(
        noise_std=NOISE_STD,
        seed=RANDOM_SEED,
    )

    regenerated = observer.collect(clean)

    if not np.allclose(
        regenerated["displacement"].to_numpy(),
        measured,
        rtol=0,
        atol=1e-12,
    ):
        raise RuntimeError(
            "Dataset reproduction failed. "
            "Do not interpret this experiment until the "
            "original dataset and simulation settings match."
        )

    if not np.allclose(
        clean["time"],
        time,
        rtol=0,
        atol=1e-12,
    ):
        raise RuntimeError("Time vector does not match.")

    print("Dataset reproduction: VERIFIED")

    # ----------------------------------------------
    # 3. Calculate actual injected measurement noise
    # ----------------------------------------------

    measurement_noise = measured - true_displacement

    # ----------------------------------------------
    # 4. Fit the existing estimator
    # ----------------------------------------------

    estimator = ParameterEstimator(observations)

    result = estimator.estimate()

    predicted = estimator.predict([
        result["mass"],
        result["damping"],
        result["stiffness"],
    ])

    # Residual convention: observed minus predicted.
    fitted_residuals = measured - predicted

    # ----------------------------------------------
    # 5. Calculate model-fitting discrepancy
    # ----------------------------------------------

    fitting_discrepancy = (
        true_displacement - predicted
    )

    # Verify the decomposition numerically.
    reconstructed_residuals = (
        measurement_noise + fitting_discrepancy
    )

    if not np.allclose(
        fitted_residuals,
        reconstructed_residuals,
        rtol=1e-10,
        atol=1e-12,
    ):
        raise RuntimeError(
            "Residual decomposition identity failed."
        )

    print("Residual decomposition identity: VERIFIED")

    # ----------------------------------------------
    # 6. Analyze each signal
    # ----------------------------------------------

    noise_stats = analyze_signal(
        "Injected measurement noise",
        measurement_noise,
    )

    fitting_stats = analyze_signal(
        "Model-fitting discrepancy",
        fitting_discrepancy,
    )

    residual_stats = analyze_signal(
        "Fitted model residuals",
        fitted_residuals,
        model_df=3,
    )

    # ----------------------------------------------
    # 7. Correlation analysis
    # ----------------------------------------------

    noise_fitting_corr, noise_fitting_p = pearsonr(
        measurement_noise,
        fitting_discrepancy,
    )

    noise_residual_corr, noise_residual_p = pearsonr(
        measurement_noise,
        fitted_residuals,
    )

    print("\nCorrelation analysis")
    print("=" * 58)

    print(
        f"Noise vs fitting discrepancy: "
        f"{noise_fitting_corr:.6f} "
        f"(p={noise_fitting_p:.6g})"
    )

    print(
        f"Noise vs fitted residuals: "
        f"{noise_residual_corr:.6f} "
        f"(p={noise_residual_p:.6g})"
    )

    # ----------------------------------------------
    # 8. Export time-series decomposition
    # ----------------------------------------------

    output_data = pd.DataFrame({
        "time": time,
        "true_displacement": true_displacement,
        "measured_displacement": measured,
        "predicted_displacement": predicted,
        "measurement_noise": measurement_noise,
        "fitting_discrepancy": fitting_discrepancy,
        "fitted_residual": fitted_residuals,
    })

    output_data.to_csv(OUTPUT, index=False)

    # ----------------------------------------------
    # 9. Summary
    # ----------------------------------------------

    print("\nDecomposition summary")
    print("=" * 58)

    print(
        f"Noise RMSE: "
        f"{noise_stats['rmse']:.10f} m"
    )

    print(
        f"Fitting discrepancy RMSE: "
        f"{fitting_stats['rmse']:.10f} m"
    )

    print(
        f"Fitted residual RMSE: "
        f"{residual_stats['rmse']:.10f} m"
    )

    print(
        f"Fitting discrepancy mean: "
        f"{fitting_stats['mean']:.10f} m"
    )

    print(f"\nResults saved to: {OUTPUT}")

    print(
        "\nScientific limitation: The fitting discrepancy is "
        "calculated using synthetic ground truth. Its components "
        "are not necessarily statistically independent. "
        "This is an in-sample diagnostic, not independent validation."
    )


if __name__ == "__main__":
    main()
