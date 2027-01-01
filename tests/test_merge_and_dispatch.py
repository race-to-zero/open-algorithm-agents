# Copyright 2026 Race to Zero contributors
# SPDX-License-Identifier: Apache-2.0
"""Unit tests for fail-closed PR approval, merge, receipt verification, Research Issue update, and dispatch gate."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
ENG_ROOT = REPO_ROOT.parent / "race-to-zero-engine"
OPENSSL_BIN = Path("/home/hilbert/miniconda3/envs/racetozero/bin/openssl")
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import pr_publish_gate as gate

HEAD_SHA = "6" * 40
MERGE_SHA = "7" * 40
VERIFIER_SHA = "8" * 40
GH_SECRET = "ghs_supersecret_token_value_123"
REV_SECRET = "ghs_reviewer_app_token_456"
DISP_SECRET = "ghs_dispatch_app_token_789"
SBEAN_SHA = "a" * 64
IR_SHA = "b" * 64


def _make_verifier_root(
    td: Path,
    *,
    ledger_events: list[dict] | None = None,
    keyring_obj: dict | None = None,
) -> Path:
    root = td / "verifier"
    (root / "challenges" / "O02" / "v1" / "examples").mkdir(parents=True)
    (root / "snapshots" / "public").mkdir(parents=True)
    (root / "community").mkdir(parents=True)
    (root / "events").mkdir(parents=True)
    (root / "transparency").mkdir(parents=True)

    (root / "challenges" / "O02" / "v1" / "baseline.json").write_text(
        json.dumps({"cases": {"O02-1": {"compare_exchanges": 42}, "O02-2": {"compare_exchanges": 145}}}),
        encoding="utf-8",
    )
    (root / "challenges" / "O02" / "v1" / "examples" / "improved_candidate.json").write_text(
        json.dumps({"cases": {"O02-1": {"compare_exchanges": 35, "wires": [[0, 1]]}}}),
        encoding="utf-8",
    )
    (root / "snapshots" / "public" / "snapshot.json").write_text(
        json.dumps({
            "intake_paused": False,
            "open_races": [{"id": "O02", "spec_version": 1, "status": "open"}],
            "entries": [],
        }),
        encoding="utf-8",
    )
    (root / "community" / "research_issues.json").write_text(
        json.dumps({
            "schema_version": "rtz-research-issues-v1",
            "repository": "race-to-zero/open-algorithm-agents",
            "repository_id": 1515721584,
            "issues": [{"race_id": "O02", "spec_version": 1, "case_id": "O02-1", "issue_number": 4}],
        }),
        encoding="utf-8",
    )
    if ENG_ROOT.is_dir() and not (root / "transparency" / "signing.py").exists():
        (root / "transparency" / "signing.py").symlink_to(ENG_ROOT / "transparency" / "signing.py")
        for fn in ("cas.py", "merkle.py", "__init__.py"):
            src = ENG_ROOT / "transparency" / fn
            if src.exists() and not (root / "transparency" / fn).exists():
                (root / "transparency" / fn).symlink_to(src)
    if keyring_obj is not None:
        (root / "transparency" / "keyring.json").write_text(json.dumps(keyring_obj), encoding="utf-8")
    if ledger_events:
        (root / "events" / "ledger.jsonl").write_text(
            "".join(json.dumps(ev) + "\n" for ev in ledger_events),
            encoding="utf-8",
        )
    return root


def _base_result(**overrides) -> dict:
    res = {
        "schema_version": "rtz-pr-verification-result-v1",
        "pr_number": 74,
        "pr_head_sha": HEAD_SHA,
        "verifier_repo_id": 1515109377,
        "verifier_commit_sha": VERIFIER_SHA,
        "race_id": "O02",
        "spec_version": 1,
        "case_id": "O02-1",
        "submission_id": "o02-1-opt-31",
        "source_kind": "sbean",
        "canonical_sbean_sha256": SBEAN_SHA,
        "lowered_ir_sha256": IR_SHA,
        "proof_engine": "lean-4.14.0-isolated",
        "accepted": True,
        "cost": 31,
        "case_baseline_cost": 42,
        "incumbent_cost": 35,
        "incumbent_source": "verified_reference",
        "strict_improvement": True,
        "all_cases_present": False,
        "authorship_mode": "ai_assisted",
        "theorem": "RaceToZero.Families.ComparatorNetwork.checkTopKHammingLeK_sound",
        "axioms": ["propext", "Classical.choice", "Quot.sound"],
        "research_issue_number": 4,
    }
    res.update(overrides)
    return res


def _sign_hybrid(td: Path, res: dict) -> tuple[dict, dict, Path]:
    if str(ENG_ROOT) not in sys.path:
        sys.path.insert(0, str(ENG_ROOT))
    from transparency import signing as t_signing

    ed_priv, ed_pub = t_signing.generate_keypair(td / "keys", "ephem-ed", algorithm=t_signing.ALG_ED25519)
    pq_priv, pq_pub = t_signing.generate_keypair(td / "keys", "ephem-pq", algorithm=t_signing.ALG_ML_DSA_65)
    keyring_obj = {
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
    }
    kr_path = td / "ephem-keyring.json"
    kr_path.write_text(json.dumps(keyring_obj), encoding="utf-8")

    receipt = t_signing.build_verification_receipt(
        discovery_id=f"RTZ-{int(res['pr_number']):06d}",
        race_id=str(res["race_id"]),
        spec_version=int(res["spec_version"]),
        spec_sha256="c" * 64,
        source_kind="sbean",
        source_sha256=str(res["canonical_sbean_sha256"]),
        proof_engine=str(res["proof_engine"]),
        accepted=bool(res["accepted"]),
        cost=res["cost"],
        theorem=res["theorem"],
        axioms=list(res["axioms"]),
        lean_version="4.14.0",
        assumptions=[
            f"pr_number={res['pr_number']}",
            f"pr_head_sha={res['pr_head_sha']}",
            "verifier_repo_id=1515109377",
            f"verifier_commit_sha={res['verifier_commit_sha']}",
            f"submission_id={res['submission_id']}",
            f"strict_improvement={res['strict_improvement']}",
            f"incumbent_cost={res['incumbent_cost']}",
            f"case_id={res['case_id']}",
            f"case_baseline_cost={res['case_baseline_cost']}",
            f"incumbent_source={res['incumbent_source']}",
            f"all_cases_present={res['all_cases_present']}",
            f"authorship_mode={res['authorship_mode']}",
            f"canonical_sbean_sha256={res['canonical_sbean_sha256']}",
            f"lowered_ir_sha256={res['lowered_ir_sha256']}",
            "rejection_category=None",
        ],
        verifier_key_id="ephem-ed",
        timestamp_utc="2026-12-29T11:00:00Z",
        canonical_plan_sha256=str(res["lowered_ir_sha256"]),
    )
    signed = t_signing.sign_receipt(
        receipt,
        ed_priv,
        "ephem-ed",
        algorithm=t_signing.ALG_HYBRID,
        pq_private_key_path=pq_priv,
        pq_key_id="ephem-pq",
    )
    return signed, keyring_obj, kr_path


def _pr_payload(
    *,
    head_sha: str = HEAD_SHA,
    base_ref: str = "main",
    state: str = "open",
    merged: bool = False,
    merge_sha: str | None = None,
    head_repo: str = "race-to-zero/open-algorithm-agents",
    base_repo: str = "race-to-zero/open-algorithm-agents",
    author_association: str = "MEMBER",
    user_id: int = 39216971,
) -> dict:
    return {
        "number": 74,
        "state": state,
        "merged": merged,
        "merge_commit_sha": merge_sha,
        "author_association": author_association,
        "user": {"id": user_id, "login": "contributor"},
        "head": {"sha": head_sha, "repo": {"full_name": head_repo}},
        "base": {"ref": base_ref, "repo": {"full_name": base_repo}},
    }


def _data_files(extra: list[dict] | None = None) -> list[dict]:
    files = [
        {"filename": "submissions/O02/v1/o02-1-opt-31/candidate.sbean", "status": "added"},
        {"filename": "submissions/O02/v1/o02-1-opt-31/metadata.json", "status": "added"},
    ]
    if extra:
        files.extend(extra)
    return files


class TestMergeAndDispatchGate(unittest.TestCase):
    def setUp(self) -> None:
        self._old_path = os.environ.get("PATH", "")
        if OPENSSL_BIN.is_file():
            os.environ["PATH"] = f"{OPENSSL_BIN.parent}:{self._old_path}"

    def tearDown(self) -> None:
        os.environ["PATH"] = self._old_path

    def _skip_if_no_pq(self) -> None:
        if not OPENSSL_BIN.is_file() or not ENG_ROOT.is_dir():
            self.skipTest("OpenSSL >= 3.5 or sibling race-to-zero-engine unavailable.")

    def test_codeowners_unowns_submissions_only(self) -> None:
        text = (REPO_ROOT / ".github" / "CODEOWNERS").read_text(encoding="utf-8")
        lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
        self.assertEqual(lines, ["* @Chokyotager @riatzukiza", "/submissions/**"])
        self.assertFalse((REPO_ROOT / "CODEOWNERS").exists())

    def test_happy_path_org_and_external_fork_with_embedded_receipt(self) -> None:
        self._skip_if_no_pq()
        scenarios = (
            ("org_member", "race-to-zero/open-algorithm-agents", "MEMBER", 39216971, False),
            ("external_fork", "alice/open-algorithm-agents", "FIRST_TIME_CONTRIBUTOR", 99887766, True),
        )
        for label, head_repo, assoc, uid, exp_cross in scenarios:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as td:
                td_p = Path(td)
                res = _base_result()
                signed, kr_obj, kr_path = _sign_hybrid(td_p, res)
                vroot = _make_verifier_root(td_p, keyring_obj=kr_obj)
                events: list[str] = []
                pr_comments: list[str] = []
                issue_comments: list[str] = []
                dispatched_payloads: list[dict] = []
                pr_queries = {"count": 0}

                def fake_http(method: str, url: str, token: str, payload=None, **_kw):
                    if method == "GET" and url.endswith("/pulls/74"):
                        pr_queries["count"] += 1
                        if pr_queries["count"] == 1:
                            return 200, _pr_payload(head_repo=head_repo, author_association=assoc, user_id=uid)
                        return 200, _pr_payload(
                            head_repo=head_repo, author_association=assoc, user_id=uid,
                            state="closed", merged=True, merge_sha=MERGE_SHA,
                        )
                    if method == "GET" and "/pulls/74/files" in url:
                        return 200, _data_files()
                    if method == "POST" and url.endswith("/pulls/74/reviews"):
                        events.append("approve")
                        self.assertEqual(token, REV_SECRET)
                        self.assertEqual(payload["event"], "APPROVE")
                        self.assertEqual(payload["commit_id"], HEAD_SHA)
                        return 200, {"id": 1}
                    if method == "GET" and "/issues/4/comments" in url:
                        return 200, []
                    if method == "POST" and url.endswith("/issues/4/comments"):
                        events.append("issue_comment")
                        issue_comments.append(payload["body"])
                        return 201, {"id": 10}
                    if method == "POST" and url.endswith("/publish-competition-data.yml/dispatches"):
                        events.append("dispatch")
                        self.assertEqual(token, DISP_SECRET)
                        dispatched_payloads.append(payload)
                        return 204, None
                    raise AssertionError(f"Unexpected HTTP {method} {url}")

                def fake_cmd(args, check=False, env=None, **_kw):
                    if args[:3] == ["gh", "pr", "merge"]:
                        events.append("merge")
                        self.assertEqual(env["GH_TOKEN"], REV_SECRET)
                        self.assertNotIn("--admin", args)
                        self.assertIn("--match-head-commit", args)
                        self.assertIn(HEAD_SHA, args)
                        self.assertTrue(check)
                    elif args[:3] == ["gh", "pr", "comment"]:
                        events.append("pr_comment")
                        pr_comments.append(args[args.index("--body") + 1])
                    return subprocess.CompletedProcess(args, 0, "", "")

                rc, outcome = gate.run_publish_gate(
                    repo="race-to-zero/open-algorithm-agents",
                    pr_number="74",
                    expected_head=HEAD_SHA,
                    verifier_root=vroot,
                    res=res,
                    signed=signed,
                    gh_token=GH_SECRET,
                    reviewer_token=REV_SECRET,
                    dispatch_token=DISP_SECRET,
                    keyring_path=kr_path,
                    http_fn=fake_http,
                    run_cmd=fake_cmd,
                )

                self.assertEqual(rc, 0, outcome)
                self.assertTrue(outcome["eligible"])
                self.assertTrue(outcome["predicates"]["receipt_signature_verified"])
                self.assertEqual(len(outcome["predicates"]), 14)
                self.assertEqual(outcome["is_cross_repository"], exp_cross)
                self.assertEqual(outcome["author_association"], assoc)
                self.assertEqual(events, ["approve", "merge", "pr_comment", "issue_comment", "dispatch"])
                self.assertEqual(dispatched_payloads[0]["inputs"]["merge_commit_sha"], MERGE_SHA)
                self.assertIn("RTZ-000074", issue_comments[0])
                # Embedded signed receipt block round-trips verbatim.
                m = re.search(
                    r"Signed hybrid verification receipt \(rtz-verification-receipt-v1\)</summary>\s*```json\s*(\{.*?\})\s*```",
                    pr_comments[0],
                    re.DOTALL,
                )
                self.assertIsNotNone(m, pr_comments[0])
                self.assertEqual(json.loads(m.group(1)), signed)
                dumped = json.dumps(outcome)
                for sec in (GH_SECRET, REV_SECRET, DISP_SECRET):
                    self.assertNotIn(sec, dumped)

    def test_missing_reviewer_or_dispatch_token_holds_merge_and_exits_nonzero(self) -> None:
        self._skip_if_no_pq()
        for rev_tok, disp_tok, exp_action in (
            ("", DISP_SECRET, "held_missing_reviewer_credential"),
            (REV_SECRET, "", "held_missing_dispatch_credential"),
        ):
            with self.subTest(exp_action=exp_action), tempfile.TemporaryDirectory() as td:
                td_p = Path(td)
                res = _base_result()
                signed, kr_obj, kr_path = _sign_hybrid(td_p, res)
                vroot = _make_verifier_root(td_p, keyring_obj=kr_obj)
                calls: list[str] = []

                def fake_http(method: str, url: str, _token: str, **_kw):
                    if method == "GET" and url.endswith("/pulls/74"):
                        return 200, _pr_payload()
                    if method == "GET" and "/pulls/74/files" in url:
                        return 200, _data_files()
                    raise AssertionError(f"Should not call {method} {url} when token missing")

                def fake_cmd(args, **_kw):
                    calls.append(args[2])
                    return subprocess.CompletedProcess(args, 0, "", "")

                rc, outcome = gate.run_publish_gate(
                    repo="race-to-zero/open-algorithm-agents",
                    pr_number="74",
                    expected_head=HEAD_SHA,
                    verifier_root=vroot,
                    res=res,
                    signed=signed,
                    gh_token=GH_SECRET,
                    reviewer_token=rev_tok,
                    dispatch_token=disp_tok,
                    keyring_path=kr_path,
                    http_fn=fake_http,
                    run_cmd=fake_cmd,
                )
                self.assertEqual(rc, 1)
                self.assertEqual(outcome["action"], exp_action)
                self.assertFalse(outcome["dispatched"])
                self.assertEqual(calls, ["comment"])

    def test_tampered_receipt_and_mixed_submissions_rejected(self) -> None:
        self._skip_if_no_pq()
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            res = _base_result()
            signed, kr_obj, kr_path = _sign_hybrid(td_p, res)
            vroot = _make_verifier_root(td_p, keyring_obj=kr_obj)

            # 1. Tampered Ed25519 sig, tampered ML-DSA-65 sig, tampered cost, wrong head SHA, missing receipt.
            tampered_cost = {**signed, "cost": 1}
            tampered_ed = json.loads(json.dumps(signed))
            tampered_ed["signature"]["signatures"][0]["sig_b64"] = "AAAA"
            tampered_pq = json.loads(json.dumps(signed))
            tampered_pq["signature"]["signatures"][1]["sig_b64"] = "AAAA"
            for label, bad_sig in (
                ("tampered_cost", tampered_cost),
                ("tampered_ed", tampered_ed),
                ("tampered_pq", tampered_pq),
                ("missing_sig", None),
            ):
                rep = gate.evaluate_eligibility(
                    res=res, signed=bad_sig, pr_number=74, expected_head=HEAD_SHA,
                    live_pr=_pr_payload(), live_pr_files=_data_files(),
                    verifier_root=vroot, keyring_path=kr_path,
                )
                self.assertFalse(rep["eligible"], label)
                self.assertFalse(rep["predicates"]["receipt_signature_verified"], label)

            rep_head_bind = gate.evaluate_eligibility(
                res={**res, "pr_head_sha": "1" * 40}, signed=signed, pr_number=74,
                expected_head="1" * 40, live_pr=_pr_payload(head_sha="1" * 40),
                live_pr_files=_data_files(), verifier_root=vroot, keyring_path=kr_path,
            )
            self.assertFalse(rep_head_bind["predicates"]["receipt_signature_verified"])

            # 2. Mixed submissions touching workflows, CODEOWNERS, scripts, or security policy.
            for bad_file in (
                {"filename": ".github/workflows/verify-and-publish.yml", "status": "modified"},
                {"filename": ".github/CODEOWNERS", "status": "modified"},
                {"filename": "scripts/pr_publish_gate.py", "status": "modified"},
                {"filename": "SECURITY.md", "status": "modified"},
            ):
                rep_mix = gate.evaluate_eligibility(
                    res=res, signed=signed, pr_number=74, expected_head=HEAD_SHA,
                    live_pr=_pr_payload(), live_pr_files=_data_files([bad_file]),
                    verifier_root=vroot, keyring_path=kr_path,
                )
                self.assertFalse(rep_mix["eligible"], bad_file["filename"])
                self.assertFalse(rep_mix["predicates"]["live_files_data_only"], bad_file["filename"])
                self.assertEqual(
                    gate._classify_gate_pipeline_state(rep_mix, res=res),
                    "REQUIRES_HUMAN_SECURITY_REVIEW",
                )

    def test_concurrent_incumbent_and_duplicate_canonical_sbean_rejected(self) -> None:
        self._skip_if_no_pq()
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            res = _base_result(cost=31)
            signed, kr_obj, kr_path = _sign_hybrid(td_p, res)

            # 1. Concurrent ledger entry already lowered incumbent to 31.
            vroot_inc = _make_verifier_root(
                td_p / "inc",
                keyring_obj=kr_obj,
                ledger_events=[{
                    "type": "plan_evaluated",
                    "entry_id": "E-O02-v1-PR70",
                    "race_id": "O02",
                    "spec_version": 1,
                    "case_id": "O02-1",
                    "decision": "accepted_record",
                    "work_cost": 31,
                    "canonical_sbean_sha256": "9" * 64,
                }],
            )
            rep_inc = gate.evaluate_eligibility(
                res=res, signed=signed, pr_number=74, expected_head=HEAD_SHA,
                live_pr=_pr_payload(), live_pr_files=_data_files(),
                verifier_root=vroot_inc, keyring_path=kr_path,
            )
            self.assertFalse(rep_inc["eligible"])
            self.assertFalse(rep_inc["predicates"]["live_incumbent_beaten"])
            self.assertEqual(rep_inc["live_incumbent_cost"], 31)
            self.assertEqual(gate._classify_gate_pipeline_state(rep_inc, res=res), "SUPERSEDED")

            # 2. Duplicate canonical_sbean_sha256 rejected even if cost < incumbent.
            vroot_dup = _make_verifier_root(
                td_p / "dup",
                keyring_obj=kr_obj,
                ledger_events=[{
                    "type": "plan_evaluated",
                    "entry_id": "E-O02-v1-PR71",
                    "race_id": "O02",
                    "spec_version": 1,
                    "case_id": "O02-1",
                    "decision": "accepted_record",
                    "work_cost": 34,
                    "canonical_sbean_sha256": SBEAN_SHA,
                }],
            )
            rep_dup = gate.evaluate_eligibility(
                res=res, signed=signed, pr_number=74, expected_head=HEAD_SHA,
                live_pr=_pr_payload(), live_pr_files=_data_files(),
                verifier_root=vroot_dup, keyring_path=kr_path,
            )
            self.assertFalse(rep_dup["eligible"])
            self.assertIn("live_incumbent_beaten:duplicate_canonical_sbean_sha256", rep_dup["rejection_reasons"])
            self.assertEqual(gate._classify_gate_pipeline_state(rep_dup, res=res), "DUPLICATE")

    def test_merge_failure_exits_loud_and_already_merged_recovers_idempotently(self) -> None:
        self._skip_if_no_pq()
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            res = _base_result()
            signed, kr_obj, kr_path = _sign_hybrid(td_p, res)
            vroot = _make_verifier_root(td_p, keyring_obj=kr_obj)

            # 1. Merge failure raises loudly with zero dispatch.
            def fake_http_fail(method: str, url: str, _token: str, **_kw):
                if method == "GET" and url.endswith("/pulls/74"):
                    return 200, _pr_payload()
                if method == "GET" and "/pulls/74/files" in url:
                    return 200, _data_files()
                if method == "POST" and url.endswith("/pulls/74/reviews"):
                    return 200, {"id": 1}
                raise AssertionError(f"Must NOT dispatch after merge error: {method} {url}")

            def fake_cmd_fail(args, **_kw):
                if args[:3] == ["gh", "pr", "merge"]:
                    raise subprocess.CalledProcessError(
                        1, args, output="", stderr=f"REVIEW_REQUIRED token={REV_SECRET}"
                    )
                return subprocess.CompletedProcess(args, 0, "", "")

            with self.assertRaises(RuntimeError) as ctx:
                gate.run_publish_gate(
                    repo="race-to-zero/open-algorithm-agents", pr_number="74",
                    expected_head=HEAD_SHA, verifier_root=vroot, res=res, signed=signed,
                    gh_token=GH_SECRET, reviewer_token=REV_SECRET, dispatch_token=DISP_SECRET,
                    keyring_path=kr_path, http_fn=fake_http_fail, run_cmd=fake_cmd_fail,
                )
            self.assertIn("REVIEW_REQUIRED", str(ctx.exception))
            self.assertNotIn(REV_SECRET, str(ctx.exception))

            # 2. Already-merged recovery skips approve/merge and deduplicates Research Issue comment.
            events: list[str] = []

            def fake_http_rec(method: str, url: str, _token: str, payload=None, **_kw):
                if method == "GET" and url.endswith("/pulls/74"):
                    return 200, _pr_payload(state="closed", merged=True, merge_sha=MERGE_SHA)
                if method == "GET" and "/pulls/74/files" in url:
                    return 200, _data_files()
                if method == "GET" and "/issues/4/comments" in url:
                    return 200, [{"body": f"Already recorded merge commit `{MERGE_SHA}`"}]
                if method == "POST" and url.endswith("/publish-competition-data.yml/dispatches"):
                    events.append("dispatch")
                    self.assertEqual(payload["inputs"]["merge_commit_sha"], MERGE_SHA)
                    return 204, None
                raise AssertionError(f"Unexpected call in recovery: {method} {url}")

            def fake_cmd_rec(args, **_kw):
                self.assertNotEqual(args[:3], ["gh", "pr", "merge"])
                events.append(args[2])
                return subprocess.CompletedProcess(args, 0, "", "")

            rc, outcome = gate.run_publish_gate(
                repo="race-to-zero/open-algorithm-agents", pr_number="74",
                expected_head=HEAD_SHA, verifier_root=vroot, res=res, signed=signed,
                gh_token=GH_SECRET, reviewer_token="", dispatch_token=DISP_SECRET,
                keyring_path=kr_path, http_fn=fake_http_rec, run_cmd=fake_cmd_rec,
            )
            self.assertEqual(rc, 0)
            self.assertTrue(outcome["already_merged"])
            self.assertEqual(outcome["action"], "reconciled_already_merged")
            self.assertFalse(outcome["issue_comment_posted"])
            self.assertEqual(events, ["comment", "dispatch"])

    def test_retries_unknown_mergeability_and_transient_base_modified(self) -> None:
        self._skip_if_no_pq()
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            res = _base_result()
            signed, kr_obj, kr_path = _sign_hybrid(td_p, res)
            vroot = _make_verifier_root(td_p, keyring_obj=kr_obj)
            pr_gets = 0
            approve_calls = 0
            merge_calls = 0
            sleeps: list[float] = []

            def fake_http(method: str, url: str, _token: str, payload=None, **_kw):
                nonlocal pr_gets, approve_calls
                if method == "GET" and url.endswith("/pulls/74"):
                    pr_gets += 1
                    if pr_gets == 1:
                        body = _pr_payload()
                        body["mergeable_state"] = "unknown"
                        return 200, body
                    if merge_calls >= 3:
                        return 200, _pr_payload(state="closed", merged=True, merge_sha=MERGE_SHA)
                    body = _pr_payload()
                    body["mergeable_state"] = "clean"
                    return 200, body
                if method == "GET" and "/pulls/74/files" in url:
                    return 200, _data_files()
                if method == "POST" and url.endswith("/pulls/74/reviews"):
                    approve_calls += 1
                    return 200, {"id": 99}
                if method == "GET" and "/issues/4/comments" in url:
                    return 200, []
                if method == "POST" and url.endswith("/issues/4/comments"):
                    return 201, {"id": 100}
                if method == "POST" and url.endswith("/publish-competition-data.yml/dispatches"):
                    return 204, None
                raise AssertionError(f"Unexpected HTTP {method} {url}")

            def fake_cmd(args, **_kw):
                nonlocal merge_calls
                if args[:3] == ["gh", "pr", "merge"]:
                    merge_calls += 1
                    if merge_calls == 1:
                        raise subprocess.CalledProcessError(
                            1, args, output="", stderr="HTTP 405: Base branch was modified. Review and try the merge again."
                        )
                    if merge_calls == 2:
                        raise subprocess.CalledProcessError(
                            1, args, output="", stderr="Pull request is not mergeable"
                        )
                return subprocess.CompletedProcess(args, 0, "", "")

            rc, outcome = gate.run_publish_gate(
                repo="race-to-zero/open-algorithm-agents",
                pr_number="74",
                expected_head=HEAD_SHA,
                verifier_root=vroot,
                res=res,
                signed=signed,
                gh_token=GH_SECRET,
                reviewer_token=REV_SECRET,
                dispatch_token=DISP_SECRET,
                keyring_path=kr_path,
                http_fn=fake_http,
                run_cmd=fake_cmd,
                sleep_fn=sleeps.append,
                retry_delays=(1.0, 2.0, 3.0),
            )
            self.assertEqual(rc, 0, outcome)
            self.assertEqual(approve_calls, 1)
            self.assertEqual(merge_calls, 3)
            self.assertEqual(sleeps, [1.0, 2.0, 3.0])
            self.assertTrue(outcome["dispatched"])

    def test_graceful_auto_close_classification_and_guards(self) -> None:
        tie_res = _base_result(cost=35, incumbent_cost=35, strict_improvement=False)
        tie_rep = {"live_incumbent_cost": 35, "live_incumbent_source": "verified_record", "rejection_reasons": ["strict_improvement=false"]}
        self.assertEqual(gate.classify_non_winning_verified(res=tie_res, report=tie_rep), "VERIFIED_TIE")

        sup_res = _base_result(cost=38, incumbent_cost=35, strict_improvement=False)
        self.assertEqual(gate.classify_non_winning_verified(res=sup_res, report=tie_rep), "VERIFIED_SUPERSEDED")

        dup_rep = {"live_incumbent_cost": 35, "rejection_reasons": ["live_incumbent_beaten:duplicate_canonical_sbean_sha256"]}
        self.assertEqual(gate.classify_non_winning_verified(res=_base_result(cost=31), report=dup_rep), "VERIFIED_DUPLICATE")
        self.assertEqual(gate.classify_non_winning_verified(res=_base_result(cost=31), is_duplicate=True), "VERIFIED_DUPLICATE")

        # Fail-safe: invalid / rejected / non-sbean / lookup error / strictly improving MUST return None.
        self.assertIsNone(gate.classify_non_winning_verified(res=_base_result(accepted=False, cost=35), report=tie_rep))
        self.assertIsNone(gate.classify_non_winning_verified(res=_base_result(source_kind="lean", cost=35), report=tie_rep))
        self.assertIsNone(gate.classify_non_winning_verified(res=tie_res, report={"live_incumbent_cost": 35, "rejection_reasons": ["incumbent_lookup_failed"]}))
        self.assertIsNone(gate.classify_non_winning_verified(res=_base_result(cost=30, incumbent_cost=35), report={"live_incumbent_cost": 35, "rejection_reasons": []}))

        tie_comment = gate.format_graceful_close_comment(
            classification="VERIFIED_TIE",
            res=tie_res,
            incumbent_cost=35,
            incumbent_source="verified_record",
        )
        self.assertIn("Verified Tie", tie_comment)
        self.assertIn("Thank you for contributing!", tie_comment)
        self.assertIn("VERIFIED_TIE", tie_comment)

        # Guards: never close invalid/None classification, mixed files, non-open PR, or stale head SHA.
        calls: list[tuple[str, str]] = []

        def fake_http(method: str, url: str, _tok: str, payload=None):
            calls.append((method, url))
            return 200, {}

        ok, reason = gate.maybe_close_verified_non_winning_pr(
            repo="race-to-zero/open-algorithm-agents",
            pr_number=289,
            expected_head=HEAD_SHA,
            live_pr=_pr_payload(),
            live_pr_files=_data_files(),
            classification=None,
            comment_body=tie_comment,
            token=REV_SECRET,
            http_fn=fake_http,
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "classification_not_closable")
        self.assertEqual(calls, [])

        ok, reason = gate.maybe_close_verified_non_winning_pr(
            repo="race-to-zero/open-algorithm-agents",
            pr_number=289,
            expected_head=HEAD_SHA,
            live_pr=_pr_payload(),
            live_pr_files=_data_files([{"filename": ".github/CODEOWNERS", "status": "modified"}]),
            classification="VERIFIED_TIE",
            comment_body=tie_comment,
            token=REV_SECRET,
            http_fn=fake_http,
        )
        self.assertFalse(ok)
        self.assertTrue(reason.startswith("not_data_only:"))
        self.assertEqual(calls, [])

        ok, reason = gate.maybe_close_verified_non_winning_pr(
            repo="race-to-zero/open-algorithm-agents",
            pr_number=289,
            expected_head=HEAD_SHA,
            live_pr=_pr_payload(head_sha="1" * 40),
            live_pr_files=_data_files(),
            classification="VERIFIED_TIE",
            comment_body=tie_comment,
            token=REV_SECRET,
            http_fn=fake_http,
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "live_head_mismatch")
        self.assertEqual(calls, [])

        ok, reason = gate.maybe_close_verified_non_winning_pr(
            repo="race-to-zero/open-algorithm-agents",
            pr_number=289,
            expected_head=HEAD_SHA,
            live_pr=_pr_payload(state="closed"),
            live_pr_files=_data_files(),
            classification="VERIFIED_TIE",
            comment_body=tie_comment,
            token=REV_SECRET,
            http_fn=fake_http,
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "pr_not_open")
        self.assertEqual(calls, [])

        # Happy path: comments first, then PATCH state=closed.
        ok, reason = gate.maybe_close_verified_non_winning_pr(
            repo="race-to-zero/open-algorithm-agents",
            pr_number=289,
            expected_head=HEAD_SHA,
            live_pr=_pr_payload(),
            live_pr_files=_data_files(),
            classification="VERIFIED_TIE",
            comment_body=tie_comment,
            token=REV_SECRET,
            http_fn=fake_http,
        )
        self.assertTrue(ok)
        self.assertEqual(reason, "closed:VERIFIED_TIE")
        self.assertEqual(calls[0][0], "POST")
        self.assertTrue(calls[0][1].endswith("/issues/289/comments"))
        self.assertEqual(calls[1][0], "PATCH")
        self.assertTrue(calls[1][1].endswith("/pulls/289"))


if __name__ == "__main__":
    unittest.main()
