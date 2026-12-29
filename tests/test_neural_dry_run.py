from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import struct
import tempfile
import unittest

from system_resonance.neural_dry_run import (
    package_symlinks,
    prospective_split_assignment,
    safetensors_header,
    validate_protocol,
    write_json_atomic_new,
)


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = (
    ROOT
    / "protocols"
    / "neural-geometry-pythia410m-prospective-dry-run.v0.1.json"
)


class NeuralDryRunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.protocol = json.loads(PROTOCOL_PATH.read_text(encoding="utf-8"))

    def test_protocol_is_e1_and_preserves_the_frozen_boundary(self) -> None:
        result = validate_protocol(
            self.protocol,
            protocol_path=PROTOCOL_PATH,
            repo_root=ROOT,
        )

        self.assertEqual(result["protocol_id"], self.protocol["protocol_id"])
        self.assertEqual(
            result["group_ids"],
            [
                "g3r_schema_dry_run__weekdays_v0",
                "g3r_schema_dry_run__weekdays_shuffled_labels_v0",
            ],
        )
        self.assertEqual(
            result["metric_family_order"],
            [
                "projection_shadow",
                "structural_observability",
                "local_geometry_distortion",
                "observer_metric_error",
            ],
        )

    def test_protocol_rejects_primary_data_authorization(self) -> None:
        changed = copy.deepcopy(self.protocol)
        changed["dry_run_boundary"][
            "primary_or_replication_generation_authorized"
        ] = True

        with self.assertRaisesRegex(ValueError, "cannot authorize"):
            validate_protocol(
                changed,
                protocol_path=PROTOCOL_PATH,
                repo_root=ROOT,
            )

    def test_protocol_rejects_replay_tolerance_weakening(self) -> None:
        changed = copy.deepcopy(self.protocol)
        changed["baseline_replay_contract"][
            "state_max_absolute_error_tolerance"
        ] = 0.01

        with self.assertRaisesRegex(ValueError, "weakened replay tolerance"):
            validate_protocol(
                changed,
                protocol_path=PROTOCOL_PATH,
                repo_root=ROOT,
            )

    def test_protocol_schema_is_closed_at_top_and_nested_boundaries(self) -> None:
        schema = json.loads(
            (
                ROOT
                / "schemas"
                / "neural-prospective-dry-run-protocol.v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )

        self.assertFalse(schema["additionalProperties"])
        for name in (
            "sourceQueryContract",
            "producerBinding",
            "dryRunGroup",
            "dryRunBoundary",
            "splitRange",
            "splitAssignmentContract",
            "observerRecordContract",
            "componentMapping",
            "targetRecordContract",
            "baselineReplayContract",
            "costContract",
            "provenanceContract",
            "operationsContract",
            "gatePolicy",
        ):
            self.assertFalse(schema["$defs"][name]["additionalProperties"])

    def test_split_assignment_is_deterministic_and_excluded(self) -> None:
        first = prospective_split_assignment(
            "g3r_schema_dry_run__weekdays_v0",
            self.protocol["split_assignment_contract"],
        )
        second = prospective_split_assignment(
            "g3r_schema_dry_run__weekdays_v0",
            self.protocol["split_assignment_contract"],
        )

        self.assertEqual(first, second)
        self.assertGreaterEqual(first["bucket"], 0)
        self.assertLess(first["bucket"], 100)
        self.assertEqual(
            first["disposition"],
            "permanently_excluded_g3r_schema_probe",
        )

    def test_safetensors_header_reader_does_not_require_tensor_loading(self) -> None:
        header = {
            "observer": {
                "dtype": "F32",
                "shape": [2, 3],
                "data_offsets": [0, 24],
            }
        }
        encoded = json.dumps(
            header,
            separators=(",", ":"),
        ).encode("utf-8")
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "fixture.safetensors"
            path.write_bytes(
                struct.pack("<Q", len(encoded))
                + encoded
                + bytes(24)
            )

            metadata = safetensors_header(path)

        self.assertEqual(metadata["observer"]["shape"], [2, 3])
        self.assertEqual(metadata["observer"]["dtype"], "F32")

    def test_safetensors_header_rejects_out_of_bounds_offsets(self) -> None:
        header = {
            "observer": {
                "dtype": "F32",
                "shape": [2, 3],
                "data_offsets": [0, 25],
            }
        }
        encoded = json.dumps(header).encode("utf-8")
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "fixture.safetensors"
            path.write_bytes(
                struct.pack("<Q", len(encoded))
                + encoded
                + bytes(24)
            )

            with self.assertRaisesRegex(ValueError, "malformed"):
                safetensors_header(path)

    def test_package_symlink_scan_precedes_content_reads(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            outside = root / "outside.json"
            outside.write_text('{"secret": true}\n', encoding="utf-8")
            package = root / "package"
            package.mkdir()
            os.symlink(outside, package / "package_manifest.json")

            self.assertEqual(
                package_symlinks(package),
                ["package_manifest.json"],
            )

    def test_atomic_json_writer_refuses_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "validation.json"
            write_json_atomic_new(output, {"valid": True})

            with self.assertRaisesRegex(FileExistsError, "refuse to overwrite"):
                write_json_atomic_new(output, {"valid": False})

            self.assertTrue(output.read_text(encoding="utf-8").endswith("\n"))


if __name__ == "__main__":
    unittest.main()
