from __future__ import annotations

import unittest

import numpy as np

from system_resonance.duffing import (
    DuffingParameters,
    ObservationSpec,
    SimulationSpec,
    measure,
    simulate,
)


class DuffingSimulationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.parameters = DuffingParameters(
            damping=0.2,
            linear_stiffness=1.0,
            cubic_stiffness=0.3,
            forcing_amplitude=0.3,
            forcing_frequency=1.0,
        )

    def test_fixed_step_integration_is_deterministic_and_finite(self) -> None:
        first = simulate(self.parameters, cycles=2, dt=0.03)
        second = simulate(self.parameters, cycles=2, dt=0.03)

        np.testing.assert_array_equal(first.time, second.time)
        np.testing.assert_array_equal(first.state, second.state)
        self.assertTrue(np.isfinite(first.state).all())
        self.assertLessEqual(first.actual_dt, 0.03)

    def test_measurement_returns_all_domain_quantities(self) -> None:
        spec = SimulationSpec(
            dt=0.03,
            total_cycles=8,
            measurement_cycles=2,
            recovery_cycles=3,
            recovery_tolerance=0.1,
            recovery_settle_cycles=0.5,
            displacement_scale=1.5,
            velocity_scale=1.5,
        )
        result = measure(
            self.parameters,
            spec,
            perturbations=((0.1, 0.0), (-0.1, 0.0)),
        )

        self.assertGreater(result.task_gain, 0)
        self.assertGreaterEqual(result.dissipation, 0)
        self.assertGreaterEqual(result.intervention_burden, 0)
        self.assertGreater(result.peak_displacement, 0)
        self.assertGreater(result.peak_velocity, 0)
        self.assertEqual(result.return_trials, 2)
        self.assertGreaterEqual(result.return_probability, 0)
        self.assertLessEqual(result.return_probability, 1)
        self.assertGreaterEqual(result.recovery_cost, 0)
        self.assertLessEqual(result.recovery_cost, 1)

    def test_displacement_frame_preserves_structure_better_than_permutation(
        self,
    ) -> None:
        spec = SimulationSpec(
            dt=0.03,
            total_cycles=8,
            measurement_cycles=2,
            recovery_cycles=3,
            recovery_tolerance=0.1,
            recovery_settle_cycles=0.5,
            displacement_scale=1.5,
            velocity_scale=1.5,
        )
        perturbations = ((0.1, 0.0), (-0.1, 0.0))
        candidate = measure(
            self.parameters,
            spec,
            perturbations,
            observer=ObservationSpec(
                frame_id="candidate",
                kind="displacement_only",
                sample_stride=4,
                seed=7,
            ),
        )
        control = measure(
            self.parameters,
            spec,
            perturbations,
            observer=ObservationSpec(
                frame_id="control",
                kind="displacement_only",
                sample_stride=4,
                time_permutation=True,
                seed=7,
            ),
        )

        self.assertGreater(candidate.structural_observability, 0.95)
        self.assertLess(control.structural_observability, 0.5)
        self.assertGreater(
            candidate.structural_observability,
            control.structural_observability,
        )

    def test_declared_clipping_bounds_measurements_and_reduces_observability(
        self,
    ) -> None:
        spec = SimulationSpec(
            dt=0.03,
            total_cycles=8,
            measurement_cycles=2,
            recovery_cycles=3,
            recovery_tolerance=0.1,
            recovery_settle_cycles=0.5,
            displacement_scale=1.5,
            velocity_scale=1.5,
        )
        perturbations = ((0.1, 0.0), (-0.1, 0.0))
        reference = measure(
            self.parameters,
            spec,
            perturbations,
            observer=ObservationSpec(
                frame_id="reference",
                kind="displacement_only",
                sample_stride=4,
                seed=7,
            ),
        )
        clipped = measure(
            self.parameters,
            spec,
            perturbations,
            observer=ObservationSpec(
                frame_id="clipped",
                kind="displacement_only",
                sample_stride=4,
                displacement_clip_abs=0.2,
                velocity_clip_abs=0.2,
                seed=7,
            ),
        )

        self.assertLessEqual(clipped.peak_displacement, 0.2)
        self.assertLessEqual(clipped.peak_velocity, 0.2)
        self.assertLess(
            clipped.structural_observability,
            reference.structural_observability,
        )


if __name__ == "__main__":
    unittest.main()
