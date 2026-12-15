from pathlib import Path

from domains.physics.simulator import SpringMassSystem
from domains.physics.observer import PhysicsObserver


def main():
    output_path = Path("research_results/spring_mass_observations.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Generate synthetic measurements from the hidden system.
    system = SpringMassSystem()

    measurements = system.simulate(
        duration=10.0,
        sample_rate=100
    )

    # Independent observation layer adds measurement noise.
    observer = PhysicsObserver(noise_std=0.0005)
    observations = observer.collect(measurements)

    # Save experimental evidence.
    observer.save(observations, str(output_path))

    print("\nOMNIS observation summary")
    print(observations.head())
    print("\nTotal observations:", len(observations))
    print("Evidence saved to:", output_path)


if __name__ == "__main__":
    main()
