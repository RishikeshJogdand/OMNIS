
import numpy as np

from domains.physics.simulator import SpringMassSystem
from domains.physics.observer import PhysicsObserver


def main():

    print("\nOMNIS — Experiment B")
    print("--------------------")

    # Four-frequency excitation.
    force_components = [
        (0.56, 0.2),
        (0.56, 0.45),
        (0.56, 0.9),
        (0.56, 1.5)
    ]

    # Keep the same physical system as Experiment A.
    system = SpringMassSystem(
        mass=2.0,
        damping=0.8,
        stiffness=20.0,
        force_components=force_components
    )

    # Keep duration and sampling unchanged.
    measurements = system.simulate(
        duration=10.0,
        sample_rate=100
    )

    # Use the same measurement noise settings as A.
    observer = PhysicsObserver(
        noise_std=0.0005,
        seed=42
    )

    observations = observer.collect(measurements)

    # Save B separately. Never overwrite Experiment A.
    output_path = (
        "research_results/"
        "spring_mass_experiment_b_observations.csv"
    )

    observer.save(observations, output_path)

    # Basic experiment information.
    force_rms = np.sqrt(
        np.mean(measurements["force"] ** 2)
    )

    displacement_rms = np.sqrt(
        np.mean(measurements["displacement"] ** 2)
    )

    print("\nExperiment B Configuration")
    print("--------------------------")

    print("Force components:", force_components)
    print("Mass: 2.0 kg")
    print("Damping: 0.8 Ns/m")
    print("Stiffness: 20.0 N/m")
    print("Duration: 10 seconds")
    print("Sampling rate: 100 Hz")
    print("Noise standard deviation: 0.0005")
    print("Random seed: 42")

    print("\nExperiment B Measurements")
    print("-------------------------")

    print("Observation count:", len(observations))
    print(f"Force RMS: {force_rms:.8f}")
    print(f"Displacement RMS: {displacement_rms:.8f}")

    print("\nExperiment B collection completed.")


if __name__ == "__main__":
    main()
