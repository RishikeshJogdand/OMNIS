
import numpy as np
import pandas as pd


class PhysicsObserver:

    def __init__(self, noise_std=0.0005, seed=42):
        self.noise_std = noise_std
        self.rng = np.random.default_rng(seed)

    def collect(self, measurements):

        time = np.asarray(measurements["time"])
        displacement = np.asarray(measurements["displacement"])
        force = np.asarray(measurements["force"])

        noise = self.rng.normal(
            loc=0.0,
            scale=self.noise_std,
            size=len(displacement)
        )

        return pd.DataFrame({
            "time": time,
            "force": force,
            "displacement": displacement + noise
        })

    def save(self, observations, filepath):
        observations.to_csv(filepath, index=False)
        print(f"Observations saved to: {filepath}")
