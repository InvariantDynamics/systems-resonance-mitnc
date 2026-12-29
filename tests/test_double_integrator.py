from __future__ import annotations

import unittest

from system_resonance.double_integrator import (
    DoubleIntegratorObserver,
    DoubleIntegratorParameters,
    DoubleIntegratorState,
    build_viability_certificate,
    is_viable,
    observe_state,
    viability_margin,
)


class DoubleIntegratorViabilityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.parameters = DoubleIntegratorParameters(
            corridor_half_width=1.0,
            acceleration_limit=1.0,
            planning_horizon=1.5,
            velocity_scale=1.5,
        )

    def test_analytic_stopping_boundary_is_directional(self) -> None:
        outward_viable = DoubleIntegratorState(0.4, 1.0)
        outward_unsafe = DoubleIntegratorState(0.6, 1.0)
        inward_viable = DoubleIntegratorState(0.8, -0.8)

        self.assertAlmostEqual(
            viability_margin(outward_viable, self.parameters),
            0.1,
        )
        self.assertAlmostEqual(
            viability_margin(outward_unsafe, self.parameters),
            -0.1,
        )
        self.assertTrue(is_viable(outward_viable, self.parameters))
        self.assertFalse(is_viable(outward_unsafe, self.parameters))
        self.assertTrue(is_viable(inward_viable, self.parameters))

    def test_state_outside_corridor_is_not_viable(self) -> None:
        state = DoubleIntegratorState(1.05, -0.2)

        self.assertFalse(is_viable(state, self.parameters))
        self.assertAlmostEqual(
            viability_margin(state, self.parameters),
            -0.05,
        )

    def test_velocity_clipping_can_hide_an_unsafe_stopping_distance(
        self,
    ) -> None:
        true_state = DoubleIntegratorState(0.4, 1.2)
        observation = observe_state(
            true_state,
            DoubleIntegratorObserver(
                frame_id="clipped",
                mode="velocity_clipped",
                velocity_clip_abs=0.8,
            ),
            self.parameters,
        )

        self.assertFalse(is_viable(true_state, self.parameters))
        self.assertTrue(is_viable(observation.state, self.parameters))
        self.assertAlmostEqual(observation.state.velocity, 0.8)
        self.assertAlmostEqual(
            observation.structural_observability,
            1.0 - 0.4 / 1.5,
        )

    def test_certificate_retains_all_eight_components(self) -> None:
        observer = DoubleIntegratorObserver(
            frame_id="reference",
            mode="full_state",
        )
        observation = observe_state(
            DoubleIntegratorState(0.4, 0.8),
            observer,
            self.parameters,
        )
        certificate = build_viability_certificate(
            observation=observation,
            observer=observer,
            parameters=self.parameters,
            perturbations=(
                DoubleIntegratorState(0.05, 0.0),
                DoubleIntegratorState(-0.05, 0.0),
                DoubleIntegratorState(0.0, 0.05),
                DoubleIntegratorState(0.0, -0.05),
            ),
            protocol_id="test-protocol",
        )
        record = certificate.to_record()

        self.assertEqual(
            set(record)
            - {"evidence_stage", "validity_scope", "context"},
            {
                "task_gain",
                "dissipation",
                "intervention_burden",
                "component_stress",
                "return_probability",
                "recovery_cost",
                "structural_observability",
                "boundary_confidence",
            },
        )
        self.assertEqual(record["structural_observability"]["value"], 1.0)


if __name__ == "__main__":
    unittest.main()
