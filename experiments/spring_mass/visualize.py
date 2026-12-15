from pathlib import Path

import matplotlib.pyplot as plt
from domains.physics.simulator import SpringMassSystem


def main():
    output_path = Path("research_results/spring_mass_observation.png")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    system = SpringMassSystem()
    observations = system.simulate()

    time = observations["time"]
    displacement = observations["displacement"]

    plt.figure(figsize=(10, 5))
    plt.plot(time, displacement, label="Simulated displacement")

    plt.title("OMNIS - Unknown Spring-Mass System")
    plt.xlabel("Time (seconds)")
    plt.ylabel("Displacement (metres)")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()

    plt.savefig(output_path, dpi=300)
    print("Graph saved to:", output_path)

    plt.show()
    plt.close()


if __name__ == "__main__":
    main()
