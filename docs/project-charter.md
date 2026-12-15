# OMNIS
## Universal System Understanding Intelligence

**Project Charter — Version 1.1**\
**Current Release: OMNIS Beta 0.1**

## 1. Vision

Build an open, extensible intelligence platform capable of investigating, understanding, modelling and reconstructing unfamiliar systems across scientific and engineering domains.

This is the long-term research vision. The current implementation is an early research prototype, not a completed universal intelligence platform.

## 2. Dual Mission

### A. Universal Scientific Discovery

- Investigate unfamiliar scientific phenomena.
- Identify patterns and governing relationships.
- Generate competing hypotheses.
- Design informative experiments.
- Evaluate mathematical and computational models.
- Support reproducible scientific research.

### B. Universal Engineering Reconstruction

- Investigate unfamiliar software systems.
- Reconstruct architectures and dependencies.
- Analyse hardware and electronic systems.
- Understand mechanical systems and interactions.
- Develop behavioural and structural models.
- Support authorised engineering analysis and reverse engineering.

## 3. Core Research Question

Can a shared, evidence-centred intelligence architecture investigate unfamiliar systems across domains through observation, decomposition, competing hypotheses, causal experimentation, mathematical modelling and independent validation?

## 4. Proposed Core Architecture

1. **OMNIS-Observe:** Collect evidence and measurements.
2. **OMNIS-Structure:** Identify components and relationships.
3. **OMNIS-Reason:** Generate hypotheses and candidate models.
4. **OMNIS-Experiment:** Select informative experiments.
5. **OMNIS-Validate:** Test predictions and quantify uncertainty.
6. **OMNIS-Reconstruct:** Produce validated system models.

These are architectural objectives. Not all six capabilities are implemented in Beta 0.1.

## 5. Hybrid Autonomy

The long-term system may independently analyse evidence, generate hypotheses, propose experiments and evaluate results.

Human approval is required before consequential physical experiments, potentially destructive tests and sensitive external actions.

All activities must respect authorisation and safety boundaries.

## 6. Scientific Integrity

- Evidence before conclusions.
- Explicit uncertainty reporting.
- Separation of observations and assumptions.
- Reproducible experiments.
- Independent validation.
- Comparison against existing methods.
- No unsupported claims of discovery.

## 7. Initial Demonstrator: OMNIS Beta 0.1

**Domain:** Physics\
**System:** Simulated damped spring-mass system.

The demonstrator investigates a synthetic system governed by:

`m*x'' + c*x' + k*x = F(t)`

Benchmark parameters:

- Mass: 2.0 kg
- Damping: 0.8 Ns/m
- Stiffness: 20 N/m

The estimator receives observed time, force and displacement data. It estimates the system parameters without receiving the hidden benchmark parameters as estimator inputs.

### Implemented capabilities

- Spring-mass system simulation.
- Synthetic observation generation with configurable noise.
- Nonlinear parameter estimation.
- Independent prediction validation using separately generated test data.
- Parameter identifiability diagnostics.
- Approximate uncertainty and parameter-correlation diagnostics.
- Multi-frequency excitation experiments.
- Repeated-trial robustness and residual investigations.

### Known limitations

- The current demonstrator is limited to a simulated physics system.
- The benchmark follows a known mathematical model.
- Initial conditions are not fully estimated as unknown parameters by the production estimator.
- Uncertainty intervals are approximate and depend on statistical assumptions that require further investigation.
- Residual analysis indicates that model errors and residual structure require additional study.
- No real-world experimental validation has been established.

## 8. Long-Term Domains

- Physics and scientific research.
- Software and computational systems.
- Hardware and electronics.
- Mechanical and industrial systems.
- Other unfamiliar systems where suitable evidence and safe investigation methods exist.

Cross-domain transfer must be demonstrated experimentally before it is claimed.

## 9. Development Roadmap

- Phase 1: Scientific foundation.
- Phase 2: Trustworthy reasoning and uncertainty.
- Phase 3: Autonomous scientific investigation.
- Phase 4: Engineering reconstruction.
- Phase 5: Shared cross-domain intelligence.
- Phase 6: Open research platform.

## 10. Definition of Success

**Technical:** Reliably investigate and reconstruct unfamiliar systems.

**Research:** Demonstrate reproducibility and measurable improvements against relevant existing methods.

**Cross-domain:** Reuse the shared reasoning architecture across multiple domains.

**Adoption:** Researchers and engineers use OMNIS for meaningful work.

**Long-term impact:** Accelerate scientific understanding and engineering.

## 11. Constraints

- Initial budget: ₹0–₹1,000.
- Prefer local-first development.
- Use open-source tools.
- Avoid paid APIs during the initial prototype.
- Maintain modular architecture.
- Develop through measurable milestones.
- Continue independent career and income development.

## 12. Guiding Principle

Understand through evidence.\
Discover through experiments.\
Reconstruct through validated reasoning.

OMNIS is intended to become an evidence-centred intelligence platform, not merely a chatbot that explains systems.
