from __future__ import annotations

import json
from pathlib import Path
import unittest

from system_resonance.contracts import (
    CERTIFICATE_COMPONENTS,
    CertificateDecision,
)
from system_resonance.run_duffing import load_protocol, run_protocol


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = (
    ROOT / "protocols" / "phase-i-duffing-worked-example.v0.1.json"
)


class DuffingProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.protocol = load_protocol(PROTOCOL_PATH)
        cls.result = run_protocol(cls.protocol)

    def test_protocol_thresholds_have_exact_equation_40_shape(self) -> None:
        self.assertEqual(
            set(self.protocol["thresholds"]),
            set(CERTIFICATE_COMPONENTS),
        )
        self.assertIn("recovery_cost", self.protocol["thresholds"])

    def test_schema_declares_all_eight_components(self) -> None:
        schema = json.loads(
            (ROOT / "schemas" / "resonance-certificate.v0.1.schema.json")
            .read_text(encoding="utf-8")
        )
        required = set(schema["required"])

        self.assertTrue(set(CERTIFICATE_COMPONENTS).issubset(required))
        self.assertIn("recovery_cost", required)
        self.assertFalse(schema["additionalProperties"])

    def test_worked_example_has_pass_fail_and_control_separation(self) -> None:
        summary = self.result["summary"]

        self.assertEqual(self.result["calibration_status"], "slice_pass")
        self.assertGreaterEqual(
            summary["decision_counts"][
                CertificateDecision.THRESHOLD_PASS.value
            ],
            1,
        )
        self.assertGreaterEqual(
            summary["decision_counts"][
                CertificateDecision.THRESHOLD_FAIL.value
            ],
            1,
        )
        self.assertGreaterEqual(summary["gain_only_false_positives"], 1)
        self.assertTrue(summary["gain_only_control_passed"])

    def test_every_result_retains_scope_and_evidence_ceiling(self) -> None:
        for item in self.result["results"]:
            certificate = item["certificate"]
            self.assertEqual(certificate["evidence_stage"], "E2")
            self.assertIn("Synthetic driven Duffing", certificate["validity_scope"])
            self.assertEqual(
                set(CERTIFICATE_COMPONENTS),
                set(certificate)
                & set(CERTIFICATE_COMPONENTS),
            )


if __name__ == "__main__":
    unittest.main()
