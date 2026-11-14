
from domains.physics.simulator import SpringMassSystem
from domains.physics.observer import PhysicsObserver


# Hidden simulator
system = SpringMassSystem()

# Generate measurements
measurements = system.simulate(
    duration=10.0,
    sample_rate=100
)

# Independent observation layer
observer = PhysicsObserver(noise_std=0.0005)

observations = observer.collect(measurements)

# Save evidence
observer.save(
    observations,
    "research_results/spring_mass_observations.csv"
)

print("\nOMNIS observation summary")
print(observations.head())
print("\nTotal observations:", len(observations))
