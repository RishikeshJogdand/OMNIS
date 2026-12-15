# OMNIS — Universal System Understanding Intelligence

- **Current Release:** Beta 0.1
- **Project Type:** Research Prototype
- **Initial Domain:** Physics — Damped Spring-Mass System

> An evidence-centred research prototype for system identification, mathematical modelling, parameter estimation, and independent validation.

---

## 1. Overview

OMNIS is a research initiative exploring how an intelligent system can investigate unfamiliar systems, construct mathematical models, estimate unknown parameters, and validate its conclusions using independent evidence.

The long-term objective is to develop a reusable architecture for system understanding across multiple domains.

Beta 0.1 is an initial research demonstrator focused on a simulated damped spring-mass system. It establishes a foundation for evidence-based modelling, parameter estimation, and independent prediction validation.

**Important:** OMNIS's broader universal intelligence and autonomous investigation goals are research objectives. They are not all implemented in this release.

## 2. Research Objectives

The long-term research direction includes:

- System observation and evidence collection.
- Mathematical modelling of observed behaviour.
- Parameter estimation and identifiability analysis.
- Independent model validation.
- Experiment design and comparison.
- Evidence-based reasoning and hypothesis investigation.
- Reusable capabilities for future domain adapters.
- Hybrid autonomy with human oversight for consequential actions.

## 3. Beta 0.1 Demonstrator

The first demonstrator investigates a damped spring-mass system.

The governing equation is:

$$
m\ddot{x}+c\dot{x}+kx=F(t)
$$

Where:

| Parameter | Description | Benchmark value |
|---|---|---:|
| \(m\) | Mass | 2.0 kg |
| \(c\) | Damping coefficient | 0.8 N·s/m |
| \(k\) | Spring stiffness | 20.0 N/m |
| \(F(t)\) | Applied external force | Time-dependent |
| \(x(t)\) | Displacement | Observed output |

The benchmark uses known simulation parameters to evaluate whether the estimation and validation pipeline can recover the underlying system behaviour.

## 4. Architecture

The current experimental pipeline follows four main stages:

```text
Spring-Mass Simulator
         |
         v
  Physics Observer
         |
         v
 Parameter Estimator
         |
         v
 Independent Validator
         |
         v
  Validation Metrics
```

### Core Components

| Component | Responsibility |
|---|---|
| Simulator | Generates spring-mass system behaviour |
| Observer | Collects observations and adds controlled noise |
| Parameter Estimator | Estimates mass, damping, and stiffness |
| Validator | Evaluates predictions against a separate synthetic experiment |

## 5. Implemented Capabilities

### System Simulation

- Damped spring-mass mathematical model.
- Numerical integration using SciPy.
- Multi-frequency external force excitation.
- Configurable simulation duration and sampling rate.

### Observation

- Time-series data collection.
- Controlled Gaussian noise.
- Reproducible observations using random seeds.
- CSV data export.

### Parameter Estimation

- Estimates mass, damping, and stiffness.
- Uses `scipy.integrate.solve_ivp` for numerical simulation.
- Uses `scipy.optimize.least_squares` for parameter fitting.
- Calculates residual root mean square error (RMSE).
- Provides approximate parameter uncertainty estimates.
- Calculates Jacobian singular values and condition number.
- Examines parameter correlations.

### Independent Validation

- Uses a separate synthetic test experiment.
- Changes excitation frequencies and initial displacement.
- Uses an independent noise seed.
- Evaluates prediction performance using RMSE and mean absolute error (MAE).

### Research and Diagnostics

- Multi-frequency experiment comparison.
- Repeated-trial robustness analysis.
- Residual analysis and decomposition.
- Initial-condition investigation.
- Parameter identifiability diagnostics.

## 6. Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python |
| Numerical Computing | NumPy |
| Scientific Computing | SciPy |
| Data Analysis | Pandas |
| Visualisation | Matplotlib |
| Testing | Pytest |
| Development Environment | VS Code |

## 7. Repository Structure

```text
OMNIS/
│
├── core/
│   ├── parameter_estimator.py
│   └── validator.py
│
├── domains/
│   ├── __init__.py
│   └── physics/
│       ├── __init__.py
│       ├── simulator.py
│       └── observer.py
│
├── experiments/
│   ├── __init__.py
│   └── spring_mass/
│       ├── __init__.py
│       ├── collect_data.py
│       ├── collect_experiment_b.py
│       ├── compare_experiments.py
│       ├── initial_displacement_test.py
│       ├── initial_velocity_experiment.py
│       ├── known_initial_state_test.py
│       ├── noise_vs_residuals.py
│       ├── plot_residual_decomposition.py
│       ├── repeated_decomposition.py
│       ├── residual_analysis.py
│       ├── residual_decomposition.py
│       ├── robustness_analysis.py
│       ├── validate_model.py
│       └── visualize.py
│
├── docs/
│   ├── project-charter.md
│   └── research-specification.md
│
├── tests/
│   ├── test_observer.py
│   ├── test_parameter_estimator.py
│   ├── test_simulator.py
│   └── test_validator.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

Generated research outputs are excluded from version control through `.gitignore`.

## 8. Installation

### Step 1 — Clone the repository

```bash
git clone https://github.com/RishikeshJogdand/OMNIS.git
cd OMNIS
```

### Step 2 — Create a virtual environment

```bash
python3 -m venv .venv
```

### Step 3 — Activate the environment

For macOS and Linux:

```bash
source .venv/bin/activate
```

### Step 4 — Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 9. Running the Demonstrator

### Step 1 — Collect Observations

```bash
python -m experiments.spring_mass.collect_data
```

This generates simulated observations and saves the training data under `research_results/`.

### Step 2 — Estimate Parameters and Validate

```bash
python -m experiments.spring_mass.validate_model
```

This estimates system parameters and evaluates predictions against a separate synthetic experiment.

## 10. Testing

Run the test suite:

```bash
python -m pytest -v
```

**Recorded Beta 0.1 development test results:**

| Metric | Recorded result |
|---|---:|
| Tests passed | 28 |
| Overall test coverage | 79% |

These figures describe a recorded development test run. They are not a guarantee of performance across real-world systems.

## 11. Research Limitations

Beta 0.1 has important limitations:

1. The demonstrator uses a predefined mathematical model.
2. The simulator generates synthetic observations rather than real-world sensor measurements.
3. The estimator assumes zero initial velocity.
4. Parameter uncertainty estimates are approximate.
5. Independent validation is performed on another synthetic experiment using the same underlying benchmark parameters.
6. Automated hypothesis generation and autonomous experiment selection are not implemented.
7. Universal cross-domain system understanding has not been demonstrated.

These limitations define the current research boundary and should not be confused with completed capabilities.

## 12. Research Roadmap

Potential future research directions include:

- Improving estimation when initial conditions are unknown.
- Expanding identifiability and uncertainty analysis.
- Investigating automated experiment selection.
- Introducing additional physical-system demonstrators.
- Exploring reusable domain adapters.
- Developing evidence-based hypothesis generation.
- Investigating hybrid autonomy with human approval for consequential actions.

Roadmap items are proposed research directions, not current release features.

## 13. Documentation

Project documentation:

- [Project Charter](docs/project-charter.md)
- [Research Specification](docs/research-specification.md)

## 14. Research Integrity and Safety

OMNIS is being developed as an evidence-centred research project.

Its conclusions should be supported by observations, explicit assumptions, reproducible experiments, and independent validation.

Future autonomous capabilities should retain human approval for consequential or physical actions.

## 15. License

No open-source license has been selected yet. All rights are reserved by default until a license is added.

---

**OMNIS — Towards Evidence-Based System Understanding**

*Research first. Evidence before conclusions.*
