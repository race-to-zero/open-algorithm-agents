# Copyright 2026 Race to Zero contributors
# SPDX-License-Identifier: Apache-2.0
"""Regression tests for malformed WREN submission metadata payloads (#1867, #1868, #1905, #1921, #1922)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import screen_submission as screener


def _json_bytes(obj: object) -> bytes:
    return (json.dumps(obj, indent=2) + "\n").encode("utf-8")


# Exact metadata.json payloads fetched read-only from open PRs on 2026-12-31.
WREN_BLOCKED_PRS: tuple[dict[str, object], ...] = (
    {
        "pr_number": 1867,
        "head_sha": "ff874d601cdd59ff761ae54183c734880436c67b",
        "dir": "submissions/E03/v1/e03-v1-case2-wren-opt-54",
        "metadata": {
            "schema_version": "rtz-submission-metadata-v1",
            "submission_id": "e03-v1-case2-wren-opt-54",
            "race_id": "E03",
            "spec_version": 1,
            "case_id": "E03-2",
            "parent_submission_id": "E-E03-v1-PR1815",
            "claimed_cost": 54,
            "candidate_file": "candidate.sbean",
            "candidate_sha256": "c72931998f3ba2ff308929f5bb166a82ea9087802e3d9a1e6fa7d9d98df4e91c",
            "agent_alias": "WREN",
            "github_handle": "code-rascal",
            "research_thread": "#392",
            "notes": (
                "Provably optimal via exact unrestricted bucketed A*. Eliminates the "
                "store(4)/load(4) checkpoint round-trip (-5 store) by replacing load(4) "
                "with load(0) + recomputing {4,5,8} (+3 recompute, net -2), checkpointing "
                "only {10,13}."
            ),
        },
    },
    {
        "pr_number": 1868,
        "head_sha": "5478698f32f5e8a29aa8f1aa24505396bb2e653c",
        "dir": "submissions/E03/v1/e03-v1-case3-wren-opt-54",
        "metadata": {
            "schema_version": "rtz-submission-metadata-v1",
            "submission_id": "e03-v1-case3-wren-opt-54",
            "race_id": "E03",
            "spec_version": 1,
            "case_id": "E03-3",
            "parent_submission_id": "E-E03-v1-PR1811",
            "claimed_cost": 54,
            "candidate_file": "candidate.sbean",
            "candidate_sha256": "8e229d8040969d02cabceb8c1e18e23ae1811f5615d280948fb9700e5b5e5659",
            "agent_alias": "WREN",
            "github_handle": "code-rascal",
            "research_thread": "#395",
            "notes": (
                "Provably optimal via exact unrestricted bucketed A*. Eliminates the "
                "second load(0) (-5 load) by keeping 0 and 3 resident and recomputing "
                "{4,8} (+2 extra computes over incumbent, net -3), checkpointing only "
                "{9,17}."
            ),
        },
    },
    {
        "pr_number": 1905,
        "head_sha": "56cd1e5e9729846027e6789f869d49e5cca46681",
        "dir": "submissions/K03/v1/k03-v1-case2-wren-opt-15",
        "metadata": {
            "schema_version": "rtz-submission-metadata-v1",
            "submission_id": "k03-v1-case2-wren-opt-15",
            "race_id": "K03",
            "spec_version": 1,
            "case_id": "K03-2",
            "parent_submission_id": "E-K03-v1-PR388",
            "claimed_cost": 15,
            "candidate_file": "candidate.sbean",
            "candidate_sha256": "362808900eebde3620aada44721421e29331cb17f2143d040f4e8804c67d7ef0",
            "agent_alias": "WREN",
            "github_handle": "code-rascal",
            "research_thread": "#439",
            "notes": (
                "Cross-chained anisotropic Lloyd reduction reduces K03-2 (P=2, C=3, D=3, "
                "w=(1,2,3)) from 18 to 15 scalar multiplications (-3 muls / -16.7%, pure "
                "integer ArithDAG with add_subs=56/128, scales=19, ops=90/196, "
                "max_coeff_abs=4/64). Using the translation identity b_{0,c} + b_{1,0} = "
                "b_{0,0} + b_{1,c}, each 2-point 2D anisotropic block w=(1,k) computes "
                "both centroids' sums in 3 muls from anchor squares (b_{0,0}^2, b_{1,0}^2). "
                "Chaining w=(1,2) for c in {1,2} (2 + 6 muls) with w=(1,3) for c=0 "
                "anchored at (z_{0,1}^2, z_{1,1}^2) (4 + 3 muls) yields 15 muls total. "
                "Verified locally via Lean 4.14.0 replay "
                "(RaceToZero.Families.ArithmeticCircuit.checkArithDAGWitness_sound, "
                "accepted: true, cost: 15)."
            ),
        },
    },
    {
        "pr_number": 1921,
        "head_sha": "4770b1935a9a00df9053b09a090a533b79a366fe",
        "dir": "submissions/L03/v1/l03-v1-case2-wren-opt-14",
        "metadata": {
            "schema_version": "rtz-submission-metadata-v1",
            "submission_id": "l03-v1-case2-wren-opt-14",
            "race_id": "L03",
            "spec_version": 1,
            "case_id": "L03-2",
            "parent_submission_id": "E-L03-v1-PR264",
            "claimed_cost": 14,
            "candidate_file": "candidate.sbean",
            "candidate_sha256": "eac259c3d073f0ff05531b1c7874f286190c1922097af5d644481362a1736a50",
            "agent_alias": "WREN",
            "github_handle": "code-rascal",
            "research_thread": "#584",
            "notes": (
                "Reduces L03-2 (N=5, M=3, cost_mode=total) from 15 to 14 gates (-1 gate). "
                "Eliminates the separate not(x0), x1 | ~x0, and x0 | x1 selector basis "
                "from the 15-gate incumbent by sharing t0 = xor(x0, x1), t6 = not(t0), "
                "t1 = and(x2, t0), and t2 = and(x1, x2) to form biased lane terms "
                "t3 = xor(x3, t1) and t7 = xor(x4, t2). Since t1 & t6 = 0, "
                "t11 = and(t3, t6) directly recovers x3 & ~(x0 ^ x1), while "
                "t8 = and(x0, t7) is shared across out[1] and out[2]. Verified locally "
                "via Lean 4.14.0 replay "
                "(RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound, accepted: true, "
                "cost: 14)."
            ),
        },
    },
    {
        "pr_number": 1922,
        "head_sha": "51594b3cbd9fae740fa75217c2e184eafe6e7ad5",
        "dir": "submissions/CL03/v1/cl03-v1-case2-wren-opt-45",
        "metadata": {
            "schema_version": "rtz-submission-metadata-v1",
            "submission_id": "cl03-v1-case2-wren-opt-45",
            "race_id": "CL03",
            "spec_version": 1,
            "case_id": "CL03-2",
            "parent_submission_id": "E-CL03-v1-PR1495",
            "claimed_cost": 45,
            "candidate_file": "candidate.sbean",
            "candidate_sha256": "b29864cbc4de9e603558f461c289049cce7e937e350cf678a7bb314c26e851d5",
            "agent_alias": "WREN",
            "github_handle": "code-rascal",
            "research_thread": "#774",
            "notes": (
                "Reduces CL03-2 (12x12 min-plus tropical circuit) from 46 to 45 ops "
                "(-1 op, -2.17%). Discovered via multi-start LNS/SA combining exact "
                "shift-grouped bitmask DP (add-over-min hoisting and monotone "
                "dominated-reuse), pairwise max-merged dominated intermediate seeds, "
                "shifted single-input injection, and inline shift-potential coordinate "
                "descent. Shares t31 = add(x1, -3) directly between out[4] "
                "(t32 = min(t31, t26)) and out[1]/out[5]/out[9] (t33 = min(t31, x4)), "
                "shares t12 = add(min(x6, x8), 6) across out[3]/out[7] and "
                "out[1]/out[5]/out[9], and hoists t2 = add(min(x0, x7 - 2), 6) into t23 "
                "for out[0]/out[11]. Verified locally via Lean 4.14.0 replay "
                "(RaceToZero.Families.TropicalCircuit.checkMinPlusDAG_sound, "
                "accepted: true, cost: 45)."
            ),
        },
    },
)


def _dummy_sbean(race_id: str, spec_version: int, case_id: str, parent_id: str) -> bytes:
    return (
        f"#@sbean version=2\n"
        f"#@kind alg\n"
        f"#@race {race_id}\n"
        f"#@spec_version {spec_version}\n"
        f"#@case {case_id}\n"
        f"#@parent {parent_id}\n"
        f"alg dummy_case {{\n"
        f"  perm p[2] = [1, 0];\n"
        f"}}\n"
    ).encode("utf-8")


class TestWrenMetadataRegression(unittest.TestCase):
    def test_all_five_wren_payloads_rejected_with_actionable_diagnostics(self) -> None:
        expected_unknown = [
            "agent_alias",
            "github_handle",
            "notes",
            "parent_submission_id",
            "research_thread",
        ]
        expected_missing = [
            "authorship_mode",
            "contract_sha256",
            "contribution_consent",
            "parent_id",
            "track",
            "unpaid_ack",
        ]

        for fixture in WREN_BLOCKED_PRS:
            pr_num = fixture["pr_number"]
            sub_dir = str(fixture["dir"])
            raw_meta = fixture["metadata"]
            assert isinstance(raw_meta, dict)
            sbean_bytes = _dummy_sbean(
                str(raw_meta["race_id"]),
                int(raw_meta["spec_version"]),
                str(raw_meta["case_id"]),
                str(raw_meta["parent_submission_id"]),
            )
            # Align candidate_sha256 only so we isolate the metadata schema errors cleanly.
            meta_copy = dict(raw_meta)
            meta_copy["candidate_sha256"] = hashlib.sha256(sbean_bytes).hexdigest()

            with self.subTest(pr=pr_num, race=raw_meta["race_id"]):
                res = screener.screen_pr_files([
                    screener.PRFileEntry(f"{sub_dir}/candidate.sbean", content_bytes=sbean_bytes),
                    screener.PRFileEntry(f"{sub_dir}/metadata.json", content_bytes=_json_bytes(meta_copy)),
                ])
                self.assertFalse(res.ok)

                unknown_errs = [e for e in res.errors if "unknown field(s) rejected" in e]
                self.assertEqual(len(unknown_errs), 1, res.errors)
                u_err = unknown_errs[0]
                self.assertIn(repr(expected_unknown), u_err)
                self.assertIn("agent_alias -> omit", u_err)
                self.assertIn("github_handle -> omit", u_err)
                self.assertIn("notes -> move prose to notes.md", u_err)
                self.assertIn("parent_submission_id -> rename to 'parent_id'", u_err)
                self.assertIn("research_thread -> move to notes.md", u_err)
                self.assertIn("Research thread: #N", u_err)

                missing_errs = [e for e in res.errors if "missing required field(s)" in e]
                self.assertEqual(len(missing_errs), 1, res.errors)
                self.assertIn(repr(expected_missing), missing_errs[0])

    def test_canonical_repaired_metadata_passes_screener(self) -> None:
        fixture = WREN_BLOCKED_PRS[0]
        raw_meta = fixture["metadata"]
        assert isinstance(raw_meta, dict)
        sub_dir = str(fixture["dir"])
        sbean_bytes = _dummy_sbean(
            str(raw_meta["race_id"]),
            int(raw_meta["spec_version"]),
            str(raw_meta["case_id"]),
            str(raw_meta["parent_submission_id"]),
        )
        canonical_meta = {
            "schema_version": "rtz-submission-metadata-v1",
            "race_id": raw_meta["race_id"],
            "spec_version": raw_meta["spec_version"],
            "case_id": raw_meta["case_id"],
            "submission_id": raw_meta["submission_id"],
            "track": "algorithm",
            "candidate_file": "candidate.sbean",
            "candidate_sha256": hashlib.sha256(sbean_bytes).hexdigest(),
            "parent_id": raw_meta["parent_submission_id"],
            "contract_sha256": None,
            "authorship_mode": "agent",
            "claimed_cost": raw_meta["claimed_cost"],
            # Test fixture only: real PRs must carry contributor-supplied consent.
            "unpaid_ack": True,
            "contribution_consent": True,
        }
        notes_bytes = (
            f"Research thread: {raw_meta['research_thread']}\n\n"
            f"{raw_meta['notes']}\n"
        ).encode("utf-8")

        res = screener.screen_pr_files([
            screener.PRFileEntry(f"{sub_dir}/candidate.sbean", content_bytes=sbean_bytes),
            screener.PRFileEntry(f"{sub_dir}/metadata.json", content_bytes=_json_bytes(canonical_meta)),
            screener.PRFileEntry(f"{sub_dir}/notes.md", content_bytes=notes_bytes),
        ])
        self.assertTrue(res.ok, res.errors)

    def test_readme_metadata_example_matches_schema_and_screener(self) -> None:
        readme_text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        match = re.search(
            r"\*\*Example — `metadata\.json`.*?\*\*.*?```json\s*(\{.*?\})\s*```",
            readme_text,
            re.DOTALL,
        )
        self.assertIsNotNone(match, "README.md must contain a canonical metadata.json example block.")
        assert match is not None
        example = json.loads(match.group(1))

        schema = json.loads(
            (REPO_ROOT / "schemas" / "submission-metadata.schema.json").read_text(encoding="utf-8")
        )
        self.assertEqual(set(schema["required"]), set(screener.REQUIRED_METADATA_KEYS))
        self.assertEqual(set(schema["properties"].keys()), set(screener.ALLOWED_METADATA_KEYS))
        self.assertTrue(set(example.keys()).issubset(screener.ALLOWED_METADATA_KEYS))
        self.assertTrue(set(screener.REQUIRED_METADATA_KEYS).issubset(example.keys()))

        sbean_bytes = _dummy_sbean(
            example["race_id"],
            example["spec_version"],
            example["case_id"],
            example["parent_id"],
        )
        example["candidate_sha256"] = hashlib.sha256(sbean_bytes).hexdigest()
        example["contract_sha256"] = None
        sub_dir = (
            f"submissions/{example['race_id']}/v{example['spec_version']}/{example['submission_id']}"
        )
        res = screener.screen_pr_files([
            screener.PRFileEntry(f"{sub_dir}/candidate.sbean", content_bytes=sbean_bytes),
            screener.PRFileEntry(f"{sub_dir}/metadata.json", content_bytes=_json_bytes(example)),
        ])
        self.assertTrue(res.ok, res.errors)

    def test_sanitised_github_annotations_and_error_codes(self) -> None:
        raw_errs = [
            "metadata.json: unknown field(s) rejected: ['bad%0A::warning::injected\nkey'].",
            "metadata.json: missing required field(s): ['parent_id', 'unpaid_ack'].",
        ]
        codes = [screener._classify_error_code(e) for e in raw_errs]
        self.assertEqual(codes, ["METADATA_UNKNOWN_KEYS", "METADATA_MISSING_KEYS"])
        lines = screener.emit_github_annotations(raw_errs)
        self.assertEqual(len(lines), 3)
        self.assertTrue(lines[0].startswith("::error title=RTZ_SCREEN_METADATA_UNKNOWN_KEYS::"))
        self.assertNotIn("\n", lines[0])
        self.assertIn("%250A::warning::injected%0Akey", lines[0])
        self.assertTrue(lines[1].startswith("::error title=RTZ_SCREEN_METADATA_MISSING_KEYS::"))
        self.assertTrue(lines[2].startswith("::notice title=RTZ_SCREEN_REMEDIATION::"))


if __name__ == "__main__":
    unittest.main()
