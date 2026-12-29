# Experiment Design and Scaling Review v0.1

## Bottom line

The current experiments establish a useful but narrow result: within one
analytic two-state system and one engineered degradation mechanism, correct
censored-measurement semantics remove the clipping hazard but expose a severe
safety-versus-coverage tradeoff.

They have not yet established operational observability, closed-loop safety,
physical scale invariance, higher-dimensional tractability, empirical
allometry, or cross-system generalization.

G6 confirmed the most consequential design flaw: the earlier experiment
treated a saturated velocity reading as an exact endpoint. On a frozen 48-state
held-out surface, interval-aware boundary confidence removed all 18 legacy
unsafe passes without unique help from the current structural-observability
component. It also rejected 16 of 24 viable states.

The unique-observability safety interpretation is therefore nullified. The
remaining program is about recovering useful coverage under honest
uncertainty, not defending that mechanism.

## Design threats after G6

| Threat | Why it matters | Experiment that can expose or nullify it |
| --- | --- | --- |
| A clipped value is treated as an exact state | G6 confirmed this flaw: the point interpretation manufactured 18 held-out unsafe passes. | Closed by G6 for this protocol; preserve censored intervals in later work. |
| Structural observability reads hidden true state | The current score is based directly on true reconstruction error. That is an oracle diagnostic, not a deployable observer. | G8: non-oracle estimator versus saturation flag, interval rule, and randomized-alert baselines. |
| Oracle and certificate share the same stopping equation | Full-state agreement is expected by construction and validates implementation alignment more than independent science. | G9 and G13: realized closed-loop outcomes and a second independently defined system. |
| R1.3 followed an uninformative R1.2 fixture | The clipping hazard was intentionally chosen after the first degradation family produced no hazard. R1.4 maps the same mechanism rather than independently confirming it. | Freeze G6-G9 before evaluation and reserve untouched surfaces and degradation families. |
| The 0.1 grid may alias a thin boundary | Very small velocity errors can flip viability near zero stopping margin while remaining above the current observability threshold. | G7: adaptive microgrid indexed by signed distance to the analytic boundary. |
| The score depends on an arbitrary velocity normalizer | Changing units or the declared scale can move a physically unchanged state across a score threshold. | G7: unit-equivalence and dimensionless-normalization tests. |
| Exact point intervals overstate certainty | G6 confirmed this flaw and propagated censored sets into interval-valued components. | Closed for the G6 implementation; require conformance tests in every later observer. |
| Static viability is not a controller | The oracle proves that an admissible braking action exists under exact dynamics; it does not prove that a delayed or imperfect controller realizes it. | G9: closed-loop rollouts with delay, bounded disturbance, and actuator error. |
| Dynamics and braking authority are treated as known | Perfect observation cannot protect against an incorrect acceleration limit or wrong model. | G9: parameter uncertainty and actuator-authority overestimate control. |
| Component attribution is incomplete | Boundary confidence and return probability may already block some hazards. Removing only structural observability does not measure unique contribution. | G6 and G8: all-component, observer-only, boundary-only, and leave-one-component-out ablations. |
| The Pareto problem has only two objectives | Error severity, margin, alert burden, time to detect, intervention cost, sensor cost, and authority are not part of the frontier. | Retain those outcomes descriptively in G6-G9; add an objective only when a decision owner supplies its meaning. |
| Every grid cell has equal weight | The grid is a geometric map, not an operational occupancy or risk distribution. One near miss and one catastrophic miss both count as one. | G9 and later domain work: report severity and use a separately justified occupancy distribution without discarding unweighted results. |
| Threshold selection and evaluation share a surface | R1.4 identifies candidate settings on the same 560 cells used to score them. | G6-G8: separate fixture development, threshold selection, and untouched evaluation roles. |
| Less clipping dominates partly by definition | A better sensor contains more information, so its dominance is an engineering sanity result rather than deep evidence for the certificate. | Compare equal-access decision rules and component ablations in G8. |
| The perturbation family is small and fixed | Return probability depends on four declared local perturbations and may change under another neighborhood definition. | G9 sensitivity study with predeclared perturbation families and held-out disturbances. |
| The system has only two state dimensions | A dense grid that works here does not establish higher-dimensional feasibility or interacting-system behavior. | G11 resource scaling followed by G13 system-family expansion. |

## What changes would falsify the present interpretation

The former unique-observability interpretation has already been nullified by
the first condition below. The remaining program would be narrowed further if
any later condition occurs:

- interval-aware boundary confidence blocks or abstains on all clipping hazards
  without structural observability — observed in G6;
- a non-oracle observer cannot reproduce the safety-coverage ordering on
  untouched states;
- a fine boundary strip reveals unsafe passes missed by the coarse grid;
- physically identical unit-rescaled cases produce different decisions;
- threshold-passing static states fail under declared closed-loop delay or
  actuator uncertainty;
- a standard robust viability rule dominates the full certificate;
- dimensionless curves fail to collapse across physical scales; or
- the fitted allometric exponent changes across ranges, parameters, or system
  families.

These outcomes would not erase the existing execution record. They would
change what it means: for example, from “structural observability uniquely
prevents false certificates” to “uncertainty-aware handling of censored state
information is required.”

## What has actually scaled

R1.4 increased the number of evaluated states and configurations. With `N`
states and `C` configurations, its direct work is approximately proportional
to:

```text
N times C
```

The current map uses `560 x 42 = 23,520` state-configuration evaluations. That
is sample-volume scaling inside the same two-dimensional analytic model. It is
not evidence of:

- scaling with state dimension;
- scaling with interacting component or agent count;
- scaling with nonlinear solver difficulty;
- scaling with real-time event rate;
- scaling across physical size; or
- scaling across system families.

For a regular grid with `m` values in each of `d` state dimensions, the state
count grows as `m^d`. The current method therefore inherits the
curse of dimensionality. G11 measures this cost and tests boundary-adaptive
sampling before the program commits to higher-dimensional dense grids.

## Physical similarity for the double integrator

Let:

- `L` be corridor half-width;
- `a` be acceleration authority;
- `x` be position;
- `v` be velocity; and
- `t` be time.

The natural scales are:

```text
position scale: L
velocity scale: sqrt(a L)
time scale:     sqrt(L / a)
```

The dimensionless variables are:

```text
x_star = x / L
v_star = v / sqrt(a L)
t_star = t / sqrt(L / a)
```

If clip limits, velocity normalization, perturbations, and planning horizons
are scaled by the same natural units, the ideal analytic viability boundary
has the same dimensionless shape. G10 tests whether the entire
safety-coverage result also collapses, rather than assuming it does.

If the current absolute clip values and velocity normalizer remain fixed while
`L` or `a` changes, the outcome will change. That is not necessarily new
science; it may be a units artifact.

## The exact area law is not yet allometry

For the uncapped analytic double-integrator viability region, phase-space area
is:

```text
A_viable = (16 / 3) sqrt(a) L^(3/2)
```

This gives an exact `3/2` exponent in `L` when `a` is held constant. If
acceleration itself scales as `a proportional to L^alpha`, then:

```text
viable-area exponent = (3 + alpha) / 2
velocity exponent    = (1 + alpha) / 2
time exponent        = (1 - alpha) / 2
```

Those are dimensional and analytic consequences of the chosen model. They are
useful positive controls for the scaling harness, but by themselves they do
not show that System Resonance scales allometrically.

## What an allometric claim requires

Allometry asks whether a response `Y` follows a power law across a family of
different-sized systems:

```text
Y = k S^b
```

The current experiment has no declared empirical size variable `S`, response
`Y`, fitted exponent `b`, held-out sizes, or alternative-law comparison.
Therefore the current answer is: allometry has not been determined.

G12 requires the protocol to choose these before execution. Candidate size
variables include physical extent, component count, node count, state
dimension, or actuator count. Candidate responses include viable-region
measure, unsafe-certificate burden, information required for a target risk,
alert burden, intervention cost, or recovery cost.

A small exploratory size ladder may still report candidate slopes even when
the promotion gate fails. A stronger allometric claim requires:

- multiple calibration sizes spanning a meaningful range;
- held-out interpolation and extrapolation sizes;
- comparison with constant, linear, curved, and piecewise alternatives;
- visible residual and finite-size behavior; and
- replication across more than one system family.

The gate protects the word *allometric*. It does not suppress useful scale
curves or candidate exponents.

## Recommended execution order

1. Preserve the G6 nullification and do not tune a new protocol against it.
2. Run G7 only as a bounded coverage and invariance challenge because a
   boundary strip and unit-equivalence test are cheaper than a
   new system.
3. Replace oracle observability in G8.
4. Require trajectory realization in G9.
5. Test physical similarity in G10 and harness cost in G11.
6. Only then fit an allometric candidate law in G12.
7. Use a second system and independent execution in G13 before any generalized
   scale claim.

This order is deep without being needlessly exclusionary: cheap falsifiers
come first, every run retains descriptive value, and expensive expansion waits
until the measurement object survives simpler challenges.
