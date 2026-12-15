# OMNIS — System Architecture

**Architecture specification:** Beta 0.1  
**Status:** Research prototype

## 1. Purpose

This document describes the implemented technical architecture of OMNIS Beta 0.1 and separates it from the broader proposed architecture.

OMNIS is an independent research initiative exploring evidence-centred methods for investigating unfamiliar systems. The current release establishes an initial demonstrator using a synthetic damped spring-mass system.

## 2. Implemented architecture

```mermaid
flowchart TD
    A["Synthetic spring-mass simulator"] --> B["Physics observer"]
    B --> C["Parameter estimator"]
    C --> D["Independent validator"]
    D --> E["Research diagnostics"]
    E --> F["Prediction errors: RMSE / MAE"]
    E --> G["Parameter recovery"]
    E --> H["Identifiability and correlation"]
    E --> I["Residual and robustness analysis"]
```

### Component responsibilities

| Component | Responsibility |
|---|---|
| Simulator | Generates synthetic physical-system behaviour. |
| Observer | Collects measurements and adds controlled measurement noise. |
| Parameter estimator | Estimates mass, damping, and stiffness from observations. |
| Validator | Evaluates predictions against separately generated synthetic observations. |
| Research diagnostics | Examines prediction error, parameter recovery, identifiability, correlations, residuals, and robustness. |

## 3. Mathematical foundation

The physics demonstrator uses:

\[
m\ddot{x}+c\dot{x}+kx=F(t)
\]

Where:

- \(m\) is mass (kg).
- \(c\) is the damping coefficient (N·s/m).
- \(k\) is spring stiffness (N/m).
- \(x\) is displacement (m).
- \(F(t)\) is external force (N).

The synthetic benchmark uses mass = 2.0 kg, damping = 0.8 N·s/m, and stiffness = 20.0 N/m. These values provide ground truth for evaluating parameter recovery; they are not measurements of a real physical object.

## 4. Parameter estimation

The estimator uses numerical integration and nonlinear least-squares optimisation:

- `scipy.integrate.solve_ivp` for model simulation.
- `scipy.optimize.least_squares` for parameter fitting.
- Displacement residuals to measure the difference between observations and predictions.
- Jacobian-based diagnostics for parameter sensitivity and identifiability.

The current estimator uses bounded optimisation and assumes zero initial velocity. Initial conditions are not fully estimated as unknown parameters in Beta 0.1.

## 5. Validation and diagnostics

The project evaluates the fitted model using a separately generated synthetic experiment.

Recorded validation dimensions include:

- Root Mean Square Error (RMSE).
- Mean Absolute Error (MAE).
- Parameter recovery error against known synthetic benchmark values.
- Scaled Jacobian condition number.
- Parameter correlation.
- Repeated-trial robustness.
- Residual behaviour.

These measurements provide evidence about the current synthetic demonstrator. They do not establish real-world generalisation.

## 6. Experimental findings and limitations

Initial multi-frequency experiments showed a lower condition number and improved mean recovery errors for damping and stiffness in the tested configuration. Mass recovery was approximately unchanged, and residual RMSE was slightly higher.

The repeated-trial investigation used 20 paired noise seeds. The multi-frequency configuration had lower mean parameter error in 16 of the 20 paired trials.

The uncertainty analysis identified poor approximate confidence-interval coverage for some parameters. Mass and stiffness also remain strongly correlated.

These findings motivate further investigation of parameter identifiability, initial conditions, residual structure, and uncertainty calibration.

## 7. Proposed long-term architecture

The following diagram represents the research vision. It is not a description of implemented Beta 0.1 functionality.

```mermaid
flowchart TD
    A["OMNIS Observe"] --> B["OMNIS Structure"]
    B --> C["OMNIS Reason"]
    C --> D["OMNIS Experiment"]
    D --> E["Human approval gate"]
    E --> F["OMNIS Validate"]
    F --> G["OMNIS Reconstruct"]
    G --> H["Evidence-based system model"]
    H --> C
```

### Proposed modules

1. **OMNIS Observe:** Collect evidence, measurements, and system behaviour.
2. **OMNIS Structure:** Identify components, states, inputs, outputs, and relationships.
3. **OMNIS Reason:** Develop competing hypotheses and candidate models.
4. **OMNIS Experiment:** Propose informative experiments.
5. **Human approval gate:** Require authorisation before consequential physical experiments or external actions.
6. **OMNIS Validate:** Compare predictions with independent observations.
7. **OMNIS Reconstruct:** Produce validated system representations.

The complete reasoning loop, including automated hypothesis generation and autonomous experiment selection, is not implemented in Beta 0.1.

## 8. Design principles

- Evidence before conclusions.
- Separate observations from assumptions.
- Validate predictions independently.
- Preserve reproducible experiments.
- Report uncertainty and limitations.
- Use modular domain-specific adapters as a future design objective.
- Require human oversight for consequential actions.
- Do not claim general intelligence or cross-domain capability without experimental evidence.

## 9. Future research milestones

| Research direction | Objective |
|---|---|
| Initial-condition estimation | Investigate estimation when initial state is unknown. |
| Uncertainty calibration | Improve statistical reliability of parameter intervals. |
| Robustness | Expand testing across noise and excitation conditions. |
| Additional demonstrators | Evaluate other physical systems. |
| Autonomous investigation | Research hypothesis generation and experiment selection. |
| Cross-domain reuse | Test whether shared methods transfer across domains. |

These are proposed research directions, not release commitments.

## 10. Conclusion

OMNIS Beta 0.1 demonstrates an initial pipeline for synthetic system simulation, parameter estimation, diagnostics, and independent prediction validation.

The broader objective is to investigate whether these capabilities can contribute to a reusable architecture for understanding unfamiliar systems. That objective requires further experiments, additional domains, and stronger validation before generalisation can be claimed.

**Understand through evidence. Test through experiments. Validate independently.**
