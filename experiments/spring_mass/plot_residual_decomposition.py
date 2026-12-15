from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]

DATA = ROOT / "research_results" / "residual_decomposition.csv"
OUTPUT = ROOT / "research_results" / "residual_decomposition_plot.png"

df = pd.read_csv(DATA)
t = df["time"]

fig, axes = plt.subplots(3, 1, figsize=(13, 11), sharex=True)

axes[0].plot(t, df["true_displacement"], label="True displacement")
axes[0].plot(t, df["predicted_displacement"], "--", label="Predicted displacement")
axes[0].set_title("True vs Predicted Displacement")
axes[0].set_ylabel("Displacement (m)")
axes[0].legend()
axes[0].grid(True)

axes[1].plot(t, df["measurement_noise"], label="Injected noise")
axes[1].plot(t, df["fitting_discrepancy"], label="Fitting discrepancy")
axes[1].set_title("Measurement Noise vs Model-Fitting Discrepancy")
axes[1].set_ylabel("Error (m)")
axes[1].legend()
axes[1].grid(True)

axes[2].plot(t, df["fitted_residual"], label="Fitted residual")
axes[2].set_title("Observed Minus Predicted")
axes[2].set_xlabel("Time (seconds)")
axes[2].set_ylabel("Residual (m)")
axes[2].legend()
axes[2].grid(True)

fig.tight_layout()
fig.savefig(OUTPUT, dpi=200)
print(f"Plot saved to: {OUTPUT}")
