#!/usr/bin/env python3
# Copyright 2026 Race to Zero contributors
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from pathlib import Path
import sys
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import sweep_open_prs as sweep  # noqa: E402

SHA_A = "a" * 40
SHA_B = "b" * 40


def _pr(number: int, head_sha: str, *, draft: bool = False, base: str = "main") -> dict:
    return {
        "number": number,
        "draft": draft,
        "head": {"sha": head_sha},
        "base": {"ref": base},
    }


def _check(conclusion: str = "success", status: str = "completed") -> dict:
    return {
        "name": sweep.REQUIRED_SCREEN_CHECK,
        "status": status,
        "conclusion": conclusion,
        "started_at": "2026-12-29T12:00:00Z",
    }


class TestSweepOpenPRs(unittest.TestCase):
    def test_dispatches_stalled_submission_pr_only(self) -> None:
        dispatches: list[dict] = []
        seen_tokens: list[tuple[str, str, str]] = []

        def fake_http(method: str, url: str, used_token: str, payload=None):
            seen_tokens.append((method, url, used_token))
            if method == "GET" and "/pulls?state=open" in url:
                return 200, [
                    _pr(116, SHA_A),
                    _pr(200, SHA_B, draft=True),
                    _pr(201, SHA_B),
                    _pr(202, SHA_B),
                ]
            if method == "GET" and f"/workflows/{sweep.VERIFY_WORKFLOW_FILE}/runs" in url:
                return 200, {
                    "workflow_runs": [
                        {"head_sha": SHA_A, "status": "completed", "conclusion": "cancelled", "display_title": "PR #116"},
                    ]
                }
            if method == "GET" and url.endswith("/pulls/116/files?per_page=100"):
                return 200, [{"filename": "submissions/CL13/v1/sub-1/candidate.sbean"}]
            if method == "GET" and url.endswith("/pulls/201/files?per_page=100"):
                return 200, [
                    {"filename": "submissions/CL13/v1/sub-2/candidate.sbean"},
                    {"filename": "scripts/pr_publish_gate.py"},
                ]
            if method == "GET" and url.endswith("/pulls/202/files?per_page=100"):
                return 200, [{"filename": "submissions/CL13/v1/sub-3/candidate.sbean"}]
            if method == "GET" and f"/commits/{SHA_A}/check-runs" in url:
                return 200, {"check_runs": [_check("success")]}
            if method == "GET" and f"/commits/{SHA_B}/check-runs" in url:
                return 200, {"check_runs": [_check("failure")]}
            if method == "GET" and url.endswith("/issues/116/comments?per_page=100"):
                return 200, []
            if method == "GET" and url.endswith("/issues/202/comments?per_page=100"):
                return 200, []
            if method == "POST" and url.endswith(f"/workflows/{sweep.VERIFY_WORKFLOW_FILE}/dispatches"):
                dispatches.append(payload)
                return 204, None
            raise AssertionError(f"Unexpected HTTP {method} {url}")

        res = sweep.sweep_open_prs(
            token="read-tok-secret",
            dispatch_token="dispatch-tok-secret",
            http_fn=fake_http,
        )
        self.assertEqual(res["dispatched"], [116])
        self.assertEqual(
            dispatches,
            [{"ref": "main", "inputs": {"pr_number": "116", "expected_head_sha": SHA_A}}],
        )
        self.assertTrue(all(tok == "read-tok-secret" for m, u, tok in seen_tokens if m == "GET" and "/check-runs" in u))
        self.assertTrue(all(tok == "dispatch-tok-secret" for m, u, tok in seen_tokens if m == "GET" and "/check-runs" not in u))
        self.assertEqual([tok for m, _u, tok in seen_tokens if m == "POST"], ["dispatch-tok-secret"])
        self.assertEqual(
            sweep._redact("boom read-tok-secret and dispatch-tok-secret", ("read-tok-secret", "dispatch-tok-secret")),
            "boom [REDACTED] and [REDACTED]",
        )
        reasons = {d["pr_number"]: d.get("reason") for d in res["decisions"]}
        self.assertEqual(reasons[200], "draft")
        self.assertEqual(reasons[201], "non_submission_path:scripts/pr_publish_gate.py")
        self.assertEqual(reasons[202], "screen_check_not_success")

    def test_skips_running_and_rejected_same_head_but_allows_new_head(self) -> None:
        sha_c = "c" * 40

        def fake_http(method: str, url: str, _token: str, payload=None):
            if method == "GET" and "/pulls?state=open" in url:
                return 200, [_pr(10, SHA_A), _pr(11, sha_c), _pr(12, SHA_B)]
            if method == "GET" and f"/workflows/{sweep.VERIFY_WORKFLOW_FILE}/runs" in url:
                return 200, {
                    "workflow_runs": [
                        {"head_sha": SHA_A, "status": "in_progress", "pull_requests": [{"number": 10}]},
                    ]
                }
            if "/files?" in url:
                return 200, [{"filename": "submissions/O02/v1/x/candidate.sbean"}]
            if "/check-runs?" in url:
                return 200, {"check_runs": [_check("success")]}
            if url.endswith("/issues/11/comments?per_page=100"):
                return 200, [{
                    "user": {"login": "github-actions[bot]"},
                    "body": (
                        "### Race to Zero Automated Verification Summary\n"
                        f"- PR head SHA: `{sha_c}`\n"
                        "- Accepted by Lean 4.14.0: `false`\n"
                    )
                }]
            if url.endswith("/issues/12/comments?per_page=100"):
                # Spoofed comment from non-bot user + rejection for SHA_A (not SHA_B) must BOTH allow SHA_B dispatch!
                return 200, [
                    {
                        "user": {"login": "random-attacker"},
                        "body": (
                            "### Race to Zero Automated Verification Summary\n"
                            f"- PR head SHA: `{SHA_B}`\n"
                            "- Accepted by Lean 4.14.0: `false`\n"
                        ),
                    },
                    {
                        "user": {"login": "race-to-zero-publisher[bot]"},
                        "body": (
                            "### Race to Zero Automated Verification Summary\n"
                            f"- PR head SHA: `{SHA_A}`\n"
                            "- Publication status: `not merged (gate predicates not met)`\n"
                        ),
                    },
                ]
            if method == "POST" and url.endswith("/dispatches"):
                return 204, None
            raise AssertionError(f"Unexpected HTTP {method} {url}")

        res = sweep.sweep_open_prs(token="tok-secret", http_fn=fake_http)
        self.assertEqual(res["dispatched"], [12])
        reasons = {d["pr_number"]: d.get("reason") for d in res["decisions"]}
        self.assertEqual(reasons[10], "already_running")
        self.assertEqual(reasons[11], "already_rejected_for_head")

    def test_respects_max_retries_cap_and_excludes_cancellations(self) -> None:
        def fake_http(method: str, url: str, _token: str, payload=None):
            if method == "GET" and "/pulls?state=open" in url:
                return 200, [_pr(99, SHA_A), _pr(100, SHA_B)]
            if method == "GET" and f"/workflows/{sweep.VERIFY_WORKFLOW_FILE}/runs" in url:
                return 200, {
                    "workflow_runs": [
                        # PR #99: 3 genuine scientific failures -> hits max_retries=3
                        {"event": "workflow_dispatch", "head_sha": SHA_B, "display_title": f"Verify PR #99 ({SHA_A})", "status": "completed", "conclusion": "failure"},
                        {"event": "workflow_dispatch", "head_sha": SHA_B, "display_title": f"Verify PR #99 ({SHA_A})", "status": "completed", "conclusion": "failure"},
                        {"event": "workflow_dispatch", "head_sha": SHA_B, "display_title": f"Verify PR #99 ({SHA_A})", "status": "completed", "conclusion": "failure"},
                        # PR #100: 5 infrastructure cancellations -> scientific retry budget MUST stay 0/3!
                        {"event": "workflow_dispatch", "head_sha": SHA_B, "display_title": f"Verify PR #100 ({SHA_B})", "status": "completed", "conclusion": "cancelled"},
                        {"event": "workflow_dispatch", "head_sha": SHA_B, "display_title": f"Verify PR #100 ({SHA_B})", "status": "completed", "conclusion": "cancelled"},
                        {"event": "workflow_dispatch", "head_sha": SHA_B, "display_title": f"Verify PR #100 ({SHA_B})", "status": "completed", "conclusion": "cancelled"},
                        {"event": "workflow_dispatch", "head_sha": SHA_B, "display_title": f"Verify PR #100 ({SHA_B})", "status": "completed", "conclusion": "cancelled"},
                        {"event": "workflow_dispatch", "head_sha": SHA_B, "display_title": f"Verify PR #100 ({SHA_B})", "status": "completed", "conclusion": "cancelled"},
                    ]
                }
            if "/files?" in url:
                return 200, [{"filename": "submissions/O02/v1/x/candidate.sbean"}]
            if "/check-runs?" in url:
                return 200, {"check_runs": [_check("success")]}
            if "/comments?" in url:
                return 200, []
            if method == "POST" and url.endswith("/dispatches"):
                return 204, None
            raise AssertionError(f"Unexpected call: {method} {url}")

        res = sweep.sweep_open_prs(token="tok-secret", max_retries=3, http_fn=fake_http)
        self.assertEqual(res["dispatched"], [100])
        by_pr = {d["pr_number"]: d for d in res["decisions"]}
        self.assertEqual(by_pr[99]["reason"], "max_retries_reached")
        self.assertEqual(by_pr[99]["scientific_attempts"], 3)
        self.assertEqual(by_pr[100]["scientific_attempts"], 0)
        self.assertEqual(by_pr[100]["cancelled_attempts"], 5)
        self.assertEqual(res["cancelled_runs_excluded"], 5)
        self.assertEqual(len(res["warnings"]), 1)

    def test_re_dispatches_after_verifier_upgrade_and_skips_current_verifier_rejection(self) -> None:
        old_v = "1" * 40
        new_v = "2" * 40
        dispatches: list[dict] = []

        def fake_http(method: str, url: str, _token: str, payload=None):
            if method == "GET" and "/pulls?state=open" in url:
                return 200, [_pr(150, SHA_A), _pr(151, SHA_B)]
            if method == "GET" and f"/workflows/{sweep.VERIFY_WORKFLOW_FILE}/runs" in url:
                return 200, {"workflow_runs": []}
            if "/files?" in url:
                return 200, [{"filename": "submissions/A03/v1/x/candidate.sbean"}]
            if "/check-runs?" in url:
                return 200, {"check_runs": [_check("success")]}
            if url.endswith("/issues/150/comments?per_page=100"):
                return 200, [{
                    "user": {"login": "github-actions[bot]"},
                    "body": (
                        "### Race to Zero Automated Verification Summary\n"
                        f"- PR head SHA: `{SHA_A}`\n"
                        f"- Verifier commit: `{old_v}`\n"
                        "- Accepted by Lean 4.14.0: `False`\n"
                    ),
                }]
            if url.endswith("/issues/151/comments?per_page=100"):
                return 200, [{
                    "user": {"login": "github-actions[bot]"},
                    "body": (
                        "### Race to Zero Automated Verification Summary\n"
                        f"- PR head SHA: `{SHA_B}`\n"
                        f"- Verifier commit: `{new_v}`\n"
                        "- Accepted by Lean 4.14.0: `False`\n"
                    ),
                }]
            if method == "POST" and url.endswith("/dispatches"):
                dispatches.append(payload)
                return 204, None
            raise AssertionError(f"Unexpected HTTP {method} {url}")

        res = sweep.sweep_open_prs(token="tok-secret", current_verifier_ref=new_v, http_fn=fake_http)
        self.assertEqual(res["dispatched"], [150])
        self.assertEqual(
            dispatches,
            [{"ref": "main", "inputs": {"pr_number": "150", "expected_head_sha": SHA_A, "verifier_ref": new_v}}],
        )
        reasons = {d["pr_number"]: d.get("reason") for d in res["decisions"]}
        self.assertEqual(reasons[151], "already_rejected_for_head")

    def test_paginates_open_prs_across_multiple_pages(self) -> None:
        def fake_http(method: str, url: str, _token: str, payload=None):
            if method == "GET" and "&page=1" in url and "/pulls?" in url:
                # 100 draft PRs on page 1 -> forces fetch of page 2.
                return 200, [_pr(i, SHA_A, draft=True) for i in range(1, 101)]
            if method == "GET" and "&page=2" in url and "/pulls?" in url:
                return 200, [_pr(250, SHA_B)]
            if method == "GET" and f"/workflows/{sweep.VERIFY_WORKFLOW_FILE}/runs" in url:
                return 200, {"workflow_runs": []}
            if url.endswith("/pulls/250/files?per_page=100"):
                return 200, [{"filename": "submissions/C05/v1/x/candidate.sbean"}]
            if f"/commits/{SHA_B}/check-runs" in url:
                return 200, {"check_runs": [_check("success")]}
            if url.endswith("/issues/250/comments?per_page=100"):
                return 200, []
            if method == "POST" and url.endswith("/dispatches"):
                return 204, None
            raise AssertionError(f"Unexpected HTTP {method} {url}")

        res = sweep.sweep_open_prs(token="tok-secret", http_fn=fake_http)
        self.assertEqual(res["open_pr_count"], 101)
        self.assertEqual(res["dispatched"], [250])

    def test_screen_workflow_runs_and_reordering_slash_github_token_calls(self) -> None:
        sha_run = "1" * 40
        sha_max = "2" * 40
        sha_rej = "3" * 40
        sha_ok = "4" * 40
        sha_old = "5" * 40
        seen_gh_tok_urls: list[str] = []
        dispatches: list[dict] = []

        def fake_http(method: str, url: str, used_token: str, payload=None):
            if used_token == "gh-token-small-quota":
                seen_gh_tok_urls.append(url)
            if method == "GET" and "/pulls?state=open" in url:
                return 200, [
                    _pr(10, sha_run),
                    _pr(11, sha_max),
                    _pr(12, sha_rej),
                    _pr(13, sha_ok),
                    _pr(14, sha_old),
                    _pr(15, sha_old),
                ]
            if method == "GET" and f"/workflows/{sweep.VERIFY_WORKFLOW_FILE}/runs" in url:
                return 200, {
                    "workflow_runs": [
                        {"head_sha": sha_run, "status": "in_progress", "pull_requests": [{"number": 10}]},
                        {"head_sha": sha_max, "display_title": f"Verify PR #11 ({sha_max})", "status": "completed", "conclusion": "failure"},
                        {"head_sha": sha_max, "display_title": f"Verify PR #11 ({sha_max})", "status": "completed", "conclusion": "failure"},
                    ]
                }
            if method == "GET" and f"/workflows/{sweep.SCREEN_WORKFLOW_FILE}/runs" in url:
                return 200, {
                    "workflow_runs": [
                        {"id": 101, "event": "pull_request", "head_sha": sha_ok, "status": "completed", "conclusion": "success", "updated_at": "2026-12-29T17:00:00Z"},
                        {"id": 100, "event": "pull_request", "head_sha": sha_ok, "status": "completed", "conclusion": "failure", "updated_at": "2026-12-29T16:50:00Z"},
                    ]
                }
            if "/files?" in url:
                return 200, [{"filename": "submissions/O02/v1/x/candidate.sbean"}]
            if url.endswith("/issues/12/comments?per_page=100"):
                return 200, [{
                    "user": {"login": "github-actions[bot]"},
                    "body": (
                        "### Race to Zero Automated Verification Summary\n"
                        f"- PR head SHA: `{sha_rej}`\n"
                        "- Accepted by Lean 4.14.0: `false`\n"
                    ),
                }]
            if "/comments?" in url:
                return 200, []
            if f"/commits/{sha_old}/check-runs" in url:
                self.assertEqual(used_token, "gh-token-small-quota")
                return 200, {"check_runs": [_check("success")]}
            if method == "POST" and url.endswith("/dispatches"):
                self.assertEqual(used_token, "app-token-5000")
                dispatches.append(payload)
                return 204, None
            raise AssertionError(f"Unexpected HTTP {method} {url}")

        res = sweep.sweep_open_prs(
            token="gh-token-small-quota",
            dispatch_token="app-token-5000",
            max_retries=2,
            use_screen_workflow_runs=True,
            http_fn=fake_http,
        )
        # Only 1 fallback check-runs call (for sha_old, cached across PR #14 and #15); 0 for PR #10-#13!
        self.assertEqual(
            seen_gh_tok_urls,
            [f"https://api.github.com/repos/{sweep.DEFAULT_REPO}/commits/{sha_old}/check-runs?per_page=100"],
        )
        # PR #13 and #14 dispatched; #15 skipped as duplicate head of #14.
        self.assertEqual(res["dispatched"], [13, 14])
        self.assertEqual(len(dispatches), 2)
        reasons = {d["pr_number"]: d.get("reason") for d in res["decisions"]}
        self.assertEqual(reasons[10], "already_running")
        self.assertEqual(reasons[11], "max_retries_reached")
        self.assertEqual(reasons[12], "already_rejected_for_head")
        self.assertEqual(reasons[15], f"duplicate_head_of_pr_14")

    def test_trusted_base_screen_and_fair_round_robin_and_pipeline_states(self) -> None:
        sha_c = "c" * 40
        sha_d = "d" * 40
        sha_e = "e" * 40
        sha_f = "f" * 40
        dispatched_order: list[int] = []

        def fake_pr(num: int, sha: str, author: str) -> dict:
            return {
                "number": num,
                "draft": False,
                "user": {"login": author},
                "head": {"sha": sha},
                "base": {"ref": "main"},
            }

        def fake_http(method: str, url: str, _token: str, payload=None):
            if method == "GET" and "/pulls?state=open" in url:
                return 200, [
                    fake_pr(1, SHA_A, "Chokyotager"),
                    fake_pr(2, SHA_B, "Chokyotager"),
                    fake_pr(3, sha_c, "riatzukiza"),
                    fake_pr(4, sha_d, "thy-xin"),
                    fake_pr(5, sha_e, "alice"),
                    fake_pr(6, sha_f, "bob"),
                ]
            if method == "GET" and f"/workflows/{sweep.VERIFY_WORKFLOW_FILE}/runs" in url:
                return 200, {"workflow_runs": []}
            if "/files?" in url:
                return 200, [{"filename": "submissions/ML016/v1/x/candidate.sbean"}]
            if "/comments?" in url:
                return 200, []
            if "/check-runs?" in url:
                # Simulate GitHub fork action_required (no successful check-run).
                return 200, {"check_runs": []}
            if method == "POST" and url.endswith("/dispatches"):
                dispatched_order.append(int(payload["inputs"]["pr_number"]))
                return 204, None
            raise AssertionError(f"Unexpected HTTP {method} {url}")

        import urllib.error

        def fake_trusted_screen(_repo: str, pr_number: int, _head: str, _tok: str) -> tuple[bool, list[str]]:
            if pr_number == 5:
                return False, ["metadata.json: missing authorship_mode"]
            if pr_number == 6:
                raise urllib.error.HTTPError("https://api.github.com/test", 403, "rate limit", {}, None)
            return True, []

        res = sweep.sweep_open_prs(
            token="gh-tok",
            dispatch_token="app-tok",
            trusted_base_screen=True,
            trusted_screen_fn=fake_trusted_screen,
            http_fn=fake_http,
        )
        # External contributors rotate round-robin ahead of founder (chokyotager): riatzukiza(3), thy-xin(4), chokyotager(1,2).
        self.assertEqual(dispatched_order, [3, 4, 1, 2])
        by_pr = {d["pr_number"]: d for d in res["decisions"]}
        self.assertEqual(by_pr[3]["screen_source"], "trusted_base_api_screen")
        self.assertEqual(by_pr[3]["pipeline_state"], "AWAITING_VERIFICATION")
        self.assertEqual(by_pr[5]["pipeline_state"], "REJECTED")
        self.assertEqual(by_pr[6]["pipeline_state"], "BLOCKED_INFRASTRUCTURE")
        for d in res["decisions"]:
            self.assertIn(d["pipeline_state"], sweep.PIPELINE_STATES)

    def test_workflow_trigger_safety(self) -> None:
        vp = (REPO_ROOT / ".github" / "workflows" / "verify-and-publish.yml").read_text(encoding="utf-8")
        self.assertIn("run-name:", vp)
        self.assertIn("expected_head_sha", vp)
        self.assertIn("GH_TOKEN: ${{ steps.reviewer_token.outputs.token || secrets.GITHUB_TOKEN }}", vp)
        wf = (REPO_ROOT / ".github" / "workflows" / "sweep-open-prs.yml").read_text(encoding="utf-8")
        active = "\n".join(ln for ln in wf.splitlines() if not ln.lstrip().startswith("#"))
        self.assertIn("schedule:", active)
        self.assertIn('cron: "5,35 * * * *"', active)
        self.assertIn("--use-screen-runs", active)
        self.assertIn("--queue-branch publish-queue-state", active)
        # Live race-to-zero-publisher App lacks checks:read; never request it or token minting HTTP 422s.
        self.assertNotIn("permission-checks:", active)
        self.assertNotIn("pull_request_target", active)
        self.assertNotIn("issue_comment", active)
        self.assertNotIn("discussion_comment", active)
        self.assertIn("RTZ_RSI_ALPHA_ENABLED", active)
        self.assertIn("--rsi-alpha-enabled", active)
        self.assertIn("--max-opt-dispatches 3", active)
        self.assertIn("--max-opt-retries 2", active)

        ev = (REPO_ROOT / ".github" / "workflows" / "evaluate-optimiser.yml").read_text(encoding="utf-8")
        ev_active = "\n".join(ln for ln in ev.splitlines() if not ln.lstrip().startswith("#"))
        self.assertIn("run-name:", ev_active)
        self.assertIn("resolve_workflow_run_pr_or_merged_skip", ev_active)
        self.assertIn("fetch_paginated_open_prs", ev_active)
        self.assertIn("809c73022dfbda5dc7c6c6908cb838d59cbbace61c02f4e6b5cbf0b3c456ca03", ev_active)
        self.assertIn("[A-Za-z0-9][A-Za-z0-9._-]{2,63}", ev_active)
        self.assertNotIn("pull_request_target", ev_active)
        self.assertNotIn("--admin", ev_active)

    def test_opt_stalled_fork_pr_dispatched_when_rsi_alpha_enabled_and_alg_unchanged(self) -> None:
        sha_alg = "1" * 40
        sha_opt = "2" * 40
        opt_vref = "6ee512da27711cad0b50c3b78d8841445bc1ba9c"
        verify_dispatches: list[dict] = []
        opt_dispatches: list[dict] = []

        def fake_pr(num: int, sha: str, author: str) -> dict:
            return {
                "number": num,
                "draft": False,
                "user": {"login": author},
                "head": {"sha": sha},
                "base": {"ref": "main"},
            }

        def fake_http(method: str, url: str, _token: str, payload=None):
            if method == "GET" and "/pulls?state=open" in url:
                return 200, [
                    fake_pr(301, sha_alg, "ext-alg"),
                    fake_pr(302, sha_opt, "ext-opt-fork"),
                ]
            if method == "GET" and f"/workflows/{sweep.VERIFY_WORKFLOW_FILE}/runs" in url:
                return 200, {"workflow_runs": []}
            if method == "GET" and f"/workflows/{sweep.EVAL_OPT_WORKFLOW_FILE}/runs" in url:
                return 200, {
                    "workflow_runs": [
                        {
                            "event": "workflow_dispatch",
                            "head_sha": sha_opt,
                            "display_title": f"Evaluate OPT PR #302 ({sha_opt})",
                            "status": "completed",
                            "conclusion": "cancelled",
                        }
                    ]
                }
            if url.endswith("/pulls/301/files?per_page=100"):
                return 200, [{"filename": "submissions/CL13/v1/alg-sub-001/candidate.sbean"}]
            if url.endswith("/pulls/302/files?per_page=100"):
                return 200, [
                    {"filename": "submissions/OPT-02/v1/ForkOpt-001/candidate.sbean"},
                    {"filename": "submissions/OPT-02/v1/ForkOpt-001/metadata.json"},
                ]
            if "/comments?" in url:
                return 200, []
            if "/check-runs?" in url:
                return 200, {"check_runs": []}
            if method == "POST" and url.endswith(f"/workflows/{sweep.VERIFY_WORKFLOW_FILE}/dispatches"):
                verify_dispatches.append(payload)
                return 204, None
            if method == "POST" and url.endswith(f"/workflows/{sweep.EVAL_OPT_WORKFLOW_FILE}/dispatches"):
                opt_dispatches.append(payload)
                return 204, None
            raise AssertionError(f"Unexpected HTTP {method} {url}")

        res = sweep.sweep_open_prs(
            token="gh-tok",
            dispatch_token="app-tok",
            rsi_alpha_enabled=True,
            current_opt_verifier_ref=opt_vref,
            trusted_base_screen=True,
            trusted_screen_fn=lambda _r, _n, _h, _t: (True, []),
            http_fn=fake_http,
        )
        self.assertEqual(res["dispatched"], [301])
        self.assertEqual(res["opt_dispatched"], [302])
        self.assertEqual(res["total_dispatched_count"], 2)
        self.assertEqual(res["cancelled_runs_excluded"], 1)
        self.assertEqual(
            verify_dispatches,
            [{"ref": "main", "inputs": {"pr_number": "301", "expected_head_sha": sha_alg}}],
        )
        self.assertEqual(
            opt_dispatches,
            [{"ref": "main", "inputs": {"pr_number": "302", "expected_head_sha": sha_opt, "verifier_ref": opt_vref}}],
        )
        by_pr = {d["pr_number"]: d for d in res["decisions"]}
        self.assertEqual(by_pr[302]["track"], "optimiser")
        self.assertEqual(by_pr[302]["target_workflow"], sweep.EVAL_OPT_WORKFLOW_FILE)
        self.assertEqual(by_pr[302]["screen_source"], "trusted_base_api_screen")

    def test_opt_active_evaluated_mixed_and_retry_cap_fail_closed(self) -> None:
        sha_run = "1" * 40
        sha_ok = "2" * 40
        sha_cmt = "3" * 40
        sha_spoof = "4" * 40
        sha_retry = "5" * 40
        sha_cap = "6" * 40
        sha_mix = "7" * 40
        opt_dispatches: list[dict] = []

        def fake_http(method: str, url: str, _token: str, payload=None):
            if method == "GET" and "/pulls?state=open" in url:
                return 200, [
                    _pr(401, sha_run),
                    _pr(402, sha_ok),
                    _pr(403, sha_cmt),
                    _pr(404, sha_spoof),
                    _pr(405, sha_retry),
                    _pr(406, sha_cap),
                    _pr(407, sha_mix),
                    _pr(408, "8" * 40),
                ]
            if method == "GET" and f"/workflows/{sweep.VERIFY_WORKFLOW_FILE}/runs" in url:
                return 200, {"workflow_runs": []}
            if method == "GET" and f"/workflows/{sweep.EVAL_OPT_WORKFLOW_FILE}/runs" in url:
                return 200, {
                    "workflow_runs": [
                        {"head_sha": sha_run, "status": "in_progress", "pull_requests": [{"number": 401}]},
                        {"event": "workflow_dispatch", "head_sha": sha_ok, "display_title": f"Evaluate OPT PR #402 ({sha_ok})", "status": "completed", "conclusion": "success"},
                        {"event": "workflow_dispatch", "head_sha": sha_retry, "display_title": f"Evaluate OPT PR #405 ({sha_retry})", "status": "completed", "conclusion": "failure"},
                        {"event": "workflow_dispatch", "head_sha": sha_retry, "display_title": f"Evaluate OPT PR #405 ({sha_retry})", "status": "completed", "conclusion": "failure"},
                    ]
                }
            if url.endswith("/pulls/407/files?per_page=100"):
                return 200, [
                    {"filename": "submissions/OPT-01/v1/mixed-001/candidate.sbean"},
                    {"filename": "scripts/sweep_open_prs.py"},
                ]
            if url.endswith("/pulls/408/files?per_page=100"):
                return 200, [{"filename": "submissions/OPT-01/v1/old-obean/candidate.obean"}]
            if "/files?" in url:
                return 200, [{"filename": "submissions/OPT-03/v1/opt-sub-001/candidate.sbean"}]
            if url.endswith("/issues/403/comments?per_page=100"):
                return 200, [{
                    "user": {"login": "github-actions[bot]"},
                    "body": f"{sweep.OPT_SUMMARY_MARKER}\n- PR head SHA: `{sha_cmt}`\n",
                }]
            if url.endswith("/issues/404/comments?per_page=100"):
                # Spoofed non-bot summary comment MUST NOT suppress legitimate dispatch.
                return 200, [{
                    "user": {"login": "random-attacker"},
                    "body": f"{sweep.OPT_SUMMARY_MARKER}\n- PR head SHA: `{sha_spoof}`\n",
                }]
            if "/comments?" in url:
                return 200, []
            if "/check-runs?" in url:
                return 200, {"check_runs": [_check("success")]}
            if method == "POST" and url.endswith(f"/workflows/{sweep.EVAL_OPT_WORKFLOW_FILE}/dispatches"):
                opt_dispatches.append(payload)
                return 204, None
            raise AssertionError(f"Unexpected HTTP {method} {url}")

        res = sweep.sweep_open_prs(
            token="gh-tok",
            dispatch_token="app-tok",
            rsi_alpha_enabled=True,
            max_opt_dispatches=1,
            max_opt_retries=2,
            http_fn=fake_http,
        )
        self.assertEqual(res["dispatched"], [])
        self.assertEqual(res["opt_dispatched"], [404])
        self.assertEqual(len(opt_dispatches), 1)
        by_pr = {d["pr_number"]: d for d in res["decisions"]}
        self.assertEqual(by_pr[401]["reason"], "opt_already_running")
        self.assertEqual(by_pr[402]["reason"], "opt_already_evaluated_for_head")
        self.assertEqual(by_pr[403]["reason"], "opt_already_evaluated_for_head")
        self.assertEqual(by_pr[405]["reason"], "opt_max_retries_reached")
        self.assertEqual(by_pr[406]["reason"], "max_opt_dispatches_reached")
        self.assertEqual(by_pr[407]["pipeline_state"], "REQUIRES_HUMAN_SECURITY_REVIEW")
        self.assertEqual(by_pr[408]["pipeline_state"], "REQUIRES_HUMAN_SECURITY_REVIEW")
        self.assertEqual(res["by_state"]["opt_evaluated"], 2)

    def test_opt_disabled_skips_explicitly_without_extra_calls_or_alg_interference(self) -> None:
        seen_urls: list[str] = []
        verify_dispatches: list[dict] = []

        def fake_http(method: str, url: str, _token: str, payload=None):
            seen_urls.append(url)
            if method == "GET" and "/pulls?state=open" in url:
                return 200, [_pr(501, SHA_A), _pr(502, SHA_B)]
            if method == "GET" and f"/workflows/{sweep.VERIFY_WORKFLOW_FILE}/runs" in url:
                return 200, {"workflow_runs": []}
            if url.endswith("/pulls/501/files?per_page=100"):
                return 200, [{"filename": "submissions/O02/v1/alg-ok/candidate.sbean"}]
            if url.endswith("/pulls/502/files?per_page=100"):
                return 200, [{"filename": "submissions/OPT-01/v1/opt-wait/candidate.sbean"}]
            if url.endswith("/issues/501/comments?per_page=100"):
                return 200, []
            if f"/commits/{SHA_A}/check-runs" in url:
                return 200, {"check_runs": [_check("success")]}
            if method == "POST" and url.endswith(f"/workflows/{sweep.VERIFY_WORKFLOW_FILE}/dispatches"):
                verify_dispatches.append(payload)
                return 204, None
            raise AssertionError(f"Unexpected HTTP {method} {url}")

        res = sweep.sweep_open_prs(
            token="gh-tok",
            dispatch_token="app-tok",
            rsi_alpha_enabled=False,
            http_fn=fake_http,
        )
        self.assertFalse(res["rsi_alpha_enabled"])
        self.assertEqual(res["dispatched"], [501])
        self.assertEqual(res["opt_dispatched"], [])
        self.assertEqual(len(verify_dispatches), 1)
        self.assertFalse(any(sweep.EVAL_OPT_WORKFLOW_FILE in u for u in seen_urls))
        by_pr = {d["pr_number"]: d for d in res["decisions"]}
        self.assertEqual(by_pr[502]["track"], "optimiser")
        self.assertEqual(by_pr[502]["action"], "skip")
        self.assertEqual(by_pr[502]["reason"], "rsi_alpha_disabled")
        self.assertEqual(res["by_state"]["rsi_alpha_disabled"], 1)


if __name__ == "__main__":
    unittest.main()
