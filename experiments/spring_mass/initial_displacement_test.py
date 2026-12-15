
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

from core.parameter_estimator import ParameterEstimator
from domains.physics.simulator import SpringMassSystem
from domains.physics.observer import PhysicsObserver


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "research_results" / "initial_displacement_test.csv"

TRIALS = 20
SEEDS = range(100, 100 + TRIALS)
NOISE_STD = 0.0005


def rmse(values):
    values = np.asarray(values, dtype=float)
    return float(np.sqrt(np.mean(values ** 2)))


def lag1_autocorrelation(values):
    values = np.asarray(values, dtype=float)

    if np.std(values[:-1]) == 0 or np.std(values[1:]) == 0:
        return float("nan")

    return float(np.corrcoef(values[:-1], values[1:])[0, 1])


def simulate_initial_offset(time, mass, damping, stiffness, offset):

    def dynamics(t, state):
        displacement, velocity = state

        acceleration = (
            -damping * velocity - stiffness * displacement
        ) / mass

        return [velocity, acceleration]

    solution = solve_ivp(
        dynamics,
        (time[0], time[-1]),
        [offset, 0.0],
        t_eval=time,
        method="RK45",
        rtol=1e-10,
        atol=1e-12,
    )

    if not solution.success:
        raise RuntimeError(solution.message)

    return solution.y[0]


def main():

    print("\nOMNIS - Initial Displacement Hypothesis Test")
    print("=" * 60)

    system = SpringMassSystem()

    clean = system.simulate(
        duration=10.0,
        sample_rate=100,
    )

    time = np.asarray(clean["time"], dtype=float)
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
            print("Estimator did not converge. Skipping.")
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

        measured = observations["displacement"].to_numpy()

        noise = measured - true_displacement
        discrepancy = true_displacement - predicted

        initial_offset = float(noise[0])

        initial_response = simulate_initial_offset(
            time=time,
            mass=result["mass"],
            damping=result["damping"],
            stiffness=result["stiffness"],
            offset=initial_offset,
        )

        corrected_discrepancy = discrepancy + initial_response

        before = rmse(discrepancy)
        after = rmse(corrected_discrepancy)

        reduction = (
            (before - after) / before * 100
            if before > 0 else float("nan")
        )

        record = {
            "trial": trial,
            "seed": seed,
            "initial_noise_m": initial_offset,
            "initial_discrepancy_m": float(discrepancy[0]),
            "initial_identity_error_m": float(
                discrepancy[0] + initial_offset
            ),
            "discrepancy_rmse_before_m": before,
            "discrepancy_rmse_after_m": after,
            "rmse_reduction_pct": reduction,
            "acf_before": lag1_autocorrelation(discrepancy),
            "acf_after": lag1_autocorrelation(
                corrected_discrepancy
            ),
        }

        records.append(record)

        print(f"Initial noise:       {initial_offset:.10f} m")
        print(f"RMSE before:         {before:.10f} m")
        print(f"RMSE after:          {after:.10f} m")
        print(f"RMSE reduction:      {reduction:.2f}%")
        print(
            f"Lag-1 ACF before:    {record['acf_before']:.6f}"
        )
        print(
            f"Lag-1 ACF after:     {record['acf_after']:.6f}"
        )

    if not records:
        raise RuntimeError("No successful trials.")

    results = pd.DataFrame(records)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUTPUT, index=False)

    metrics = [
        "discrepancy_rmse_before_m",
        "discrepancy_rmse_after_m",
        "rmse_reduction_pct",
        "acf_before",
        "acf_after",
    ]

    print("\nSUMMARY")
    print("=" * 60)

    print(
        results[metrics]
        .agg(["mean", "std"])
        .T.to_string()
    )

    print("\nInitial identity check:")
    print(
        "Maximum absolute error:",
        f"{results['initial_identity_error_m'].abs().max():.12e} m",
    )

    print(f"\nSuccessful trials: {len(results)}/{TRIALS}")
    print(f"Results saved to: {OUTPUT}")

    print(
        "\nNote: This diagnostic correction does not prove "
        "initial displacement is the only source of discrepancy."
    )


if __name__ == "__main__":
    main()
