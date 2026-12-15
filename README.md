# OMNIS — Universal System Understanding Intelligence

- **Current release:** Beta 0.1
- **Project type:** Research prototype
- **Initial domain:** Physics — damped spring-mass system

> An evidence-centred research prototype for system identification, mathematical modelling, parameter estimation, and independent validation.

OMNIS is an independent research initiative exploring a reusable architecture for investigating unfamiliar scientific and engineering systems. Its long-term vision includes observation, structural analysis, hypothesis testing, experiment planning, mathematical modelling, and independent validation.

**Research boundary:** Beta 0.1 is an early synthetic-physics demonstrator. It does not demonstrate universal intelligence, real-world system reconstruction, autonomous hypothesis generation, or cross-domain generalisation.

## Beta 0.1 demonstrator

The initial system is a simulated damped spring-mass model:

\[
m\ddot{x}+c\dot{x}+kx=F(t)
\]

| Parameter | Synthetic benchmark |
|---|---:|
| Mass | 2.0 kg |
| Damping coefficient | 0.8 N·s/m |
| Spring stiffness | 20.0 N/m |

The estimator receives time, force, and displacement observations and estimates the underlying parameters.

### Implemented capabilities

- Damped spring-mass simulation and synthetic observation generation.
- Configurable measurement noise.
- Nonlinear parameter estimation using SciPy.
- Independent prediction validation on separately generated synthetic observations.
- Parameter uncertainty, correlation, and identifiability diagnostics.
- Multi-frequency excitation comparison.
- Repeated-trial robustness analysis.
- Residual and initial-condition investigations.

## Implemented pipeline

```text
Synthetic spring-mass system
            |
            v
      Physics simulator
            |
            v
       Physics observer
      (controlled noise)
            |
            v
     Parameter estimator
       (SciPy least squares)
            |
            v
    Independent validator
            |
            v
      Research diagnostics
  (errors, identifiability,
   correlations, robustness)
```

This describes the Beta 0.1 implementation. The broader OMNIS reasoning architecture is a future research objective.

## Recorded validation results

A fresh-clone validation was completed in a Python 3.14.2 environment.

| Metric | Recorded result |
|---|---:|
| Automated tests | 28 passed |
| Estimated mass | 1.997580 kg |
| Estimated damping | 0.800599 N·s/m |
| Estimated stiffness | 19.975774 N/m |
| Prediction RMSE | 0.00050574 m |
| Prediction MAE | 0.00040234 m |

These results describe performance on the project's synthetic benchmark. They should not be interpreted as evidence of equivalent real-world performance.

### Experiment comparison and robustness

In the tested synthetic setup, the multi-frequency experiment produced a lower mean condition number and improved mean recovery errors for damping and stiffness. Mass recovery was effectively unchanged, while residual RMSE was slightly higher.

Across 20 paired noise-seed trials, the multi-frequency setup had lower mean parameter error in 16 trials. This is an initial controlled investigation, not a general claim that multi-frequency excitation is always superior.

The uncertainty diagnostics also exposed inadequate approximate confidence-interval coverage for some parameters. Further statistical calibration is required.

## Technology

- **Language:** Python
- **Numerical and scientific computing:** NumPy, SciPy
- **Data analysis:** Pandas
- **Visualisation:** Matplotlib
- **Testing:** Pytest

## Repository structure

```text
OMNIS/
├── core/
├── domains/
│   └── physics/
├── experiments/
│   └── spring_mass/
├── docs/
│   ├── project-charter.md
│   ├── research-specification.md
│   └── architecture.md
├── tests/
└── requirements.txt
```

## Installation

```bash
git clone https://github.com/RishikeshJogdand/OMNIS.git
cd OMNIS

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the demonstrator

Generate the baseline observations:

```bash
python -m experiments.spring_mass.collect_data
```

Estimate parameters and validate predictions:

```bash
python -m experiments.spring_mass.validate_model
```

Run automated tests:

```bash
python -m pytest -v
```

Run the multi-frequency comparison:

```bash
python -m experiments.spring_mass.collect_experiment_b
python -m experiments.spring_mass.compare_experiments
```

Run repeated-trial robustness analysis:

```bash
python -m experiments.spring_mass.robustness_analysis
```

Generated research outputs are excluded from version control by the current ignore rules.

## Known limitations

1. The demonstrator uses a predefined mathematical model and synthetic data.
2. The production estimator assumes zero initial velocity.
3. Unknown initial conditions are not fully estimated as parameters.
4. Uncertainty intervals are approximate and require further calibration.
5. Mass and stiffness remain strongly coupled in the tested experiments.
6. Residual structure and model assumptions require further study.
7. No real-world experimental validation has been established.
8. Automated hypothesis generation and autonomous experiment selection are not implemented.
9. Cross-domain system understanding has not been demonstrated.

## Research roadmap

Potential future investigations include improved unknown-initial-condition estimation, uncertainty calibration, broader robustness testing, additional physical-system demonstrators, automated experiment selection, and reusable domain adapters.

These are research directions, not implemented Beta 0.1 capabilities or guaranteed release commitments.

## Documentation and release

- [Project Charter](docs/project-charter.md)
- [Research Specification](docs/research-specification.md)
- [System Architecture](docs/architecture.md)
- [OMNIS Beta 0.1 Release](https://github.com/RishikeshJogdand/OMNIS/releases/tag/v0.1.0-beta)

## Research integrity and safety

OMNIS aims to separate observations from assumptions, hypotheses from conclusions, and demonstrated capabilities from future objectives. Future workflows involving consequential physical experiments or external actions require human approval.

---

**Understand through evidence. Test through experiments. Validate independently.**
