
import matplotlib.pyplot as plt

from domains.physics.simulator import SpringMassSystem

system = SpringMassSystem()
observations = system.simulate()

time = observations["time"]
displacement = observations["displacement"]

plt.figure(figsize=(10, 5))
plt.plot(time, displacement, label="Observed displacement")

plt.title("OMNIS - Unknown Spring-Mass System")
plt.xlabel("Time (seconds)")
plt.ylabel("Displacement (metres)")
plt.grid(True)
plt.legend()

plt.tight_layout()
plt.savefig("research_results/spring_mass_observation.png")
plt.show()

print("Observation graph generated successfully.")
