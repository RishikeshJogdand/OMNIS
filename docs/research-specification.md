# OMNIS — Universal System Understanding Intelligence

**Research Specification — Version 1.1**\
**Current Release: Beta 0.1**

## 1. Mission

Develop an evidence-centred intelligence architecture that investigates unfamiliar systems through observation, structural decomposition, hypothesis generation, experiment planning, mathematical modelling, and independent validation.

OMNIS aims to develop reusable capabilities for understanding systems across scientific and engineering domains.

The long-term mission is broader than the current prototype. Beta 0.1 establishes an initial research foundation using a controlled physics simulation.

## 2. Core Research Question

Can a shared reasoning architecture learn useful models of unfamiliar systems by combining observations, structural decomposition, causal experiments, mathematical modelling, and evidence-based reasoning?

## 3. Research Hypothesis

A modular architecture combining evidence representation, competing hypotheses, informative experiment selection, mathematical modelling, and independent validation may support system understanding across different domains.

This hypothesis remains a research objective. Cross-domain generalisation has not yet been demonstrated.

## 4. Core Reasoning Loop — Proposed Architecture

The intended OMNIS reasoning loop consists of:

1. Observe the system.
2. Decompose it into components, states, inputs, and outputs.
3. Generate competing hypotheses.
4. Predict what each hypothesis would produce.
5. Select an informative experiment.
6. Obtain human approval where physical experiments or consequential actions are involved.
7. Compare predictions against observations.
8. Update confidence and reconstruct the system model.

**Implementation status:** Beta 0.1 implements selected system simulation, parameter estimation, diagnostic analysis, and validation capabilities. The complete autonomous reasoning loop, including automated hypothesis generation and experiment selection, is not yet implemented.

## 5. Initial Demonstrator — Physics

### 5.1 Research Objective

Investigate a simulated damped spring-mass system and estimate its physical parameters from synthetic observations.

### 5.2 Mathematical Model

The system is represented by:

\[
m\ddot{x}+c\dot{x}+kx=F(t)
\]

Where:

- \(m\): Mass (kg)
- \(c\): Damping coefficient (Ns/m)
- \(k\): Spring stiffness (N/m)
- \(x\): Displacement (m)
- \(F(t)\): External force (N)

### 5.3 Benchmark Parameters

The simulation uses the following known benchmark values:

| Parameter | Ground-truth value |
|---|---:|
| Mass | 2.0 kg |
| Damping coefficient | 0.8 Ns/m |
| Spring stiffness | 20 N/m |

These values provide controlled ground truth for evaluating parameter recovery.

The estimator receives observed time, force, and displacement data rather than direct access to the hidden benchmark parameters.

### 5.4 Beta 0.1 Implemented Capabilities

The current prototype includes:

- Damped spring-mass system simulation.
- Synthetic observation generation with configurable noise.
- Nonlinear parameter estimation.
- Independent prediction validation using separately generated test data.
- Parameter identifiability diagnostics.
- Approximate parameter uncertainty and correlation analysis.
- Multi-frequency excitation experiments.
- Repeated-trial robustness investigations.
- Residual and initial-condition investigations.

These capabilities form an initial experimental foundation. They do not establish general-purpose system understanding.

## 6. Validation Framework

OMNIS uses the following validation dimensions:

### 6.1 Parameter Recovery

Measure the difference between estimated parameters and known benchmark values.

### 6.2 Independent Prediction Validation

Evaluate predictions against separately generated observations that were not used during parameter estimation.

### 6.3 Identifiability

Investigate whether available observations and experimental inputs contain sufficient information to distinguish system parameters.

### 6.4 Robustness

Repeat experiments under controlled variations, including noise and excitation conditions, to evaluate estimation stability.

### 6.5 Residual Analysis

Investigate the structure of prediction errors to identify unexplained behaviour and potential model limitations.

### 6.6 Evidence and Reproducibility

- Preserve experiment configurations and assumptions.
- Record the source of observations and benchmark values.
- Make experiments reproducible.
- Report limitations and uncertainty.
- Avoid presenting approximate statistical estimates as established confidence guarantees.

**Important limitation:** The current validation is based on a simulated system with a known mathematical model. It is not yet evidence of successful reconstruction of real-world unknown systems.

## 7. Safety and Research Integrity

- Begin with simulation and synthetic data.
- Require human approval before physical experiments.
- Require human approval for consequential or destructive actions.
- Link conclusions to supporting evidence.
- Report uncertainty and assumptions honestly.
- Do not present unsupported hypotheses as facts.
- Compare results against appropriate existing methods.
- Preserve reproducibility and experimental integrity.

## 8. Scope and Release Definition

### OMNIS Beta 0.1 — Current Scope

The initial release focuses on a controlled physics demonstrator.

Its purpose is to establish and test the foundations of:

- System simulation.
- Observation and data generation.
- Mathematical parameter estimation.
- Independent validation.
- Identifiability and robustness analysis.
- Evidence-based experimental investigation.

### Known Limitations

- Only the simulated spring-mass physics domain has been demonstrated.
- The underlying mathematical model is known.
- The production estimator does not fully estimate unknown initial conditions.
- Uncertainty estimates are approximate and require further statistical investigation.
- Residual structure and model assumptions remain research topics.
- Real-world experimental validation has not been established.
- Automated hypothesis generation and autonomous experiment selection are not implemented.

### Future Research Scope

After the initial prototype has been evaluated, future work may investigate:

- Automated hypothesis generation.
- Informative experiment selection.
- Additional physics systems.
- Software and infrastructure systems.
- Hardware and electronic systems.
- Mechanical and industrial systems.
- Cross-domain model reuse and transfer.

Cross-domain capabilities must be demonstrated experimentally rather than assumed from the architecture.

## 9. Constraints

- Initial budget: ideally zero.
- Local-first development.
- Open-source tools.
- Prefer reproducible experiments.
- Avoid unnecessary paid APIs and services.
- Develop incrementally through measurable research milestones.

## 10. Research Principle

OMNIS should distinguish observation from interpretation, hypotheses from conclusions, and demonstrated capabilities from future objectives.

The central principle is:

**Understand systems through evidence, test explanations through experiments, and validate conclusions independently.**
