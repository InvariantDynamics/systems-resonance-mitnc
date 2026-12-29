# Toward a Theory of System Resonance

*Structural Pressure, Friction, Reducibility, and Bounded Resonance Episodes*

**Zachary C. Nickens**  
Resonance Systems / Invariant Dynamics

**Draft 2.0 — August 2, 2026**

**Research status.** This paper combines an E0 theoretical synthesis with E1
executable contracts and bounded E2 internal results from the Systems Resonance
research harness. The results calibrate instruments, preserve null and negative
outcomes, and establish one exact-roster candidate pocket of computational
reducibility. They do not establish a qualified resonance episode, external
domain validity, independent replication, mechanism, scaling, allometry, or
product readiness.

**Version note.** Draft 2.0 preserves Draft 1.5 as a genuine predecessor while
incorporating the reducibility-first correction, the exact eight-component
executable certificate, controlled Duffing and double-integrator findings, the
G6 measurement-semantics nullification, the narrow Pythia 410M G4 result, and
the blocked G5 localization boundary.

## Contents

- [Abstract](#abstract)
- [1. Introduction](#introduction)
- [2. Position within the Existing Research Program](#position-within-the-existing-research-program)
- [3. Scientific Context and Construct Boundaries](#scientific-context-and-construct-boundaries)
- [4. System, Task, Observer Frame, and Structural Pressure](#sec-system-model)
- [5. Friction as Burden, Excess, and Observation](#sec-friction)
- [6. A Task-Conditioned Resonance Certificate](#sec-resonance)
- [7. Observability, Reducibility, and Navigability](#sec-reducibility)
- [8. Horizon and TypedWorld as an Applied Research Architecture](#sec-horizon)
- [9. Implemented Evidence and Theory Revision](#sec-evidence-update)
- [10. A Falsifiable Research Program](#sec-research-program)
- [11. Discussion and Limitations](#discussion-and-limitations)
- [12. Conclusion](#conclusion)
- [Appendix A. Notation and Construct Glossary](#app-notation)
- [Appendix B. Claim Ledger and Evidence Requirements](#app-claims)
- [Endnotes](#endnotes)
- [Bibliography](#bibliography)

<a id="abstract"></a>

## Abstract

Engineering practice commonly responds to resistance by adding force: more
compute, labor, capital, redundancy, or control. Yet acceptable output sustained
only through persistent correction may conceal exported burden, fragility, or
an invalid model of the system boundary. This paper proposes *system
resonance* as an observer-relative, task-conditioned episode inside a
demonstrated pocket of computational reducibility. A lower-cost shortcut must
first answer a declared query within frozen error, coverage, horizon, and cost
bounds. Only then may an eight-component certificate ask whether the shortcut
pocket is also useful, sustainable, recoverable, observable, and bounded. The
proposal generalizes an engineering intuition associated with physical
resonance without claiming that software, neural, organizational, or
sociotechnical systems are literally oscillators.

The theory is developed inside an existing research program on Structural
Observability, Perceptual Shadows, Decision Geometry, Structural
Spectrography, and Structural Neural Observability. It introduces an
observer-relative structural-pressure signature rather than presuming a
universal scalar potential; distinguishes directional misalignment from total
friction; represents noncommensurate burdens through Pareto or declared
lexicographic order; defines intrinsic friction as a conditional minimum or
nondominated frontier; and propagates estimator bounds into uncertainty for
extrinsic friction. In this framework, site reliability engineering toil is a
familiar human-labor projection of extrinsic friction, but not its full extent.
Friction can reveal model error, hidden coupling, and constraint conflict,
although friction is not automatically informative. “Move toward friction”
therefore becomes a risk-bounded active-observation policy, not an instruction
to maximize organizational conflict or operational failure.

The paper rejects a generic high-gain ratio as sufficient. High response can
indicate destructive oscillation, fragility, saturation, or a weak baseline.
The certificate therefore contains exactly eight components: computational
shortcut gain, dissipation, intervention burden, component stress, return
probability, recovery cost, structural observability, and boundary confidence.
Missing, non-finite, or threshold-straddling evidence fails closed or returns
`abstain`; the full vector precedes any policy scalarization.

Draft 2.0 also reports what happened when the proposal was made executable.
Controlled Duffing studies implemented all eight components and separated
gain-only false positives, but two degradation fixtures failed their
informativeness gates. A double-integrator study exposed a safety–coverage
tradeoff, after which a frozen measurement-semantics kill test nullified the
claim that the current structural-observability score provided unique safety
value beyond correct censored-measurement handling. A separately frozen neural
trial found a narrow Pythia 410M affine shortcut candidate: normalized macro
error $0.499436$ against a $0.5$ tolerance, five of six primary groups within
tolerance, one retained $1.288947$ outlier, and positive fully burdened
recurring-60 FLOP gain. This is E2 exact-roster evidence for candidate
reducibility, not resonance, transfer, mechanism, scaling, or measured
operational savings. Atlas admission, localization measurement, and replication
remain unperformed. The result is a revised theory, an auditable instrument,
and a bounded evidence record rather than a completed general science of
resonance.

**Keywords:** complex dynamical systems; structural
observability; resonance; friction; toil; computational reducibility; active
observation; neural geometry; systems intelligence

**Author's note.** The phrase “move toward friction” is attributed here
to a lesson Kit Merker gave the author years ago. The wording is reconstructed
from memory and should be read as a paraphrase rather than a verified direct
quotation.

<a id="introduction"></a>

## 1. Introduction

Most engineering is concerned with overcoming resistance. When systems begin
to strain, we add compute, labor, capital, redundancy, process, or control. We
make components stronger. We increase the rate at which we can detect a
failure, route around it, and restore a known state. These interventions are
often necessary, and any serious theory of complex systems must preserve the
value of repair, reliability, and operational discipline. But greater applied
force does not necessarily produce a healthier system. A platform that meets
its service objective only through continuous emergency intervention may be
available without being coherent. An organization that increases output by
consuming its people may be productive on a quarterly report while destroying
the components that make future production possible. A neural or computational
system that exhibits a large response to a small perturbation may be highly
sensitive rather than constructively aligned.

The alternative is not passivity. It is resonance: the discovery and
cultivation of configurations in which structure, dynamics, observation, and
intervention support one another strongly enough that useful behavior is
amplified without a proportional increase in dissipative effort or component
stress. Physics supplies the canonical intuition. When a forcing function
aligns with a natural mode, a system may produce a response whose amplitude is
large relative to the applied input. Yet physics also supplies the warning.
Resonance can destroy a bridge, saturate a component, or drive a nonlinear
system across a bifurcation. A generalized theory cannot equate resonance with
high gain alone. It must distinguish constructive amplification from
destructive amplification and must make sustainability, controllability, and
recovery part of the definition.[^note-1]

This paper asks whether that intuition can be stated with sufficient precision
to become useful beyond literal oscillatory mechanics. The answer is
necessarily conditional. Software systems, organizations, neural networks,
markets, and careers are not interchangeable physical objects. Their states,
inputs, constraints, outputs, and costs are established through different
measurement practices. Any proposal that describes all of them with the same
metaphor, while leaving its observables undefined, produces rhetoric rather
than science. The purpose here is therefore not to announce that all complex
systems resonate. It is to define the conditions under which a claim of system
resonance would be meaningful, measurable, and capable of being disproved.

The motivating engineering heuristic is personal. Years ago, Kit Merker taught
me to *move toward friction*: in an organization, in a technical stack,
and in a career. The exact sentence has changed in my memory, but the lesson
has not. Friction is where assumptions fail, where interfaces reveal their
actual contracts, where incentives diverge from declared purpose, and where
the cost of an incomplete model becomes visible. The instruction was never to
glorify difficulty. It was to treat resistance as information and to understand
why a system requires more force than it should.[^note-2]

At first glance, moving toward friction appears to contradict the pursuit of
resonance. It does not. Friction is an observation; resonance is a candidate
destination. We move toward friction to locate the places where our model is
wrong, our trajectory is poorly aligned, or our system has accumulated
avoidable burden. We do not remain there. We infer the geometry that produced
the resistance, determine which part of the burden is unavoidable, and search
for a configuration in which useful effort propagates instead of dissipating.
This progression—observation, discrimination, redesign, and verified
intervention—is the practical spine of the theory.

The cave offers an intuitive representation. Imagine entering an unexplored
cave through a narrow tunnel. The geometry admits little meaningful choice.
If the passage continues for a kilometer, traversing that kilometer may be the
only way to reach its end. Every step is part of the computation. Then the
tunnel opens into a chamber. The chamber contains vastly more accessible
coordinates, yet crossing it does not require tracing a space-filling curve
through each one. Walls, ridges, openings, gradients, and other structure
permit shorter paths. The shortcut is not imposed by the observer. It is latent
in the geometry and becomes available when the observer can represent enough
of that geometry to navigate it.

The tunnel and chamber should not be mistaken for a proof about computational
irreducibility. They distinguish two empirical possibilities. In one region,
no shortcut is available within a declared model class and resource profile.
In another, a compressed model supports a bounded-error transition or
decision. The broader system may remain computationally difficult while
containing local pockets of reducibility. Structural Observability concerns
the conditions under which those pockets and their boundaries can be
identified from a particular observer frame. Resonance adds a different
question: when does the path through such a region not merely reduce
computation, but also align useful dynamics with the structure well enough to
lower dissipation, corrective effort, and stress?

This distinction matters because four properties that are often collapsed are
not equivalent:

1. A region may be observable without being easily controllable.

2. A region may be locally reducible without producing a sustainable operating regime.

3. A configuration may produce high gain while being destructive or fragile.

4. A system may be stable while producing little useful work.

A theory of resonance must therefore be task-conditioned, observer-relative,
and resource-bounded. It must say what counts as useful behavior; which
disturbances, interventions, and horizons matter; how stress and dissipation
are measured; what the observer can access; and how uncertain the boundary of
the claimed region remains. Without these declarations, “resonance” becomes
a retrospective label applied to whatever outcome appears desirable.

The present paper develops such a conditional framework. It begins by placing
system resonance within an existing body of work on Structural Observability,
Perceptual Shadows, Decision Geometry, Structural Spectrography, Neural
Tomology and Tomography, and Structural Neural Observability. This placement
is not cosmetic. The observer-frame discipline prevents the theory from
claiming access to an unmediated system state. The computational-irreducibility
work prevents shortcut non-discovery from becoming a proof that no shortcut
exists. Decision Geometry prevents structural pressure from being treated as
an unexplained physical force. Structural Spectrography provides a proposed
measurement family for temporal structural change. Neural Geometry provides a
specialized and falsifiable domain in which alignment, representational
structure, and intervention can be studied without assuming that any geometric
description is automatically causal.

The formal development then makes seven contributions. First, it defines a
system and task relative to an observer frame and resource profile. Second, it
introduces a vector-valued structural-pressure signature, denoted
$\boldsymbol{K}_f(x,t)$, while explicitly refusing to assume that the pressures of a
complex sociotechnical system combine into a universal scalar potential.
Third, it distinguishes scalarizable burden from non-additive burden vectors,
defines intrinsic friction as a conditional minimum or Pareto frontier, and
propagates estimator bounds into extrinsic-friction uncertainty. This permits
operational toil to be located as one human-cost projection of a broader class
of avoidable resistance. Fourth, it formalizes moving toward friction as
risk-bounded active observation whose value depends on expected information
gain, not on the magnitude of resistance alone. Fifth, it requires a positive,
observer-relative computational shortcut before a claim-bearing resonance
evaluation and binds certificate task gain to that shortcut's declared cost
advantage. Sixth, it defines an exact eight-component, vector-thresholded
resonance certificate over an adaptive evaluation horizon rather than a single
optimizing ratio. Seventh, it reports the implemented research trajectory,
including positive calibrations, failed informativeness gates, a
measurement-semantics nullification, and one narrow neural reducibility
candidate.

The claim remains intentionally narrower than the ambition. The repository now
shows that the instrument can execute, abstain, preserve negative results, and
replay a bounded neural shortcut result. It does not establish a universal law
of resonance or even one qualified resonance episode. It does not demonstrate
that Horizon can autonomously heal production systems into an optimal
configuration. It does not show that organizational friction has a literal
gradient, nor that neural representations form a smooth manifold at every
useful scale. It proposes a theory precise enough to fail and records where the
first implementations did fail. That is evidence of a functioning research
program, not the conclusion of one.

<a id="position-within-the-existing-research-program"></a>

## 2. Position within the Existing Research Program

System resonance enters an active research program rather than an empty
conceptual space. The program has developed across papers, formal
specifications, experimental repositories, and public essays that do not all
carry the same evidentiary weight. A scientific account must preserve those
differences. A formal definition can establish a contract without validating
the phenomenon named by the contract. A repository can demonstrate that an
instrument or pipeline exists without showing that its output is a valid
measurement of the proposed construct. A synthetic experiment can establish
behavior under controlled assumptions without supporting external
generalization. A public essay can preserve intellectual provenance and
motivation without functioning as independent evidence.

The immediate foundation is Structural Observability. In its current formal
specification, Structural Observability describes what can be inferred about a
system's structure from bounded observations made through a declared observer
frame. The frame determines projection, measurement, granularity, and
interpretive commitments. Structural Observability therefore does not identify
a property that a system possesses in isolation. It identifies a relation among
a system, a frame, a target, a task, and a resource profile.[^note-3]
This relational discipline is indispensable to the resonance proposal.
Alignment visible to one frame may disappear under another; a low-burden
trajectory for one task may be irrelevant or unsafe for another.

The manuscript *Structural Observability under Computational
Irreducibility* adds a second constraint. It distinguishes structural closure,
task adequacy, empirical shortcut non-discovery, and proof of irreducibility.
A bounded observer may answer a declared query without reconstructing the full
system. Conversely, repeated failure to construct a shortcut within one
surrogate class does not prove that no shortcut exists. The manuscript
therefore treats reducibility as local, task-relative, and empirical unless a
stronger computational result is available.[^note-4] The present paper inherits that distinction.
The chamber in the motivating analogy is not declared reducible because it
looks open. Reducibility must be demonstrated by a compressed representation
or policy that achieves a declared transition or inference within bounded
error and cost.

*Perceptual Shadows* supplies a narrower result with a clearer evidence
class. It studies how locally plausible guidance can be distorted under limited
observability and tests the claim in a bounded synthetic environment. Its
importance for the present theory is methodological: a locally coherent signal
need not point toward a globally viable trajectory. A system can appear
aligned within a restricted projection while moving toward a boundary,
bottleneck, or failure state that the observer cannot see.[^note-5] Any resonance
certificate must therefore contain an observability term and a boundary term.
Useful amplification measured inside a perceptual shadow is not enough.

Decision Geometry contributes a complementary language. It represents
decisions as trajectories through feasible regions formed by composed
constraints rather than as motion under vaguely specified forces. That choice
is important for the present use of structural pressure. Technical,
organizational, informational, and economic pressures may constrain the same
trajectory, but they do not necessarily share units or combine into a
conservative field. Decision Geometry encourages us to model feasibility,
slack, active boundaries, and projection explicitly before invoking gradients
or flow.[^note-6] This paper consequently treats
$\boldsymbol{K}_f$ as a structural-pressure signature. Scalarization is permitted
only after weights, units, frame, and metric have been declared.

Structural Spectrography extends Structural Observability from a static or
snapshot-oriented question toward a proposed family of temporal measurements.
Its central interest is whether structural change can be detected,
discriminated, and tracked across observer frames. The working paper
*From Neural Geometry to Structural Spectrography* is explicit that this
is a research bridge, not a validation result, and that product interfaces sit
downstream from the science.[^note-7] Resonance depends on this temporal layer.
A configuration that appears favorable at one instant but rapidly drifts,
saturates, or requires growing corrective effort is not a resonant region in
the sense proposed here.

The neural branch of the program provides a specialized test domain. The
current Structural Neural Observability framework asks whether observer frames
preserve task-relevant aspects of latent representational geometry. Structural
Abstraction Tomography supplies implemented diagnostic infrastructure, while
tomological and reconstruction outputs remain bounded by their documented
evidence stage. Current repository artifacts support synthetic controls,
prompt fixtures, smoke tests, cyclic contracts, diagnostic chains, surrogate
observers, and portions of an observer/evaluator interface; they do not
establish safe steering, mechanistic identification, or production
readiness.[^note-8] The resonance theory will be useful to this branch only if it
produces discriminating experiments beyond relabeling existing geometry scores.

The earlier synthesis *Knowledge as Observable Geometry* supplies the
program's broader ontological motivation: knowledge is approached through
observable relational structure, decision trajectories, and reconstruction
under bounded access.[^note-9]
That manuscript is theoretical synthesis. It does not become independent
validation merely because the present paper is compatible with it. Compatibility
across internal manuscripts establishes coherence and intellectual lineage,
not replication.

### 2.1. Corpus crosswalk

Table [1](#tab-corpus-crosswalk) states the role of each branch in the proposed
theory. The table is also a boundary document. It prevents the resonance
construct from absorbing earlier terms, and it prevents a product architecture
from being presented as the empirical completion of the science.

<a id="tab-corpus-crosswalk"></a>

**Table 1. Relationship of system resonance to the existing research
program.**

| **Research branch** | **Construct contributed** | **Boundary preserved in this paper** |
| --- | --- | --- |
| Structural Observability | Observer frames, structural targets, mutual-observability relations, bounded structural access, and algorithmic contracts. | Observer-relative access does not imply complete state reconstruction, mechanistic identification, or frame-invariant truth. |
| Computational Irreducibility manuscript | Task adequacy, closure, resource profiles, empirical shortcut non-discovery, reducibility pockets, and atlas construction. | Failure to find a shortcut is not proof of irreducibility; local reducibility does not by itself establish resonance. |
| Perceptual Shadows | Distortion of local navigational guidance under limited observation; bounded synthetic evaluation. | A locally favorable signal can conceal a global boundary or failure mode; synthetic evidence does not establish external generality. |
| Decision Geometry | Feasible regions, composed constraints, disciplined descent, and trajectory selection across projections. | Pressures are not presumed to be literal forces or commensurate scalar potentials. |
| Structural Spectrography | Proposed temporal measurement of structural change across frames. | An instrument or interface is not validation of the construct it is intended to measure. |
| Structural Neural Observability / Structural Abstraction Tomography | Neural specialization, observer-preservation tests, diagnostic infrastructure, and staged evidence contracts. | Geometric regularity is not automatically causal, mechanistic, or safe for intervention. |
| TypedWorld / Horizon | Observer-frame substrate, repository/deployment/runtime context, state estimation, intervention proposals, and read-back architecture. | Product capability and interface evidence do not prove resonance, autonomous healing, or scientific validity. |
| System resonance (this paper) | Task-conditioned certificate joining constructive amplification with bounded dissipation, intervention burden, stress, recovery, observability, and boundary confidence. | The certificate is a theoretical proposal and experimental target, not an empirically established universal property. |

### 2.2. A shared evidence ladder

The corpus uses a staged evidence ladder because constructs mature at
different rates. The labels adopted here are:

**E0 — conceptual.** A coherent construct, definition, or proposed relationship.

**E1 — implemented.** Code, schema, instrument, or workflow exists and passes its declared technical checks.

**E2 — synthetic.** The construct or instrument behaves as expected in controlled synthetic environments.

**E3 — benchmark.** Performance survives declared baselines, negative controls, leakage checks, and held-out benchmark conditions.

**E4 — external.** Results replicate across independent systems, environments, or investigators.

**E5 — mechanistic.** A causal or mechanistic account survives targeted intervention and serious alternative explanations.

Evidence does not move upward by rhetorical inheritance. An E1 implementation
does not validate an E0 construct. An E2 synthetic result does not establish E4
external generality. A polished manuscript does not raise the evidence class
of the measurements it describes. The present paper is principally E0. Some
of the instruments to which it points occupy E1 or E2 for narrower claims.
Every hypothesis in Section [10](#sec-research-program) is designed to make
movement beyond E0 explicit and contestable.

<a id="scientific-context-and-construct-boundaries"></a>

## 3. Scientific Context and Construct Boundaries

System resonance sits near several established traditions but is identical to
none of them. The nearest bodies of work already contain much of the
mathematics required to evaluate local versions of the theory. The novelty
claimed here is not a replacement for modal analysis, nonlinear dynamics,
control theory, observability, reduced-order modeling, viability, or
sociotechnical design. It is a proposed composition: a demonstrated
observer-relative computational shortcut must be evaluated together with
dissipation, intervention burden, component stress, return probability,
recovery cost, observer access, and boundary uncertainty. Whether that
composition adds scientific value beyond its components remains an empirical
question.

### 3.1. Physical resonance, entrainment, and nonlinear response

In linear mechanics, resonance is associated with a strong response when
forcing approaches a natural frequency. In nonlinear systems the picture is
richer: the response can depend on amplitude, multiple stable solutions may
coexist, entrainment may occur across frequency ratios, and forcing can move
the system across bifurcations. Coupled oscillators can synchronize without
becoming identical, and coherent macroscopic behavior can emerge from local
interactions.[^note-10] These
traditions show why “alignment” cannot be reduced to a static similarity
score. Phase relations, coupling strength, stability, hysteresis, and the
domain of attraction matter.

They also constrain the generalization. A software organization does not
possess a natural frequency in the same sense as a mechanical oscillator
unless such a mode is operationally defined and measured. The theory therefore
uses physical resonance as the strongest motivating instance, not as a license
to transfer every physical term without a measurement model. In non-oscillatory
domains, *resonance* denotes a certified relation among task response,
burden, stress, and recovery. If that relation cannot be operationalized, the
word should remain metaphorical and outside the scientific claim.

### 3.2. Dissipativity, passivity, stability, and viability

Dissipativity theory supplies a disciplined way to relate stored quantity,
supply, and dissipation without requiring every system to be a simple energy
conserving mechanism. Willems's formulation asks whether a storage function
and supply rate can be identified such that the change in storage is bounded
by supplied quantity over time.[^note-11] This is a more defensible starting
point for complex technical systems than assuming a literal mechanical energy.
It allows domain-specific quantities—compute, latency budget, retry work,
human intervention, or financial cost—to be named and audited.

Stability and viability add different requirements. Stability concerns how
trajectories behave near a state or set. Viability concerns whether a
trajectory can remain inside an admissible region under the available controls
and disturbances.[^note-12] A highly productive configuration that routinely
crosses safety, resource, or human-sustainability boundaries is not resonant
under the present definition. Conversely, a system can be stable and viable
while producing no meaningful task output. Resonance includes stability and
viability terms, but neither is sufficient.

Ecological resilience further distinguishes persistence from local efficiency.
Holling's classic account separates the stability of return near an equilibrium
from the capacity of a system to absorb change while maintaining its organizing
relations.[^note-13]
The proposed return
term in a resonance certificate follows this set-oriented intuition. It asks
whether a candidate operating region remains recoverable after a declared
family of perturbations, not whether a single nominal point is attractive
under infinitesimal disturbance.

### 3.3. Observability, regulation, and reduced descriptions

Classical observability asks whether internal state can be reconstructed from
outputs over time. In linear systems, the Kalman framework gives a precise
rank condition; nonlinear observability generalizes the problem through local
and differential-geometric constructions.[^note-14]
Structural Observability
borrows the discipline of explicit access but broadens the target beyond
continuous state reconstruction. It may concern topology, coupling, boundary,
dependency, or latent organization, and it remains indexed to the observer
frame.

The good-regulator principle provides another constraint: a regulator that
successfully controls a system must embody a model adequate to the relevant
regularities of that system.[^note-15]
Adequacy does not require a
complete replica. It requires a model sufficient for the regulatory task. This
is compatible with task observability and reducibility pockets: the useful
model may be much smaller than the full state description, but its scope and
failure boundary must be known.

Reduced-order modeling and operator-theoretic approaches offer concrete ways
to search for such representations. Koopman analysis represents nonlinear
dynamics through the evolution of observables; modern work studies
finite-dimensional invariant subspaces and their limits for control.[^note-16] Coarse-graining
studies in computational systems similarly ask whether macroscopic dynamics
can preserve predictive structure at lower description cost.[^note-17] These traditions motivate
the formal definition of local reducibility in Section [7](#sec-reducibility),
but they do not imply that every useful reduction produces resonance.

### 3.4. Active observation and the value of friction

The proposition that friction can be informative belongs to experimental
design, not mysticism. In Bayesian design, an action or experiment is valuable
when its expected observations reduce uncertainty about a target model or
decision. Lindley's information measure and later work on Bayesian
experimental design make that value explicit.[^note-18] A failed deployment may expose a
hidden dependency, but a repeated failure with no discriminating measurement
may produce cost without learning. An organizational dispute may expose a
misaligned authority boundary, but conflict magnitude is not a reliable proxy
for information gain.

“Move toward friction” must therefore mean: select safe, bounded observations
or interventions near regions of model disagreement when their expected
information value exceeds their cost and risk. It does not mean deliberately
creating outages, forcing people into conflict, or treating harm as a useful
experiment. The ethical and operational constraint is not an afterthought; it
is part of the policy.

### 3.5. Sociotechnical systems and toil

The sociotechnical tradition rejects the idea that technical and social
subsystems can be optimized independently. Trist and Bamforth's study of work
organization showed how a technically rational production arrangement could
degrade the social organization through which the work was actually
performed.[^note-19] This tradition is directly
relevant to resonance because an apparent technical efficiency can export
burden to people, coordination paths, or future maintenance.

Site reliability engineering provides a familiar operational construct:
*toil*. Google's SRE literature characterizes toil as work that is manual,
repetitive, automatable, tactical, without enduring value, and liable to scale
with service growth.[^note-20] Toil fits naturally
inside the present framework, but the scope should remain clear. Toil is one
recurring human manifestation of extrinsic friction. Extrinsic friction also
includes machine retries, unnecessary synchronization, information loss,
architectural contention, procedural delay, and other avoidable burden that
may not first appear as repetitive human work. Removing toil matters.
Understanding the structural misalignment that generated it matters more.

<a id="sec-system-model"></a>

## 4. System, Task, Observer Frame, and Structural Pressure

### 4.1. System and admissible motion

Let a system be represented by

$$
\begin{aligned}
\mathcal{S}
=
\bigl(
\mathcal{X},\,
\mathcal{A},\,
F,\,
B,\,
G,\,
\mathcal{U},\,
\mathcal{W}
\bigr),
\end{aligned}
\tag{1}
$$

where $\mathcal{X}$ is an accessible state space, $\mathcal{A}(t)\subseteq\mathcal{X}$ is the
admissible region at time $t$, $F$ is the endogenous dynamical law, $B$
maps admissible interventions $u\in\mathcal{U}$ into the dynamics, $G$
maps disturbances $w\in\mathcal{W}$, and the system evolves, when a
continuous representation is appropriate, according to

<a id="eq-dynamics"></a>

$$
\begin{aligned}
\dot{x}(t)
=
F\bigl(x(t),t;\theta\bigr)
+
B\bigl(x(t),t\bigr)u(t)
+
G\bigl(x(t),t\bigr)w(t).
\end{aligned}
\tag{2}
$$

The unknown or partially known parameter $\theta$ may encode couplings,
topology, response regimes, or other structural quantities. Equation
[(2)](#eq-dynamics) is a convenience, not an ontological requirement. A
software system may be better represented as a stochastic hybrid system, a
graph rewrite process, a discrete-event system, or a composition of queues and
controllers. An organization may require event histories and relational state
rather than a smooth manifold. The theory applies only after the chosen
representation has been justified for the task.

Admissibility is defined through constraints

<a id="eq-admissible"></a>

$$
\begin{aligned}
\mathcal{A}(t)
=
\left\{
x\in\mathcal{X}
\;:\;
c_j(x,t)\leq 0,\quad j=1,\ldots,m
\right\}.
\end{aligned}
\tag{3}
$$

The constraint family may include safety, service, capacity, financial,
privacy, human-sustainability, and policy conditions. Constraints can be hard
or probabilistic. When a condition is soft, its violation cost and confidence
must be declared rather than hidden inside a generic penalty.

### 4.2. Task and resource profile

Resonance is not meaningful without a task. Define

$$
\begin{aligned}
\mathcal{T}
=
\bigl(
q,\,
U_{\mathcal{T}},\,
H,\,
\epsilon,\,
\mathcal{L}
\bigr),
\end{aligned}
\tag{4}
$$

where $q$ is a declared query or outcome map, $U_{\mathcal{T}}$ assigns
task-relative utility, $H$ is an evaluation horizon, $\epsilon$ is an
acceptable error profile, and $\mathcal{L}$ specifies material loss and
exclusions. The task declaration should state whose utility is represented and
which burdens are not allowed to disappear from the accounting. If throughput
improves by exporting exhaustion to an on-call team, for example, the
measurement is incomplete unless human burden is explicitly outside the
declared system boundary. Excluding it may be analytically useful, but it must
not be presented as a whole-system result.

Let the available resource profile be

$$
\begin{aligned}
\rho
=
\bigl(
C_{\mathrm{compute}},
C_{\mathrm{time}},
C_{\mathrm{sample}},
C_{\mathrm{intervention}},
C_{\mathrm{human}},
C_{\mathrm{risk}}
\bigr).
\end{aligned}
\tag{5}
$$

Task adequacy, intrinsic burden, and local reducibility are indexed to
$\rho$. A transition that is reducible with unlimited simulation may be
irreducible for a real-time controller. A diagnostic that is observable with
full activation access may be unavailable to a production observer restricted
to logs and traces.

### 4.3. Observer frame

An observer does not receive $x$ directly. Let the observer frame be

<a id="eq-observer-frame"></a>

$$
\begin{aligned}
f
=
\bigl(
\pi_f,\,
\mu_f,\,
\gamma_f,\,
\iota_f
\bigr),
\end{aligned}
\tag{6}
$$

where $\pi_f$ is the projection or access map, $\mu_f$ is the measurement
model, $\gamma_f$ is the granularity and aggregation policy, and $\iota_f$
is the interpretive model class. Observations are

<a id="eq-observation"></a>

$$
\begin{aligned}
y_f(t)
=
\mu_f\!\left(
\pi_f\bigl(x_{[t-h,t]}\bigr)
\right)
+
\eta_f(t),
\end{aligned}
\tag{7}
$$

for history window $h$ and observation error $\eta_f$. The frame may join
source-repository state, deployment events, runtime telemetry, topology,
infrastructure configuration, or human annotations. Each source enlarges the
accessible projection but also introduces latency, missingness, measurement
error, and interpretive assumptions.

Let $Z$ be a structural target such as dependency topology, coupling class,
boundary location, failure propagation path, or latent representational
organization. Structural observability is expressed abstractly as

$$
\begin{aligned}
\mathrm{SO}_{\mathrm{struct}}
\bigl(
Z;\,
f,\mathcal{T},\rho
\bigr)
\in[0,1],
\end{aligned}
\tag{8}
$$

where the numerical form is instrument-specific. The scalar notation is not a
claim that all forms of structural access are commensurate. In practice the
score should be accompanied by a profile of target coverage, uncertainty,
resolution, and known blind regions.

### 4.4. Structural-pressure signature

The motivating conversation treated $K$ as pressure over a system's state
space. A single scalar $K(x,t)$ would be mathematically convenient, because
its gradient could define a preferred direction. It would also be scientifically
premature in most of the intended domains. Operational load, computational
cost, coordination burden, information loss, policy risk, and economic
constraint do not share natural units. Their interactions may be nonlinear,
history-dependent, discontinuous, and nonconservative.

We therefore begin with an observer-relative signature:

**Definition 4.1 (Structural-pressure signature).**

For observer frame $f$, task $\mathcal{T}$, and resource profile $\rho$, the
structural-pressure signature is

<a id="eq-k-signature"></a>

$$
\begin{aligned}
\boldsymbol{K}_{f,\mathcal{T},\rho}(x,t)
=
\begin{bmatrix}
k_{\mathrm{operational}}(x,t)\\
k_{\mathrm{computational}}(x,t)\\
k_{\mathrm{informational}}(x,t)\\
k_{\mathrm{coordination}}(x,t)\\
k_{\mathrm{economic}}(x,t)\\
k_{\mathrm{policy}}(x,t)
\end{bmatrix},
\end{aligned}
\tag{9}
$$

with components defined only where the observer has a measurement model,
units, uncertainty estimate, and declared aggregation rule.

The components in Equation [(9)](#eq-k-signature) are illustrative. A
mechanical experiment may replace them with displacement, velocity, stored
energy, damping, and stress. A service graph may use queue depth, saturation,
retry work, dependency criticality, change load, and intervention hours. A
neural experiment may use representation distortion, activation saturation,
task loss, intervention norm, and observer uncertainty. The signature is
indexed to the frame because different observers can expose different
pressures.

Table [2](#tab-k-instantiations) gives two running instantiations. They share a
contract—declared coordinates, units, observer access, and uncertainty—but
not a common physical field.

<a id="tab-k-instantiations"></a>

**Table 2. Illustrative structural-pressure instantiations.**

| **Domain** | **Observer-relative coordinates** | **Interpretive boundary** |
| --- | --- | --- |
| Damped Duffing oscillator | Displacement $x$, velocity $\dot{x}$, damping loss $c\dot{x}^{2}$, forcing effort $u^{2}$, stress margin, and estimated distance to an unsafe basin. | Coordinates have physical units and may support an energy or modal analysis only under the declared mechanical model. |
| Three-service queue | Per-service queue depth, service rate, tail latency, retry work, saturation, error-budget consumption, change state, and on-call intervention minutes. | Coordinates mix machine, service, and human units; topology changes may be discrete. No scalar potential is implied. |

A scalarization is permitted when required for a specific decision:

<a id="eq-scalarization"></a>

$$
\begin{aligned}
\Phi_{f,\mathcal{T},\rho,\boldsymbol{\alpha}}(x,t)
=
\boldsymbol{\alpha}(x,t)^{\top}
M_f(x,t)
\boldsymbol{K}_{f,\mathcal{T},\rho}(x,t),
\end{aligned}
\tag{10}
$$

where $M_f$ normalizes or couples components and
$\boldsymbol{\alpha}$ states the task-relative weights. Any gradient
$\nabla\Phi$ is therefore conditional on the coordinate chart, metric,
normalization, and scalarization. It is not “the gradient of the system” in a
frame-independent sense.

> **Coordinate constraint.** A reported
$\nabla\Phi_{f,\mathcal{T},\rho,\boldsymbol{\alpha}}$ is interpretable only with its
chart, metric, units, normalization, observer frame, and scalarization policy.
Without those declarations, the expression does not identify a measurable
system gradient.

When differentiability is unavailable, pressure can instead be represented by
finite differences, local constraint slack, graph cuts, event-conditioned
transition costs, or order relations over candidate moves. This is not a
minor technical exception. Many software and organizational boundaries are
categorical. A deployment approval either exists or does not; a service
dependency can be introduced by one commit; an ownership transfer can alter
the feasible decision set discontinuously.

### 4.5. Natural motion, desired motion, and safe motion

Let $d_f(x,t)$ denote the observer's estimate of locally supported or
endogenous motion. In the smooth case this might be estimated from $F$, a
local vector field, or a pressure scalarization. Let $v_{\mathcal{T}}(x,t)$ denote
task-desired motion and let $T_x\mathcal{A}$ denote the tangent cone of admissible
motion. These objects need not agree:

$$
\begin{aligned}
d_f(x,t)
\;\neq\;
v_{\mathcal{T}}(x,t)
\;\neq\;
\operatorname{Proj}_{T_x\mathcal{A}}v_{\mathcal{T}}(x,t).
\end{aligned}
\tag{11}
$$

Endogenous motion can be unsafe. Desired motion can be infeasible. Safe motion
can require short-term movement away from the steepest improvement in the task
objective. Resonance therefore cannot be defined as simply following the
pressure gradient. The relevant question is whether a viable trajectory
produces useful amplification with bounded burden and stress over the declared
horizon.

### 4.6. Uncertainty and identification

The observer maintains a posterior or uncertainty set over $\theta$,
$\boldsymbol{K}$, dynamics, and boundaries:

$$
\begin{aligned}
p_t\bigl(
\theta,\boldsymbol{K},\mathcal{A}
\,\vert\,
y_{f,[0,t]},u_{[0,t]}
\bigr).
\end{aligned}
\tag{12}
$$

Every derived friction or resonance quantity should carry uncertainty from
this estimate. A point estimate can support exploration, but it cannot support
an intervention claim when uncertainty crosses the task's risk tolerance.
Where a full probabilistic model is not credible, interval, ensemble, or
conformal bounds may be used. The essential requirement is that ignorance
remain visible.

<a id="sec-friction"></a>

## 5. Friction as Burden, Excess, and Observation

Friction is often used as a synonym for inconvenience. That usage is too broad
for measurement and too narrow for theory. In a complex system, the burden
experienced along a trajectory can arise from at least five sources:
intervention effort, dissipative loss, constraint conflict, coordination cost,
and terminal failure or shortfall. Directional disagreement with an estimated
flow may contribute to those sources, but it is not identical to their sum.
Throughout Sections [5](#sec-friction) and [6](#sec-resonance),
$\varepsilon_{\mathrm{num}}>0$ denotes a preregistered numerical guard used
only to prevent division by zero. It is not a fitted performance parameter,
and sensitivity to its value must be reported.

### 5.1. Trajectory burden

Let $\gamma:[t_0,t_1]\rightarrow\mathcal{X}$ be a trajectory generated under policy
$\pi$ and intervention $u$. Define the task- and frame-conditioned burden
functional

<a id="eq-burden"></a>

$$
\begin{aligned}
\mathcal{J}_{f,\mathcal{T},\rho}[\gamma,u]
=&
\int_{t_0}^{t_1}
\Bigl[
\ell_{\mathrm{int}}(x,u,t)
+
\ell_{\mathrm{diss}}(x,u,t)
+
\ell_{\mathrm{constraint}}(x,\dot{x},t)
\\
&\qquad\quad
+
\ell_{\mathrm{coord}}(x,u,t)
+
\ell_{\mathrm{stress}}(x,u,t)
\Bigr]\,dt
+
L_{\mathcal{T}}\bigl(x(t_1)\bigr).
\end{aligned}
\tag{13}
$$

Here $\ell_{\mathrm{int}}$ measures corrective or control effort;
$\ell_{\mathrm{diss}}$ measures input that does not become declared useful
work; $\ell_{\mathrm{constraint}}$ measures approach to or violation of
admissibility boundaries; $\ell_{\mathrm{coord}}$ measures burden imposed by
coupling, waiting, handoff, synchronization, or reconciliation; and
$\ell_{\mathrm{stress}}$ measures loading that consumes component health or
headroom. The terminal loss $L_{\mathcal{T}}$ prevents a low-burden trajectory
that simply abandons the task from appearing favorable.

Equation [(13)](#eq-burden) is a continuous scalarizable template, not the
universal or default empirical representation. Its terms require
domain-specific operationalization and may not be additively commensurate.
The primary empirical record should therefore retain the burden vector in
Equation [(14)](#eq-vector-burden). Equation [(13)](#eq-burden) is a permissible
policy projection only when the units, normalization, and weighting policy are
part of the declared task. Where a weighted sum would hide tradeoffs,
comparisons should use partial orders or Pareto sets.

For noncommensurate or discrete burdens, define instead

<a id="eq-vector-burden"></a>

$$
\begin{aligned}
\boldsymbol{\mathcal{J}}_{f,\mathcal{T},\rho}[\gamma,u]
=
\left(
\mathcal{J}_{\mathrm{int}},
\mathcal{J}_{\mathrm{diss}},
\mathcal{J}_{\mathrm{constraint}},
\mathcal{J}_{\mathrm{coord}},
\mathcal{J}_{\mathrm{stress}},
L_{\mathcal{T}}
\right).
\end{aligned}
\tag{14}
$$

This form is appropriate when, for example, a software transition changes a
graph edge, crosses an approval boundary, consumes a retry budget, and imposes
human coordination cost that cannot be converted defensibly into one common
unit. For two candidate trajectories $a$ and $b$, Pareto dominance is

<a id="eq-pareto-burden"></a>

$$
\begin{aligned}
\boldsymbol{\mathcal{J}}^{(a)}
\preceq_{\mathrm{P}}
\boldsymbol{\mathcal{J}}^{(b)}
\quad\Longleftrightarrow\quad
\mathcal{J}^{(a)}_k
\leq
\mathcal{J}^{(b)}_k
\ \forall k,
\quad
\mathcal{J}^{(a)}_j
<
\mathcal{J}^{(b)}_j
\ \text{for at least one }j.
\end{aligned}
\tag{15}
$$

The nondominated candidates form the burden Pareto frontier. When the task
requires strict priority among burdens, a lexicographic order
$\preceq_{\mathrm{lex}(\sigma,\boldsymbol{\epsilon})}$ may be declared through
priority permutation $\sigma$ and indifference tolerances
$\boldsymbol{\epsilon}$. Hard admissibility and stress limits are applied before
either comparison. A weighted scalarization is permitted only when its units,
normalization, and trade policy have been justified; it may rank eligible
candidates but must not make a dominated or inadmissible trajectory appear
preferable.

### 5.2. Intrinsic and extrinsic friction

Let $\Gamma_{a\rightarrow b}^{f,\mathcal{T},\rho}$ be the set of trajectories and
policies available from state region $a$ to a task-adequate terminal region
$b$, under the observer frame, constraints, declared policy class
$\Pi_\rho$, and resource profile. In the scalarizable case, the conditional
minimum burden is

<a id="eq-intrinsic"></a>

$$
\begin{aligned}
\mathcal{F}_{\mathrm{int}}
\bigl(
a,b
\,\vert\,
f,\mathcal{T},\rho
\bigr)
=
\inf_{(\gamma,u)\in
\Gamma_{a\rightarrow b}^{f,\mathcal{T},\rho}}
\mathcal{J}_{f,\mathcal{T},\rho}[\gamma,u].
\end{aligned}
\tag{16}
$$

**Definition 5.1 (Intrinsic friction).**

Intrinsic friction is the minimum burden required to complete the declared
transition or task within the stated system boundary, observer frame, policy
class, constraints, and resource profile.

For vector-valued burden, the corresponding intrinsic object is not generally
a single minimum. It is the nondominated set

<a id="eq-intrinsic-frontier"></a>

$$
\begin{aligned}
\mathfrak{P}_{\mathrm{int}}
=
\operatorname{ND}_{\preceq_{\mathrm{P}}}
\left\{
\boldsymbol{\mathcal{J}}_{f,\mathcal{T},\rho}[\gamma,u]
:
(\gamma,u)\in
\Gamma_{a\rightarrow b}^{f,\mathcal{T},\rho}
\right\},
\end{aligned}
\tag{17}
$$

with a lexicographic minimum used only when the task declares a priority order.

For an observed trajectory $(\hat{\gamma},\hat{u})$, define

<a id="eq-extrinsic"></a>

$$
\begin{aligned}
\mathcal{F}_{\mathrm{ext}}
\bigl[
\hat{\gamma},\hat{u}
\,\vert\,
f,\mathcal{T},\rho
\bigr]
=
\mathcal{J}_{f,\mathcal{T},\rho}[\hat{\gamma},\hat{u}]
-
\mathcal{F}_{\mathrm{int}}
\bigl(
a,b
\,\vert\,
f,\mathcal{T},\rho
\bigr).
\end{aligned}
\tag{18}
$$

**Definition 5.2 (Extrinsic friction).**

Extrinsic friction is the excess burden of an observed or proposed trajectory
above the conditional minimum burden for the declared task and accessible
policy class. In empirical use it is reported as an estimate
$\widehat{\mathcal{F}}_{\mathrm{ext}}$ together with estimator uncertainty
$\Sigma_{\mathcal{F}_{\mathrm{ext}}}$, or with explicit lower and upper bounds
when a covariance representation is not justified. For vector-valued burden,
excess is evaluated relative to the estimated intrinsic Pareto frontier rather
than subtracted from an arbitrary scalarized point.

By construction, $\mathcal{F}_{\mathrm{ext}}\geq 0$ when the infimum and observed
burden are evaluated under the same assumptions. The definition has two
important consequences. First, intrinsic does not mean metaphysically
unavoidable. A new technology, observer frame, resource budget, or policy
class can lower the minimum. Second, extrinsic friction is not directly
observed unless the conditional minimum is known. In real systems it must be
estimated through lower bounds, competing policies, counterfactual models, or
best-observed frontiers. The paper's intuitive language should not obscure
this identification problem.

#### 5.2.1. Estimating the conditional minimum

No single estimator is appropriate across all domains. A best-observed policy
or empirical Pareto frontier supplies an *upper* bound on the unknown
minimum because an unobserved policy may do better. Counterfactual simulation,
model-predictive search, or policy optimization supplies another upper bound,
conditional on model adequacy. A valid convex relaxation, dual program,
admissible heuristic, queueing bound, or physically derived lower-bound
surrogate can supply a *lower* bound. The strongest practical estimate
brackets the quantity:

<a id="eq-intrinsic-bounds"></a>

$$
\begin{aligned}
\underline{\mathcal{F}}_{\mathrm{int}}
\leq
\mathcal{F}_{\mathrm{int}}
\leq
\overline{\mathcal{F}}_{\mathrm{int}}.
\end{aligned}
\tag{19}
$$

**Proposition 5.3 (Bias of the best-observed estimator).**

Let $\mathcal{D}_N$ be a finite set of observed feasible trajectories under
the declared $(f,\mathcal{T},\rho,\Pi_\rho)$, and define

<a id="eq-best-observed-intrinsic"></a>

$$
\begin{aligned}
\widehat{\mathcal{F}}_{\mathrm{int}}^{\mathrm{obs}}
=
\min_{(\gamma,u)\in\mathcal{D}_N}
\mathcal{J}_{f,\mathcal{T},\rho}[\gamma,u].
\end{aligned}
\tag{20}
$$

Then
$\mathcal{F}_{\mathrm{int}}\leq
\widehat{\mathcal{F}}_{\mathrm{int}}^{\mathrm{obs}}$.
Consequently, ignoring observation error,
$\widehat{\mathcal{F}}_{\mathrm{ext}}^{\mathrm{obs}}
=
\widehat{\mathcal{J}}
-
\widehat{\mathcal{F}}_{\mathrm{int}}^{\mathrm{obs}}$
is a lower-biased estimate of extrinsic friction.

 The result follows because $\mathcal{D}_N$ is a subset of the
feasible comparison set. It formalizes the danger in treating “best policy
tried” as “intrinsic minimum”: unexplored policies can lower the minimum and
increase the inferred avoidable burden. For vector burdens, the empirical
Pareto frontier is an inner approximation of the observed attainable set, not
proof that its points are nondominated in the full feasible set. Frontier
expansion with additional policies is therefore evidence about estimator
coverage, not a change in the theoretical definition.

For observed-burden interval
$[\underline{\mathcal{J}},\overline{\mathcal{J}}]$, the induced
extrinsic-friction interval is

<a id="eq-extrinsic-bounds"></a>

$$
\begin{aligned}
\mathcal{F}_{\mathrm{ext}}
\in
\left[
\max\!\left\{
0,\,
\underline{\mathcal{J}}
-
\overline{\mathcal{F}}_{\mathrm{int}}
\right\},
\;
\max\!\left\{
0,\,
\overline{\mathcal{J}}
-
\underline{\mathcal{F}}_{\mathrm{int}}
\right\}
\right].
\end{aligned}
\tag{21}
$$

When probabilistic estimators are defensible, first-order propagation gives

<a id="eq-extrinsic-uncertainty"></a>

$$
\begin{aligned}
\Sigma_{\mathcal{F}_{\mathrm{ext}}}
\approx
\Sigma_{\mathcal{J}}
+
\Sigma_{\mathcal{F}_{\mathrm{int}}}
-
2\operatorname{Cov}
\left(
\mathcal{J},
\widehat{\mathcal{F}}_{\mathrm{int}}
\right).
\end{aligned}
\tag{22}
$$

The covariance term matters because the same observations may inform both
burden and the estimated frontier. If its identification is weak, interval or
ensemble reporting is preferred to a falsely precise variance.

For vector burdens, bounds are componentwise and the estimated frontier is
reported with coverage or set uncertainty. Evaluation should measure frontier
coverage, dominance misclassification, hypervolume error, and regret relative
to an oracle where one is available. A point estimate of extrinsic friction
without its estimator class, comparison set, and uncertainty object is
incomplete.

The cave analogy now has a precise role. The tunnel can impose a high
conditional minimum path cost because the admissible set contains no shortcut.
In the chamber, multiple trajectories may reach the same terminal region. A
space-filling path accumulates excess burden relative to a shorter admissible
crossing. Whether the shortest crossing has actually been found remains an
empirical and computational question.

### 5.3. Directional misalignment as a diagnostic

When locally supported motion $d_f$ and intended motion $v$ are defined in
a common tangent space with metric $M(x)$, a directional-misalignment score
can be written

<a id="eq-misalignment"></a>

$$
\begin{aligned}
\mathcal{F}_{\theta}(x,v)
=
1
-
\frac{
\langle v,d_f\rangle_{M}
}{
\lVert v\rVert_{M}\lVert d_f\rVert_{M}
+\varepsilon_{\mathrm{num}}
}.
\end{aligned}
\tag{23}
$$

The score is small when directions align and large when they oppose one
another. The orthogonal component

$$
\begin{aligned}
\mathcal{F}_{\perp}(x,v)
=
\left\lVert
v
-
\frac{\langle v,d_f\rangle_M}
{\lVert d_f\rVert_M^2+\varepsilon_{\mathrm{num}}}
d_f
\right\rVert_M
\end{aligned}
\tag{24}
$$

captures movement unsupported by the estimated flow.

Neither quantity is a complete friction measure. Moving against endogenous
motion may be necessary to prevent failure. Following endogenous motion may
lead directly out of the viable region. A reliable controller can deliberately
accept short-term misalignment to reduce total burden over the horizon.
Directional scores are therefore diagnostics inside
$\mathcal{J}$, not substitutes for the task, safety, and terminal terms.

### 5.4. Toil as a human projection of extrinsic friction

Reliability engineers already possess a concrete name for one visible form of
extrinsic friction: toil. Let $h_i(t)$ denote human effort allocated to work
item $i$, and let the indicators $r_i,a_i,\tau_i,n_i,s_i\in[0,1]$ represent
the degree to which the item is repetitive, automatable, tactical,
non-enduring, and scaling with service growth. A provisional toil measure is

<a id="eq-toil"></a>

$$
\begin{aligned}
\mathcal{T}_{\mathrm{toil}}
=
\int_{t_0}^{t_1}
\sum_i
h_i(t)\,
r_i(t)\,
a_i(t)\,
\tau_i(t)\,
n_i(t)\,
s_i(t)\,dt.
\end{aligned}
\tag{25}
$$

This multiplicative form is intentionally strict: it is a theoretical construct
filter, not the default estimator for noisy production telemetry. Work is not
toil merely because it is manual or unpleasant. The equation's purpose is to
make the classification criteria explicit.

Production telemetry may require a relaxed estimator because noise or an
unobserved factor can force the strict product to zero. Let
$\boldsymbol{z}_i=(r_i,a_i,\tau_i,n_i,s_i)$. A calibrated logistic model

<a id="eq-toil-relaxed"></a>

$$
\begin{aligned}
p_i^{\mathrm{toil}}
=
\operatorname{logit}^{-1}
\left(
\beta_0+\boldsymbol{\beta}^{\top}\boldsymbol{z}_i
\right)
\end{aligned}
\tag{26}
$$

or an additive rubric with a hard classification threshold may estimate
toil under noisy observation. In production studies, this calibrated
probability or an equivalently validated rubric is the default empirical
estimator. Such a relaxation is an instrument, not a redefinition: it must be
validated against expert labels, report false positives and false negatives,
and preserve the distinction between toil and necessary operational work.

Let $\Pi_{\mathrm{human}}$ project system burden onto human labor and
attention. Then the conceptual relation is

$$
\begin{aligned}
\mathcal{T}_{\mathrm{toil}}
\subseteq
\Pi_{\mathrm{human}}
\left(
\mathcal{F}_{\mathrm{ext}}
\right),
\end{aligned}
\tag{27}
$$

where the subset symbol denotes construct scope rather than a numerical set
identity. Some extrinsic friction appears as toil: recurring restarts,
reconciliation, approval chasing, manual data repair, or repeated execution of
a known runbook. Some appears elsewhere: contention, retries, excess
replication, unnecessary serialization, schema conversion, opaque ownership,
or latency imposed before a human ever touches the system.

The practical implication is that toil is telemetry emitted by structural
misalignment. Automating a toilful action may reduce its human projection
while preserving the underlying extrinsic friction in machine form. A bot that
restarts a failing job every morning can improve human sustainability and
still return the platform to the same fragile basin. The intervention is useful
but incomplete. The theory asks whether the dependency, interface, or control
logic that makes the restart necessary can be changed without increasing
intrinsic burden elsewhere.

### 5.5. When friction is informative

Resistance is not information by definition. Let $\Theta_K$ denote uncertain
structural parameters, including hidden coupling, boundary location, or
pressure components. For candidate observation or intervention $a$, define
expected information gain

<a id="eq-eig"></a>

$$
\begin{aligned}
\operatorname{EIG}(a)
=
\mathbb{E}_{Y\sim p(Y\mid a)}
\left[
D_{\mathrm{KL}}\!\left(
p(\Theta_K\mid Y,a)
\;\Vert\;
p(\Theta_K)
\right)
\right].
\end{aligned}
\tag{28}
$$

A friction event is informative when its observations discriminate among
plausible models, reduce decision-relevant uncertainty, or reveal a boundary
that changes the feasible policy set. Repeated paging from an already
understood failure mode may have high burden and nearly zero information gain.
Conversely, a small anomaly at an architectural seam may have high information
value.

The heuristic “move toward friction” can now be stated as a bounded
experimental policy:

<a id="eq-friction-policy"></a>

$$
\begin{aligned}
a^\star
=
\arg\max_{a\in\mathcal{A}_{\mathrm{probe}}}
\left[
\operatorname{EIG}(a)
-
\lambda C(a)
-
\eta\,\operatorname{Risk}(a)
-
\zeta\,\operatorname{Burden}_{\mathrm{human}}(a)
\right],
\end{aligned}
\tag{29}
$$

subject to hard safety and ethical constraints. The policy moves toward
*informative disagreement*, not maximum pain. It favors probes,
instrumentation, canaries, shadow traffic, counterfactual replay, bounded
fault injection, structured interviews, and other methods that expose geometry
without imposing uncontrolled harm.

### 5.6. Friction maps and model revision

Observed friction events can be accumulated into an atlas

$$
\begin{aligned}
\mathfrak{F}_f
=
\left\{
(R_i,\widehat{\mathcal{J}}_i,
\widehat{\mathcal{F}}_{\mathrm{ext},i},
\widehat{\operatorname{EIG}}_i,
\Sigma_i,
\mathcal{V}_i)
\right\}_{i=1}^{N},
\end{aligned}
\tag{30}
$$

where $R_i$ is a region or event class, $\Sigma_i$ records uncertainty, and
$\mathcal{V}_i$ records the evidence stage and validation history. The map is
useful when it changes future action: repeated incidents update topology;
failed deployments revise dependency models; saturation events refine safe
boundaries; organizational handoff delays reveal authority or information
constraints.

The mistake is not encountering friction. The mistake is repeatedly paying
for the same resistance while preserving a model that cannot explain it.

<a id="sec-resonance"></a>

## 6. A Task-Conditioned Resonance Certificate

The intuitive definition of resonance is constructive amplification through
alignment. The scientific difficulty lies in deciding what is amplified, what
is aligned, and what prevents destructive gain from receiving the same label.
This section proposes a certificate rather than a universal scalar. The
certificate is evaluated for a candidate region $\Omega\subseteq\mathcal{A}$, an
observer frame $f$, a task $\mathcal{T}$, a resource profile $\rho$, and a
horizon $H$.

### 6.1. Computational shortcut gain and task validity

Draft 1.5 allowed the first certificate component to be a generic ratio of
useful response to supplied intervention. That form proved too permissive: a
favorable outcome measure could be relabeled as gain even when no computational
shortcut had been demonstrated. Draft 2.0 therefore makes reducibility prior to
resonance.

Let $q_{\mathcal{T}}$ be a declared query, $b$ the reference procedure, and $m$
an admissible shortcut. Let $C_b$ and $C_m$ be their fully declared costs
under matched frame $f$, resource profile $\rho$, region $\Omega$, and
horizon $H$. Let $\epsilon_m$ and $c_m$ denote held-out task error and
coverage. When
$\epsilon_m\leq\epsilon_{\mathcal{T}}$ and $c_m\geq\tau_{\mathrm{cov}}$, define

<a id="eq-task-gain"></a>

$$
\begin{aligned}
\mathcal{A}_{\mathcal{T}}
\bigl(
\Omega;f,q_{\mathcal{T}},\rho,H
\bigr)
=
\log
\frac{C_b(q_{\mathcal{T}};\Omega,f,\rho,H)}
{C_m(q_{\mathcal{T}};\Omega,f,\rho,H)}.
\end{aligned}
\tag{31}
$$

If error, coverage, provenance, or cost eligibility fails, the shortcut is not
admissible and $\mathcal{A}_{\mathcal{T}}$ cannot be used in a claim-bearing
certificate.

Cost accounting must state whether it includes construction, calibration,
inference, maintenance, and amortization. Different units—for example FLOPs,
wall-clock time, memory, energy, money, and human effort—remain separate
profiles unless a preregistered conversion rule is independently justified.
A byproduct profile is eligible only when the claimed upstream computation was
performed for an independent purpose; a cost incurred to create the shortcut's
training target cannot be retroactively declared free.

Useful work $W_{\mathcal{T}}$, material losses, and intervention input remain
necessary outcome measures, but they no longer substitute for reducibility.
For a physical oscillator, useful work might be displacement or power transfer
inside stress limits. For a service graph it might be valid transactions or
satisfied service objectives. For a neural system it might be bounded-error
prediction of a declared representation query. These task measures establish
validity and practical relevance; Equation [(31)](#eq-task-gain) supplies the
certificate's computational gain.

### 6.2. Dissipation, intervention burden, and stress

Let

$$
\begin{aligned}
\mathcal{D}
\bigl(
\Omega;f,\mathcal{T},\rho,H
\bigr)
=
\mathbb{E}\left[
\int_0^H
\ell_{\mathrm{diss}}(x,u,t)\,dt
\right]
\end{aligned}
\tag{32}
$$

measure dissipative loss, and let

<a id="eq-control-effort"></a>

$$
\begin{aligned}
\mathcal{E}_{u}
\bigl(
\Omega;f,\mathcal{T},\rho,H
\bigr)
=
\mathbb{E}\left[
\int_0^H
u(t)^{\top}R(x,t)u(t)\,dt
\right]
\end{aligned}
\tag{33}
$$

measure corrective intervention burden. These terms are separated because a
system can require little explicit control while wasting substantial supplied
work, or it can be thermodynamically efficient while demanding continuous
human correction.

Component stress is represented by a vector

$$
\begin{aligned}
\boldsymbol{\mathcal{S}}
\bigl(
\Omega;H
\bigr)
=
\left[
s_1,\ldots,s_p
\right]^{\top},
\end{aligned}
\tag{34}
$$

where each $s_i$ measures cumulative load, saturation, error budget
consumption, degradation, fatigue, or human burden relative to a declared safe
limit. Aggregating stress into a mean is usually unsafe. One component can be
destroyed while the average remains acceptable. The resonance certificate
therefore requires componentwise or risk-weighted bounds

<a id="eq-stress-bound"></a>

$$
\begin{aligned}
\mathbb{P}\left(
s_i\leq \tau_{S_i}
\;\text{for all }i
\right)
\geq
1-\delta_S.
\end{aligned}
\tag{35}
$$

### 6.3. Return, persistence, and drift

Resonance is defined over a region because complex systems change. Let
$\mathcal{D}_{\Delta}$ be a declared disturbance family. For perturbation
$\Delta\sim\mathcal{D}_{\Delta}$, define the finite-horizon return
probability

<a id="eq-return"></a>

$$
\begin{aligned}
P_{\mathrm{return}}
\bigl(
\Omega,H_r
\bigr)
=
\mathbb{P}\left(
\exists\,t\leq H_r:
X_t\in\Omega
\;\middle|\;
X_0=x+\Delta,\,
x\in\Omega
\right).
\end{aligned}
\tag{36}
$$

The support, severity distribution, covariance or dependence structure, and
sampling prevalence of $\mathcal{D}_{\Delta}$ must be specified before
return testing; otherwise the return probability can be improved by silently
weakening the perturbations. Section [10](#sec-research-program) incorporates
this requirement into the validation protocol.
Return alone is not enough; an intervention that resets the system through a
high-cost rebuild can produce a nominal return while consuming unacceptable
burden. Recovery cost and time are therefore reported with
$P_{\mathrm{return}}$.

Let $d_{\Omega}(x)$ be distance to the candidate region under a declared
metric. Define the local drift estimate by

$$
\begin{aligned}
\mathcal{V}_{\mathrm{drift}}
=
\mathbb{E}\left[
\frac{d}{dt}d_{\Omega}(X_t)
\;\middle|\;
X_t\in \mathcal{N}(\Omega)
\right],
\end{aligned}
\tag{37}
$$

with regime-change tests used where smooth distance is inappropriate. A
resonant region need not be static. It may be an orbit, a synchronized regime,
a moving viable set, or a metastable operating band. What matters is that the
system can remain within or recover to a region satisfying the certificate
under the declared disturbances and control budget.

The evaluation horizon must contract when the system changes faster than the
observer can refresh and recalibrate. Let $H_{\mathcal{T}}$ be the maximum horizon
required by the task. Define the calibration horizon

<a id="eq-calibration-horizon"></a>

$$
\begin{aligned}
H_{\mathrm{cal}}(t)
=
\sup
\left\{
h\leq H_{\mathcal{T}}
:
\mathbb{P}\!\left(
\text{certificate calibration remains valid on }[t,t+h]
\,\vert\,
Y_{f,[0,t]}
\right)
\geq
1-\delta_H
\right\},
\end{aligned}
\tag{38}
$$

and let $H_{\mathrm{regime}}(t)$ be the estimated time to a material regime
change under the current change-point model. If
$H_{\mathrm{refresh}}(t)$ is the time until the observer can incorporate a
new complete frame, the effective horizon is

<a id="eq-adaptive-horizon"></a>

$$
\begin{aligned}
H(t)
=
\min
\left\{
H_{\mathcal{T}},
H_{\mathrm{cal}}(t),
H_{\mathrm{regime}}(t),
H_{\mathrm{refresh}}(t)
\right\}.
\end{aligned}
\tag{39}
$$

An increase in $\lvert\mathcal{V}_{\mathrm{drift}}\rvert$, a loss of
calibration, or a regime-change alarm therefore shortens $H(t)$. A confirmed
structural change invalidates the prior certificate beyond the change point;
evaluation resumes only after the observer frame, baseline, and boundary
estimate have been refreshed. An adaptive horizon does not permit an
undesirable result to be hidden by retrospective window selection. Its update
rule and alarm thresholds must be preregistered.

### 6.4. Observability and boundary confidence

An unobserved failure boundary can turn apparent resonance into a perceptual
shadow. Let
$\mathrm{SO}_{\mathrm{struct}}(Z;f,\mathcal{T},\rho)$ measure access to the structural
targets needed for the certificate. Let
$\mathcal{V}_{\partial\Omega}\in[0,1]$ represent validation confidence in the
estimated region boundary. This quantity may combine held-out boundary probes,
coverage of known failure modes, calibration error, and uncertainty under
distribution shift.

The two terms answer different questions. Structural observability asks
whether the observer has access to the relevant topology, coupling, or latent
structure. Boundary confidence asks how well the favorable region and its
failure frontier have been tested. A model can see the right variables and
still estimate the wrong boundary.

### 6.5. Certificate definition

A claim-bearing certificate is downstream of a hash-bound
*Reducibility Atlas* entry whose status is
`supported_reducibility`. Instrument-calibration studies may compute
the eight-component vector before such admission, but their outputs are
certificate measurements rather than System Resonance evidence.

**Definition 6.1 (Resonance certificate).**

For candidate region $\Omega$, observer frame $f$, task $\mathcal{T}$, resource
profile $\rho$, and effective horizon $H(t)$, the resonance certificate is
the profile

<a id="eq-certificate"></a>

$$
\begin{aligned}
\mathcal{C}_{R}
\bigl(
\Omega;f,\mathcal{T},\rho,H(t)
\bigr)
=
\left(
\mathcal{A}_{\mathcal{T}},
\mathcal{D},
\mathcal{E}_{u},
\boldsymbol{\mathcal{S}},
P_{\mathrm{return}},
\mathcal{C}_{\mathrm{recovery}},
\mathrm{SO}_{\mathrm{struct}},
\mathcal{V}_{\partial\Omega}
\right),
\end{aligned}
\tag{40}
$$

reported with uncertainty, baselines, and evidence stage.

**Definition 6.2 (Task-conditioned resonance-episode candidate).**

A candidate region $\Omega_R\subseteq\mathcal{A}$ is eligible for the label
`resonance_episode_candidate` for
$(f,\mathcal{T},\rho,H)$ only when it is bound to a
`supported_reducibility` atlas entry and its certificate satisfies
every predeclared threshold:

<a id="eq-resonant-region"></a>

$$
\begin{aligned}
\mathcal{A}_{\mathcal{T}}
&\geq \tau_A,
&
\mathcal{D}
&\leq \tau_D,
&
\mathcal{E}_u
&\leq \tau_E,
\\
\boldsymbol{\mathcal{S}}
&\preceq \boldsymbol{\tau}_S,
&
P_{\mathrm{return}}
&\geq \tau_P,
&
\mathcal{C}_{\mathrm{recovery}}
&\leq \tau_C,
\\
\mathrm{SO}_{\mathrm{struct}}
&\geq \tau_O,
&
\mathcal{V}_{\partial\Omega}
&\geq \tau_V.
\end{aligned}
\tag{41}
$$

Thresholds, confidence levels, disturbance families, baselines, and material
exclusions must be specified before evaluation.

Thresholds are not free parameters to be tuned against the test result. Hard
safety, policy, and viability limits supply non-negotiable bounds. Remaining
thresholds are set from a separate calibration set, baseline operating
quantiles, domain risk tolerance, and the minimum practically material task
effect. The derivation, uncertainty, and decision owner for each threshold are
preregistered. The full certificate vector is reported before any scalar
ranking, together with sensitivity over a justified threshold range. Post hoc
threshold adjustment requires a new evaluation; it cannot retroactively
certify the same observations.

Vector thresholding is logically prior to scalarization. Define the eligible
set

<a id="eq-eligible-resonance-set"></a>

$$
\begin{aligned}
\mathfrak{E}_{R}(t)
=
\left\{
\Omega\subseteq\mathcal{A}
:
\mathcal{C}_R
\bigl(
\Omega;f,\mathcal{T},\rho,H(t)
\bigr)
\text{ satisfies every threshold in
Equation [(41)](#eq-resonant-region)}
\right\}.
\end{aligned}
\tag{42}
$$

A scalar score may be constructed only to rank candidates inside
$\mathfrak{E}_{R}(t)$, for example

$$
\begin{aligned}
\widehat{\mathcal{R}}
=
g\left(
\mathcal{C}_R;\boldsymbol{\omega}
\right),
\end{aligned}
\tag{43}
$$

but $g$ and $\boldsymbol{\omega}$ encode policy. They determine how much stress
can be exchanged for output, how much uncertainty can be tolerated, and whose
burden counts. Those decisions should remain inspectable rather than disappear
inside a proprietary “health” number. No value of
$g(\mathcal{C}_R;\boldsymbol{\omega})$ can compensate for failure of a hard
certificate threshold. If candidate burdens remain noncommensurate, Pareto or
declared lexicographic comparison is retained instead of $g$.

### 6.6. Why high gain is insufficient

Under the certificate definition, no threshold on
$\mathcal{A}_{\mathcal{T}}$ alone is sufficient to qualify a resonance episode.
This is a definition-level consequence, not an independent theorem: the other
seven components impose distinct constraints in
Equation [(41)](#eq-resonant-region). A trajectory can produce arbitrarily high
short-horizon output while violating stress, dissipation, viability, or return
requirements. The familiar physical case is destructive resonance. Software
analogues include throughput achieved by exhausting queues or error budgets;
organizational analogues include output achieved through unsustainable human
load; neural analogues include task changes produced by activation
perturbations that collapse other capabilities or behave unpredictably off the
measured distribution.

The point is not semantic caution. It changes the optimization target. If gain
alone is rewarded, a controller can exploit unmeasured boundaries. If the
certificate includes component stress, recovery, observer access, and boundary
validation, the controller must produce useful response while preserving the
system's capacity to continue.

### 6.7. Resonance is not optimization

Conventional optimization seeks a point or policy

$$
\begin{aligned}
(x^\star,\pi^\star)
=
\arg\min_{x,\pi}
J(x,\pi).
\end{aligned}
\tag{44}
$$

The optimum is only as complete as $J$. It may be brittle, poorly observed,
or expensive to maintain under disturbances. Resonance instead asks whether a
region satisfies a multi-constraint certificate across a distribution of
states and perturbations. An optimizer may be used to search for candidate
regions, but optimality under one objective does not establish resonance.

The distinction can be expressed through margin. Let
$m_j(x)=\tau_j-c_j(x)$ denote distance from a certificate boundary. Two
configurations can have the same objective value while one possesses greater
minimum margin,

$$
\begin{aligned}
m_{\min}(x)
=
\min_j m_j(x).
\end{aligned}
\tag{45}
$$

The higher-margin configuration may support comparable useful work with
greater tolerance to uncertainty and disturbance. Resonance is thus closer to
a robust viable operating regime than to a sharp local optimum.

### 6.8. Alignment as an inferred relation

The word *alignment* in this theory names an inferred relation, not an
unobserved essence. Evidence for alignment is present when a declared input or
intervention couples reliably to a task-relevant mode; useful response rises
relative to control burden; dissipation and stress remain bounded; the effect
survives perturbation and held-out conditions; and plausible alternative
explanations are weakened by controls. In a periodic physical system, phase
and modal analysis may identify the relation directly. In a service graph,
alignment may appear when deployment topology, scaling policy, dependency
structure, and workload produce stable service with less corrective action. In
a neural system, it may appear when a geometrically structured intervention
outperforms norm-matched random and linear baselines without degrading
untargeted behavior.

These examples are hypotheses with different measurement models. The general
certificate creates a common argumentative structure; only domain-specific
evidence can establish that the structure corresponds to a real phenomenon.

<a id="sec-reducibility"></a>

## 7. Observability, Reducibility, and Navigability

The resonance proposal depends on three neighboring properties that should not
be used as synonyms. *Observability* concerns accessible inference.
*Reducibility* concerns whether a bounded-cost representation or procedure
can replace more exhaustive evolution for a declared task. *Navigability*
concerns whether an observer-controller can select and execute viable
trajectories under uncertainty and resource limits. Resonance concerns whether
such trajectories occupy a region of constructive, sustainable alignment.

### 7.1. Local computational reducibility

Let $R\subseteq\mathcal{X}$ be a region and let $\Gamma_R$ be a task-relevant class
of trajectories through $R$. Let
$C_{\mathrm{full}}(\gamma;\rho)$ denote the cost of a reference procedure
that evolves or evaluates the system at its native resolution, and let
$C_{m}(\gamma;\rho)$ denote the cost under surrogate $m$. Let
$\epsilon_m(\gamma)$ be task error.

**Definition 7.1 (Local task reducibility).**

Region $R$ is locally reducible for
$(f,\mathcal{T},\rho,\mathcal{M})$ if there exists a surrogate
$m\in\mathcal{M}$ and a nontrivial subset
$\Gamma_R'\subseteq\Gamma_R$ such that

<a id="eq-local-reducibility"></a>

$$
\begin{aligned}
C_m(\gamma;\rho)
\leq
\kappa\,C_{\mathrm{full}}(\gamma;\rho),
\qquad
\epsilon_m(\gamma)\leq\epsilon_{\mathcal{T}},
\quad
\text{for all }\gamma\in\Gamma_R',
\end{aligned}
\tag{46}
$$

for predeclared $\kappa<1$, with performance retained on held-out
trajectories and compared against appropriate baselines.

The definition prevents a shortcut from being declared after observing only
the cases on which it happened to work. The surrogate class, cost accounting,
error tolerance, and held-out regime must be stated. The phrase “pocket of
reducibility” refers to a region and trajectory class satisfying these
conditions, accompanied by an estimated validity boundary.

The cave chamber illustrates Equation [(46)](#eq-local-reducibility). A compact
map and a direct crossing replace exhaustive coordinate visitation for the
task of reaching an exit. The same representation may fail for a different
task, such as measuring every mineral deposit. Reducibility attaches to the
query and the observer, not to the chamber in isolation.

### 7.2. Reducibility-first admission and episode ordering

An empirical shortcut result is not yet a resonance result. The source research
program owns a typed *Reducibility Atlas* entry that binds the system,
observer frame, query, region, horizon, tolerance, error metric, cost unit,
shortcut gain, coverage, validity scope, evidence stage, and auditable
artifact. The resonance harness binds that entry by source revision, schema
hash, and canonical record hash rather than copying or silently changing its
semantics.

The claim-bearing order is:

1. declare the system, frame, query, region, horizon, tolerance, error metric, baseline, and cost model;

2. evaluate a frozen shortcut against access-matched controls and an untouched split;

3. admit only a positive, bounded result to the Reducibility Atlas;

4. bind the exact admitted entry to the resonance protocol;

5. evaluate all eight certificate components across a declared ordered interval; and

6. label a result `resonance_episode_candidate` only when the atlas status is `supported_reducibility` and every certificate threshold passes.

A `candidate_reducibility` entry remains reducibility-only. Shortcut
non-discovery does not establish global irreducibility, and a supported
shortcut does not establish resonance. This ordering prevents stable or
high-performing behavior from entering the certificate as an unearned proxy
for the construct's load-bearing computational claim.

### 7.3. Bounded navigability

Let $\Pi_\rho$ be the policy class available under resource profile $\rho$.
For start distribution $p_0$, target set $B$, admissible set $\mathcal{A}$, and
deadline $H$, define

<a id="eq-navigability"></a>

$$
\begin{aligned}
\mathcal{N}
\bigl(
B;f,\mathcal{T},\rho,H
\bigr)
=
\sup_{\pi\in\Pi_\rho}
\mathbb{P}_{\pi}
\left(
X_H\in B,\;
X_t\in\mathcal{A}(t)\;\forall t\leq H
\,\vert\,
Y_f
\right),
\end{aligned}
\tag{47}
$$

reported with expected burden and uncertainty. High reachability obtained only
through unacceptable intervention or stress does not constitute useful
navigability. A fuller profile therefore includes
$$

\left(
\mathcal{N},
\mathbb{E}[\mathcal{J}],
\operatorname{CVaR}_{\alpha}[\mathcal{J}],
\mathcal{V}_{\partial\mathcal{A}}
\right).

$$

Navigability can increase when an observer identifies a reducible region,
because a compressed model allows more trajectories to be evaluated inside the
decision budget. But the properties can separate. A region may be reducible
yet unreachable under available control. A controller may navigate safely by
reactive feedback without possessing a compressive global model. The
relationship must be tested.

### 7.4. No automatic implication among the constructs

The theory makes the following non-implication claims:

$$
\mathrm{SO}_{\mathrm{struct}}\text{ high}
\not\Rightarrow
\mathcal{N}\text{ high},
\tag{48}
$$

$$
\text{local reducibility}
\not\Rightarrow
\text{resonance},
\tag{49}
$$

$$
\text{resonance}
\not\Rightarrow
\text{global reducibility},
\tag{50}
$$

$$
\text{stability}
\not\Rightarrow
\text{useful amplification},
\tag{51}
$$

$$
\text{high task gain}
\not\Rightarrow
\text{resonance}.
\tag{52}
$$

The first relation fails when the observer understands a system that it cannot
control. The second fails when a compressed representation identifies an
efficient path through a region whose dynamics remain dissipative or
stressful. The third fails when a narrow resonant mode exists inside a system
whose remaining behavior requires full evolution. The fourth fails for a
stable but unproductive equilibrium. The fifth fails under destructive gain.

Positive relationships are hypotheses rather than definitions. Structural
observability may improve resonance estimation because hidden boundaries and
couplings become visible. Reducibility may lower the computation required to
navigate a resonant basin. Resonance may stabilize certain observables and
thereby make reduction easier. Each direction requires separate evidence.

### 7.5. Observer-frame transitions

Suppose two observer frames $f_i$ and $f_j$ view the same system. A
frame-transition map

$$
\begin{aligned}
\Psi_{i\rightarrow j}:
\mathcal{Y}_{f_i}
\rightarrow
\mathcal{Y}_{f_j}
\end{aligned}
\tag{53}
$$

may preserve some relations and distort others. A resonance claim that appears
only in one frame can have at least three explanations:

1. the frame uniquely exposes a real task-relevant mode;

2. the frame creates a measurement artifact or perceptual shadow; or

3. the task itself is defined in terms visible only to that frame.

Cross-frame agreement is therefore valuable but not mandatory. The correct
test is whether the frame-specific claim predicts held-out behavior and
intervention outcomes. Mutual-observability analysis can identify where frames
share enough structure to support comparison, while explicit frame
disagreement becomes an experimental target rather than noise to be averaged
away.

### 7.6. Neural geometry as a specialized test case

Recent work reports that neural network representations may exhibit structured
geometries related to behavior and that nonlinear, manifold-aware
interventions can sometimes outperform simple linear steering
constructions.[^note-21] These reports make neural systems a
useful domain for testing the distinctions above. They do not establish that
all task-relevant representation is manifold-like, that a recovered geometry
is causal, or that an effective intervention is safe.

Structural Neural Observability asks what aspects of latent organization are
preserved by a given observer. Neural Tomology asks whether the target
structure is identifiable from the available projections before Neural
Tomography attempts reconstruction. Structural Spectrography asks how the
recovered structure changes over time. System resonance adds a further test:
does intervention aligned to the estimated structure produce greater
task-relevant response per unit burden while keeping representation distortion,
untargeted capability loss, saturation, and off-distribution risk within
predeclared limits?

The strongest experiment is comparative. A proposed geometry-aware
intervention should be evaluated against norm-matched random directions,
linear probes, principal-component baselines, off-manifold controls, shuffled
labels, and access-matched observers. It should be tested across layers,
prompts, seeds, models, and held-out task families. If its advantage disappears
under these controls, the resonance interpretation is weakened even if the
intervention remains practically useful.

### 7.7. The reducibility atlas

An operational system rarely admits one global classification. A useful
artifact is therefore an atlas

<a id="eq-atlas"></a>

$$
\begin{aligned}
\mathfrak{A}
=
\left\{
\left(
R_i,\,
f_i,\,
\mathcal{T}_i,\,
\rho_i,\,
\widehat{\mathrm{SO}}_i,\,
\widehat{\mathcal{C}}_{m,i},\,
\widehat{\mathcal{C}}_{R,i},\,
\partial R_i,\,
\Sigma_i,\,
\mathcal{V}_i
\right)
\right\}_{i=1}^{N},
\end{aligned}
\tag{54}
$$

where $\widehat{\mathcal{C}}_{m,i}$ records compression or surrogate
performance, $\widehat{\mathcal{C}}_{R,i}$ records the resonance certificate,
$\partial R_i$ records the estimated validity boundary, $\Sigma_i$ records
uncertainty, and $\mathcal{V}_i$ records evidence stage.

The atlas does not claim that the system has been solved. It records where
specific observers and models have earned predictive or navigational trust,
where that trust fails, and how the boundary changes after deployment,
intervention, or drift. In the language of the opening analogy, it distinguishes
known tunnels, mapped chambers, untested openings, and routes whose apparent
shortness has not survived a changed terrain.

<a id="sec-horizon"></a>

## 8. Horizon and TypedWorld as an Applied Research Architecture

Horizon is introduced here because the theory emerged from an operational
problem: code fails, and an observability system limited to infrastructure
symptoms cannot explain or safely change the code-level trajectory that
produced the failure. Repository state, build artifacts, deployment events,
runtime behavior, infrastructure topology, and human intervention history are
different projections of one changing sociotechnical system. TypedWorld and
Horizon are intended to join those projections into explicit observer frames.
When repository and platform telemetry are insufficient, a sensor class can
extend the frame into a container, process, or other execution environment,
subject to security and access boundaries. Sensor classes are least-privilege,
read-only by default, purpose-scoped, and governed by data minimization and
explicit retention. An intervention authority is never inherited merely
because an observer can read a source.

That architecture makes system resonance an implementable research target, but
it does not validate it. The scientific role of the platform is to preserve
provenance, represent competing structural hypotheses, propose bounded
interventions, and read back outcomes. A dashboard showing “resonance” would
be premature unless the underlying certificate had passed domain-specific
tests. A product that remediates incidents successfully would demonstrate
useful automation, not necessarily movement toward a resonant region.

### 8.1. Observer-frame substrate

TypedWorld can represent an observer frame as a typed contract over source,
time, granularity, and semantics. A minimal frame record should state:

1. which repositories, services, deployments, runtimes, infrastructure resources, and organizational annotations are in scope;

2. the temporal alignment and known latency of each source;

3. the entities and relations preserved by projection;

4. missingness, uncertainty, retention, and access-control policies;

5. the structural target and task for which the frame is being used; and

6. the transformations by which raw events become model features or structural claims.

The frame record prevents the model from presenting a view assembled from six
partial systems as if it were the system itself. It also makes negative results
portable. If a surrogate fails under a runtime-only frame but succeeds after
code and deployment context are added, the difference can be attributed to a
declared change in access rather than an unexplained improvement in the model.

### 8.2. The operational learning loop

The applied loop is:

<a id="eq-learning-loop"></a>

$$
\begin{aligned}
\boxed{
\text{observe}
\rightarrow
\text{estimate}
\rightarrow
\text{propose}
\rightarrow
\text{authorize}
\rightarrow
\text{intervene}
\rightarrow
\text{read back}
\rightarrow
\text{revise}
}
\end{aligned}
\tag{55}
$$

Each transition is a governance boundary.

<a id="fig-horizon-learning-loop"></a>

**Figure 1. Applied learning loop and evidence boundaries.**

> **Observe**
> $\rightarrow$
> **Estimate**
> $\rightarrow$
> **Propose**
> $\rightarrow$
> **Authorize**
> $\rightarrow$
> **Intervene**
> $\rightarrow$
> **Read back**
> $\rightarrow$
> **Revise**
>
> **E1 — instrument evidence:** typed observer frames, provenance,
> access boundaries, estimators, and evidence-object construction can be
> implemented and inspected.
>
> **E2 — controlled behavioral evidence:** synthetic, replay,
> preproduction, or canary studies can test estimator calibration, intervention
> effects, negative controls, and read-back behavior.
>
> **Production control boundary:** authorization, least privilege,
> reversibility, and operational safety require separate evidence and governance;
> they are not inherited from E1 or E2.

**Observe.**
The platform acquires time-aligned evidence from the declared frame.
Observation must distinguish event time from ingestion time, direct
measurement from inferred relation, and absence from unobserved state.

**Estimate.**
Horizon updates posterior beliefs or uncertainty sets over topology, failure
coupling, pressure signatures, friction concentration, candidate reducibility
pockets, and possible resonance regions. Competing hypotheses should remain
available where evidence is underdetermined. Estimation operates over
versioned sliding windows
$W_t=[t-w(t),t]$, with $w(t)\leq H(t)$ and with shorter and longer windows
retained when the domain supports multiscale comparison. A change-point or
structural-drift detector updates $H_{\mathrm{regime}}(t)$ and
$H_{\mathrm{cal}}(t)$. When its preregistered alarm threshold is crossed,
the platform closes the prechange window, expires certificates that depend on
that regime, and begins a new baseline rather than blending incompatible
states into one estimate.

**Propose.**
The system generates an intervention with an expected task effect, cost, risk,
reversibility class, confidence, and predicted certificate movement. A
proposal should identify whether it is symptom suppression, restoration to a
prior state, structural correction, or an information-gathering probe.

**Authorize.**
Policy determines whether the intervention may proceed automatically, requires
human approval, or is prohibited. Authorization depends on blast radius,
evidence stage, reversibility, uncertainty, and the presence of security,
privacy, financial, or human consequences. Scientific interest is never itself
authorization for a production experiment.

**Intervene.**
The approved action executes through a typed control surface with idempotency,
scope, timeout, and rollback semantics. The action and its assumptions become
part of the evidence record.

**Read back.**
The platform verifies both the direct mutation and its downstream effects. A
successful API response is not proof that the system entered the predicted
region. Read-back includes task output, burden, stress, boundary proximity,
unintended consequences, and rollback viability over the adaptive horizon
$H(t)$. The post-action window advances only while the frame remains
calibrated. If structural nonstationarity is detected, the platform separates
the intervention-effect window from the new regime, shortens or censors the
attribution horizon, refreshes the baseline and boundary estimate, and reports
the result as partial rather than assigning post-change behavior to the
intervention.

**Revise.**
The observation updates structural models, intervention reliability,
counterfactual estimates, friction maps, and resonance certificates. Failed
predictions are retained as evidence against the model rather than discarded
as operational noise.

### 8.3. Healing as navigation rather than restoration

Conventional self-healing detects a deviation and returns a system to a
known-good state. This is valuable. It is also limited by the assumption that
the prior state is structurally preferable. A platform can repeatedly restore
the same fragile configuration, converting an incident into automated toil.

In the present framework, healing is a navigation problem with at least three
levels:

**Level 1: containment.** Stop propagation, protect hard boundaries, and preserve evidence.

**Level 2: restoration.** Return service to an operationally acceptable state through a known reversible procedure.

**Level 3: structural learning.** Determine whether another viable region offers lower recurring burden, greater margin, or a stronger resonance certificate; test that hypothesis under controlled conditions.

The levels must not be collapsed. During an outage, containment and restoration
usually dominate. Structural exploration belongs in a safe replay,
preproduction environment, canary, or separately authorized change process.
Over time, however, a system that learns only to restore and never to revise its
structural model will become faster at returning to the same problem.

### 8.4. Evidence objects

For each candidate intervention $a$, Horizon should retain an evidence object

$$
\begin{aligned}
\mathcal{E}_a
=
\left(
f,\mathcal{T},\rho,\,
\mathcal{H}_{\mathrm{before}},\,
a,\,
\widehat{\Delta\mathcal{C}_R},\,
\operatorname{Risk},\,
\operatorname{Auth},\,
\mathcal{H}_{\mathrm{after}},\,
\Delta\mathcal{C}_R,\,
\mathcal{V}
\right),
\end{aligned}
\tag{56}
$$

where $\mathcal{H}_{\mathrm{before}}$ and
$\mathcal{H}_{\mathrm{after}}$ are structured evidence windows,
$\widehat{\Delta\mathcal{C}_R}$ is the predicted certificate change,
$\Delta\mathcal{C}_R$ is the observed change, and $\mathcal{V}$ records
validation stage and review status.

This object makes learning cumulative. It supports calibration of predicted
effects, comparison of interventions, detection of regime change, and
reconstruction of why an action was allowed. It also preserves counterevidence.
If a structural intervention improves latency while increasing toil or
component stress, the result should not be compressed into a successful
incident closure.

### 8.5. Autonomy boundary

Nothing in the theory requires unsupervised production control. The appropriate
autonomy level is an empirical and governance decision. A conservative
progression is:

1. read-only structural estimation;

2. human-reviewed recommendations;

3. automatically executed reversible diagnostics;

4. preauthorized, bounded remediations with deterministic rollback;

5. adaptive interventions only after prospective validation, calibration, independent safety review, and demonstrated control of distribution shift.

The product vision is not weakened by this boundary. The deeper objective is
not theatrical autonomy. It is the accumulation of a trustworthy map of where
the system can be understood, where intervention is safe, where friction
contains new information, and where constructive amplification survives
contact with real constraints.

<a id="sec-evidence-update"></a>

## 9. Implemented Evidence and Theory Revision

Draft 1.5 was an E0 theoretical synthesis. The research harness built from that
paper has since produced E1 executable contracts and bounded E2 internal
results. This section incorporates those results without treating a successful
run, a polished artifact, or a synthetic threshold pass as external validation.
The evidence stages used here are: E0 for theory or hypothesis; E1 for an
implemented instrument or executable contract; E2 for an internally controlled
or synthetic result; E3 for externally relevant benchmark or domain
validation; E4 for independent replication; and E5 for mechanistic or strongly
causal support where the domain permits it.[^note-22]

<a id="tab-draft2-evidence"></a>

**Table 3. Evidence incorporated into Draft 2.0.**

| **Slice** | **Stage and disposition** | **Bounded finding** | **Resonance status** |
| --- | --- | --- | --- |
| Duffing R0 | E2 synthetic calibration; passed instrument gate | All eight certificate components executed over 21 cells; 7 gain-only false positives were rejected by the full vector. | Not evaluated; no prior reducibility entry. |
| Duffing R1.1 | E2 within-system calibration; passed | The displacement-only frame matched all 18 held-out oracle decisions; the time-permuted control rejected every oracle-positive cell. | Not evaluated; no prior reducibility entry. |
| Duffing R1.2 and clipping | E2 negative results; scientific gates failed | Neither degradation family generated an unsafe unprotected false positive, so the proposed safety mechanism was not exercised. | No positive claim. |
| Double integrator R1.3–R1.4 | E2 analytic calibration; mixed safety–coverage finding | Point-valued clipping created false certificates; conservative guards reduced hazard while sacrificing viable-state coverage. | Instrument finding only. |
| G6 measurement semantics | E2 confirmatory negative; unique claim nullified | Censored-interval semantics removed all held-out unsafe passes without unique help from the current structural-observability score and rejected 16 of 24 viable states. | No positive claim. |
| Neural G4 v0.3 | E2 exact-roster candidate; replication unopened | A frozen affine map predicted one Pythia 410M layer query narrowly better than frozen controls with positive recurring-60 FLOP gain. | Candidate reducibility only. |
| Neural G5 | E1 design and conformance; execution blocked | The nine-cell fixed-map design and synthetic runner conform, but the merged producer lacks a scientific model-running entrypoint and authorization. | No localization or atlas admission. |

### 9.1. The certificate became executable

The first Duffing protocol implemented the exact eight-component vector over a
21-cell forcing-amplitude and forcing-frequency sweep. Eleven cells passed all
declared thresholds, ten failed at least one, and seven of the failures would
have been admitted by a gain-only control. For example, the cell at forcing
amplitude $0.7$ and frequency $1.2$ passed its gain threshold while failing
dissipation, intervention burden, displacement stress, and velocity stress.
The result supplies a constructive counterexample to gain-only classification,
but only inside the frozen synthetic protocol. It does not promote the
definition-level consequence in Section [6](#sec-resonance) into a general
theorem.

The held-out Duffing observer calibration then evaluated 18 interleaved cells
without changing the R0 thresholds. A noiseless displacement-only observer
with fixed stride-4 sampling matched all ten oracle-positive and eight
oracle-negative decisions. The access-matched time-permuted control rejected
all ten positives. This established that the implemented decision pipeline did
not require direct velocity access in that narrow setting; it did not show that
partial observation is generally sufficient.

The next two protocols are more important for scientific discipline than for a
positive result. Across the frozen degradation surface and a separately
versioned clipping fixture, disabling structural observability produced zero
unsafe false positives. Both protocols therefore returned exit status 2 and
failed their preregistered informativeness gates. The fixtures, thresholds, and
outcomes remain preserved rather than being retuned after inspection. These
studies showed that a fail-closed evaluator can be too conservative while
still providing no evidence that the component under test caused the safe
decision.

### 9.2. The safety interpretation failed under honest measurement semantics

An analytic double-integrator viability kernel supplied an independently
defined safety boundary. In the first 31-state study, velocity clipping created
six false certificates among ten unsafe states when the
structural-observability component was disabled. The protected vector blocked
all six but also rejected four of 21 viable states. A subsequent 560-state map
over 42 clipping/threshold configurations exposed a non-scalar frontier:
coverage-preserving settings admitted two unsafe cells, while the
safety-maximizing point rejected 22 viable states. No single optimum was
declared because the protocol supplied no exchange rate between unsafe
admission and lost viable-state coverage.

That apparent component-specific safety value did not survive G6. The frozen
kill test treated a clipped velocity as a censored interval rather than an
exact endpoint. On 48 held-out states, the legacy point interpretation admitted
18 of 24 unsafe states. Boundary-confidence uncertainty and full interval
propagation each removed all 18 without the structural-observability guard.
Adding the oracle-scored guard removed no additional unsafe pass. Correct
semantics were also severely conservative, rejecting 16 of 24 viable states.
The narrow claim that the current structural-observability component uniquely
prevented clipping-induced false certificates is therefore nullified. The
remaining research question concerns calibrated selective prediction and
coverage recovery under honest uncertainty, not defense of the prior
mechanism.

### 9.3. Reducibility became a prerequisite

The initial physical studies calibrated the certificate but did not establish
a computational shortcut. They therefore cannot be reclassified after the fact
as System Resonance evidence. The accepted theory revision now orders the
program around a source-owned Reducibility Atlas entry, as specified in
Section [7](#sec-reducibility). Task gain in the certificate is the bound
shortcut gain from that exact entry, not a favorable performance ratio selected
inside the resonance evaluation.

This correction motivated an existing-system neural program rather than
another invented fixture. G2 froze a query, baseline, ordered metric target,
cost model, and producer contract. G3 found that an existing Pythia payload was
only partially compatible and could not support the frozen replay, leakage,
split, provenance, and cost requirements. G3R repaired the prospective producer
path and passed producer and independent-consumer conformance with zero
observed replay error. Those were E1 instrument results. They authorized
planning, not a shortcut claim.

### 9.4. A narrow neural reducibility candidate

G4 v0.3 asked whether one 4-to-4 affine-ridge map could predict the ordered
layer-24 vector from the layer-12 vector on untouched
`EleutherAI/pythia-410m-deduped` prompt groups. The protocol bound one
model revision, the complete eight-file and 1,824,952,788-byte model snapshot,
clean producer and consumer commits, a 34-group roster, training-only
normalization, calibration-only penalty selection, five frozen controls, full
target-generation costs, and one authorization consumed before model load.
The run opened 15 training, 9 calibration, and 6 primary groups. All four
replication groups remained sealed.

The candidate normalized macro error was
$0.49943623132091625$ against the frozen $0.5$ tolerance. Exactly five of
six primary groups were within tolerance; the retained outlier had RMSE
$1.2889467644094368$. The candidate was better than layer-12 persistence
$(0.5488824054621864)$, the training mean
$(0.7967564131105913)$, the flat-feature ablation
$(0.7959706559883136)$, and the target-permutation control
$(0.8117945180916429)$. Direct replay error was zero.

The fully burdened recurring-60 FLOP profile had log shortcut gain
$0.4226459680384159$, a baseline-to-shortcut ratio of
$1.5259939496908002$, and break-even at
$39.31863005459756$ queries. The implied fractional FLOP reduction under the
same estimator was approximately $34.47$ percent. This is not a wall-clock,
energy, memory, financial, carbon, or measured operational-savings result. The
separate six-query upstream-byproduct profile was unavailable because the
training and calibration targets had been generated for G4 itself.

The disposition is deliberately narrow: an E2 exact-roster candidate pocket of
computational reducibility for one model, query, observer frame, affine family,
prompt roster, and cost profile. It does not establish a stable region,
transfer, mechanism, scaling, allometry, or resonance. The narrow pass margin,
minimum five-of-six coverage, and retained outlier make the result worth
challenging rather than broadening.

### 9.5. The next measurement remains blocked

G5 freezes a fixed-map localization question over eight neighboring
final-token layer cells and one penultimate-token observer ablation, producing
270 planned cell-by-group observations across the 30 already opened G4 groups.
The G4 affine map, ridge penalty, and normalizers cannot be refit or reselected,
and the four replication groups remain sealed. Each cell will be classified
independently so that a negative neighbor does not erase the retained G4
candidate.

Synthetic runner conformance passed without model access, but the source-bound
execution preflight found that the merged producer exposes only synthetic
entrypoints. It cannot load the model, generate the neural records, or publish
the scientific package. Explicit one-shot authorization is also absent.
Accordingly, no G5 model load, localization measurement, replication read,
atlas admission, resonance evaluation, or product promotion has occurred.

### 9.6. What the evidence changes

The implemented program changes the paper in four ways. First, the certificate
is now an executable fail-closed contract with exactly eight components, not
only a conceptual list. Second, computational reducibility is a prerequisite
for a claim-bearing resonance evaluation; the historical synthetic studies are
instrument evidence, not resonance evidence. Third, the program has already
produced a material nullification: correct censored-measurement semantics
removed the current structural-observability component's claimed unique safety
value in the double-integrator family. Fourth, the only positive reducibility
result is a narrow unreplicated candidate, and no resonance episode has yet
been evaluated. The generalized theory therefore remains at E0 even though
parts of its instrumentation and bounded predicates have reached E1 and E2.

<a id="sec-research-program"></a>

## 10. A Falsifiable Research Program

The proposed theory is scientifically useful only if its components can fail
independently. The completed work in Section [9](#sec-evidence-update)
demonstrates that requirement in practice: two gates failed for lack of an
informative hazard, one component-specific claim was nullified, and the first
positive neural result stopped at candidate reducibility. The remaining
program is therefore reordered. A bounded shortcut must be established and
admitted before a claim-bearing resonance certificate is evaluated. Cross-domain
reuse should occur at the level of typed evidence, the eight-component
certificate, and experimental logic, not through an assumption that all
domains share the same state variables.

### 10.1. Predeclared hypotheses

**Hypothesis 1 (Friction-targeted information).**

Risk-bounded probes selected for expected information gain near regions of
model disagreement will reduce structural-model uncertainty more per unit cost
than uniform sampling, alert-magnitude sampling, and random boundary probing.

**Hypothesis 2 (Certificate and corrective effort).**

Within a fixed domain, task, and disturbance family, regions with stronger
prospectively estimated resonance certificates will require less realized
corrective intervention for equivalent useful output than matched regions with
weaker certificates.

**Hypothesis 3 (Structural toil reduction).**

Interventions that remove an identified source of extrinsic friction will
reduce recurring toil more durably than interventions that automate the same
manual action without changing the generating structure, after controlling for
service growth and workload.

**Hypothesis 4 (Reducibility–resonance dissociation).**

Local task reducibility and system resonance will be positively related in some
operating regimes but empirically dissociable: examples will exist in which
bounded-error compression is high and resonance is low, and examples in which
a resonant mode is controllable despite low global reducibility.

**Hypothesis 5 (Restoration recurrence).**

Repeated remediation that restores a prior state without updating the
structural model will exhibit greater recurrence under the same disturbance
class than remediation followed by a validated structural intervention, when
such an intervention exists.

**Hypothesis 6 (Neural alignment).**

For selected open neural systems and tasks, interventions aligned to a
validated latent structural model will yield greater task response per unit
intervention norm than access- and norm-matched baselines, while satisfying
predeclared bounds on untargeted behavior, representation distortion, and
off-distribution performance.

**Hypothesis 7 (External generality).**

A resonance certificate calibrated in one system family will not be treated as
externally valid unless its component measurements retain calibration and
predictive value across independent systems, observers, and investigators.

The seventh hypothesis is deliberately conservative. The expected outcome of
early cross-domain experiments is partial failure of measurement transfer.
That failure will identify which parts of the certificate are general and which
are domain-specific.

### 10.2. Phase I: canonical dynamical systems

The first instrument-calibration phase has begun where ground truth is
available. The Duffing and double-integrator studies are complete through the
G6 measurement-semantics kill test, with their positive, mixed, negative, and
nullified outcomes preserved in Section [9](#sec-evidence-update). They
calibrate the measurement logic but do not qualify as System Resonance evidence
because no computational shortcut was established first. Remaining candidate
systems include:

1. a damped, driven linear oscillator with known modal response;

2. a Duffing oscillator exhibiting nonlinear resonance, hysteresis, and multiple attractors;

3. coupled Kuramoto oscillators with controlled coupling and noise; and

4. a constrained control system with a known viability kernel.

For each system, the experiment should estimate the certificate from partial
observations and compare it to quantities computed from full state. Observer
frames can be degraded systematically through lower sampling rates, omitted
state variables, noise, delay, and projection. The study should test whether
the estimated resonant region remains calibrated, whether perceptual shadows
produce false certificates, and whether active probes recover boundary
information more efficiently than matched baselines.

Phase I should make the intrinsic-friction identification problem explicit.
Where the state space is sufficiently small, exhaustive dynamic programming or
known optimal control supplies a reference minimum or Pareto frontier.
Estimator baselines should then include: the best-observed empirical frontier
as an upper bound; a model-based optimizer or counterfactual simulator as a
model-conditional upper bound; a valid convex or occupation-measure relaxation
as a lower bound; and an admissible heuristic or physically derived bound.
Each method must report the interval induced by
Equations [(19)](#eq-intrinsic-bounds) and
[(21)](#eq-extrinsic-bounds). For vector burden, the study should compare
estimated and reference nondominated sets rather than evaluate only a weighted
sum.

Negative controls include shuffled time series, phase-randomized observations,
incorrect model families, random probe selection, and gain-only scoring.
The gain-only control is essential: it should classify destructive or
high-stress regimes as favorable more often than the full certificate. Failure
to show this separation would weaken the need for the proposed composition.

Primary metrics include region intersection-over-union against ground truth,
boundary calibration, false-certificate rate, intervention energy, component
stress, return probability error, expected information gained per probe, and
held-out trajectory prediction. Intrinsic-friction estimation adds interval
coverage, interval width, lower- and upper-bound gap, Pareto-frontier
hypervolume error, nondominated-set coverage, dominance misclassification, and
regret. Results should be reported across seeds and parameter regimes,
including regimes in which no candidate region satisfies the certificate.

### 10.3. Phase II: controlled software systems

The second phase should use a reproducible service graph or digital testbed in
which code, topology, deployment state, queues, resources, and failure
injections are available. A suitable environment would contain multiple
services, asynchronous and synchronous dependencies, autoscaling, retries,
circuit breakers, and a deployment pipeline. The experiment would manipulate:

- workload shape and burstiness;

- service and queue capacity;

- dependency topology and coupling;

- rollout and rollback policy;

- timeout, retry, and backpressure configuration;

- injected code, configuration, and infrastructure faults; and

- observer access to source, deployment, topology, and runtime state.

The task might require a defined transaction-validity rate and latency service
objective under bounded compute and on-call intervention. Useful work,
dissipation, and stress would be grounded in explicit measures: valid completed
transactions; wasted retries and discarded work; compute and queue
saturation; error-budget consumption; intervention minutes; and repeated
manual actions. A toil proxy should be classified using the criteria in
Equation [(25)](#eq-toil) and audited by human reviewers rather than inferred
from time alone.

Observer conditions should include runtime telemetry only; runtime plus
topology; runtime, topology, and deployment history; and the full declared
frame including code change. These conditions test the additive value of
TypedWorld-like structural context. The evaluation must compare against strong
operational baselines: conventional alert thresholds, static dependency maps,
standard root-cause heuristics, runbook automation, and an oracle with full
state where feasible.

The intrinsic-friction baselines should include: a best-observed empirical
Pareto frontier over executed policies; a queueing, network-flow, or capacity
relaxation that supplies a valid lower bound for the declared subproblem; a
model-predictive or simulator-based policy search that supplies a
model-conditional upper bound; and a static heuristic based on current
operational practice. Small service graphs should retain an exhaustive or
full-state oracle so estimator coverage can be tested directly. Larger graphs,
for which the true frontier is unavailable, should report bound width,
stability under observer-frame ablation, and frontier sensitivity to omitted
burdens rather than present the best observed policy as the minimum.

Intervention comparisons should distinguish:

1. symptom suppression, such as restart or scale-out;

2. restoration, such as rollback to a known version;

3. structural change, such as correcting retry coupling or queue ownership; and

4. information-gathering action, such as a canary or bounded trace expansion.

Primary outcomes are recurrence under matched disturbance, corrective control
burden, valid throughput, tail latency, saturation, wasted work, toil hours,
time within admissible boundaries, rollback rate, and prediction calibration.
Vector-burden evaluation should additionally report nondominated-set coverage,
Pareto hypervolume, dominance reversals under held-out workloads, and
lexicographic violations of declared hard priorities. Extrinsic-friction
results must include estimator bounds or
$\Sigma_{\mathcal{F}_{\mathrm{ext}}}$, not point estimates alone.
Temporal splits must ensure that future deployments do not leak into training.
Topology holdouts should test whether the model learned structural relations
rather than memorizing service identities. Entity holdouts should test new
services and ownership boundaries.

### 10.4. Phase III: neural structural observability

The neural phase should be conducted on open models for which activations,
weights, prompts, and evaluation harnesses can be reproduced. The experiment
begins with tomology: determine whether a structural target is identifiable
under a declared observer frame. Only then should tomography or intervention
be evaluated. The target might be a task-relevant representational subspace,
nonlinear trajectory family, or cross-layer relation.

The resonance claim should be operationalized as a comparison among
intervention families:

1. a proposed geometry-aware or manifold-aware intervention;

2. norm-matched random directions;

3. activation-norm and layer-matched linear steering;

4. principal-component and supervised-probe baselines;

5. off-manifold or curvature-shuffled controls;

6. label-shuffled and prompt-shuffled controls; and

7. a no-intervention baseline.

Useful response is task-specific and must include negative tasks. Intervention
burden includes vector norm, affected layers, compute, and inference overhead.
Stress proxies may include activation saturation, distribution shift, loss of
calibration, degradation on untargeted capabilities, and sensitivity to
prompt perturbation. Because these are proxies rather than component damage in
a physical sense, the paper must retain the distinction.

Evaluation splits should hold out prompts, task templates, semantic categories,
model checkpoints, and where feasible model families. The observer used to
discover the geometry must not receive evaluation labels unavailable to the
baselines. Leakage checks should test whether task information enters through
prompt construction, feature selection, or manual inspection. Mechanistic
claims require targeted causal interventions and alternative-model tests;
predictive improvement alone remains E3 at best.

Structural Spectrography adds the temporal question. Does the recovered
geometry remain stable across fine-tuning, context changes, and checkpoints?
Can spectrographic change predict when a previously effective intervention
will leave its validity region? A useful result may be negative: geometry-aware
steering might work only in narrow task families or might fail to transfer
across models. Such a result would refine the boundary of the theory rather
than invalidate the broader observer-frame program.

### 10.5. Phase IV: sociotechnical observation

Organizations should not be treated as experimental objects in the same way as
oscillators or service graphs. The initial program should be observational,
participatory, and privacy-preserving. It should not manufacture conflict,
withhold support, or use personnel decisions as uncontrolled interventions.

A bounded study could examine naturally occurring engineering work across
teams that already record incidents, handoffs, change failures, toil, and
service ownership. Structural variables might include dependency and
communication graphs, ownership clarity, review latency, escalation paths,
and repeated manual work. Outcomes might include durable toil reduction,
incident recurrence, unplanned work, on-call burden, and component or team
turnover proxies. Qualitative interviews are necessary because low observed
conflict can indicate either coherence or suppressed reporting.

The causal burden is high. Team selection, leadership, service maturity,
workload, and staffing are confounders. The paper should therefore begin with
descriptive and predictive questions, use interrupted time-series or matched
comparisons only where assumptions are defensible, and avoid claiming that a
resonance metric measures human well-being. Any human-sustainability claim
requires direct, consented measurement and independent ethical review.

### 10.6. Validation protocol

Across phases, every study should publish or preserve the following:

1. a predeclared task, system boundary, observer frame, resource profile, disturbance family, and certificate thresholds;

2. for any claim-bearing resonance study, a source-owned `supported_reducibility` atlas entry bound by repository revision, schema hash, record hash, evidence artifact, and stage;

3. construct definitions and units for useful work, dissipation, intervention burden, stress, recovery, and observability;

4. temporal, entity, topology, and environment splits appropriate to the domain;

5. baselines, negative controls, ablations, and access parity;

6. a strong operational baseline policy $\pi_0$, selected before evaluation and matched on observer access, resources, and safety constraints;

7. intrinsic-friction estimator class, lower and upper bounds, Pareto or lexicographic comparison policy, uncertainty intervals, calibration plots, and failure cases;

8. the evidence stage of each conclusion;

9. artifacts sufficient to reproduce data generation, fitting, and evaluation; and

10. an explicit list of claims not supported by the experiment.

The analysis should report the vector certificate before any composite score.
It should test sensitivity to thresholds and weights. Results should not be
selected only from regimes in which resonance is known to exist. A credible
instrument must be able to return “no certified resonant region under this
frame and budget.”

### 10.7. Immediate bounded gate

The next measurement is not replication, scaling, or a resonance certificate.
It is the already frozen G5 fixed-map localization study. Before execution, the
Neural Geometry producer must expose a separately reviewed scientific
entrypoint that can load the attested model, generate exactly the nine declared
cells over the 30 already opened groups, and atomically publish the package.
The source commits, transitive helper hashes, model snapshot, output path, run
identifier, and explicit one-shot authorization must then be rebound in a new
preflight. The four replication groups remain sealed.

If localization runs, every cell-level positive, partial, null, negative,
observer-ablation, prompt-stratum, and uncertain-boundary result remains
reportable. No result may refit the G4 map or convert finite-roster localization
into prompt-distribution transfer. A supported atlas entry and a resonance
episode remain later, separately authorized gates.

### 10.8. Disconfirmation criteria

The research program should weaken or abandon the generalized construct if:

- the certificate adds no predictive or decision value beyond standard domain-specific metrics;

- its components cannot be measured with adequate reliability;

- the apparent relationship between alignment and useful gain disappears under access-matched controls;

- cross-domain commonality exists only through vague relabeling;

- active friction sampling does not outperform safer or simpler sampling policies after cost and risk adjustment;

- extrinsic-friction estimates are too dependent on unverifiable counterfactual minima to guide action; or

- scalar implementations repeatedly hide burden transfer and produce unsafe optimization.

A narrower outcome remains valuable. The certificate may prove useful for
software service graphs but not organizations; the pressure signature may work
as a diagnostic vocabulary without supporting gradient methods; neural
resonance may reduce to task-specific control efficiency. A theory becomes
stronger when its boundary is learned rather than protected.

<a id="discussion-and-limitations"></a>

## 11. Discussion and Limitations

### 11.1. A general form without universal units

The proposed certificate has a general form but no universal unit. This is a
feature only if it is handled honestly. Shortcut gain, useful work,
dissipation, stress, and recovery can be measured physically in one domain,
operationally in another, and only through validated proxies in a third. The
common structure supports comparative reasoning: reducibility gain must be
tested against burden, stress, return, recovery, observability, and boundary
confidence. It does not support direct
numerical comparison between a bridge, a service graph, a neural network, and
an engineering organization.

The pressure signature has the same limitation. Writing
$\boldsymbol{K}_{f,\mathcal{T},\rho}$ does not demonstrate the existence of a latent
field waiting to be recovered. It records a family of measured or inferred
constraints and burdens under an observer frame. A scalar pressure field may
emerge in a particular experiment, but the scalarization must earn its
meaning through prediction and intervention. The theory should resist the
temptation to use mathematical notation as evidence for an object that has not
yet been identified.

### 11.2. The counterfactual problem in extrinsic friction

Extrinsic friction depends on a conditional minimum that is rarely known.
Operational systems expose observed trajectories, not the best feasible
trajectory under every policy. Estimates can be biased by a weak comparison
class, missing constraints, or an observer that does not see burden exported to
another component. An organization may appear to have reduced friction by
transferring work to a vendor, another team, or an unmeasured future period.

Several practices can reduce, but not eliminate, this problem: report the best
observed frontier rather than an unqualified optimum; compute analytical lower
bounds where possible; compare multiple policy classes; audit burden transfer;
perform sensitivity analysis over system boundaries; and retain uncertainty in
$\widehat{\mathcal{F}}_{\mathrm{ext}}$. The label *intrinsic* should always be
read as conditional on the declared observer frame $f$, observer access and
resource profile $\rho$, task $\mathcal{T}$, and policy class $\Pi_\rho$.
Changing any of these changes the comparison set and may change both
$\mathcal{F}_{\mathrm{int}}$ and
$\Sigma_{\mathcal{F}_{\mathrm{ext}}}$. Today's irreducible burden may become
tomorrow's avoidable toil after a new interface, model, observer, or
architecture changes the feasible set. Draft 2.0 therefore treats empirical
frontiers, convex or analytical lower bounds, and model-conditional upper
bounds as estimator evidence, not as access to an unconditional optimum.

### 11.3. Resonance can be local, plural, and contested

A complex system may contain multiple candidate resonance episodes for
different tasks.
An architecture that resonates with rapid experimentation may conflict with a
task requiring strict determinism. A team configuration that amplifies one
kind of work may exclude another. A neural intervention that improves one
behavior may degrade another. There is no reason to expect a single natural
state toward which the system “wants” to move.

The theory is therefore plural and normative. The task declaration identifies
what is valued; the admissible set identifies what may not be sacrificed; the
observer frame identifies what can be known; and the resource profile
identifies the practical decision boundary. Disagreement about those choices
cannot be resolved by discovering a gradient. It requires governance.

This is especially important for organizations. The language of resonance can
be abused to present conformity as alignment or silence as low friction. A
healthy organization can contain disagreement because disagreement reveals
different information and values. The relevant question is whether that
difference can be processed into better decisions without persistent
exhaustion, coercion, or information loss. Human systems require voice,
consent, and contestability in addition to efficiency.

### 11.4. Scale and aggregation

Resonance at one scale can conceal dissipation at another. A service can appear
stable because a downstream dependency absorbs retries. A platform can appear
efficient because teams carry undocumented operational burden. A model can
improve an aggregate score while minority or tail behavior worsens. A physical
assembly can amplify an intended mode while concentrating stress at a joint.

The certificate should therefore be evaluated across relevant scales and
components. Aggregation rules must preserve critical tails. Nested systems may
require a multilevel profile

$$
\begin{aligned}
\left\{
\mathcal{C}_{R}^{(0)},
\mathcal{C}_{R}^{(1)},
\ldots,
\mathcal{C}_{R}^{(L)}
\right\},
\end{aligned}
\tag{57}
$$

with coupling terms that identify burden transfer across levels. A
whole-system certificate should not be granted when a required subsystem
violates a hard stress or viability boundary.

### 11.5. Temporal nonstationarity

The territory changes. Code, dependencies, workloads, people, incentives,
markets, and representation geometry evolve. A resonance certificate is
therefore versioned evidence, not a permanent property. The observer must
detect when the generating regime, measurement model, or task has changed
enough that prior calibration no longer applies.

Structural Spectrography is relevant precisely because snapshot metrics cannot
distinguish a stable basin from a transient crossing. Drift tests, sequential
calibration, change-point detection, and validity-expiration policies should be
part of any implementation. The cost of maintaining the certificate also
belongs in the burden accounting. A supposedly low-friction system that
requires an expensive measurement apparatus may simply have moved its control
burden into observation.

### 11.6. Causality and intervention

The certificate is initially associational. A region may exhibit high task
gain and low corrective effort because of an unmeasured common cause. A
pressure signature can predict failure without representing the mechanism that
produces it. A geometric neural score can correlate with behavior without
being causally responsible for that behavior.

Causal language should enter only after interventions distinguish plausible
models. Even then, intervention effects can be local to a regime. The research
program's staged evidence ladder is designed to prevent a predictive result
from becoming a mechanistic claim by prose alone. Horizon can use calibrated
prediction operationally before the mechanism is complete, but its actions
must be bounded by the evidence actually available.

### 11.7. The observer changes the system

Observation and control are not costless. Instrumentation consumes resources,
changes timing, creates security surface, and can affect human behavior.
Probing friction can move a system closer to a boundary. Publishing a metric
can create incentives to game the metric. The observer is therefore part of
the dynamical environment it attempts to map.

This reflexivity is not a reason to abandon measurement. It is a reason to
include observation burden and policy response in the model. Active probes
should be reversible and risk-bounded. Organizational metrics should be used
for learning rather than individual performance scoring unless separately
validated and governed. Sensors inside containers or runtimes should obey
least-privilege, data-minimization, and retention constraints.

### 11.8. Relation to engineering practice

Even before the general theory is validated, the framework yields a disciplined
set of questions:

1. What useful behavior is being amplified, and for whom?

2. What input, control, and human effort produce that behavior?

3. Which components absorb the stress?

4. What burden is unavoidable under the declared constraints, and what appears avoidable?

5. Does removing visible toil change the generating structure or merely automate compensation?

6. What happens under perturbation, and what does recovery cost?

7. Which observer frame supports the claim, and what can it not see?

8. Where is the estimated boundary, and how has that boundary been tested?

These questions improve engineering because they make burden transfer and
measurement limits visible. They do not require an organization to adopt the
word *resonance*. The construct will deserve its place only if the full
certificate explains or predicts something that the component questions do
not capture as effectively on their own.

### 11.9. What the paper does not establish

For clarity, this draft does not establish:

- that a universal system-resonance field exists;

- that $\boldsymbol{K}$ is a physical force, stiffness, or conservative potential in software or organizations;

- that friction magnitude is proportional to information value;

- that toil accounts for all human or extrinsic burden;

- that every complex system contains useful reducibility pockets;

- that the retained Pythia 410M candidate has been admitted as `supported_reducibility`, localized, or replicated;

- that any resonance episode has been evaluated or qualified;

- that the current structural-observability score provides unique safety value in the double-integrator clipping family;

- that resonance implies equilibrium, optimality, or global predictability;

- that neural representation geometry is universally manifold-like or causally controlling;

- that Horizon has learned autonomous convergence toward resonant operating regions; or

- that product telemetry, interface demonstrations, or internal manuscript agreement constitutes independent scientific validation.

These exclusions are not disclaimers appended to an otherwise universal claim.
They define the present stage of the work.

<a id="conclusion"></a>

## 12. Conclusion

Years ago, I was taught to move toward friction. The lesson has remained useful
because resistance is rarely just an inconvenience. It can reveal a hidden
dependency, an invalid assumption, a saturated component, a broken ownership
boundary, a missing interface, or a part of the problem that is genuinely
irreducible. Friction shows us where the map and the territory disagree.

The purpose of moving toward friction is not to remain there. It is to infer
the structure that produced the resistance, distinguish unavoidable burden
from avoidable burden, and determine whether another viable trajectory exists.
In a tunnel, traversal may be the only path. In a chamber, geometry may admit a
shortcut that does not require visiting every coordinate. Intelligence begins
in part with learning the difference, and systems intelligence requires that
the distinction be made under a declared observer frame, task, and resource
budget.

This paper has proposed system resonance as a further distinction. A shortcut
is not necessarily resonant. A stable state is not necessarily useful. A
high-response regime is not necessarily constructive. A locally optimized
system can remain brittle, dissipative, opaque, or dependent on the continuous
consumption of its people and components. Resonance, if it is to become a
scientific rather than rhetorical construct, must begin with a demonstrated
observer-relative shortcut and then join its computational gain to bounded
dissipation, bounded intervention burden, sustainable component stress, return
after perturbation, bounded recovery cost, structural observability, and
validated boundary knowledge.

The resulting object is not a single mystical frequency or a universal health
score. It is a task-conditioned, observer-relative episode certificate over a
region and horizon, downstream of a typed Reducibility Atlas entry. Its
measurements differ by domain. Its scalarizations encode policy. Its boundaries
expire as the system changes. Its claims advance only when they survive
baselines, negative controls, held-out regimes, and external replication.

This formulation places resonance inside the existing Structural Observability
research program. Structural Observability identifies what structure can be
inferred through a frame. Perceptual Shadows warns that local guidance can be
distorted. Decision Geometry represents feasible trajectories through composed
constraints. The computational-irreducibility work distinguishes local
shortcut discovery from unwarranted global claims. Structural Spectrography
seeks to measure structural change over time. Structural Neural Observability
provides a specialized test environment. Horizon and TypedWorld supply an
applied architecture through which observations, hypotheses, interventions,
and read-back can accumulate.

The work is now empirical, and its first lessons are corrective. The
certificate executed and rejected gain-only false positives. Two synthetic
hazard fixtures failed to exercise the mechanism they were intended to test.
Correct censored-measurement semantics nullified the current
structural-observability score's claimed unique safety value in the
double-integrator family. A frozen Pythia 410M trial produced a narrow
reducibility candidate, but the next localization measurement is blocked and
replication remains sealed. No resonance episode has yet been admitted.

The larger engineering proposition remains simple, but it is still a
hypothesis. The best systems do not
produce their best work by burning up the components that carry it. They do so
when structure, dynamics, observation, and intervention become aligned enough
that effort propagates, knowledge compounds, and correction becomes less
expensive. That outcome is what resonance may feel like from inside the system.
The task of science is to determine when that feeling corresponds to a real,
measurable, and navigable relation—and to preserve the cases in which it
does not.

<a id="app-notation"></a>

## Appendix A. Notation and Construct Glossary

<a id="tab-notation"></a>

**Table 4. Primary notation.**

| **Symbol** | **Meaning** |
| --- | --- |
| $\mathcal{S}$ | System representation, including state space, admissible region, endogenous dynamics, intervention map, disturbance map, and action spaces. |
| $\mathcal{X}$ | Accessible state space. It may be continuous, discrete, graph-structured, hybrid, or relational. Smoothness is not presumed. |
| $\mathcal{A}(t)$ | Admissible or viable region under declared hard and probabilistic constraints at time $t$. |
| $x(t)$, $u(t)$, $w(t)$ | System state, intervention or control input, and disturbance. |
| $\theta$ | Unknown or partially known structural or dynamical parameter. |
| $\mathcal{T}$ | Task declaration: query or outcome map, utility, horizon, error profile, and material losses or exclusions. |
| $q_{\mathcal{T}}$ | Declared query for which a reference computation and admissible shortcut are compared. |
| $\rho$ | Resource profile over compute, time, samples, intervention, human effort, and risk. |
| $\Pi_\rho$ | Policy class available under resource profile $\rho$. Intrinsic friction is conditional on this class. |
| $f=(\pi_f,\mu_f,\gamma_f,\iota_f)$ | Observer frame: access projection, measurement model, granularity policy, and interpretive model class. |
| $y_f(t)$ | Observation under frame $f$, including measurement error and history window. |
| $\boldsymbol{K}_{f,\mathcal{T},\rho}(x,t)$ | Observer-relative structural-pressure signature. Components require declared units, measurement models, uncertainty, and aggregation rules. |
| $\Phi_{f,\mathcal{T},\rho,\boldsymbol{\alpha}}$ | Task-specific scalarization of the pressure signature. It is not presumed to be a universal potential. |
| $\mathcal{J}_{f,\mathcal{T},\rho}[\gamma,u]$ | Scalarizable trajectory burden, including intervention, dissipation, constraint, coordination, stress, and terminal task loss. |
| $\boldsymbol{\mathcal{J}}_{f,\mathcal{T},\rho}[\gamma,u]$ | Non-additive burden vector used when components are noncommensurate or discrete. |
| $\preceq_{\mathrm{P}}$ | Pareto partial order: one burden vector is no worse in every component and strictly better in at least one. |
| $\preceq_{\mathrm{lex}(\sigma,\boldsymbol{\epsilon})}$ | Declared lexicographic burden order with priority permutation $\sigma$ and indifference tolerances $\boldsymbol{\epsilon}$. |
| $\mathcal{F}_{\mathrm{int}}$ | Conditional minimum burden over the declared policy class and resource profile; intrinsic friction. |
| $\mathfrak{P}_{\mathrm{int}}$ | Intrinsic Pareto frontier for vector-valued burden. |
| $\underline{\mathcal{F}}_{\mathrm{int}}, \overline{\mathcal{F}}_{\mathrm{int}}$ | Estimator lower and upper bounds on intrinsic friction. |
| $\widehat{\mathcal{F}}_{\mathrm{int}}^{\mathrm{obs}}$ | Best-observed intrinsic-friction estimator. It is an upper bound on the conditional minimum under the declared feasible comparison set. |
| $\mathcal{F}_{\mathrm{ext}}$ | Observed burden above the conditional minimum; extrinsic friction. |
| $\Sigma_{\mathcal{F}_{\mathrm{ext}}}$ | Propagated uncertainty for estimated extrinsic friction; an interval or set-valued uncertainty object is preferred when covariance is not justified. |
| $\mathcal{T}_{\mathrm{toil}}$ | Recurring human effort classified as repetitive, automatable, tactical, non-enduring, and scaling with service growth. |
| $p_i^{\mathrm{toil}}$ | Relaxed, calibrated probability that work item $i$ satisfies the toil classification under noisy production observation. |
| $\varepsilon_{\mathrm{num}}$ | Preregistered numerical guard used only to prevent division by zero; it is not a fitted performance parameter. |
| $\operatorname{EIG}(a)$ | Expected information gain from observation or intervention $a$. |
| $\mathcal{A}_{\mathcal{T}}$ | Log computational shortcut gain, $\log(C_b/C_m)$, after frozen error, coverage, provenance, and cost eligibility gates pass. |
| $C_b, C_m$ | Fully declared reference and shortcut costs for $q_{\mathcal{T}}$, including the applicable construction, calibration, inference, maintenance, and amortization terms. |
| $\epsilon_m, c_m$ | Held-out shortcut error and coverage. |
| $\mathcal{D}$ | Dissipative loss over the evaluation horizon. |
| $\mathcal{E}_u$ | Corrective intervention or control burden. |
| $\boldsymbol{\mathcal{S}}$ | Componentwise stress, saturation, degradation, or human-burden profile. |
| $P_{\mathrm{return}}$ | Probability of returning to a candidate region after a declared disturbance within a declared horizon. |
| $\mathcal{C}_{\mathrm{recovery}}$ | Cost and time required to return after the declared disturbance; reported separately from return probability. |
| $\mathrm{SO}_{\mathrm{struct}}$ | Instrument-specific structural-observability profile or score for a declared target, frame, task, and resource profile. |
| $\mathcal{V}_{\partial\Omega}$ | Validation confidence in the estimated boundary of candidate region $\Omega$. |
| $\mathcal{C}_R$ | Vector-valued resonance certificate. |
| $H(t)$ | Adaptive evaluation horizon bounded by task, calibration, regime-change, and observer-refresh horizons. |
| $\mathfrak{E}_{R}(t)$ | Set of candidate regions satisfying every vector certificate threshold before any policy-based scalar ranking. |
| $\Omega_R$ | Candidate region bound to a `supported_reducibility` atlas entry whose certificate satisfies every predeclared threshold. |
| $\mathcal{N}$ | Bounded navigability: probability of reaching a target while remaining admissible under an available policy class, reported with burden and risk. |
| $\mathfrak{F}_f$ | Frame-conditioned atlas of friction regions, estimates, uncertainty, and validation. |
| $\mathfrak{A}$ | Atlas of observer frames, reducibility pockets, resonance certificates, boundaries, uncertainty, and evidence stages. |

### A.1. Construct distinctions

**Structural observability.** Bounded access to a declared structural target through an observer frame. It is neither complete state reconstruction nor proof of mechanism.

**Task observability.** Sufficient access to answer a declared query within an error and resource profile, even when the full structure is not recovered.

**Local reducibility.** Existence of a lower-cost surrogate or procedure for a declared trajectory class with bounded held-out error.

**Navigability.** Ability to select and execute admissible trajectories toward a target under uncertainty, control, and resource limits.

**Intrinsic friction.** The best achievable scalar burden, or the nondominated burden frontier, under a declared frame, task, policy class, resource profile, and system boundary.

**Extrinsic friction.** Excess burden relative to that conditional best or frontier. Its estimation is counterfactual and is incomplete without bounds or $\Sigma_{\mathcal{F}_{\mathrm{ext}}}$.

**Toil.** A familiar SRE category representing a recurring human-labor projection of extrinsic friction. It is narrower than extrinsic friction.

**Resonance.** A bounded episode candidate inside a supported, observer-relative computational-reducibility pocket, qualified by shortcut gain, dissipation, intervention burden, component stress, return probability, recovery cost, structural observability, and boundary confidence.

**Optimization.** Selection under an objective. Optimization can help locate a resonant region but does not certify it unless the full certificate is part of the objective and constraints.

<a id="app-claims"></a>

## Appendix B. Claim Ledger and Evidence Requirements

This appendix separates definitions, implemented instruments, bounded results,
nullified interpretations, open hypotheses, and withheld claims. A component
may reach E1 or E2 while the generalized theory remains E0.

<a id="tab-claim-ledger"></a>

**Table 5. Claim ledger for Draft 2.0.**

| **Claim** | **Current status** | **Evidence required to advance** |
| --- | --- | --- |
| The eight-component certificate can be represented, evaluated, and made to fail closed. | E1 implemented contract; E2 synthetic calibration | Domain-valid measurement, reliability, incremental predictive or decision value, and independent replication. |
| Gain alone is insufficient under the certificate. | Definition-level consequence; E2 Duffing construction | Held-out constructive families and independent systems showing that gain-only classification admits materially unsafe or unsustainable regimes more often than the full vector. |
| Computational reducibility must precede a claim-bearing resonance evaluation. | E0 theory revision; E1 accepted contract and gate ordering | A source-owned supported atlas entry followed by a separately frozen eight-component episode evaluation; revisit the prerequisite if it becomes circular or adds no explanatory value. |
| The current structural-observability score uniquely prevents clipping-induced false certificates in the double-integrator family. | Nullified at E2 by G6 | A new non-oracle construct, frozen independently of the prior result, that adds calibrated safety or coverage value beyond censored intervals and simple saturation baselines. |
| The G4 Pythia 410M affine map identifies a bounded shortcut pocket. | E2 exact-roster candidate reducibility; narrow pass; unreplicated | Frozen localization, source-owned atlas admission, separately authorized same-system replication, and then transfer tests before any broader claim. |
| The retained G4 candidate is a resonance episode. | Not evaluated and not established | A supported reducibility entry plus all eight certificate components across a declared ordered interval under a new protocol and authorization. |
| Friction-targeted active observation improves structural learning. | E0 hypothesis | Prospective comparison against random, uniform, alert-magnitude, and model-disagreement baselines after cost and risk adjustment. |
| Estimator-bounded extrinsic friction supports calibrated comparison. | E0 measurement proposal | Coverage of intrinsic-friction bounds; calibrated set uncertainty; comparison with full-state or exhaustive references; sensitivity to observer access, policy class, and omitted burden. |
| Vector-valued burden preserves material tradeoffs better than arbitrary scalarization. | E0 general proposal; E2 exploratory safety–coverage frontier | Prospective decision comparisons, nondominated-set coverage, dominance misclassification, hard-priority violations, and outcome validity in held-out systems. |
| Toil is a human-labor projection of extrinsic friction. | E0 construct mapping grounded in SRE terminology | Reliable toil classification, complete burden accounting, and evidence that structural changes reduce recurrence rather than relocate work. |
| Local reducibility improves navigability. | E0 conditional hypothesis | Held-out experiments showing improved target reach or decision quality under fixed resources, including dissociation cases. |
| Structural observability improves resonance estimation. | E0 hypothesis; one narrower safety interpretation nullified | Non-oracle observer-frame ablations that add calibrated value beyond honest measurement semantics, telemetry volume, model size, and access-matched baselines. |
| Geometry-aware neural interventions can be resonant. | E0 hypothesis; G4 addresses prediction cost, not intervention or resonance | Independent benchmarks with norm-matched controls, leakage checks, held-out tasks and models, safety measures, and causal tests for mechanistic language. |
| Horizon can estimate and navigate resonance episodes in production. | Not established | Prospective domain validation, calibrated uncertainty, safe control policies, read-back evidence, independent review, and external replication. |
| The framework generalizes across physical, software, neural, and organizational systems. | Not established | Domain-valid measures and evidence that the certificate adds explanatory or decision value beyond metaphor and existing domain metrics. |

### B.1. Minimum artifact package for an empirical paper

An empirical successor should include:

1. a machine-readable system, query, observer-frame, resource-profile, disturbance-family, and boundary contract;

2. for resonance claims, the exact source-owned `supported_reducibility` entry and its repository revision, schema hash, record hash, evidence stage, and artifact;

3. a versioned definition of each certificate component and unit;

4. data-generation or acquisition provenance and a complete split lock;

5. code, interpreter, dependency, model-byte, and environment locks;

6. predeclared baselines, negative controls, ablations, leakage tests, thresholds, and failure semantics;

7. separate construction, inference, maintenance, and amortization costs, with noncommensurate units left unblended;

8. the full vector, uncertainty, abstentions, continuous findings, failure cases, no-result regimes, and boundary estimates;

9. authorization, attempt, atomic-publication, and independent-validation receipts where claim-bearing execution is one-shot;

10. a claim ledger mapping each conclusion to E0–E5;

11. a product/science boundary statement; and

12. a record of reproduction and independent replication status.

### B.2. Terminology prohibited without additional evidence

The following formulations should not appear as factual conclusions at the
current stage:

- the system's true pressure field, without a domain-valid identification result;

- proof of computational irreducibility, when only bounded shortcut non-discovery has been shown;

- the neural manifold, when the geometric model and alternatives have not been compared;

- a resonant system, as an unconditional system property;

- certified resonant region or resonance episode for the retained G4 result, which is candidate reducibility only;

- replicated or reproduced for G4 v0.3, whose four replication groups remain sealed and whose consumed protocol cannot be rerun;

- measured savings, billing savings, energy savings, or carbon savings when the evidence is a deterministic FLOP estimate;

- structural observability uniquely prevented the double-integrator clipping hazard, a claim nullified by G6;

- organizational resonance improves well-being without direct, consented, validated human measures; and

- scientifically validated when the support consists only of theory, internal contracts, synthetic calibration, repository artifacts, or product interfaces.

<a id="endnotes"></a>

## Endnotes

[^note-1]: For the classical and nonlinear foundations of resonance, stability, and bifurcation, see Ali H. Nayfeh and Dean T. Mook, *Nonlinear Oscillations* (New York: Wiley, 1979); and John Guckenheimer and Philip Holmes, *Nonlinear Oscillations, Dynamical Systems, and Bifurcations of Vector Fields* (New York: Springer, 1983).

[^note-2]: The attribution to Kit Merker is an acknowledgment of intellectual provenance. Because the wording is reconstructed after many years, the phrase is deliberately presented as a paraphrase.

[^note-3]: Zachary C. Nickens, “Structural Observability, Mutual Observability Fields, and the Structural Observability Algorithm: Formal Definitions and Algorithmic Specification,” version 0.2, working formal specification, June 6, 2026.

[^note-4]: Zachary C. Nickens, “Structural Observability under Computational Irreducibility,” Draft 3, working manuscript, July 2026.

[^note-5]: Zachary C. Nickens, “Perceptual Shadows: Distortion of Local Navigational Guidance under Limited Observability,” public preprint and repository manuscript, 2026.

[^note-6]: Zachary C. Nickens, “Decision Geometry Framework: Disciplined Descent and Multi-Projection Constraint Composition at Decision Points,” working draft, 2026.

[^note-7]: Zac Nickens, “From Neural Geometry to Structural Spectrography: Toward an Observer-Frame Science of Dynamic AI Systems,” Draft 0.1, July 9, 2026.

[^note-8]: Resonance Systems, “Structural Neural Observability Formal Framework,” repository technical specification, 2026; and Resonance Systems, “Structural Neural Observability Research Charter,” repository working document, 2026.

[^note-9]: Zachary C. Nickens, “Knowledge as Observable Geometry: Structural Observability, Decision Trajectories, and Neural Tomography,” Draft 0.3, 2026.

[^note-10]: Arkady Pikovsky, Michael Rosenblum, and Jürgen Kurths, *Synchronization: A Universal Concept in Nonlinear Sciences* (Cambridge: Cambridge University Press, 2001); Yoshiki Kuramoto, *Chemical Oscillations, Waves, and Turbulence* (Berlin: Springer, 1984).

[^note-11]: Jan C. Willems, “Dissipative Dynamical Systems—Part I: General Theory,” *Archive for Rational Mechanics and Analysis* 45 (1972): 321–351.

[^note-12]: Jean-Pierre Aubin, *Viability Theory* (Boston: Birkhäuser, 1991).

[^note-13]: C. S. Holling, “Resilience and Stability of Ecological Systems,” *Annual Review of Ecology and Systematics* 4 (1973): 1–23.

[^note-14]: Rudolf E. Kalman, “On the General Theory of Control Systems,” in *Proceedings of the First International Congress of Automatic Control* (Moscow, 1960), 481–492; Robert Hermann and Arthur J. Krener, “Nonlinear Controllability and Observability,” *IEEE Transactions on Automatic Control* 22, no. 5 (1977): 728–740.

[^note-15]: Roger C. Conant and W. Ross Ashby, “Every Good Regulator of a System Must Be a Model of That System,” *International Journal of Systems Science* 1, no. 2 (1970): 89–97.

[^note-16]: B. O. Koopman, “Hamiltonian Systems and Transformation in Hilbert Space,” *Proceedings of the National Academy of Sciences* 17, no. 5 (1931): 315–318; Steven L. Brunton et al., “Koopman Invariant Subspaces and Finite Linear Representations of Nonlinear Dynamical Systems for Control,” *PLOS ONE* 11, no. 2 (2016): e0150171.

[^note-17]: Navot Israeli and Nigel Goldenfeld, “Computational Irreducibility and the Predictability of Complex Physical Systems,” *Physical Review Letters* 92 (2004): 074105; Navot Israeli and Nigel Goldenfeld, “Coarse-Graining of Cellular Automata, Emergence, and the Predictability of Complex Systems,” *Physical Review E* 73 (2006): 026203.

[^note-18]: Dennis V. Lindley, “On a Measure of the Information Provided by an Experiment,” *Annals of Mathematical Statistics* 27, no. 4 (1956): 986–1005; Kathryn Chaloner and Isabella Verdinelli, “Bayesian Experimental Design: A Review,” *Statistical Science* 10, no. 3 (1995): 273–304.

[^note-19]: E. L. Trist and K. W. Bamforth, “Some Social and Psychological Consequences of the Longwall Method of Coal-Getting,” *Human Relations* 4, no. 1 (1951): 3–38.

[^note-20]: Vivek Rau, “Eliminating Toil,” in *Site Reliability Engineering: How Google Runs Production Systems*, ed. Betsy Beyer et al. (Sebastopol, CA: O'Reilly Media, 2016).

[^note-21]: Atticus Geiger et al., “The World Inside Neural Networks,” Goodfire Research, May 7, 2026; Daniel Wurgaft et al., “Manifold Steering Reveals the Shared Geometry of Neural Network Representation and Behavior,” arXiv:2605.05115, May 2026.

[^note-22]: The exact protocols, reports, retained packages, and claim rules summarized in this section are in Invariant Dynamics, *Systems Resonance Research Harness*, commit `62bc121`, August 2, 2026, [https://github.com/InvariantDynamics/systems-resonance-mitnc/tree/62bc121853ad03bac3ce8f70c44595764d08a6fc](https://github.com/InvariantDynamics/systems-resonance-mitnc/tree/62bc121853ad03bac3ce8f70c44595764d08a6fc). The repository documents exact interpreter versions, commands, protocol hashes, package hashes, and first-run exit semantics.

<a id="bibliography"></a>

## Bibliography

### Published and External Sources

- Aubin, Jean-Pierre. *Viability Theory*. Boston: Birkhäuser, 1991.

- Brunton, Steven L., Bingni W. Brunton, Joshua L. Proctor, and J. Nathan Kutz. “Koopman Invariant Subspaces and Finite Linear Representations of Nonlinear Dynamical Systems for Control.” *PLOS ONE* 11, no. 2 (2016): e0150171. [https://doi.org/10.1371/journal.pone.0150171](https://doi.org/10.1371/journal.pone.0150171).

- Chaloner, Kathryn, and Isabella Verdinelli. “Bayesian Experimental Design: A Review.” *Statistical Science* 10, no. 3 (1995): 273–304. [https://doi.org/10.1214/ss/1177009939](https://doi.org/10.1214/ss/1177009939).

- Conant, Roger C., and W. Ross Ashby. “Every Good Regulator of a System Must Be a Model of That System.” *International Journal of Systems Science* 1, no. 2 (1970): 89–97. [https://doi.org/10.1080/00207727008920220](https://doi.org/10.1080/00207727008920220).

- Geiger, Atticus, Ekdeep Singh Lubana, Thomas Fel, Jack Merullo, Michael Jae Byun, Owen Lewis, and Tom McGrath. “The World Inside Neural Networks.” Goodfire Research, May 7, 2026. [https://www.goodfire.ai/research/geometry](https://www.goodfire.ai/research/geometry).

- Guckenheimer, John, and Philip Holmes. *Nonlinear Oscillations, Dynamical Systems, and Bifurcations of Vector Fields*. New York: Springer, 1983. [https://doi.org/10.1007/978-1-4612-1140-2](https://doi.org/10.1007/978-1-4612-1140-2).

- Hermann, Robert, and Arthur J. Krener. “Nonlinear Controllability and Observability.” *IEEE Transactions on Automatic Control* 22, no. 5 (1977): 728–740. [https://doi.org/10.1109/TAC.1977.1101601](https://doi.org/10.1109/TAC.1977.1101601).

- Holling, C. S. “Resilience and Stability of Ecological Systems.” *Annual Review of Ecology and Systematics* 4 (1973): 1–23. [https://doi.org/10.1146/annurev.es.04.110173.000245](https://doi.org/10.1146/annurev.es.04.110173.000245).

- Israeli, Navot, and Nigel Goldenfeld. “Coarse-Graining of Cellular Automata, Emergence, and the Predictability of Complex Systems.” *Physical Review E* 73 (2006): 026203. [https://doi.org/10.1103/PhysRevE.73.026203](https://doi.org/10.1103/PhysRevE.73.026203).

- Israeli, Navot, and Nigel Goldenfeld. “Computational Irreducibility and the Predictability of Complex Physical Systems.” *Physical Review Letters* 92 (2004): 074105. [https://doi.org/10.1103/PhysRevLett.92.074105](https://doi.org/10.1103/PhysRevLett.92.074105).

- Kalman, Rudolf E. “On the General Theory of Control Systems.” In *Proceedings of the First International Congress of Automatic Control*, 481–492. Moscow, 1960.

- Koopman, B. O. “Hamiltonian Systems and Transformation in Hilbert Space.” *Proceedings of the National Academy of Sciences* 17, no. 5 (1931): 315–318. [https://doi.org/10.1073/pnas.17.5.315](https://doi.org/10.1073/pnas.17.5.315).

- Kuramoto, Yoshiki. *Chemical Oscillations, Waves, and Turbulence*. Berlin: Springer, 1984. [https://doi.org/10.1007/978-3-642-69689-3](https://doi.org/10.1007/978-3-642-69689-3).

- Lindley, Dennis V. “On a Measure of the Information Provided by an Experiment.” *Annals of Mathematical Statistics* 27, no. 4 (1956): 986–1005. [https://doi.org/10.1214/aoms/1177728069](https://doi.org/10.1214/aoms/1177728069).

- Nayfeh, Ali H., and Dean T. Mook. *Nonlinear Oscillations*. New York: Wiley, 1979. [https://doi.org/10.1002/9783527617586](https://doi.org/10.1002/9783527617586).

- Pikovsky, Arkady, Michael Rosenblum, and Jürgen Kurths. *Synchronization: A Universal Concept in Nonlinear Sciences*. Cambridge: Cambridge University Press, 2001. [https://doi.org/10.1017/CBO9780511755743](https://doi.org/10.1017/CBO9780511755743).

- Rau, Vivek. “Eliminating Toil.” In *Site Reliability Engineering: How Google Runs Production Systems*, edited by Betsy Beyer, Chris Jones, Jennifer Petoff, and Niall Richard Murphy. Sebastopol, CA: O'Reilly Media, 2016. [https://sre.google/sre-book/eliminating-toil/](https://sre.google/sre-book/eliminating-toil/).

- Trist, E. L., and K. W. Bamforth. “Some Social and Psychological Consequences of the Longwall Method of Coal-Getting.” *Human Relations* 4, no. 1 (1951): 3–38. [https://doi.org/10.1177/001872675100400101](https://doi.org/10.1177/001872675100400101).

- Willems, Jan C. “Dissipative Dynamical Systems—Part I: General Theory.” *Archive for Rational Mechanics and Analysis* 45 (1972): 321–351. [https://doi.org/10.1007/BF00276493](https://doi.org/10.1007/BF00276493).

- Wurgaft, Daniel, et al. “Manifold Steering Reveals the Shared Geometry of Neural Network Representation and Behavior.” arXiv:2605.05115, May 2026. [https://arxiv.org/abs/2605.05115](https://arxiv.org/abs/2605.05115).

### Research Program Documents

- Invariant Dynamics. *Systems Resonance Research Harness*. Repository commit `62bc121`. August 2, 2026. [https://github.com/InvariantDynamics/systems-resonance-mitnc/tree/62bc121853ad03bac3ce8f70c44595764d08a6fc](https://github.com/InvariantDynamics/systems-resonance-mitnc/tree/62bc121853ad03bac3ce8f70c44595764d08a6fc).

- Invariant Dynamics. “Double-Integrator Measurement Semantics Kill Test v0.1.” In *Systems Resonance Research Harness*, commit `62bc121`. July 30, 2026.

- Invariant Dynamics. “Neural Geometry G4 Primary Result v0.3.” In *Systems Resonance Research Harness*, commit `62bc121`. August 2, 2026.

- Nickens, Zac. “From Neural Geometry to Structural Spectrography: Toward an Observer-Frame Science of Dynamic AI Systems.” Draft 0.1. July 9, 2026.

- Nickens, Zachary C. “Decision Geometry Framework: Disciplined Descent and Multi-Projection Constraint Composition at Decision Points.” Working draft. 2026.

- Nickens, Zachary C. “Knowledge as Observable Geometry: Structural Observability, Decision Trajectories, and Neural Tomography.” Draft 0.3. 2026. [https://resonancesystems.ai/insights/knowledge-as-observable-geometry](https://resonancesystems.ai/insights/knowledge-as-observable-geometry).

- Nickens, Zachary C. “Perceptual Shadows: Distortion of Local Navigational Guidance under Limited Observability.” Public preprint and repository manuscript. 2026. [https://resonancesystems.ai/insights/perceptual-shadows](https://resonancesystems.ai/insights/perceptual-shadows).

- Nickens, Zachary C. “Structural Observability under Computational Irreducibility.” Draft 3. Working manuscript. July 2026.

- Nickens, Zachary C. “Structural Observability, Mutual Observability Fields, and the Structural Observability Algorithm: Formal Definitions and Algorithmic Specification.” Version 0.2. Working formal specification. June 6, 2026.

- Resonance Systems. “Structural Neural Observability Formal Framework.” Repository technical specification. 2026.

- Resonance Systems. “Structural Neural Observability Research Charter.” Repository working document. 2026.
