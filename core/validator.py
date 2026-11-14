
import numpy as np
from scipy.integrate import solve_ivp


class SystemValidator:
    """
    Tests an estimated system model against independent
    observations from a separate experiment.
    """

    def __init__(self, parameters):
        self.mass = parameters["mass"]
        self.damping = parameters["damping"]
        self.stiffness = parameters["stiffness"]

    def predict(self, time, force, initial_state):

        def dynamics(t, state):
            x, velocity = state
            applied_force = np.interp(t, time, force)

            acceleration = (
                applied_force
                - self.damping * velocity
                - self.stiffness * x
            ) / self.mass

            return [velocity, acceleration]

        solution = solve_ivp(
            dynamics,
            (time[0], time[-1]),
            initial_state,
            t_eval=time,
            method="RK45",
            rtol=1e-10,
            atol=1e-12
        )

        if not solution.success:
            raise RuntimeError(solution.message)

        return solution.y[0]

    def evaluate(self, predicted, actual):

        error = predicted - actual

        rmse = np.sqrt(np.mean(error ** 2))
        mae = np.mean(np.abs(error))

        return {
            "rmse": rmse,
            "mae": mae
        }
