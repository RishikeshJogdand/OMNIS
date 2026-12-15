
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.stattools import acf

from core.parameter_estimator import ParameterEstimator


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = PROJECT_ROOT / "research_results"

EXPERIMENTS = {
    "Experiment A - Baseline":
        RESULTS_DIR / "spring_mass_observations.csv",

    "Experiment B - Multi-frequency":
        RESULTS_DIR / "spring_mass_experiment_b_observations.csv",
}

LAGS = [5, 10, 20, 30]
NUMBER_OF_ESTIMATED_PARAMETERS = 3


def analyze_experiment(name, filepath):
    if not filepath.exists():
        raise FileNotFoundError(
            f"Dataset not found: {filepath}"
        )

    observations = pd.read_csv(filepath)

    estimator = ParameterEstimator(observations)
    result = estimator.estimate()

    parameters = [
        result["mass"],
        result["damping"],
        result["stiffness"],
    ]

    predicted = estimator.predict(parameters)

    # Residual sign is observed minus predicted.
    # Sign reversal does not change ACF or Ljung-Box results.
    residuals = estimator.displacement - predicted

    if not np.all(np.isfinite(residuals)):
        raise ValueError(
            f"Non-finite residuals found in {name}"
        )

    return {
        "name": name,
        "residuals": residuals,
        "mean": float(np.mean(residuals)),
        "std": float(np.std(residuals, ddof=1)),
        "rmse": float(np.sqrt(np.mean(residuals ** 2))),
        "parameters": result,
    }


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    print("\nOMNIS - Residual Autocorrelation Analysis")
    print("=" * 48)

    analyses = []

    for name, filepath in EXPERIMENTS.items():
        analysis = analyze_experiment(name, filepath)
        analyses.append(analysis)

        residuals = analysis["residuals"]

        print(f"\n{name}")
        print("-" * len(name))

        print(f"Observations: {len(residuals)}")
        print(f"Residual mean: {analysis['mean']:.10f}")
        print(f"Residual standard deviation: {analysis['std']:.10f}")
        print(f"Residual RMSE: {analysis['rmse']:.10f}")

        print("\nEstimated parameters:")
        for parameter in ("mass", "damping", "stiffness"):
            print(
                f"{parameter}: "
                f"{analysis['parameters'][parameter]:.8f}"
            )

        valid_lags = [
            lag for lag in LAGS
            if lag > NUMBER_OF_ESTIMATED_PARAMETERS
            and lag < len(residuals)
        ]

        if not valid_lags:
            raise ValueError(
                f"Not enough observations for Ljung-Box test: {name}"
            )

        ljung_box = acorr_ljungbox(
            residuals,
            lags=valid_lags,
            model_df=NUMBER_OF_ESTIMATED_PARAMETERS,
            return_df=True,
        )

        print("\nLjung-Box test:")
        print(ljung_box.to_string())

        analysis["ljung_box"] = ljung_box

        analysis["acf"] = acf(
            residuals,
            nlags=min(40, len(residuals) - 1),
            fft=True,
        )

    # Build a combined statistical summary.
    summary_rows = []

    for analysis in analyses:
        for lag, row in analysis["ljung_box"].iterrows():
            summary_rows.append({
                "experiment": analysis["name"],
                "lag": int(lag),
                "ljung_box_statistic": float(row["lb_stat"]),
                "p_value": float(row["lb_pvalue"]),
                "residual_mean": analysis["mean"],
                "residual_std": analysis["std"],
                "residual_rmse": analysis["rmse"],
            })

    summary = pd.DataFrame(summary_rows)

    output_csv = (
        RESULTS_DIR / "residual_autocorrelation.csv"
    )
    summary.to_csv(output_csv, index=False)

    # Plot residual autocorrelation for both experiments.
    fig, axes = plt.subplots(
        len(analyses),
        1,
        figsize=(11, 8),
        sharex=True,
    )

    if len(analyses) == 1:
        axes = [axes]

    for axis, analysis in zip(axes, analyses):
        values = analysis["acf"]
        sample_count = len(analysis["residuals"])

        axis.stem(
            range(len(values)),
            values,
        )

        confidence_limit = 1.96 / np.sqrt(sample_count)

        axis.axhline(0, linewidth=1)

        axis.axhline(
            confidence_limit,
            linestyle="--",
            label="Approx. 95% reference limit",
        )

        axis.axhline(
            -confidence_limit,
            linestyle="--",
        )

        axis.set_title(analysis["name"])
        axis.set_ylabel("Autocorrelation")
        axis.legend()

    axes[-1].set_xlabel("Lag (samples)")

    fig.suptitle(
        "OMNIS - Fitted Residual Autocorrelation"
    )

    fig.tight_layout()

    output_plot = (
        RESULTS_DIR / "residual_autocorrelation.png"
    )

    fig.savefig(output_plot, dpi=300)
    plt.close(fig)

    print("\n" + "=" * 48)
    print("Residual analysis completed.")
    print(f"CSV report: {output_csv}")
    print(f"ACF plot: {output_plot}")

    print(
        "\nInterpretation note: These are in-sample fitted "
        "residuals. Ljung-Box results are diagnostic evidence, "
        "not proof of physical model failure."
    )


if __name__ == "__main__":
    main()
