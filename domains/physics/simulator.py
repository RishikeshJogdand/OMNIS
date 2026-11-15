
import numpy as np
from scipy.integrate import solve_ivp


class SpringMassSystem:
    """
    Simulates a damped spring-mass system.

    Hidden physical parameters are available only
    inside the simulator.

    External excitation can be configured using
    multiple sinusoidal frequency components.
    """

    def __init__(
        self,
        mass=2.0,
        damping=0.8,
        stiffness=20.0,
        force_components=None
    ):

        self._mass = mass
        self._damping = damping
        self._stiffness = stiffness

        # Preserve the original excitation by default.
        if force_components is None:
            force_components = [
                (1.0, 0.5),
                (0.5, 1.3)
            ]

        self.force_components = force_components

    def external_force(self, t):
        """
        Calculate external force as a sum
        of sinusoidal frequency components.

        Each component contains:
        (amplitude, frequency_in_Hz)
        """

        total_force = 0.0

        for amplitude, frequency in self.force_components:

            total_force += (
                amplitude
                * np.sin(2 * np.pi * frequency * t)
            )

        return total_force

    def simulate(self, duration=10.0, sample_rate=100):

        time = np.linspace(
            0,
            duration,
            int(duration * sample_rate) + 1
        )

        initial_state = [0.0, 0.0]

        def system_dynamics(t, state):

            displacement, velocity = state

            force = self.external_force(t)

            acceleration = (
                force
                - self._damping * velocity
                - self._stiffness * displacement
            ) / self._mass

            return [velocity, acceleration]

        solution = solve_ivp(
            system_dynamics,
            (0, duration),
            initial_state,
            t_eval=time,
            method="RK45",
            rtol=1e-9,
            atol=1e-11
        )

        if not solution.success:
            raise RuntimeError(solution.message)

        return {
            "time": solution.t,
            "displacement": solution.y[0],
            "force": np.array([
                self.external_force(t)
                for t in solution.t
            ])
        }


if __name__ == "__main__":

    system = SpringMassSystem()

    observations = system.simulate()

    print("OMNIS-Observe: Excitation experiment complete")

    print(
        "Number of observations:",
        len(observations["time"])
    )

    print(
        "Configured force components:",
        system.force_components
    )

    print("First five displacement measurements:")

    print(observations["displacement"][:5])
