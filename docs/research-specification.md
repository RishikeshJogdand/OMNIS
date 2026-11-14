# OMNIS — Universal System Understanding Intelligence

## Mission
Develop an evidence-centred intelligence architecture that investigates
unfamiliar systems through observation, decomposition, hypothesis generation,
experiment planning, and validation.

## Core Research Question
Can a shared reasoning architecture learn useful models of unfamiliar systems
by combining observations, structural decomposition, causal experiments,
mathematical modelling, and evidence-based reasoning?

## Research Hypothesis
A modular architecture combining evidence representation, competing
hypotheses, informative experiment selection, and independent validation
can support system understanding across different domains.

## Core Reasoning Loop
1. Observe the system.
2. Decompose it into components, states, inputs, and outputs.
3. Generate competing hypotheses.
4. Predict what each hypothesis would produce.
5. Select an informative experiment.
6. Obtain human approval where physical experiments are involved.
7. Compare predictions against observations.
8. Update confidence and reconstruct the system model.

## Initial Demonstrator: Physics
Investigate an unknown damped spring-mass system.

Ground-truth model:
m*x'' + c*x' + k*x = F(t)

Hidden parameters:
- Mass: 2.0 kg
- Damping coefficient: 0.8 Ns/m
- Spring stiffness: 20 N/m

OMNIS must estimate these parameters from synthetic observations.

## Validation
- Parameter recovery error
- Prediction error on unseen observations
- Competing model selection accuracy
- Evidence provenance
- Reproducibility
- Explicit uncertainty reporting

## Safety and Research Integrity
- Begin with simulation and synthetic data.
- Require human approval before physical experiments.
- Link conclusions to supporting evidence.
- Report uncertainty honestly.
- Do not present unsupported hypotheses as facts.
- Compare results against existing methods and research.

## Initial Scope
OMNIS Alpha 0.1 will demonstrate the physics experiment.
Cross-domain adapters will be considered after the initial prototype
has been tested.

## Constraints
- Initial budget: ideally zero.
- Local-first development.
- Open-source tools.
- Initial prototype target: 45 days.
