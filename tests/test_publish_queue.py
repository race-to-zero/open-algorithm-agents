#!/usr/bin/env python3
# Copyright 2026 Race to Zero contributors
# SPDX-License-Identifier: Apache-2.0
"""Unit tests and 25-PR synthetic burst regression test for scripts/publish_queue.py."""

from __future__ import annotations

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import publish_queue as pq  # noqa: E402
import sweep_open_prs as sweep  # noqa: E402

VERIFIER_SHA = "b" * 40


def _make_verifier_root(td: Path, *, ledger_events: list[dict] | None = None) -> Path:
    root = td / "verifier"
    for race_id, base_cost, ref_cost in [("O02", 42, 35), ("N03", 100, 80), ("ML016", 60, 50), ("ML017", 60, 50)]:
        (root / "challenges" / race_id / "v1" / "examples").mkdir(parents=True, exist_ok=True)
        (root / "challenges" / race_id / "v1" / "baseline.json").write_text(
            json.dumps({"cases": {f"{race_id}-1": {"cost": base_cost}, f"{race_id}-2": {"cost": base_cost}}}),
            encoding="utf-8",
        )
        (root / "challenges" / race_id / "v1" / "examples" / "improved_candidate.json").write_text(
            json.dumps({"cases": {f"{race_id}-1": {"cost": ref_cost}, f"{race_id}-2": {"cost": ref_cost}}}),
            encoding="utf-8",
        )
    (root / "challenges" / "open_races.json").write_text(
        json.dumps({
            "schema_version": "rtz-open-races-v1",
            "races": [
                {
                    "race_id": r,
                    "spec_version": 1,
                    "activation_status": "open",
                    "package_path": f"challenges/{r}/v1",
                }
                for r in ("O02", "N03", "ML016", "ML017")
            ],
        }),
        encoding="utf-8",
    )
    (root / "snapshots" / "public").mkdir(parents=True, exist_ok=True)
    (root / "snapshots" / "public" / "snapshot.json").write_text(
        json.dumps({
            "intake_paused": False,
            "open_races": [
                {"id": r, "spec_version": 1, "status": "open"}
                for r in ("O02", "N03", "ML016", "ML017")
            ],
            "entries": [],
        }),
        encoding="utf-8",
    )
    (root / "community").mkdir(parents=True, exist_ok=True)
    (root / "community" / "research_issues.json").write_text(
        json.dumps({
            "schema_version": "rtz-research-issues-v1",
            "repository": "race-to-zero/open-algorithm-agents",
            "repository_id": 1515721584,
            "issues": [{"race_id": "O02", "spec_version": 1, "case_id": "O02-1", "issue_number": 4}],
        }),
        encoding="utf-8",
    )
    (root / "events").mkdir(parents=True, exist_ok=True)
    if ledger_events:
        (root / "events" / "ledger.jsonl").write_text(
            "".join(json.dumps(ev) + "\n" for ev in ledger_events),
            encoding="utf-8",
        )
    return root


def _make_ticket(
    *,
    pr_number: int,
    race_id: str,
    case_id: str,
    cost: int,
    sbean_sha: str,
    owner_id: int,
    owner_handle: str,
    head_sha: str | None = None,
    enqueued_at: str = "2026-12-30T08:00:00Z",
    incumbent_cost: int = 50,
    accepted: bool = True,
) -> dict:
    h = head_sha or f"{pr_number:040x}"
    res = {
        "schema_version": "rtz-pr-verification-result-v1",
        "pr_number": pr_number,
        "pr_head_sha": h,
        "verifier_repo_id": 1515109377,
        "verifier_commit_sha": VERIFIER_SHA,
        "race_id": race_id,
        "spec_version": 1,
        "case_id": case_id,
        "submission_id": f"{race_id.lower()}-v1-pr{pr_number}",
        "source_kind": "sbean",
        "canonical_sbean_sha256": sbean_sha,
        "lowered_ir_sha256": f"{pr_number + 900:064x}",
        "proof_engine": "lean-4.14.0-isolated",
        "accepted": accepted,
        "cost": cost,
        "case_baseline_cost": 60,
        "incumbent_cost": incumbent_cost,
        "incumbent_source": "verified_reference",
        "strict_improvement": True,
        "all_cases_present": False,
        "authorship_mode": "ai_assisted",
        "theorem": "RaceToZero.Test.sound",
        "axioms": ["Classical.choice", "Quot.sound", "propext"],
        "research_issue_number": 4,
    }
    signed = {
        "receipt_version": "rtz-verification-receipt-v1",
        "dimension": "mathematical_correctness",
        "source_kind": "sbean",
        "discovery_id": f"RTZ-{pr_number:06d}",
        "race_id": race_id,
        "spec_version": 1,
        "accepted": accepted,
        "cost": cost,
        "theorem": "RaceToZero.Test.sound",
        "axioms": ["Classical.choice", "Quot.sound", "propext"],
        "assumptions": [
            f"pr_number={pr_number}",
            f"pr_head_sha={h}",
            "verifier_repo_id=1515109377",
            f"verifier_commit_sha={VERIFIER_SHA}",
            "strict_improvement=True",
            f"canonical_sbean_sha256={sbean_sha}",
            f"lowered_ir_sha256={pr_number + 900:064x}",
            f"case_id={case_id}",
        ],
        "signature": {"algorithm": "hybrid-ed25519-ml-dsa-65", "ed25519": "sig", "ml_dsa_65": "pq"},
    }
    return pq.build_ticket(
        pr_number=pr_number,
        pr_head_sha=h,
        verification_result=res,
        signed_receipt=signed,
        owner_id=owner_id,
        owner_handle=owner_handle,
        enqueued_at=enqueued_at,
    )


class TestPublishQueueOrderingAndSecurity(unittest.TestCase):
    def test_fair_round_robin_and_lowest_cost_first_per_case(self) -> None:
        tickets = [
            _make_ticket(pr_number=1, race_id="ML016", case_id="ML016-1", cost=40, sbean_sha="1" * 64, owner_id=39216971, owner_handle="Chokyotager"),
            _make_ticket(pr_number=2, race_id="ML016", case_id="ML016-1", cost=32, sbean_sha="2" * 64, owner_id=10676925, owner_handle="riatzukiza"),
            _make_ticket(pr_number=3, race_id="ML017", case_id="ML017-1", cost=45, sbean_sha="3" * 64, owner_id=39216971, owner_handle="Chokyotager"),
            _make_ticket(pr_number=4, race_id="ML017", case_id="ML017-2", cost=44, sbean_sha="4" * 64, owner_id=50000001, owner_handle="thy-xin"),
            _make_ticket(pr_number=5, race_id="O02", case_id="O02-1", cost=30, sbean_sha="5" * 64, owner_id=39216971, owner_handle="Chokyotager"),
        ]
        ordered = pq.order_pending_tickets(tickets)
        order_prs = [t["pr_number"] for t in ordered]
        # Rank-0 (best per case) rotates external contributors (riatzukiza #2, thy-xin #4) ahead of founder (#3, #5),
        # while higher-cost competing ticket #1 on ML016-1 MUST come LAST (rank-1)!
        self.assertEqual(order_prs[-1], 1)
        self.assertEqual(set(order_prs[:2]), {2, 4})

    def test_refuses_main_branch_and_rejects_tampered_ticket(self) -> None:
        with self.assertRaises(ValueError):
            pq._safe_branch("main")
        with self.assertRaises(ValueError):
            pq._safe_branch("Main/foo")

        t = _make_ticket(pr_number=10, race_id="O02", case_id="O02-1", cost=31, sbean_sha="a" * 64, owner_id=10676925, owner_handle="riatzukiza")
        tampered = copy.deepcopy(t)
        tampered["cost"] = 1
        ok, err = pq.validate_ticket_schema(tampered)
        self.assertFalse(ok)
        self.assertEqual(err, "ticket_result_cost_mismatch")

    def test_concurrent_head_update_not_clobbered_by_drain_transition(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            qdir = Path(tmp)
            old_t = _make_ticket(pr_number=55, race_id="O02", case_id="O02-1", cost=33, sbean_sha="1" * 64, owner_id=10676925, owner_handle="riatzukiza", head_sha="1" * 40)
            new_t = _make_ticket(pr_number=55, race_id="O02", case_id="O02-1", cost=30, sbean_sha="2" * 64, owner_id=10676925, owner_handle="riatzukiza", head_sha="2" * 40)
            pq.enqueue_ticket_dir(qdir, old_t)
            # Simulate concurrent enqueue of newer PR head commit before drain transitions old head.
            pq.enqueue_ticket_dir(qdir, new_t)
            proc_rec = pq._make_processed_record(old_t, terminal_state="STALE_HEAD", reason="head_moved")
            pq._apply_ticket_transition_dir(qdir, pr_number=55, expected_head_sha="1" * 40, processed_record=proc_rec)
            pend, proc = pq.load_queue_dir(qdir)
            self.assertEqual(len(pend), 1)
            self.assertEqual(pend[0]["pr_head_sha"], "2" * 40)
            self.assertEqual(len(proc), 1)
            self.assertEqual(proc[0]["terminal_state"], "STALE_HEAD")


class TestSyntheticBurstRegression(unittest.TestCase):
    """25-PR synthetic burst test proving zero lost tickets, fair order, zero dup awards, intact retry budgets."""

    def test_25_pr_burst_with_races_dups_tampered_stale_and_cancellations(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            qdir = td / "queue_repo"
            ledger_events = [
                {
                    "type": "plan_evaluated",
                    "entry_id": "E-ML017-v1-PR1",
                    "pr_number": 1,
                    "race_id": "ML017",
                    "spec_version": 1,
                    "case_id": "ML017-1",
                    "work_cost": 40,
                    "canonical_sbean_sha256": "f" * 64,
                },
            ]
            vroot = _make_verifier_root(td, ledger_events=ledger_events)
            # Stub evaluate_eligibility signature check cleanly for unit burst test (separate crypto test below).
            orig_verify = pq.gate.verify_signed_receipt_binding
            pq.gate.verify_signed_receipt_binding = lambda **kw: (
                (False, "tampered_sig")
                if kw.get("pr_number") == 20
                else (True, None)
            )
            try:
                contribs = [
                    (39216971, "Chokyotager"),
                    (10676925, "riatzukiza"),
                    (50000001, "thy-xin"),
                ]
                tickets: list[dict] = []
                # PRs 10..13: 4 competing PRs on O02-1 (costs 34, 30, 32, 31) -> ONLY #11 (cost 30) may merge!
                for pr_n, cost, cid_idx in [(10, 34, 0), (11, 30, 1), (12, 32, 2), (13, 31, 0)]:
                    oid, handle = contribs[cid_idx]
                    tickets.append(_make_ticket(pr_number=pr_n, race_id="O02", case_id="O02-1", cost=cost, sbean_sha=f"{pr_n:064x}", owner_id=oid, owner_handle=handle))
                # PR 14: duplicate canonical_sbean_sha256 of winning PR #11 (same cost 30, later enqueue) -> DUPLICATE!
                tickets.append(_make_ticket(pr_number=14, race_id="O02", case_id="O02-1", cost=30, sbean_sha=f"{11:064x}", owner_id=39216971, owner_handle="Chokyotager", enqueued_at="2026-12-30T08:01:00Z"))
                # PRs 15..16: already superseded against live ledger ML017-1=40 -> SUPERSEDED!
                tickets.append(_make_ticket(pr_number=15, race_id="ML017", case_id="ML017-1", cost=40, sbean_sha=f"{15:064x}", owner_id=10676925, owner_handle="riatzukiza"))
                tickets.append(_make_ticket(pr_number=16, race_id="ML017", case_id="ML017-1", cost=42, sbean_sha=f"{16:064x}", owner_id=50000001, owner_handle="thy-xin"))
                # PR 17: stale head commit moved after enqueue -> STALE_HEAD!
                tickets.append(_make_ticket(pr_number=17, race_id="N03", case_id="N03-1", cost=65, sbean_sha=f"{17:064x}", owner_id=10676925, owner_handle="riatzukiza"))
                # PR 18: mixed non-data-only files -> INVALID!
                tickets.append(_make_ticket(pr_number=18, race_id="N03", case_id="N03-1", cost=64, sbean_sha=f"{18:064x}", owner_id=39216971, owner_handle="Chokyotager"))
                # PR 19: already closed unmerged -> CLOSED!
                tickets.append(_make_ticket(pr_number=19, race_id="N03", case_id="N03-1", cost=63, sbean_sha=f"{19:064x}", owner_id=50000001, owner_handle="thy-xin"))
                # PR 20: tampered cryptographic signature on untrusted queue branch -> INVALID!
                tickets.append(_make_ticket(pr_number=20, race_id="N03", case_id="N03-1", cost=60, sbean_sha=f"{20:064x}", owner_id=39216971, owner_handle="Chokyotager"))
                # PR 21: unique valid winner on N03-1 (cost 70) -> PUBLISHED!
                tickets.append(_make_ticket(pr_number=21, race_id="N03", case_id="N03-1", cost=70, sbean_sha=f"{21:064x}", owner_id=10676925, owner_handle="riatzukiza"))
                # PR 22: unique valid winner on ML016-1 (cost 45) -> PUBLISHED!
                tickets.append(_make_ticket(pr_number=22, race_id="ML016", case_id="ML016-1", cost=45, sbean_sha=f"{22:064x}", owner_id=50000001, owner_handle="thy-xin"))
                # PR 23: transient infra error (mergeable_state=unknown) -> RETRY_INFRA (stays pending, never dropped!)
                tickets.append(_make_ticket(pr_number=23, race_id="ML016", case_id="ML016-2", cost=44, sbean_sha=f"{23:064x}", owner_id=39216971, owner_handle="Chokyotager"))
                # PR 24: valid winner on ML017-2 (cost 43) -> PUBLISHED!
                tickets.append(_make_ticket(pr_number=24, race_id="ML017", case_id="ML017-2", cost=43, sbean_sha=f"{24:064x}", owner_id=10676925, owner_handle="riatzukiza"))
                # PR 25: valid winner on N03-2 (cost 71) -> PUBLISHED!
                tickets.append(_make_ticket(pr_number=25, race_id="N03", case_id="N03-2", cost=71, sbean_sha=f"{25:064x}", owner_id=50000001, owner_handle="thy-xin"))
                # PRs 26..34: 9 more competing higher-cost submissions on O02-1 & N03-1 & ML016-1 -> SUPERSEDED!
                for idx, pr_n in enumerate(range(26, 35)):
                    oid, handle = contribs[idx % 3]
                    race, case, cost = [("O02", "O02-1", 33 + idx), ("N03", "N03-1", 72 + idx), ("ML016", "ML016-1", 46 + idx)][idx % 3]
                    tickets.append(_make_ticket(pr_number=pr_n, race_id=race, case_id=case, cost=cost, sbean_sha=f"{pr_n:064x}", owner_id=oid, owner_handle=handle))

                self.assertEqual(len(tickets), 25)
                for t in tickets:
                    ok, _ = pq.enqueue_ticket_dir(qdir, t)
                    self.assertTrue(ok)
                # Duplicate enqueue is strictly idempotent.
                ok_dup, reason_dup = pq.enqueue_ticket_dir(qdir, tickets[0])
                self.assertFalse(ok_dup)
                self.assertEqual(reason_dup, "already_pending")

                merged_prs: list[int] = []
                closed_prs: list[int] = []
                dispatched_prs: list[int] = []

                def fake_http(method: str, url: str, _tok: str, payload=None):
                    if method == "PATCH" and "/pulls/" in url and (payload or {}).get("state") == "closed":
                        pr_n = int(url.rstrip("/").split("/")[-1])
                        closed_prs.append(pr_n)
                        return 200, {"state": "closed"}
                    if method == "GET" and "/pulls/" in url and "/files" not in url:
                        pr_n = int(url.rstrip("/").split("/")[-1])
                        t = next(x for x in tickets if x["pr_number"] == pr_n)
                        if pr_n in merged_prs:
                            return 200, {"state": "closed", "merged": True, "merge_commit_sha": f"{pr_n + 500:040x}", "head": {"sha": t["pr_head_sha"]}, "base": {"ref": "main"}}
                        if pr_n == 17:
                            return 200, {"state": "open", "merged": False, "mergeable_state": "clean", "head": {"sha": "e" * 40}, "base": {"ref": "main"}}
                        if pr_n == 19:
                            return 200, {"state": "closed", "merged": False, "head": {"sha": t["pr_head_sha"]}, "base": {"ref": "main"}}
                        if pr_n == 23:
                            return 200, {"state": "open", "merged": False, "mergeable_state": "unknown", "head": {"sha": t["pr_head_sha"]}, "base": {"ref": "main"}}
                        return 200, {"state": "open", "merged": False, "mergeable_state": "clean", "head": {"sha": t["pr_head_sha"]}, "base": {"ref": "main"}}
                    if method == "GET" and "/files" in url:
                        pr_n = int(url.split("/pulls/")[1].split("/")[0])
                        t = next(x for x in tickets if x["pr_number"] == pr_n)
                        if pr_n == 18:
                            return 200, [
                                {"filename": f"submissions/{t['race_id']}/v1/{t['submission_id']}/candidate.sbean", "status": "added"},
                                {"filename": "scripts/publish_queue.py", "status": "modified"},
                            ]
                        return 200, [
                            {"filename": f"submissions/{t['race_id']}/v1/{t['submission_id']}/candidate.sbean", "status": "added"},
                            {"filename": f"submissions/{t['race_id']}/v1/{t['submission_id']}/metadata.json", "status": "added"},
                        ]
                    if method == "GET" and "/comments" in url:
                        return 200, []
                    if method == "POST" and "/reviews" in url:
                        return 200, {}
                    if method == "POST" and "/issues/" in url and "/comments" in url:
                        return 201, {}
                    if method == "POST" and url.endswith("/publish-competition-data.yml/dispatches"):
                        dispatched_prs.append(int(payload["inputs"]["pr_number"]))
                        return 204, None
                    raise AssertionError(f"Unexpected HTTP {method} {url}")

                def fake_run(cmd, **_kw):
                    if cmd[:3] == ["gh", "pr", "merge"]:
                        pr_n = int(cmd[3])
                        merged_prs.append(pr_n)
                    return subprocess.CompletedProcess(cmd, 0, "", "")

                # Note: mock receipt signature check in drain matches pq.gate patch.
                summary = pq.drain_queue_dir(
                    queue_dir=qdir,
                    verifier_root=vroot,
                    reviewer_token="rev-tok",
                    dispatch_token="disp-tok",
                    max_batch=30,
                    http_fn=fake_http,
                    run_cmd=fake_run,
                    verify_receipt_fn=lambda t, **kw: (False, "tampered_sig") if t["pr_number"] == 20 else (True, None),
                )
            finally:
                pq.gate.verify_signed_receipt_binding = orig_verify

            # Exact 5 unique winners merged & dispatched (zero duplicates, zero lost tickets!).
            # HTTP 2xx dispatch MUST record DISPATCHED (NOT terminal PUBLISHED!).
            self.assertEqual(sorted(merged_prs), [11, 21, 22, 24, 25])
            self.assertEqual(sorted(dispatched_prs), [11, 21, 22, 24, 25])
            # All verified data-only duplicate/superseded PRs gracefully closed;
            # mixed-file (#18), tampered (#20), stale (#17), already-closed (#19),
            # transient (#23), and winners (#11,#21,#22,#24,#25) MUST NOT be auto-closed.
            self.assertEqual(
                sorted(closed_prs),
                [10, 12, 13, 14, 15, 16, 26, 27, 28, 29, 30, 31, 32, 33, 34],
            )
            self.assertEqual(summary["processed_count"], 25)
            # Only PR #23 (transient infra error) stays pending in queue/pending!
            self.assertEqual(summary["remaining_pending_count"], 1)
            by_pr = {r["pr_number"]: r["action"] for r in summary["results"]}
            self.assertEqual(by_pr[11], "DISPATCHED")
            self.assertEqual(by_pr[14], "DUPLICATE")
            self.assertEqual(by_pr[15], "SUPERSEDED")
            self.assertEqual(by_pr[16], "SUPERSEDED")
            self.assertEqual(by_pr[17], "STALE_HEAD")
            self.assertEqual(by_pr[18], "INVALID")
            self.assertEqual(by_pr[19], "CLOSED")
            self.assertEqual(by_pr[20], "INVALID")
            self.assertEqual(by_pr[23], "RETRY_INFRA")
            for pr_n in (10, 12, 13, 26, 27, 28, 29, 30, 31, 32, 33, 34):
                self.assertEqual(by_pr[pr_n], "SUPERSEDED")

            # Now verify sweep_open_prs keeps scientific retry budget 0/5 after 5 infra cancellations
            # and classifies queued PR #23 as "verified" without re-running Lean!
            def sweep_http(method: str, url: str, _tok: str, payload=None):
                if method == "GET" and "/pulls?state=open" in url:
                    return 200, [
                        {"number": 23, "draft": False, "user": {"login": "Chokyotager"}, "head": {"sha": f"{23:040x}"}, "base": {"ref": "main"}},
                        {"number": 40, "draft": False, "user": {"login": "riatzukiza"}, "head": {"sha": f"{40:040x}"}, "base": {"ref": "main"}},
                    ]
                if method == "GET" and f"/workflows/{sweep.VERIFY_WORKFLOW_FILE}/runs" in url:
                    return 200, {
                        "workflow_runs": [
                            {"event": "workflow_dispatch", "head_sha": "f" * 40, "display_title": f"Verify PR #40 ({40:040x})", "status": "completed", "conclusion": "cancelled"}
                            for _ in range(5)
                        ]
                    }
                if method == "GET" and "/workflows/publish-queue-drain.yml/runs" in url:
                    return 200, {"workflow_runs": []}
                if "/files?" in url:
                    return 200, [{"filename": "submissions/O02/v1/x/candidate.sbean"}]
                if "/check-runs?" in url:
                    return 200, {"check_runs": [{"name": sweep.REQUIRED_SCREEN_CHECK, "status": "completed", "conclusion": "success", "started_at": "2026-12-30T08:00:00Z"}]}
                if "/comments?" in url:
                    return 200, []
                if method == "POST" and url.endswith("/dispatches"):
                    return 204, None
                raise AssertionError(f"Unexpected sweep HTTP {method} {url}")

            sw = sweep.sweep_open_prs(
                token="tok",
                max_retries=5,
                queued_pending={23: f"{23:040x}"},
                dispatch_drain_if_pending=True,
                http_fn=sweep_http,
            )
            self.assertEqual(sw["dispatched"], [40])
            self.assertEqual(sw["cancelled_runs_excluded"], 5)
            self.assertTrue(sw["drain_dispatched"])
            self.assertEqual(sw["by_state"]["verified"], 1)
            self.assertEqual(sw["by_contributor"]["riatzukiza"]["in_progress"], 1)

    def test_mergeable_state_unknown_retries_and_merges_when_computed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            qdir = td / "queue_repo"
            vroot = _make_verifier_root(td)
            t = _make_ticket(
                pr_number=77,
                race_id="O02",
                case_id="O02-1",
                cost=30,
                sbean_sha="7" * 64,
                owner_id=39216971,
                owner_handle="Chokyotager",
            )
            ok, _ = pq.enqueue_ticket_dir(qdir, t)
            self.assertTrue(ok)

            pr_fetches = 0
            sleeps: list[float] = []
            merged_prs: list[int] = []
            dispatched_prs: list[int] = []

            orig_verify = pq.gate.verify_signed_receipt_binding
            pq.gate.verify_signed_receipt_binding = lambda **_kw: (True, None)
            try:
                def fake_http(method: str, url: str, _tok: str, payload=None):
                    nonlocal pr_fetches
                    if method == "GET" and url.endswith("/pulls/77"):
                        pr_fetches += 1
                        if 77 in merged_prs:
                            return 200, {
                                "state": "closed",
                                "merged": True,
                                "merge_commit_sha": "c" * 40,
                                "head": {"sha": t["pr_head_sha"]},
                                "base": {"ref": "main"},
                            }
                        state = "unknown" if pr_fetches == 1 else "clean"
                        return 200, {
                            "state": "open",
                            "merged": False,
                            "mergeable_state": state,
                            "head": {"sha": t["pr_head_sha"]},
                            "base": {"ref": "main"},
                        }
                    if method == "GET" and "/files" in url:
                        return 200, [
                            {"filename": f"submissions/O02/v1/{t['submission_id']}/candidate.sbean", "status": "added"},
                            {"filename": f"submissions/O02/v1/{t['submission_id']}/metadata.json", "status": "added"},
                        ]
                    if method == "GET" and "/comments" in url:
                        return 200, []
                    if method == "POST" and "/reviews" in url:
                        return 200, {}
                    if method == "POST" and "/issues/" in url and "/comments" in url:
                        return 201, {}
                    if method == "POST" and url.endswith("/publish-competition-data.yml/dispatches"):
                        dispatched_prs.append(int(payload["inputs"]["pr_number"]))
                        return 204, None
                    raise AssertionError(f"Unexpected HTTP {method} {url}")

                def fake_run(cmd, **_kw):
                    if cmd[:3] == ["gh", "pr", "merge"]:
                        merged_prs.append(int(cmd[3]))
                    return subprocess.CompletedProcess(cmd, 0, "", "")

                summary = pq.drain_queue_dir(
                    queue_dir=qdir,
                    verifier_root=vroot,
                    reviewer_token="rev-tok",
                    dispatch_token="disp-tok",
                    max_batch=5,
                    http_fn=fake_http,
                    run_cmd=fake_run,
                    verify_receipt_fn=lambda _t, **_kw: (True, None),
                    sleep_fn=sleeps.append,
                )
            finally:
                pq.gate.verify_signed_receipt_binding = orig_verify

            self.assertEqual(sleeps, [2.0])
            self.assertEqual(merged_prs, [77])
            self.assertEqual(dispatched_prs, [77])
            self.assertEqual(summary["remaining_pending_count"], 0)
            self.assertEqual(summary["by_terminal_state"], {"DISPATCHED": 1})

    def test_no_premature_announcement_and_ledger_to_site_confirmation(self) -> None:
        """HTTP 2xx dispatch -> DISPATCHED (no issue announcement); ledger match -> LEDGER_CONFIRMED + announce once; site match -> SITE_CONFIRMED."""
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            qdir = td / "queue_repo"
            vroot = _make_verifier_root(td)
            ledger_p = vroot / "events" / "ledger.jsonl"
            t = _make_ticket(
                pr_number=88,
                race_id="O02",
                case_id="O02-1",
                cost=30,
                sbean_sha="8" * 64,
                owner_id=10676925,
                owner_handle="riatzukiza",
            )
            pq.enqueue_ticket_dir(qdir, t)
            issue_comments: list[str] = []
            merged_prs: list[int] = []
            dispatched: list[int] = []

            def fake_http(method: str, url: str, _tok: str, payload=None):
                if method == "GET" and url.endswith("/pulls/88"):
                    if 88 in merged_prs:
                        return 200, {"state": "closed", "merged": True, "merge_commit_sha": "d" * 40, "head": {"sha": t["pr_head_sha"]}, "base": {"ref": "main"}}
                    return 200, {"state": "open", "merged": False, "mergeable_state": "clean", "head": {"sha": t["pr_head_sha"]}, "base": {"ref": "main"}}
                if method == "GET" and "/files" in url:
                    return 200, [
                        {"filename": f"submissions/O02/v1/{t['submission_id']}/candidate.sbean", "status": "added"},
                        {"filename": f"submissions/O02/v1/{t['submission_id']}/metadata.json", "status": "added"},
                    ]
                if method == "GET" and "/comments" in url:
                    return 200, [{"body": c} for c in issue_comments]
                if method == "POST" and "/reviews" in url:
                    return 200, {}
                if method == "POST" and "/issues/4/comments" in url:
                    issue_comments.append(str((payload or {}).get("body") or ""))
                    return 201, {}
                if method == "POST" and url.endswith("/publish-competition-data.yml/dispatches"):
                    dispatched.append(88)
                    return 204, None
                raise AssertionError(f"Unexpected HTTP {method} {url}")

            def fake_run(cmd, **_kw):
                if cmd[:3] == ["gh", "pr", "merge"]:
                    merged_prs.append(88)
                return subprocess.CompletedProcess(cmd, 0, "", "")

            orig_verify = pq.gate.verify_signed_receipt_binding
            pq.gate.verify_signed_receipt_binding = lambda **_kw: (True, None)
            try:
                drain_res = pq.drain_queue_dir(
                    queue_dir=qdir,
                    verifier_root=vroot,
                    reviewer_token="rev-tok",
                    dispatch_token="disp-tok",
                    max_batch=5,
                    http_fn=fake_http,
                    run_cmd=fake_run,
                    verify_receipt_fn=lambda _t, **_kw: (True, None),
                )
            finally:
                pq.gate.verify_signed_receipt_binding = orig_verify
            self.assertEqual(drain_res["by_terminal_state"], {"DISPATCHED": 1})
            self.assertEqual(dispatched, [88])
            # CRITICAL: zero premature Research Issue announcement before ledger confirmation!
            self.assertEqual(issue_comments, [])

            # Confirm while ledger is still empty (e.g. engine dispatch failed silently) -> stays DISPATCHED!
            cf1 = pq.confirm_dispatched_dir(
                queue_dir=qdir,
                verifier_root=vroot,
                ledger_path=ledger_p,
                reviewer_token="rev-tok",
                dispatch_token="",
                http_fn=fake_http,
            )
            self.assertEqual(cf1["ledger_confirmed_now"], [])
            self.assertEqual(cf1["still_awaiting_ledger"], [88])
            self.assertEqual(issue_comments, [])

            # Mismatched merge_commit_sha in ledger MUST NOT confirm!
            ledger_p.write_text(json.dumps({
                "type": "plan_evaluated",
                "event_id": "evt-pr-88-bad",
                "entry_id": "E-O02-v1-PR88",
                "pr_number": 88,
                "pr_head_sha": t["pr_head_sha"],
                "merge_commit_sha": "e" * 40,
                "race_id": "O02",
                "spec_version": 1,
                "case_id": "O02-1",
                "work_cost": 30,
                "case_baseline_cost": 40,
                "canonical_sbean_sha256": "8" * 64,
            }) + "\n", encoding="utf-8")
            cf_bad = pq.confirm_dispatched_dir(
                queue_dir=qdir,
                verifier_root=vroot,
                ledger_path=ledger_p,
                reviewer_token="rev-tok",
                dispatch_token="",
                http_fn=fake_http,
            )
            self.assertEqual(cf_bad["ledger_confirmed_now"], [])
            self.assertEqual(issue_comments, [])

            # Exact binding in canonical ledger -> LEDGER_CONFIRMED + announced ONCE!
            ledger_p.write_text(json.dumps({
                "type": "plan_evaluated",
                "event_id": "evt-pr-88-good",
                "entry_id": "E-O02-v1-PR88",
                "pr_number": 88,
                "pr_head_sha": t["pr_head_sha"],
                "merge_commit_sha": "d" * 40,
                "race_id": "O02",
                "spec_version": 1,
                "case_id": "O02-1",
                "work_cost": 30,
                "case_baseline_cost": 40,
                "canonical_sbean_sha256": "8" * 64,
                "theorem": "RaceToZero.Test.sound",
                "owner_handle": "riatzukiza",
            }) + "\n", encoding="utf-8")
            cf2 = pq.confirm_dispatched_dir(
                queue_dir=qdir,
                verifier_root=vroot,
                ledger_path=ledger_p,
                reviewer_token="rev-tok",
                check_site=True,
                site_fetch_fn=lambda _u: "stale agent.txt without entry",
                http_fn=fake_http,
            )
            self.assertEqual(cf2["ledger_confirmed_now"], [88])
            self.assertEqual(cf2["announced_now"], [88])
            self.assertEqual(cf2["site_confirmed_now"], [])
            self.assertEqual(len(issue_comments), 1)

            # Re-run confirm once live site updates -> SITE_CONFIRMED, zero duplicate announcement!
            cf3 = pq.confirm_dispatched_dir(
                queue_dir=qdir,
                verifier_root=vroot,
                ledger_path=ledger_p,
                reviewer_token="rev-tok",
                check_site=True,
                site_fetch_fn=lambda _u: "CURRENT INCUMBENT: 30 via E-O02-v1-PR88",
                http_fn=fake_http,
            )
            self.assertEqual(cf3["site_confirmed_now"], [88])
            self.assertEqual(cf3["announced_now"], [])
            self.assertEqual(len(issue_comments), 1)


if __name__ == "__main__":
    unittest.main()
