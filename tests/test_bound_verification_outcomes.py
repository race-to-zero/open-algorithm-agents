# Copyright 2026 Race to Zero contributors
# SPDX-License-Identifier: Apache-2.0
"""Regression tests for typed `#@kind bound` verification outcomes in run_pr_verification."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import run_pr_verification as rpv  # noqa: E402


class TestBoundVerificationOutcomes(unittest.TestCase):
    def _run_case(
        self,
        *,
        replay_out: dict,
        incumbent_cost: int | None,
        lower_bound: int | None,
        replay_lean: bool = True,
    ) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            snap_dir = tdir / "snapshots" / "public"
            snap_dir.mkdir(parents=True)
            (snap_dir / "snapshot.json").write_text(
                json.dumps({
                    "intake_paused": False,
                    "open_races": [{"id": "ML097", "spec_version": 1, "status": "open", "cases": []}],
                }),
                encoding="utf-8",
            )
            cand_dir = tdir / "sub"
            cand_dir.mkdir()
            sbean_bytes = (
                b"#@sbean version=2\n#@kind bound\n#@race ML097\n#@spec_version 1\n#@case ML097-1\n#@parent none\n"
                b'bound b { strategy star_egress_tail_lb; admissible_space "full_admissible_space"; lower_bound 22; witness "t"; }\n'
            )
            (cand_dir / "candidate.sbean").write_bytes(sbean_bytes)
            sha = hashlib.sha256(sbean_bytes).hexdigest()
            (cand_dir / "metadata.json").write_text(json.dumps({"authorship_mode": "agent"}), encoding="utf-8")
            screen = {
                "ok": True,
                "race_id": "ML097",
                "spec_version": 1,
                "case_id": "ML097-1",
                "submission_id": "ml097-lb-test",
                "submission_dir": "submissions/ML097/v1/ml097-lb-test",
                "candidate_file": "candidate.sbean",
                "candidate_sha256": sha,
                "authorship_mode": "agent",
            }
            fake_specs = {
                ("ML097", 1): {
                    "replay_race_id": "ML097",
                    "contract_rel": "challenges/ML097/v1/cases.json",
                    "baseline_rel": "challenges/ML097/v1/baseline.sbean",
                    "reference_rel": "challenges/ML097/v1/reference.sbean",
                    "expected_theorem": "RaceToZero.Families.JointCommComputeOptimalCerts.opt_ml097_1",
                    "use_semantic_checker": False,
                    "open_races_case_map": {},
                }
            }
            fake_inc = {
                "case_baseline_cost": 42,
                "reference_incumbent_cost": 22,
                "incumbent_cost": incumbent_cost,
                "lower_bound": lower_bound,
                "incumbent_source": "reference",
                "all_cases_present": True,
                "reference_case_plan": None,
            }
            with (
                patch.object(rpv, "load_open_race_specs", return_value=fake_specs),
                patch.object(rpv, "_invoke_isolated_sbean_pipeline", return_value=replay_out),
                patch.object(rpv, "_load_case_incumbent_context", return_value=fake_inc),
                patch.object(rpv, "lookup_research_issue_number", return_value=None),
            ):
                return rpv.run_verify(
                    verifier_root=tdir,
                    screen_report=screen,
                    candidate_dir=cand_dir,
                    pr_number=9999,
                    pr_head_sha="a" * 40,
                    verifier_commit_sha="b" * 40,
                    replay_lean=replay_lean,
                )

    def _base_replay(self, **over) -> dict:
        out = {
            "stage_ok": True,
            "accepted": True,
            "math_ok": True,
            "sbean_kind": "bound",
            "case_id": "ML097-1",
            "canonical_sbean_sha256": "c" * 64,
            "verified_lower_bound": 22,
            "theorem": "RaceToZero.Families.JointCommComputeOptimalCerts.opt_ml097_1",
            "axioms": ["Classical.choice", "Quot.sound", "propext"],
            "admissible_space": "full_admissible_space",
            "strategy": "star_egress_tail_lb",
            "proof_replayed": True,
            "lean_version": "4.14.0",
        }
        out.update(over)
        return out

    def test_optimality_certification_when_l_equals_u_replayed(self) -> None:
        res = self._run_case(replay_out=self._base_replay(), incumbent_cost=22, lower_bound=None)
        self.assertTrue(res["accepted"])
        self.assertTrue(res["strict_improvement"])
        self.assertEqual(res["submission_outcome"], "optimality_certification")
        self.assertEqual(res["verified_lower_bound"], 22)
        self.assertIsNone(res["cost"])
        self.assertTrue(res["proof_replayed"])

    def test_partial_lower_bound_discovery(self) -> None:
        res = self._run_case(
            replay_out=self._base_replay(verified_lower_bound=18),
            incumbent_cost=22,
            lower_bound=15,
        )
        self.assertTrue(res["accepted"])
        self.assertTrue(res["strict_improvement"])
        self.assertEqual(res["submission_outcome"], "lower_bound_discovery")

    def test_resubmitted_or_weaker_bound_is_tie_no_award(self) -> None:
        res = self._run_case(
            replay_out=self._base_replay(verified_lower_bound=22),
            incumbent_cost=22,
            lower_bound=22,
        )
        self.assertTrue(res["accepted"])
        self.assertFalse(res["strict_improvement"])
        self.assertEqual(res["submission_outcome"], "tie")

    def test_registry_lookup_without_fresh_replay_rejected(self) -> None:
        res = self._run_case(
            replay_out=self._base_replay(proof_replayed=False),
            incumbent_cost=22,
            lower_bound=None,
            replay_lean=True,
        )
        self.assertFalse(res["accepted"])
        self.assertEqual(res["rejection_category"], "missing_fresh_lean_replay")

    def test_contradiction_l_gt_u_triggers_integrity_hold(self) -> None:
        res = self._run_case(
            replay_out=self._base_replay(verified_lower_bound=25),
            incumbent_cost=22,
            lower_bound=15,
        )
        self.assertFalse(res["accepted"])
        self.assertEqual(res["submission_outcome"], "integrity_hold")
        self.assertEqual(res["rejection_category"], "lower_bound_contradicts_incumbent")

    def test_unmocked_incumbent_context_loads_live_lower_bound_and_respects_withdrawal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "challenges" / "ML097" / "v1").mkdir(parents=True)
            (t / "challenges" / "ML097" / "v1" / "cases.json").write_text(
                json.dumps({"cases": [{"case_id": "ML097-1", "baseline_cost": 42, "reference_cost": 22}]}),
                encoding="utf-8",
            )
            (t / "events").mkdir()
            (t / "events" / "ledger.jsonl").write_text(
                json.dumps({
                    "type": "lower_bound_evaluated", "race_id": "ML097", "spec_version": 1, "case_id": "ML097-1",
                    "bound_id": "B-1", "lower_bound": 18, "decision": "accepted_lower_bound", "accepted": True,
                }) + "\n" + json.dumps({
                    "type": "lower_bound_evaluated", "race_id": "ML097", "spec_version": 1, "case_id": "ML097-1",
                    "bound_id": "B-2", "lower_bound": 21, "decision": "accepted_lower_bound", "accepted": True,
                }) + "\n" + json.dumps({
                    "type": "bound_withdrawn", "race_id": "ML097", "spec_version": 1, "bound_id": "B-2",
                }) + "\n",
                encoding="utf-8",
            )
            ctx = rpv._load_case_incumbent_context(
                t, "ML097", 1, "ML097-1",
                "challenges/ML097/v1/baseline.json", "challenges/ML097/v1/reference.json",
            )
            self.assertEqual(ctx["incumbent_cost"], 22)
            self.assertEqual(ctx["lower_bound"], 18)


if __name__ == "__main__":
    unittest.main()
