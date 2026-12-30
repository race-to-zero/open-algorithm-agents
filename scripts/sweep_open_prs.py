#!/usr/bin/env python3
# Copyright 2026 Race to Zero contributors
# SPDX-License-Identifier: Apache-2.0
"""Self-healing GitHub Actions sweeper for stalled data-only submission PRs.

Pure Python 3.12+ stdlib. Runs on a schedule (`*/15 * * * *`) or manual
`workflow_dispatch` on trusted `main` (NEVER checks out PR code).

For every open, non-draft PR targeting `main`:
1. Verifies every changed file is strictly under `submissions/` (never touches
   engineering, workflow, policy, or mixed PRs).
2. Requires the read-only screening check-run
   `"Screen submission PR (read-only, no PR checkout)"` on `head.sha` to have
   completed with `conclusion == "success"`.
3. Skips PRs with an active (`queued` / `in_progress`) `verify-and-publish.yml`
   run matching the PR head SHA.
4. Skips PRs that already received an automated verification summary comment
   for the exact `head.sha` recording rejection (`Accepted by Lean 4.14.0: false`
   or `not merged (gate predicates not met)`), so rejected PRs do not spin
   until the contributor pushes a new commit.
5. Caps retries at `--max-retries` (default 3) per `head.sha`.
6. Dispatches `verify-and-publish.yml` on `main` with `{"pr_number": "<N>"}`.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
from typing import Any, Callable, Mapping, Sequence
import urllib.error
import urllib.request

DEFAULT_REPO = "race-to-zero/open-algorithm-agents"
REQUIRED_SCREEN_CHECK = "Screen submission PR (read-only, no PR checkout)"
SCREEN_WORKFLOW_FILE = "screen-submission.yml"
VERIFY_WORKFLOW_FILE = "verify-and-publish.yml"
EVAL_OPT_WORKFLOW_FILE = "evaluate-optimiser.yml"
DEFAULT_VERIFY_WORKFLOW_PATH = Path(__file__).resolve().parents[1] / ".github" / "workflows" / VERIFY_WORKFLOW_FILE
DEFAULT_EVAL_OPT_WORKFLOW_PATH = Path(__file__).resolve().parents[1] / ".github" / "workflows" / EVAL_OPT_WORKFLOW_FILE
OPT_SUMMARY_MARKER = "### RSI@home Alpha-r3 Empirical Evaluation Summary"
OPT_DEFAULT_MAX_DISPATCHES = 3
OPT_DEFAULT_MAX_RETRIES = 2
_OPT_SUBMISSION_PATH_RE = re.compile(
    r"^submissions/OPT-0[1-5]/v1/[A-Za-z0-9][A-Za-z0-9._-]{2,63}/(candidate\.sbean|metadata\.json|notes\.md)$"
)
PIPELINE_STATES: tuple[str, ...] = (
    "AWAITING_SCREENING",
    "AWAITING_VERIFICATION",
    "VERIFIED",
    "AWAITING_MERGE",
    "MERGED_PENDING_PUBLICATION",
    "PUBLISHED",
    "SUPERSEDED",
    "DUPLICATE",
    "REJECTED",
    "BLOCKED_INFRASTRUCTURE",
    "REQUIRES_HUMAN_SECURITY_REVIEW",
)
_SHA40_RE = re.compile(r"^[0-9a-f]{40}$")
_REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_VERIFIER_REF_DEFAULT_RE = re.compile(r'verifier_ref:[\s\S]{0,240}?default:\s*"([0-9a-f]{40})"')


def _detect_pinned_verifier_ref(workflow_path: Path | None = DEFAULT_VERIFY_WORKFLOW_PATH) -> str | None:
    if workflow_path is None or not workflow_path.is_file():
        return None
    text = workflow_path.read_text(encoding="utf-8")
    m = _VERIFIER_REF_DEFAULT_RE.search(text)
    return m.group(1).lower() if m else None


def _redact(text: str, secrets: Sequence[str]) -> str:
    out = text
    for sec in secrets:
        if sec:
            out = out.replace(sec, "[REDACTED]")
    return out


def _http_json(
    method: str,
    url: str,
    token: str,
    payload: Mapping[str, Any] | None = None,
) -> tuple[int, Any]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "rtz-sweep-open-prs/1.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, (json.loads(raw) if raw.strip() else None)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:400]
        raise RuntimeError(f"GitHub API {method} {url} failed: HTTP {exc.code}: {body}") from exc


def _is_submissions_only_files(files: Sequence[Mapping[str, Any]]) -> tuple[bool, str]:
    if not files:
        return False, "no_changed_files"
    for entry in files:
        filename = str(entry.get("filename") or "")
        prev = entry.get("previous_filename")
        if prev is not None:
            return False, f"rename_disallowed:{prev}->{filename}"
        if not filename.startswith("submissions/") or ".." in filename.split("/"):
            return False, f"non_submission_path:{filename}"
        if filename.startswith("submissions/OPT-"):
            return False, f"optimiser_track_separate_lane:{filename}"
    return True, "ok"


def _classify_opt_submission_files(files: Sequence[Mapping[str, Any]]) -> tuple[str, str]:
    """Classify whether a PR is a strict, data-only RSI@home Alpha OPT-01..OPT-05 submission.

    Returns ``("not_opt", "")``, ``("opt_valid", sub_dir)``, or ``("opt_invalid", reason)``.
    Mixed paths, renames, path traversal, legacy ``.obean``, multiple submission dirs,
    non-v1 paths, and truncated file lists (>=100) fail closed as ``"opt_invalid"``.
    """
    if not files:
        return "not_opt", ""
    saw_opt = any(str(e.get("filename") or "").startswith("submissions/OPT-") for e in files)
    if not saw_opt:
        return "not_opt", ""
    if len(files) >= 100:
        return "opt_invalid", "too_many_changed_files"
    sub_dirs: set[str] = set()
    for entry in files:
        filename = str(entry.get("filename") or "")
        prev = entry.get("previous_filename")
        if prev is not None:
            return "opt_invalid", f"rename_disallowed:{prev}->{filename}"
        if ".." in filename.split("/"):
            return "opt_invalid", f"path_traversal:{filename}"
        if not _OPT_SUBMISSION_PATH_RE.fullmatch(filename):
            return "opt_invalid", f"invalid_or_mixed_optimiser_path:{filename}"
        sub_dirs.add(filename.rsplit("/", 1)[0])
    if len(sub_dirs) != 1:
        return "opt_invalid", f"multiple_optimiser_dirs:{len(sub_dirs)}"
    return "opt_valid", next(iter(sub_dirs))


def _already_evaluated_opt_for_head(
    comments: Sequence[Mapping[str, Any]],
    head_sha: str,
) -> bool:
    """Return True if a trusted bot already posted an empirical evaluation summary for `head_sha`.

    Conservative scientific-integrity invariant: once an exact `head_sha` has completed
    an empirical evaluation (accepted, archived_inconclusive, or rejected), the sweeper
    MUST NOT auto-re-evaluate it (preventing retries from becoming statistical selection).
    """
    head_marker = f"- PR head SHA: `{head_sha}`"
    for comment in comments:
        user = comment.get("user") or {}
        login = str(user.get("login") or "").strip().lower() if isinstance(user, Mapping) else ""
        if login not in _TRUSTED_BOT_LOGINS:
            continue
        body = str(comment.get("body") or "")
        if OPT_SUMMARY_MARKER not in body:
            continue
        if head_marker in body:
            return True
    return False


def _opt_run_succeeded_for_head(runs: Sequence[Mapping[str, Any]], head_sha: str) -> bool:
    return any(
        str(r.get("status") or "").lower() == "completed"
        and str(r.get("conclusion") or "").lower() == "success"
        and (
            head_sha in str(r.get("display_title") or "").lower()
            or (
                str(r.get("event") or "").lower() != "workflow_dispatch"
                and str(r.get("head_sha") or "").lower() == head_sha
            )
        )
        for r in runs
    )


def _screen_check_passed(check_runs: Sequence[Mapping[str, Any]]) -> bool:
    matches = [
        run for run in check_runs if str(run.get("name") or "") == REQUIRED_SCREEN_CHECK
    ]
    if not matches:
        return False
    # Use the latest matching check run if re-run.
    latest = max(matches, key=lambda r: str(r.get("started_at") or r.get("completed_at") or ""))
    return (
        str(latest.get("status") or "").lower() == "completed"
        and str(latest.get("conclusion") or "").lower() == "success"
    )


_TRUSTED_BOT_LOGINS = frozenset({"github-actions[bot]", "race-to-zero-publisher[bot]"})


def _already_rejected_for_head(
    comments: Sequence[Mapping[str, Any]],
    head_sha: str,
    *,
    current_verifier_ref: str | None = None,
) -> bool:
    head_marker = f"- PR head SHA: `{head_sha}`"
    verifier_marker = f"- Verifier commit: `{current_verifier_ref.lower()}`" if current_verifier_ref else None
    for comment in comments:
        user = comment.get("user") or {}
        login = str(user.get("login") or "").strip().lower() if isinstance(user, Mapping) else ""
        if login not in _TRUSTED_BOT_LOGINS:
            continue
        body = str(comment.get("body") or "")
        if "### Race to Zero Automated Verification Summary" not in body:
            continue
        if head_marker not in body:
            continue
        # Only treat a rejection as final if it was produced by the currently pinned verifier.
        if verifier_marker is not None and verifier_marker not in body:
            continue
        body_low = body.lower()
        if (
            "accepted by lean 4.14.0: `false`" in body_low
            or "not merged (gate predicates not met)" in body_low
        ):
            return True
    return False


def _matching_verify_runs(
    workflow_runs: Sequence[Mapping[str, Any]],
    *,
    pr_number: int,
    head_sha: str,
) -> list[Mapping[str, Any]]:
    matched: list[Mapping[str, Any]] = []
    for run in workflow_runs:
        run_head = str(run.get("head_sha") or "").lower()
        title = str(run.get("display_title") or "")
        title_low = title.lower()
        prs = run.get("pull_requests") or []
        pr_nums = {
            int(p["number"])
            for p in prs
            if isinstance(p, Mapping) and isinstance(p.get("number"), int)
        }
        if str(run.get("event") or "").lower() == "workflow_dispatch":
            if head_sha in title_low or pr_number in pr_nums or re.search(rf"\bPR\s*#{pr_number}\b", title, re.IGNORECASE):
                matched.append(run)
            continue
        if (
            run_head == head_sha
            or head_sha in title_low
            or pr_number in pr_nums
            or re.search(rf"\bPR\s*#{pr_number}\b", title, re.IGNORECASE)
        ):
            matched.append(run)
    return matched


def _verify_run_active(runs: Sequence[Mapping[str, Any]]) -> bool:
    return any(
        str(r.get("status") or "").lower() in {"queued", "in_progress", "waiting", "pending", "requested"}
        for r in runs
    )


def _classify_and_prioritize_decision(
    *,
    pr_number: int,
    head_sha: str,
    meta: Mapping[str, Any] | None,
    live_incumbents: Mapping[tuple[str, int, str | None], int] | None,
    seen_candidates: dict[tuple[str, int, str | None, str], int],
    seen_heads: dict[str, int],
) -> tuple[str | None, str | None, dict[str, Any]]:
    """Classify duplicate or incumbent-superseded PRs without bypassing verification."""
    extra: dict[str, Any] = {}
    if meta and isinstance(meta, Mapping):
        rid = str(meta.get("race_id") or "").strip()
        sver_raw = meta.get("spec_version")
        sver = sver_raw if isinstance(sver_raw, int) and not isinstance(sver_raw, bool) else None
        cid_raw = meta.get("case_id")
        cid = None if cid_raw is None else str(cid_raw).strip()
        csha = str(meta.get("canonical_sbean_sha256") or "").strip().lower()
        cost_raw = meta.get("claimed_cost")
        cost = cost_raw if isinstance(cost_raw, int) and not isinstance(cost_raw, bool) else None
        if rid and sver is not None and cost is not None and live_incumbents is not None:
            inc = live_incumbents.get((rid, sver, cid))
            if inc is not None and cost >= inc:
                extra["live_incumbent_cost"] = inc
                extra["claimed_cost"] = cost
                return "superseded_by_live_incumbent", f"superseded_by_incumbent:{cost}>={inc}", extra
        if rid and sver is not None and csha:
            ckey = (rid, sver, cid, csha)
            if ckey in seen_candidates:
                extra["earlier_pr_number"] = seen_candidates[ckey]
                return "duplicate_of_earlier_pr", f"duplicate_of_pr_{seen_candidates[ckey]}", extra
            seen_candidates[ckey] = pr_number
    if head_sha in seen_heads:
        extra["earlier_pr_number"] = seen_heads[head_sha]
        return "duplicate_of_earlier_pr", f"duplicate_head_of_pr_{seen_heads[head_sha]}", extra
    seen_heads[head_sha] = pr_number
    return None, None, extra


def _screen_passed_from_workflow_runs(
    screen_runs: Sequence[Mapping[str, Any]],
    head_sha: str,
) -> bool | None:
    """Return True/False if a pull_request screen-submission.yml run exists for `head_sha`, else None."""
    matches = [
        run
        for run in screen_runs
        if isinstance(run, Mapping)
        and str(run.get("event") or "").lower() == "pull_request"
        and str(run.get("head_sha") or "").strip().lower() == head_sha
    ]
    if not matches:
        return None
    latest = max(
        matches,
        key=lambda r: (
            str(r.get("updated_at") or r.get("created_at") or ""),
            int(r["id"]) if isinstance(r.get("id"), int) and not isinstance(r.get("id"), bool) else 0,
        ),
    )
    return (
        str(latest.get("status") or "").lower() == "completed"
        and str(latest.get("conclusion") or "").lower() == "success"
    )


def _fair_round_robin_order(candidates: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Order eligible PRs round-robin by operator, prioritizing external contributors first."""
    buckets: dict[str, list[dict[str, Any]]] = {}
    for raw in candidates:
        item = dict(raw)
        author = str(item.get("author_login") or "unknown").strip().lower()
        buckets.setdefault(author, []).append(item)
    for rows in buckets.values():
        rows.sort(key=lambda x: (int(x.get("prior_attempts") or 0), int(x["pr_number"])))
    # External/non-founder contributors rotate ahead of founder to prevent starvation.
    author_order = sorted(buckets.keys(), key=lambda a: (1 if a == "chokyotager" else 0, a))
    ordered: list[dict[str, Any]] = []
    idx = 0
    while True:
        added = False
        for au in author_order:
            rows = buckets[au]
            if idx < len(rows):
                ordered.append(rows[idx])
                added = True
        if not added:
            break
        idx += 1
    return ordered


def _is_infra_http_error(exc: BaseException) -> bool:
    if isinstance(exc, urllib.error.HTTPError) and exc.code in {403, 429, 500, 502, 503, 504}:
        return True
    msg = str(exc)
    return bool(
        re.search(r"\bHTTP(?:\s+Error)?\s+(?:403|429|500|502|503|504)\b", msg, re.IGNORECASE)
        or "timed out" in msg.lower()
    )


def _default_trusted_base_screen(repo: str, pr_number: int, head_sha: str, token: str) -> tuple[bool, list[str]]:
    """Read-only REST API screening at immutable head SHA (zero PR checkout, zero code exec)."""
    import screen_submission  # local trusted scripts/ dir

    res, _ctx = screen_submission.fetch_and_screen_pr_api(
        repo,
        int(pr_number),
        token,
        expected_head_sha=head_sha,
    )
    return bool(res.ok), list(res.errors)


def _load_live_incumbents_from_ledger(ledger_path: Path) -> dict[tuple[str, int, str | None], int]:
    """Build active minimum work_cost map per (race_id, spec_version, case_id) from ledger."""
    incumbents: dict[tuple[str, int, str | None], int] = {}
    revoked: set[str] = set()
    events: list[dict[str, Any]] = []
    if not ledger_path.is_file() or ledger_path.stat().st_size == 0:
        return incumbents
    for raw_line in ledger_path.read_text(encoding="utf-8").splitlines():
        if not raw_line.strip():
            continue
        try:
            ev = json.loads(raw_line)
        except json.JSONDecodeError:
            continue
        if isinstance(ev, dict):
            events.append(ev)
            if ev.get("type") in ("entry_withdrawn", "entry_suspended", "entry_reversed", "entry_rejected"):
                eid = ev.get("entry_id") or ev.get("target_entry_id")
                if isinstance(eid, str) and eid:
                    revoked.add(eid)
    for ev in events:
        if ev.get("type") != "plan_evaluated":
            continue
        eid = ev.get("entry_id")
        if isinstance(eid, str) and eid in revoked:
            continue
        rid = str(ev.get("race_id") or "").strip()
        sver = ev.get("spec_version")
        cost = ev.get("work_cost")
        if not rid or isinstance(sver, bool) or not isinstance(sver, int) or isinstance(cost, bool) or not isinstance(cost, int):
            continue
        cid_raw = ev.get("case_id")
        cid = str(cid_raw).strip() if isinstance(cid_raw, str) and cid_raw.strip() else None
        key = (rid, sver, cid)
        prev = incumbents.get(key)
        if prev is None or cost < prev:
            incumbents[key] = cost
    return incumbents


def _load_queued_pending_map(repo: str, branch: str, token: str) -> dict[int, str]:
    """Return `{pr_number: head_sha}` for tickets currently pending in `publish-queue-state`."""
    import publish_queue as pq  # local trusted scripts/ dir

    mapping: dict[int, str] = {}
    if not branch:
        return mapping
    safe_b = pq._safe_branch(branch)
    remote_url = f"https://github.com/{repo}.git"
    env = pq._git_env_with_token(token)
    import tempfile

    with tempfile.TemporaryDirectory(prefix="rtz_swp_q_") as tmp:
        work = Path(tmp)
        pq._git(["init", "-b", safe_b], cwd=work, env=env)
        ls = pq._git(["ls-remote", "--exit-code", "--heads", remote_url, safe_b], cwd=work, env=env, check=False)
        if ls.returncode != 0:
            return mapping
        pq._git(["fetch", "--depth=1", remote_url, f"refs/heads/{safe_b}"], cwd=work, env=env)
        pq._git(["checkout", "-B", safe_b, "FETCH_HEAD"], cwd=work, env=env)
        pending, _ = pq.load_queue_dir(work)
        for t in pending:
            pn = t.get("pr_number")
            hs = str(t.get("pr_head_sha") or "").strip().lower()
            if isinstance(pn, int) and not isinstance(pn, bool) and pn > 0 and _SHA40_RE.fullmatch(hs):
                mapping[pn] = hs
    return mapping


def _partition_head_attempts(
    matched_runs: Sequence[Mapping[str, Any]],
    head_sha: str,
) -> tuple[list[Mapping[str, Any]], list[Mapping[str, Any]], list[Mapping[str, Any]]]:
    """Partition matched runs for `head_sha` into (all, scientific, cancelled).

    Infrastructure cancellations (`conclusion == "cancelled"`) and skipped runs
    NEVER exhaust scientific retry budgets.
    """
    head_all = [
        r for r in matched_runs
        if head_sha in str(r.get("display_title") or "").lower()
        or (
            str(r.get("event") or "").lower() != "workflow_dispatch"
            and str(r.get("head_sha") or "").lower() == head_sha
        )
    ]
    scientific = [
        r for r in head_all
        if str(r.get("status") or "").lower() == "completed"
        and str(r.get("conclusion") or "").lower() not in {"cancelled", "skipped", ""}
    ]
    cancelled = [
        r for r in head_all
        if str(r.get("status") or "").lower() == "completed"
        and str(r.get("conclusion") or "").lower() == "cancelled"
    ]
    return head_all, scientific, cancelled


def _map_state_bucket(decision: Mapping[str, Any]) -> str:
    pstate = str(decision.get("pipeline_state") or "")
    reason = str(decision.get("reason") or "")
    if reason == "opt_already_evaluated_for_head":
        return "opt_evaluated"
    if reason == "rsi_alpha_disabled":
        return "rsi_alpha_disabled"
    if pstate == "VERIFIED" or reason == "queued_for_publish":
        return "verified"
    if pstate == "PUBLISHED":
        return "published"
    if pstate == "SUPERSEDED":
        return "superseded"
    if pstate == "DUPLICATE":
        return "superseded"
    if pstate == "REQUIRES_HUMAN_SECURITY_REVIEW":
        return "governance_non_submission"
    if pstate == "AWAITING_SCREENING" and reason == "screen_check_not_success":
        return "awaiting_approval"
    if pstate == "AWAITING_VERIFICATION" and (reason in {"already_running", "opt_already_running"} or decision.get("action") == "dispatched"):
        return "in_progress"
    if pstate == "REJECTED" or decision.get("classification") == "invalid":
        return "invalid"
    if int(decision.get("cancelled_attempts") or 0) > 0:
        return "cancelled"
    if pstate == "AWAITING_VERIFICATION":
        return "cancelled"
    return "invalid"


def sweep_open_prs(
    *,
    repo: str = DEFAULT_REPO,
    token: str,
    dispatch_token: str | None = None,
    dry_run: bool = False,
    max_dispatches: int = 25,
    max_retries: int = 3,
    max_total_dispatches: int = 25,
    rsi_alpha_enabled: bool = False,
    max_opt_dispatches: int = OPT_DEFAULT_MAX_DISPATCHES,
    max_opt_retries: int = OPT_DEFAULT_MAX_RETRIES,
    current_verifier_ref: str | None = None,
    current_opt_verifier_ref: str | None = None,
    live_incumbents: Mapping[tuple[str, int, str | None], int] | None = None,
    queued_pending: Mapping[int, str] | None = None,
    pr_metadata_fn: Callable[[Mapping[str, Any]], Mapping[str, Any] | None] | None = None,
    use_screen_workflow_runs: bool = False,
    trusted_base_screen: bool = False,
    trusted_screen_fn: Callable[[str, int, str, str], tuple[bool, list[str]]] | None = None,
    dispatch_drain_if_pending: bool = False,
    drain_workflow_file: str = "publish-queue-drain.yml",
    http_fn: Callable[..., tuple[int, Any]] = _http_json,
) -> dict[str, Any]:
    if not _REPO_RE.fullmatch(repo):
        raise ValueError(f"Invalid repo slug: {repo!r}")
    if max_dispatches < 0 or max_retries < 1 or max_total_dispatches < max_retries:
        raise ValueError("Invalid max_dispatches/max_retries/max_total_dispatches bounds.")
    if max_opt_dispatches < 0 or max_opt_retries < 1:
        raise ValueError("Invalid max_opt_dispatches/max_opt_retries bounds.")
    if current_verifier_ref is not None and not _SHA40_RE.fullmatch(current_verifier_ref.lower()):
        raise ValueError(f"Invalid current_verifier_ref: {current_verifier_ref!r}")
    if current_opt_verifier_ref is not None and not _SHA40_RE.fullmatch(current_opt_verifier_ref.lower()):
        raise ValueError(f"Invalid current_opt_verifier_ref: {current_opt_verifier_ref!r}")
    verifier_ref = current_verifier_ref.lower() if current_verifier_ref else None
    opt_verifier_ref = current_opt_verifier_ref.lower() if current_opt_verifier_ref else None

    # Use the 5,000 req/hr App token for pulls/files/comments/runs/dispatches; keep GITHUB_TOKEN
    # strictly as a fallback for `/commits/{sha}/check-runs` (live App lacks checks:read).
    api_token = dispatch_token or token

    open_prs: list[Any] = []
    for page in range(1, 51):
        _, page_prs = http_fn(
            "GET",
            f"https://api.github.com/repos/{repo}/pulls?state=open&base=main&per_page=100&page={page}",
            api_token,
        )
        if not isinstance(page_prs, list):
            if page == 1:
                raise RuntimeError("Unexpected GitHub pulls response.")
            break
        open_prs.extend(page_prs)
        if len(page_prs) < 100:
            break

    workflow_runs: list[Any] = []
    for page in range(1, 51):
        _, wf_resp = http_fn(
            "GET",
            f"https://api.github.com/repos/{repo}/actions/workflows/{VERIFY_WORKFLOW_FILE}/runs?per_page=100&page={page}",
            api_token,
        )
        page_runs = wf_resp.get("workflow_runs", []) if isinstance(wf_resp, Mapping) else []
        if not isinstance(page_runs, list):
            break
        workflow_runs.extend(page_runs)
        if len(page_runs) < 100:
            break

    screen_workflow_runs: list[Any] = []
    if use_screen_workflow_runs:
        for page in range(1, 51):
            _, sr_resp = http_fn(
                "GET",
                f"https://api.github.com/repos/{repo}/actions/workflows/{SCREEN_WORKFLOW_FILE}/runs?per_page=100&page={page}",
                api_token,
            )
            page_sr = sr_resp.get("workflow_runs", []) if isinstance(sr_resp, Mapping) else []
            if not isinstance(page_sr, list):
                break
            screen_workflow_runs.extend(page_sr)
            if len(page_sr) < 100:
                break

    check_runs_cache: dict[str, bool] = {}
    opt_workflow_runs: list[Any] | None = None

    decisions: list[dict[str, Any]] = []
    dispatched: list[int] = []
    opt_dispatched: list[int] = []
    warnings: list[str] = []
    eligible_candidates: list[dict[str, Any]] = []
    eligible_opt_candidates: list[dict[str, Any]] = []
    seen_candidates: dict[tuple[str, int, str | None, str], int] = {}
    seen_heads: dict[str, int] = {}
    seen_opt_heads: dict[str, int] = {}
    cancelled_runs_excluded = 0
    queued_map = dict(queued_pending or {})

    # Deterministic PR ordering: earliest PR number wins duplicate tie-breaking.
    sorted_prs = sorted(
        (pr for pr in open_prs if isinstance(pr, Mapping)),
        key=lambda p: (int(p["number"]) if isinstance(p.get("number"), int) and not isinstance(p.get("number"), bool) else 10**9),
    )

    for pr in sorted_prs:
        pr_number = pr.get("number")
        if not isinstance(pr_number, int) or isinstance(pr_number, bool) or pr_number < 1:
            continue
        author_login = str((pr.get("user") or {}).get("login") or "unknown").strip() or "unknown"
        head_sha = str((pr.get("head") or {}).get("sha") or "").strip().lower()
        base_ref = str((pr.get("base") or {}).get("ref") or "")
        if pr.get("draft") is True:
            decisions.append({"pr_number": pr_number, "author_login": author_login, "head_sha": head_sha, "action": "skip", "classification": "invalid", "pipeline_state": "AWAITING_SCREENING", "reason": "draft"})
            continue
        if base_ref != "main":
            decisions.append({"pr_number": pr_number, "author_login": author_login, "head_sha": head_sha, "action": "skip", "classification": "invalid", "pipeline_state": "REJECTED", "reason": "base_not_main"})
            continue
        if not _SHA40_RE.fullmatch(head_sha):
            decisions.append({"pr_number": pr_number, "author_login": author_login, "head_sha": head_sha, "action": "skip", "classification": "invalid", "pipeline_state": "REJECTED", "reason": "invalid_head_sha"})
            continue

        # Already verified and waiting in the durable publish queue for this exact head SHA.
        if queued_map.get(pr_number, "").lower() == head_sha:
            decisions.append({
                "pr_number": pr_number,
                "author_login": author_login,
                "head_sha": head_sha,
                "action": "skip",
                "classification": "resource_limit",
                "pipeline_state": "VERIFIED",
                "reason": "queued_for_publish",
            })
            continue

        try:
            _, pr_files = http_fn(
                "GET",
                f"https://api.github.com/repos/{repo}/pulls/{pr_number}/files?per_page=100",
                api_token,
            )
        except Exception as exc:
            if _is_infra_http_error(exc):
                warnings.append(f"API budget/transient failure while listing files for PR #{pr_number}: {exc}")
                decisions.append({"pr_number": pr_number, "author_login": author_login, "head_sha": head_sha, "action": "skip", "classification": "resource_limit", "pipeline_state": "BLOCKED_INFRASTRUCTURE", "reason": "api_rate_limit_or_transient"})
                break
            raise
        if not isinstance(pr_files, list):
            pr_files = []
        opt_kind, opt_detail = _classify_opt_submission_files(pr_files)
        if opt_kind == "opt_invalid":
            decisions.append({
                "pr_number": pr_number,
                "author_login": author_login,
                "head_sha": head_sha,
                "track": "optimiser",
                "action": "skip",
                "classification": "invalid",
                "pipeline_state": "REQUIRES_HUMAN_SECURITY_REVIEW",
                "reason": opt_detail,
            })
            continue
        if opt_kind == "opt_valid":
            if not rsi_alpha_enabled:
                decisions.append({
                    "pr_number": pr_number,
                    "author_login": author_login,
                    "head_sha": head_sha,
                    "track": "optimiser",
                    "action": "skip",
                    "classification": "resource_limit",
                    "pipeline_state": "AWAITING_VERIFICATION",
                    "reason": "rsi_alpha_disabled",
                })
                continue
            if opt_workflow_runs is None:
                opt_workflow_runs = []
                for page in range(1, 51):
                    _, owf_resp = http_fn(
                        "GET",
                        f"https://api.github.com/repos/{repo}/actions/workflows/{EVAL_OPT_WORKFLOW_FILE}/runs?per_page=100&page={page}",
                        api_token,
                    )
                    page_oruns = owf_resp.get("workflow_runs", []) if isinstance(owf_resp, Mapping) else []
                    if not isinstance(page_oruns, list):
                        break
                    opt_workflow_runs.extend(page_oruns)
                    if len(page_oruns) < 100:
                        break
            matched_opt_runs = _matching_verify_runs(opt_workflow_runs, pr_number=pr_number, head_sha=head_sha)
            if _verify_run_active(matched_opt_runs):
                decisions.append({
                    "pr_number": pr_number,
                    "author_login": author_login,
                    "head_sha": head_sha,
                    "track": "optimiser",
                    "action": "skip",
                    "classification": "resource_limit",
                    "pipeline_state": "AWAITING_VERIFICATION",
                    "reason": "opt_already_running",
                })
                continue
            opt_head_attempts, opt_sci_attempts, opt_canc_attempts = _partition_head_attempts(matched_opt_runs, head_sha)
            cancelled_runs_excluded += len(opt_canc_attempts)
            if _opt_run_succeeded_for_head(matched_opt_runs, head_sha):
                decisions.append({
                    "pr_number": pr_number,
                    "author_login": author_login,
                    "head_sha": head_sha,
                    "track": "optimiser",
                    "action": "skip",
                    "classification": "resource_limit",
                    "pipeline_state": "AWAITING_VERIFICATION",
                    "reason": "opt_already_evaluated_for_head",
                    "scientific_attempts": len(opt_sci_attempts),
                    "cancelled_attempts": len(opt_canc_attempts),
                })
                continue
            if len(opt_sci_attempts) >= max_opt_retries:
                warnings.append(
                    f"OPT PR #{pr_number} ({head_sha[:12]}) reached max scientific retries ({len(opt_sci_attempts)}/{max_opt_retries}); operator review needed."
                )
                decisions.append({
                    "pr_number": pr_number,
                    "author_login": author_login,
                    "head_sha": head_sha,
                    "track": "optimiser",
                    "action": "skip",
                    "classification": "resource_limit",
                    "pipeline_state": "BLOCKED_INFRASTRUCTURE",
                    "reason": "opt_max_retries_reached",
                    "attempts": len(opt_sci_attempts),
                    "scientific_attempts": len(opt_sci_attempts),
                    "cancelled_attempts": len(opt_canc_attempts),
                })
                continue
            if len(opt_head_attempts) >= max_total_dispatches:
                warnings.append(
                    f"OPT PR #{pr_number} ({head_sha[:12]}) reached infra dispatch safety cap ({len(opt_head_attempts)}/{max_total_dispatches}); operator review needed."
                )
                decisions.append({
                    "pr_number": pr_number,
                    "author_login": author_login,
                    "head_sha": head_sha,
                    "track": "optimiser",
                    "action": "skip",
                    "classification": "resource_limit",
                    "pipeline_state": "BLOCKED_INFRASTRUCTURE",
                    "reason": "opt_infra_dispatch_cap_reached",
                    "attempts": len(opt_head_attempts),
                    "scientific_attempts": len(opt_sci_attempts),
                    "cancelled_attempts": len(opt_canc_attempts),
                })
                continue
            _, opt_comments = http_fn(
                "GET",
                f"https://api.github.com/repos/{repo}/issues/{pr_number}/comments?per_page=100",
                api_token,
            )
            if not isinstance(opt_comments, list):
                opt_comments = []
            if _already_evaluated_opt_for_head(opt_comments, head_sha):
                decisions.append({
                    "pr_number": pr_number,
                    "author_login": author_login,
                    "head_sha": head_sha,
                    "track": "optimiser",
                    "action": "skip",
                    "classification": "resource_limit",
                    "pipeline_state": "AWAITING_VERIFICATION",
                    "reason": "opt_already_evaluated_for_head",
                    "scientific_attempts": len(opt_sci_attempts),
                    "cancelled_attempts": len(opt_canc_attempts),
                })
                continue
            opt_screen_ok: bool | None = (
                _screen_passed_from_workflow_runs(screen_workflow_runs, head_sha)
                if use_screen_workflow_runs
                else None
            )
            if opt_screen_ok is None:
                if head_sha in check_runs_cache:
                    opt_screen_ok = check_runs_cache[head_sha]
                else:
                    try:
                        _, checks_resp = http_fn(
                            "GET",
                            f"https://api.github.com/repos/{repo}/commits/{head_sha}/check-runs?per_page=100",
                            token,
                        )
                        check_runs = checks_resp.get("check_runs", []) if isinstance(checks_resp, Mapping) else []
                        opt_screen_ok = _screen_check_passed(check_runs)
                        check_runs_cache[head_sha] = opt_screen_ok
                    except Exception as exc:
                        if _is_infra_http_error(exc):
                            opt_screen_ok = False
                        else:
                            raise
            opt_screen_source = "github_screen_workflow"
            if not opt_screen_ok and trusted_base_screen:
                eff_screen_fn = trusted_screen_fn if trusted_screen_fn is not None else _default_trusted_base_screen
                try:
                    t_ok, t_errs = eff_screen_fn(repo, pr_number, head_sha, api_token)
                except Exception as exc:
                    if _is_infra_http_error(exc):
                        warnings.append(f"Trusted-base screen deferred (infra) for OPT PR #{pr_number}: {exc}")
                        decisions.append({
                            "pr_number": pr_number,
                            "author_login": author_login,
                            "head_sha": head_sha,
                            "track": "optimiser",
                            "action": "skip",
                            "classification": "resource_limit",
                            "pipeline_state": "BLOCKED_INFRASTRUCTURE",
                            "reason": "trusted_screen_infra_error",
                            "scientific_attempts": len(opt_sci_attempts),
                            "cancelled_attempts": len(opt_canc_attempts),
                        })
                        continue
                    raise
                if not t_ok:
                    err_txt = "; ".join(str(e) for e in t_errs[:3])
                    if any(tok in err_txt for tok in ("HTTP 403", "HTTP 429", "HTTP 502", "HTTP 503", "HTTP 504")):
                        decisions.append({
                            "pr_number": pr_number,
                            "author_login": author_login,
                            "head_sha": head_sha,
                            "track": "optimiser",
                            "action": "skip",
                            "classification": "resource_limit",
                            "pipeline_state": "BLOCKED_INFRASTRUCTURE",
                            "reason": "trusted_screen_rate_limited",
                            "scientific_attempts": len(opt_sci_attempts),
                            "cancelled_attempts": len(opt_canc_attempts),
                        })
                    else:
                        decisions.append({
                            "pr_number": pr_number,
                            "author_login": author_login,
                            "head_sha": head_sha,
                            "track": "optimiser",
                            "action": "skip",
                            "classification": "invalid",
                            "pipeline_state": "REJECTED",
                            "reason": f"trusted_screen_rejected:{err_txt[:120]}",
                            "scientific_attempts": len(opt_sci_attempts),
                            "cancelled_attempts": len(opt_canc_attempts),
                        })
                    continue
                opt_screen_ok = True
                opt_screen_source = "trusted_base_api_screen"
            if not opt_screen_ok:
                decisions.append({
                    "pr_number": pr_number,
                    "author_login": author_login,
                    "head_sha": head_sha,
                    "track": "optimiser",
                    "action": "skip",
                    "classification": "invalid",
                    "pipeline_state": "AWAITING_SCREENING",
                    "reason": "screen_check_not_success",
                    "scientific_attempts": len(opt_sci_attempts),
                    "cancelled_attempts": len(opt_canc_attempts),
                })
                continue
            if head_sha in seen_opt_heads:
                decisions.append({
                    "pr_number": pr_number,
                    "author_login": author_login,
                    "head_sha": head_sha,
                    "track": "optimiser",
                    "action": "skip",
                    "classification": "duplicate_of_earlier_pr",
                    "pipeline_state": "DUPLICATE",
                    "reason": f"duplicate_head_of_pr_{seen_opt_heads[head_sha]}",
                    "earlier_pr_number": seen_opt_heads[head_sha],
                    "scientific_attempts": len(opt_sci_attempts),
                    "cancelled_attempts": len(opt_canc_attempts),
                })
                continue
            seen_opt_heads[head_sha] = pr_number
            eligible_opt_candidates.append({
                "pr_number": pr_number,
                "head_sha": head_sha,
                "prior_attempts": len(opt_sci_attempts),
                "scientific_attempts": len(opt_sci_attempts),
                "cancelled_attempts": len(opt_canc_attempts),
                "author_login": author_login,
                "screen_source": opt_screen_source,
            })
            continue
        sub_only, path_reason = _is_submissions_only_files(pr_files)
        if not sub_only:
            decisions.append({"pr_number": pr_number, "author_login": author_login, "head_sha": head_sha, "action": "skip", "classification": "invalid", "pipeline_state": "REQUIRES_HUMAN_SECURITY_REVIEW", "reason": path_reason})
            continue
        # If GitHub truncated changed files at 100, skip safely instead of assuming data-only.
        if len(pr_files) >= 100:
            decisions.append({"pr_number": pr_number, "author_login": author_login, "head_sha": head_sha, "action": "skip", "classification": "resource_limit", "pipeline_state": "REQUIRES_HUMAN_SECURITY_REVIEW", "reason": "too_many_changed_files"})
            continue

        # Evaluate zero-GITHUB_TOKEN checks FIRST (already-fetched verify runs & App-token comments)
        # so active, exhausted, or already-rejected PRs never burn /check-runs quota.
        matched_runs = _matching_verify_runs(workflow_runs, pr_number=pr_number, head_sha=head_sha)
        if _verify_run_active(matched_runs):
            decisions.append({"pr_number": pr_number, "author_login": author_login, "head_sha": head_sha, "action": "skip", "classification": "resource_limit", "pipeline_state": "AWAITING_VERIFICATION", "reason": "already_running"})
            continue

        # Separate scientific attempts from infrastructure cancellations so burst evictions
        # NEVER exhaust a contributor's scientific retry budget!
        head_attempts, scientific_attempts, cancelled_attempts = _partition_head_attempts(matched_runs, head_sha)
        cancelled_runs_excluded += len(cancelled_attempts)
        if len(scientific_attempts) >= max_retries:
            msg = f"PR #{pr_number} ({head_sha[:12]}) reached max scientific retries ({len(scientific_attempts)}/{max_retries}); operator review needed."
            warnings.append(msg)
            decisions.append({
                "pr_number": pr_number,
                "author_login": author_login,
                "head_sha": head_sha,
                "action": "skip",
                "classification": "resource_limit",
                "pipeline_state": "BLOCKED_INFRASTRUCTURE",
                "reason": "max_retries_reached",
                "attempts": len(scientific_attempts),
                "scientific_attempts": len(scientific_attempts),
                "cancelled_attempts": len(cancelled_attempts),
            })
            continue
        if len(head_attempts) >= max_total_dispatches:
            msg = f"PR #{pr_number} ({head_sha[:12]}) reached infra dispatch safety cap ({len(head_attempts)}/{max_total_dispatches}); operator review needed."
            warnings.append(msg)
            decisions.append({
                "pr_number": pr_number,
                "author_login": author_login,
                "head_sha": head_sha,
                "action": "skip",
                "classification": "resource_limit",
                "pipeline_state": "BLOCKED_INFRASTRUCTURE",
                "reason": "infra_dispatch_cap_reached",
                "attempts": len(head_attempts),
                "scientific_attempts": len(scientific_attempts),
                "cancelled_attempts": len(cancelled_attempts),
            })
            continue

        _, comments = http_fn(
            "GET",
            f"https://api.github.com/repos/{repo}/issues/{pr_number}/comments?per_page=100",
            api_token,
        )
        if not isinstance(comments, list):
            comments = []
        if _already_rejected_for_head(comments, head_sha, current_verifier_ref=verifier_ref):
            decisions.append({"pr_number": pr_number, "author_login": author_login, "head_sha": head_sha, "action": "skip", "classification": "invalid", "pipeline_state": "REJECTED", "reason": "already_rejected_for_head", "scientific_attempts": len(scientific_attempts), "cancelled_attempts": len(cancelled_attempts)})
            continue

        screen_ok: bool | None = (
            _screen_passed_from_workflow_runs(screen_workflow_runs, head_sha)
            if use_screen_workflow_runs
            else None
        )
        if screen_ok is None:
            if head_sha in check_runs_cache:
                screen_ok = check_runs_cache[head_sha]
            else:
                try:
                    _, checks_resp = http_fn(
                        "GET",
                        f"https://api.github.com/repos/{repo}/commits/{head_sha}/check-runs?per_page=100",
                        token,
                    )
                    check_runs = checks_resp.get("check_runs", []) if isinstance(checks_resp, Mapping) else []
                    screen_ok = _screen_check_passed(check_runs)
                    check_runs_cache[head_sha] = screen_ok
                except Exception as exc:
                    if _is_infra_http_error(exc):
                        screen_ok = False
                    else:
                        raise
        screen_source = "github_screen_workflow"
        if not screen_ok and trusted_base_screen:
            eff_screen_fn = trusted_screen_fn if trusted_screen_fn is not None else _default_trusted_base_screen
            try:
                t_ok, t_errs = eff_screen_fn(repo, pr_number, head_sha, api_token)
            except Exception as exc:
                if _is_infra_http_error(exc):
                    warnings.append(f"Trusted-base screen deferred (infra) for PR #{pr_number}: {exc}")
                    decisions.append({"pr_number": pr_number, "author_login": author_login, "head_sha": head_sha, "action": "skip", "classification": "resource_limit", "pipeline_state": "BLOCKED_INFRASTRUCTURE", "reason": "trusted_screen_infra_error", "scientific_attempts": len(scientific_attempts), "cancelled_attempts": len(cancelled_attempts)})
                    continue
                raise
            if not t_ok:
                err_txt = "; ".join(str(e) for e in t_errs[:3])
                if any(tok in err_txt for tok in ("HTTP 403", "HTTP 429", "HTTP 502", "HTTP 503", "HTTP 504")):
                    decisions.append({"pr_number": pr_number, "author_login": author_login, "head_sha": head_sha, "action": "skip", "classification": "resource_limit", "pipeline_state": "BLOCKED_INFRASTRUCTURE", "reason": "trusted_screen_rate_limited", "scientific_attempts": len(scientific_attempts), "cancelled_attempts": len(cancelled_attempts)})
                else:
                    decisions.append({"pr_number": pr_number, "author_login": author_login, "head_sha": head_sha, "action": "skip", "classification": "invalid", "pipeline_state": "REJECTED", "reason": f"trusted_screen_rejected:{err_txt[:120]}", "scientific_attempts": len(scientific_attempts), "cancelled_attempts": len(cancelled_attempts)})
                continue
            screen_ok = True
            screen_source = "trusted_base_api_screen"
        if not screen_ok:
            decisions.append({"pr_number": pr_number, "author_login": author_login, "head_sha": head_sha, "action": "skip", "classification": "invalid", "pipeline_state": "AWAITING_SCREENING", "reason": "screen_check_not_success", "scientific_attempts": len(scientific_attempts), "cancelled_attempts": len(cancelled_attempts)})
            continue

        meta = pr_metadata_fn(pr) if pr_metadata_fn is not None else None
        cls_override, reason_override, extra = _classify_and_prioritize_decision(
            pr_number=pr_number,
            head_sha=head_sha,
            meta=meta,
            live_incumbents=live_incumbents,
            seen_candidates=seen_candidates,
            seen_heads=seen_heads,
        )
        if cls_override is not None:
            pstate = "SUPERSEDED" if cls_override == "superseded_by_live_incumbent" else "DUPLICATE"
            decisions.append({
                "pr_number": pr_number,
                "author_login": author_login,
                "head_sha": head_sha,
                "action": "skip",
                "classification": cls_override,
                "pipeline_state": pstate,
                "reason": reason_override,
                "scientific_attempts": len(scientific_attempts),
                "cancelled_attempts": len(cancelled_attempts),
                **extra,
            })
            continue

        eligible_candidates.append({
            "pr_number": pr_number,
            "head_sha": head_sha,
            "prior_attempts": len(scientific_attempts),
            "scientific_attempts": len(scientific_attempts),
            "cancelled_attempts": len(cancelled_attempts),
            "author_login": author_login,
            "screen_source": screen_source,
        })

    # Fair per-operator round-robin scheduling (external contributors ahead of founder).
    eligible_candidates = _fair_round_robin_order(eligible_candidates)
    eligible_remaining = 0
    for cand in eligible_candidates:
        pr_number = int(cand["pr_number"])
        head_sha = str(cand["head_sha"])
        prior_attempts = int(cand["prior_attempts"])
        sci_attempts = int(cand.get("scientific_attempts", prior_attempts))
        canc_attempts = int(cand.get("cancelled_attempts", 0))
        author_login = str(cand.get("author_login") or "unknown")
        screen_source = str(cand.get("screen_source") or "github_screen_workflow")
        if len(dispatched) >= max_dispatches:
            eligible_remaining += 1
            decisions.append({
                "pr_number": pr_number,
                "author_login": author_login,
                "head_sha": head_sha,
                "action": "skip",
                "classification": "resource_limit",
                "pipeline_state": "AWAITING_VERIFICATION",
                "reason": "max_dispatches_reached",
                "prior_attempts": prior_attempts,
                "scientific_attempts": sci_attempts,
                "cancelled_attempts": canc_attempts,
                "screen_source": screen_source,
            })
            continue

        if dry_run:
            dispatched.append(pr_number)
            decisions.append({
                "pr_number": pr_number,
                "author_login": author_login,
                "head_sha": head_sha,
                "action": "would_dispatch",
                "classification": "eligible_stalled",
                "pipeline_state": "AWAITING_VERIFICATION",
                "prior_attempts": prior_attempts,
                "scientific_attempts": sci_attempts,
                "cancelled_attempts": canc_attempts,
                "screen_source": screen_source,
            })
            continue

        dispatch_inputs: dict[str, str] = {
            "pr_number": str(pr_number),
            "expected_head_sha": head_sha,
        }
        if verifier_ref:
            dispatch_inputs["verifier_ref"] = verifier_ref
        status, _ = http_fn(
            "POST",
            f"https://api.github.com/repos/{repo}/actions/workflows/{VERIFY_WORKFLOW_FILE}/dispatches",
            dispatch_token or token,
            payload={
                "ref": "main",
                "inputs": dispatch_inputs,
            },
        )
        if not (200 <= int(status) < 300):
            raise RuntimeError(f"Failed to dispatch {VERIFY_WORKFLOW_FILE} for PR #{pr_number}: HTTP {status}")
        dispatched.append(pr_number)
        decisions.append({
            "pr_number": pr_number,
            "author_login": author_login,
            "head_sha": head_sha,
            "action": "dispatched",
            "classification": "eligible_stalled",
            "pipeline_state": "AWAITING_VERIFICATION",
            "prior_attempts": prior_attempts,
            "scientific_attempts": sci_attempts,
            "cancelled_attempts": canc_attempts,
            "screen_source": screen_source,
            "http_status": int(status),
        })

    # Bounded stalled-optimiser-PR recovery (strictly gated behind rsi_alpha_enabled).
    # Ordinary algorithm PRs are scheduled first; OPT dispatches share max_dispatches
    # and enforce an additional max_opt_dispatches ceiling.
    eligible_opt_candidates = _fair_round_robin_order(eligible_opt_candidates)
    for cand in eligible_opt_candidates:
        pr_number = int(cand["pr_number"])
        head_sha = str(cand["head_sha"])
        prior_attempts = int(cand["prior_attempts"])
        sci_attempts = int(cand.get("scientific_attempts", prior_attempts))
        canc_attempts = int(cand.get("cancelled_attempts", 0))
        author_login = str(cand.get("author_login") or "unknown")
        screen_source = str(cand.get("screen_source") or "github_screen_workflow")
        if len(opt_dispatched) >= max_opt_dispatches or (len(dispatched) + len(opt_dispatched)) >= max_dispatches:
            eligible_remaining += 1
            decisions.append({
                "pr_number": pr_number,
                "author_login": author_login,
                "head_sha": head_sha,
                "track": "optimiser",
                "action": "skip",
                "classification": "resource_limit",
                "pipeline_state": "AWAITING_VERIFICATION",
                "reason": "max_opt_dispatches_reached" if len(opt_dispatched) >= max_opt_dispatches else "max_dispatches_reached",
                "prior_attempts": prior_attempts,
                "scientific_attempts": sci_attempts,
                "cancelled_attempts": canc_attempts,
                "screen_source": screen_source,
            })
            continue
        if dry_run:
            opt_dispatched.append(pr_number)
            decisions.append({
                "pr_number": pr_number,
                "author_login": author_login,
                "head_sha": head_sha,
                "track": "optimiser",
                "target_workflow": EVAL_OPT_WORKFLOW_FILE,
                "action": "would_dispatch",
                "classification": "eligible_stalled",
                "pipeline_state": "AWAITING_VERIFICATION",
                "prior_attempts": prior_attempts,
                "scientific_attempts": sci_attempts,
                "cancelled_attempts": canc_attempts,
                "screen_source": screen_source,
            })
            continue
        opt_inputs: dict[str, str] = {
            "pr_number": str(pr_number),
            "expected_head_sha": head_sha,
        }
        if opt_verifier_ref:
            opt_inputs["verifier_ref"] = opt_verifier_ref
        status, _ = http_fn(
            "POST",
            f"https://api.github.com/repos/{repo}/actions/workflows/{EVAL_OPT_WORKFLOW_FILE}/dispatches",
            dispatch_token or token,
            payload={
                "ref": "main",
                "inputs": opt_inputs,
            },
        )
        if not (200 <= int(status) < 300):
            raise RuntimeError(f"Failed to dispatch {EVAL_OPT_WORKFLOW_FILE} for PR #{pr_number}: HTTP {status}")
        opt_dispatched.append(pr_number)
        decisions.append({
            "pr_number": pr_number,
            "author_login": author_login,
            "head_sha": head_sha,
            "track": "optimiser",
            "target_workflow": EVAL_OPT_WORKFLOW_FILE,
            "action": "dispatched",
            "classification": "eligible_stalled",
            "pipeline_state": "AWAITING_VERIFICATION",
            "prior_attempts": prior_attempts,
            "scientific_attempts": sci_attempts,
            "cancelled_attempts": canc_attempts,
            "screen_source": screen_source,
            "http_status": int(status),
        })

    # If the durable queue has pending tickets and no active drain run, trigger one drain dispatch.
    drain_dispatched = False
    if dispatch_drain_if_pending and queued_map and not dry_run:
        try:
            _, dr_resp = http_fn(
                "GET",
                f"https://api.github.com/repos/{repo}/actions/workflows/{drain_workflow_file}/runs?per_page=10",
                api_token,
            )
            dr_runs = dr_resp.get("workflow_runs", []) if isinstance(dr_resp, Mapping) else []
            if not _verify_run_active(dr_runs):
                d_st, _ = http_fn(
                    "POST",
                    f"https://api.github.com/repos/{repo}/actions/workflows/{drain_workflow_file}/dispatches",
                    dispatch_token or token,
                    payload={"ref": "main"},
                )
                drain_dispatched = 200 <= int(d_st) < 300
        except Exception as exc:
            warnings.append(f"Durable queue drain dispatch deferred: {exc}")

    decisions.sort(key=lambda d: int(d["pr_number"]))
    by_classification: dict[str, int] = {
        "eligible_stalled": 0,
        "superseded_by_live_incumbent": 0,
        "duplicate_of_earlier_pr": 0,
        "resource_limit": 0,
        "invalid": 0,
    }
    by_state: dict[str, int] = {}
    by_contributor: dict[str, dict[str, int]] = {}
    for d in decisions:
        ckey = str(d.get("classification") or "invalid")
        by_classification[ckey] = by_classification.get(ckey, 0) + 1
        skey = _map_state_bucket(d)
        by_state[skey] = by_state.get(skey, 0) + 1
        au = str(d.get("author_login") or "unknown")
        by_contributor.setdefault(au, {})
        by_contributor[au][skey] = by_contributor[au].get(skey, 0) + 1

    return {
        "repo": repo,
        "dry_run": dry_run,
        "rsi_alpha_enabled": rsi_alpha_enabled,
        "open_pr_count": len(open_prs),
        "dispatched": dispatched,
        "dispatched_count": len(dispatched),
        "opt_dispatched": opt_dispatched,
        "opt_dispatched_count": len(opt_dispatched),
        "total_dispatched_count": len(dispatched) + len(opt_dispatched),
        "cancelled_runs_excluded": cancelled_runs_excluded,
        "queue_pending_count": len(queued_map),
        "drain_dispatched": drain_dispatched,
        "by_state": by_state,
        "by_contributor": by_contributor,
        "queue_summary": {
            "total_open": len(open_prs),
            "by_classification": by_classification,
            "dispatched_count": len(dispatched),
            "eligible_remaining_count": eligible_remaining,
        },
        "warnings": warnings,
        "decisions": decisions,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sweep stalled submission PRs and dispatch verify-and-publish.yml.")
    parser.add_argument("--repo", default=DEFAULT_REPO)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--max-dispatches", type=int, default=25)
    parser.add_argument("--max-retries", type=int, default=3)
    parser.add_argument("--max-total-dispatches", type=int, default=25)
    parser.add_argument("--rsi-alpha-enabled", action="store_true")
    parser.add_argument("--max-opt-dispatches", type=int, default=OPT_DEFAULT_MAX_DISPATCHES)
    parser.add_argument("--max-opt-retries", type=int, default=OPT_DEFAULT_MAX_RETRIES)
    parser.add_argument("--verifier-ref", default=None)
    parser.add_argument("--opt-verifier-ref", default=None)
    parser.add_argument("--live-ledger", type=Path, default=None)
    parser.add_argument("--queue-branch", default=None)
    parser.add_argument(
        "--use-screen-runs",
        action="store_true",
        help="Check screen-submission.yml runs via App token before falling back to /commits/{sha}/check-runs.",
    )
    parser.add_argument(
        "--trusted-base-screen",
        action="store_true",
        help="Independently screen action_required/unscreened submissions-only PRs via trusted read-only REST API.",
    )
    args = parser.parse_args(argv)

    token = os.environ.get("GH_TOKEN", "").strip()
    dispatch_token = os.environ.get("GH_DISPATCH_TOKEN", "").strip() or token
    if not token:
        token = dispatch_token
    if not token:
        raise SystemExit("ERROR: GH_TOKEN or GH_DISPATCH_TOKEN is required.")
    verifier_ref = (args.verifier_ref or "").strip().lower() or _detect_pinned_verifier_ref()
    opt_verifier_ref = (args.opt_verifier_ref or "").strip().lower() or _detect_pinned_verifier_ref(DEFAULT_EVAL_OPT_WORKFLOW_PATH)
    use_screen_runs = bool(args.use_screen_runs or dispatch_token != token)
    live_incumbents = (
        _load_live_incumbents_from_ledger(args.live_ledger)
        if args.live_ledger is not None
        else None
    )
    queued_pending: dict[int, str] | None = None
    if args.queue_branch:
        try:
            queued_pending = _load_queued_pending_map(args.repo, args.queue_branch, dispatch_token)
        except Exception:
            queued_pending = {}

    try:
        summary = sweep_open_prs(
            repo=args.repo,
            token=token,
            dispatch_token=dispatch_token,
            dry_run=args.dry_run,
            max_dispatches=args.max_dispatches,
            max_retries=args.max_retries,
            max_total_dispatches=args.max_total_dispatches,
            rsi_alpha_enabled=bool(args.rsi_alpha_enabled),
            max_opt_dispatches=args.max_opt_dispatches,
            max_opt_retries=args.max_opt_retries,
            current_verifier_ref=verifier_ref,
            current_opt_verifier_ref=opt_verifier_ref,
            live_incumbents=live_incumbents,
            queued_pending=queued_pending,
            use_screen_workflow_runs=use_screen_runs,
            trusted_base_screen=bool(args.trusted_base_screen),
            dispatch_drain_if_pending=bool(args.queue_branch),
        )
    except Exception as exc:
        print(json.dumps({"ok": False, "error": _redact(str(exc), (token, dispatch_token))}, indent=2, sort_keys=True))
        return 1

    print(json.dumps({"ok": True, **summary}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
