from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from system_resonance.neural_g5_v06 import (
    G5_V06_PROTOCOL_ID,
    main,
    validate_g5_v06_preregistration,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = (
    REPO_ROOT
    / "protocols/neural-geometry-pythia410m-g5-fixed-map-localization-preregistration.v0.6.json"
)


def _load_protocol() -> dict:
    return json.loads(PROTOCOL_PATH.read_text(encoding="utf-8"))


def test_g5_v06_preregistration_replays_g4_v04_and_validates_fail_closed() -> None:
    report = validate_g5_v06_preregistration(_load_protocol(), repo_root=REPO_ROOT)
    assert report["valid"] is True
    assert report["protocol_id"] == G5_V06_PROTOCOL_ID
    assert report["status"] == "valid_but_blocked_pending_one_shot_authorization"
    assert report["opened_group_count"] == 26
    assert report["measurement_cell_count"] == 9
    assert report["observation_count"] == 234
    assert report["structured_primary_subgroup_caveat_nrmse"] == pytest.approx(0.604975172, abs=1e-6)
    assert report["execution_authorized"] is False


def test_g5_v06_rejects_retired_v03_bindings_tampered_map_missing_caveat_and_self_auth() -> None:
    base = _load_protocol()

    # 1. Binding to invalidated G4 v0.3 must fail closed
    v03_bound = copy.deepcopy(base)
    v03_bound["prerequisite_bindings"]["g4_v04_receipt"]["path"] = (
        "artifacts/reference/neural-geometry-pythia410m-g4-primary.v0.3/reference.json"
    )
    with pytest.raises(ValueError, match="never bind to invalidated G4 v0.3"):
        validate_g5_v06_preregistration(v03_bound, repo_root=REPO_ROOT)

    # 2. Tampering frozen coefficient digest must fail closed
    bad_coef = copy.deepcopy(base)
    bad_coef["frozen_shortcut"]["coefficient_matrix_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="coefficient_matrix_sha256 mismatch"):
        validate_g5_v06_preregistration(bad_coef, repo_root=REPO_ROOT)

    # 3. Softening or omitting structured-subgroup caveat must fail closed
    softened_caveat = copy.deepcopy(base)
    softened_caveat["retained_g4_v04_caveats"]["structured_primary_subgroup_macro_nrmse"] = 0.41
    with pytest.raises(ValueError, match="structured-subgroup and 4/6 coverage caveats"):
        validate_g5_v06_preregistration(softened_caveat, repo_root=REPO_ROOT)

    # 4. Self-authorizing model load or execution in preflight must fail closed
    self_auth = copy.deepcopy(base)
    self_auth["authorization"]["execution_authorized"] = True
    with pytest.raises(ValueError, match="keep all authorization flags set to false"):
        validate_g5_v06_preregistration(self_auth, repo_root=REPO_ROOT)

    # 5. Re-admitting G3R-consumed weekdays_v0 must fail closed
    missing_exclusion = copy.deepcopy(base)
    missing_exclusion["measurement_design"]["prompt_roster"]["permanently_excluded_prompt_sets"].remove(
        "weekdays_v0"
    )
    with pytest.raises(ValueError, match="failed v0.4 firewall checks"):
        validate_g5_v06_preregistration(missing_exclusion, repo_root=REPO_ROOT)

    # 6. Dropping the consumed v0.5 predecessor binding must fail closed
    missing_consumed = copy.deepcopy(base)
    missing_consumed["consumed_predecessors"] = missing_consumed["consumed_predecessors"][:1]
    with pytest.raises(ValueError, match="consumed v0.5 predecessor set"):
        validate_g5_v06_preregistration(missing_consumed, repo_root=REPO_ROOT)

    # 7. Re-authorizing v0.5 retry through the v0.6 successor must fail closed
    retry_authorized = copy.deepcopy(base)
    retry_authorized["consumed_predecessors"][1]["retry_under_same_protocol_permitted"] = True
    with pytest.raises(ValueError, match="consumed v0.5 predecessor binding drifted"):
        validate_g5_v06_preregistration(retry_authorized, repo_root=REPO_ROOT)


def test_g5_v06_cli_entrypoint(capsys) -> None:  # type: ignore[no-untyped-def]
    rc = main(["--repo-root", str(REPO_ROOT)])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["valid"] is True
    assert out["execution_authorized"] is False
