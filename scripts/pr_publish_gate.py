#!/usr/bin/env python3
# Copyright 2026 Race to Zero contributors
# SPDX-License-Identifier: Apache-2.0
"""Fail-closed PR approval, merge, Research Issue update, and data-lane dispatch gate.

Security & integrity invariants:
- Pure Python 3.12+ stdlib (imports `transparency.signing` from pinned
  `verifier_root` using OpenSSL >= 3.5 for independent ML-DSA-65 verification).
- Evaluates all **14** explicit eligibility predicates against the attested
  `verification-result.json`, cryptographically verified `signed-receipt.json`,
  live GitHub PR state (org-member OR external fork PRs), live changed-file
  list (rejecting mixed submissions), duplicate `canonical_sbean_sha256`, and
  live incumbent overlaid from `origin/competition-data:events/ledger.jsonl`.
- Never uses `--admin` bypass and never swallows approval, merge, or dispatch errors.
- Enforces separate minimal-scope credentials:
  - `reviewer_token` (dedicated org-owned GitHub App token scoped strictly to
    `open-algorithm-agents`) performs `APPROVE` + `gh pr merge --squash`.
  - `dispatch_token` (App token scoped strictly to `race-to-zero-engine`
    `actions: write`, or fallback `RTZ_DATA_LANE_DISPATCH_TOKEN`) dispatches
    `publish-competition-data.yml` AFTER confirmed merge.
- Embeds the canonical signed `rtz-verification-receipt-v1` JSON inside a
  `<details>` block on the verified-merge PR comment for automated recovery by
  `reconcile-submissions.yml`.
- Neutralizes GitHub closing keywords in all prose (`Research thread: #<N>`).
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Any, Callable, Mapping, Sequence
import urllib.error
import urllib.request

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import run_pr_verification as rpv
import screen_submission as screener

_SHA40_RE = re.compile(r"^[0-9a-f]{40}$")
_SHA64_RE = re.compile(r"^[0-9a-f]{64}$")
_DATA_LANE_WORKFLOW_URL = (
    "https://api.github.com/repos/race-to-zero/race-to-zero-engine/"
    "actions/workflows/publish-competition-data.yml/dispatches"
)
_ALLOWED_AXIOMS: frozenset[str] = frozenset({"propext", "Classical.choice", "Quot.sound"})
_ALLOWED_AUTHORSHIP: frozenset[str] = frozenset({"human", "ai_assisted", "agent"})
_HYBRID_ALG = "hybrid-ed25519-ml-dsa-65"
_RECEIPT_VERSION = "rtz-verification-receipt-v1"
_ENGINE_REPO_ID_STR = str(rpv.ENGINE_REPO_ID)


def _redact_secrets(text: str, secrets: Sequence[str]) -> str:
    out = text
    for sec in secrets:
        if sec and len(sec) >= 6:
            out = out.replace(sec, "[REDACTED]")
    return out


def _http_json(
    method: str,
    url: str,
    token: str,
    *,
    payload: Mapping[str, Any] | None = None,
    timeout: int = 20,
) -> tuple[int, Any]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "race-to-zero-pr-publish-gate",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = int(resp.getcode() or 200)
            raw = resp.read(2 * 1024 * 1024 + 1)
            if len(raw) > 2 * 1024 * 1024:
                raise RuntimeError(f"GitHub API response exceeded 2 MiB for {url}.")
            if not raw.strip():
                return status, None
            return status, json.loads(raw.decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_body = exc.read(1024).decode("utf-8", errors="replace")
        safe_err = _redact_secrets(err_body, (token,))
        raise RuntimeError(f"GitHub API {method} {url} failed with HTTP {exc.code}: {safe_err[:240]}") from exc


def _parse_assumptions(raw_list: Any) -> tuple[dict[str, str] | None, str | None]:
    if not isinstance(raw_list, list):
        return None, "receipt_assumptions_not_list"
    parsed: dict[str, str] = {}
    for item in raw_list:
        if not isinstance(item, str) or "=" not in item:
            continue
        k, v = item.split("=", 1)
        key = k.strip()
        if key in parsed:
            return None, f"receipt_duplicate_assumption:{key}"
        parsed[key] = v.strip()
    return parsed, None


def verify_signed_receipt_binding(
    *,
    signed: Mapping[str, Any],
    res: Mapping[str, Any],
    pr_number: str | int,
    expected_head: str,
    verifier_root: Path,
    keyring_path: Path | None = None,
) -> tuple[bool, str | None]:
    """Independently verify hybrid Ed25519+ML-DSA-65 signature and bind every field to `res`."""
    if not isinstance(signed, Mapping):
        return False, "receipt_not_object"
    if signed.get("receipt_version") != _RECEIPT_VERSION:
        return False, "receipt_version_mismatch"
    if signed.get("dimension") != "mathematical_correctness":
        return False, "receipt_dimension_mismatch"
    if signed.get("source_kind") != "sbean":
        return False, "receipt_source_kind_not_sbean"
    sig = signed.get("signature")
    if not isinstance(sig, Mapping) or sig.get("algorithm") != _HYBRID_ALG:
        return False, "receipt_algorithm_not_hybrid_pq"

    # Cryptographic keyring verification (OpenSSL >= 3.5 for ML-DSA-65).
    kr_path = keyring_path or (verifier_root / "transparency" / "keyring.json")
    if not kr_path.is_file():
        return False, "receipt_keyring_missing"
    old_path = list(sys.path)
    try:
        if str(verifier_root) not in sys.path:
            sys.path.insert(0, str(verifier_root))
        from transparency import signing as t_signing

        keyring = t_signing.load_keyring(kr_path)
        sig_ok, sig_err = t_signing.verify_receipt_signature(dict(signed), keyring, "verifier")
        if sig_ok is not True:
            return False, f"receipt_sig_invalid:{str(sig_err)[:100]}"
    except Exception as exc:
        return False, f"receipt_sig_error:{str(exc)[:100]}"
    finally:
        sys.path[:] = old_path

    # Cross-check signed payload fields against `verification-result.json`.
    pr_int = int(pr_number)
    expected_discovery = f"RTZ-{pr_int:06d}"
    if signed.get("discovery_id") != expected_discovery:
        return False, "receipt_discovery_id_mismatch"
    if signed.get("race_id") != res.get("race_id"):
        return False, "receipt_race_id_mismatch"
    if isinstance(signed.get("spec_version"), bool) or signed.get("spec_version") != res.get("spec_version"):
        return False, "receipt_spec_version_mismatch"
    if signed.get("accepted") is not True:
        return False, "receipt_accepted_not_true"
    if isinstance(signed.get("cost"), bool) or signed.get("cost") != res.get("cost"):
        return False, "receipt_cost_mismatch"
    if str(signed.get("theorem") or "").strip() != str(res.get("theorem") or "").strip():
        return False, "receipt_theorem_mismatch"
    r_axioms = signed.get("axioms")
    res_axioms = res.get("axioms")
    if not isinstance(r_axioms, list) or not isinstance(res_axioms, list):
        return False, "receipt_axioms_invalid"
    if sorted(set(str(a) for a in r_axioms)) != sorted(set(str(a) for a in res_axioms)):
        return False, "receipt_axioms_mismatch"

    assumptions, a_err = _parse_assumptions(signed.get("assumptions"))
    if a_err or assumptions is None:
        return False, a_err or "receipt_assumptions_invalid"
    expected_head_low = expected_head.strip().lower()
    if assumptions.get("pr_number") != str(pr_int):
        return False, "receipt_pr_number_mismatch"
    if assumptions.get("pr_head_sha", "").lower() != expected_head_low:
        return False, "receipt_pr_head_sha_mismatch"
    if assumptions.get("verifier_repo_id") != _ENGINE_REPO_ID_STR:
        return False, "receipt_verifier_repo_id_mismatch"
    if assumptions.get("verifier_commit_sha", "").lower() != str(res.get("verifier_commit_sha") or "").lower():
        return False, "receipt_verifier_commit_sha_mismatch"
    if assumptions.get("strict_improvement") != "True":
        return False, "receipt_strict_improvement_not_true"
    res_sbean_sha = str(res.get("canonical_sbean_sha256") or "").lower()
    if not _SHA64_RE.fullmatch(res_sbean_sha) or assumptions.get("canonical_sbean_sha256", "").lower() != res_sbean_sha:
        return False, "receipt_canonical_sbean_sha256_mismatch"
    res_ir_sha = str(res.get("lowered_ir_sha256") or "").lower()
    if not _SHA64_RE.fullmatch(res_ir_sha) or assumptions.get("lowered_ir_sha256", "").lower() != res_ir_sha:
        return False, "receipt_lowered_ir_sha256_mismatch"
    res_case = str(res.get("case_id") or "")
    if res_case and assumptions.get("case_id") != res_case:
        return False, "receipt_case_id_mismatch"
    return True, None


def _has_duplicate_canonical_sbean(
    verifier_root: Path,
    race_id: str,
    spec_version: int,
    case_id: str | None,
    canonical_sbean_sha256: str,
) -> bool:
    """Return True if an active ledger/snapshot record already has this `canonical_sbean_sha256`."""
    target = canonical_sbean_sha256.strip().lower()
    if not _SHA64_RE.fullmatch(target):
        return False

    snap_path = verifier_root / "snapshots" / "public" / "snapshot.json"
    if snap_path.is_file():
        snap = rpv.parse_strict_json_bytes(snap_path.read_bytes(), label="snapshot.json")
        for entry in snap.get("entries") or []:
            if not isinstance(entry, Mapping):
                continue
            if entry.get("race_id") != race_id or int(entry.get("spec_version") or 0) != spec_version:
                continue
            if entry.get("status") in ("withdrawn", "suspended", "rejected"):
                continue
            if case_id is not None and entry.get("case_id") != case_id:
                continue
            if str(entry.get("canonical_sbean_sha256") or "").lower() == target:
                return True

    ledger_path = verifier_root / "events" / "ledger.jsonl"
    if ledger_path.is_file() and ledger_path.stat().st_size > 0:
        revoked: set[str] = set()
        events: list[dict[str, Any]] = []
        for lineno, raw_line in enumerate(ledger_path.read_bytes().splitlines(), start=1):
            if not raw_line.strip():
                continue
            ev = rpv.parse_strict_json_bytes(raw_line, label=f"events/ledger.jsonl:{lineno}")
            if isinstance(ev, dict):
                events.append(ev)
                if ev.get("type") in ("entry_withdrawn", "entry_suspended", "entry_reversed", "entry_rejected"):
                    eid = ev.get("entry_id") or ev.get("target_entry_id")
                    if isinstance(eid, str) and eid:
                        revoked.add(eid)
        for ev in events:
            if ev.get("type") != "plan_evaluated":
                continue
            if ev.get("entry_id") in revoked:
                continue
            if ev.get("race_id") != race_id or int(ev.get("spec_version") or 0) != spec_version:
                continue
            if case_id is not None and ev.get("case_id") != case_id:
                continue
            if str(ev.get("canonical_sbean_sha256") or "").lower() == target:
                return True
    return False


def _fetch_pr_files(repo: str, pr_number: str, token: str, http_fn: Callable[..., tuple[int, Any]]) -> list[dict[str, Any]]:
    files: list[dict[str, Any]] = []
    for page in range(1, 6):
        _, batch = http_fn(
            "GET",
            f"https://api.github.com/repos/{repo}/pulls/{pr_number}/files?per_page=100&page={page}",
            token,
        )
        if not isinstance(batch, list):
            raise RuntimeError("Unexpected GitHub PR files response.")
        files.extend(item for item in batch if isinstance(item, dict))
        if len(batch) < 100:
            break
    return files


def _fetch_issue_comments(repo: str, issue_num: int, token: str, http_fn: Callable[..., tuple[int, Any]]) -> list[dict[str, Any]]:
    comments: list[dict[str, Any]] = []
    for page in range(1, 11):
        _, batch = http_fn(
            "GET",
            f"https://api.github.com/repos/{repo}/issues/{issue_num}/comments?per_page=100&page={page}",
            token,
        )
        if not isinstance(batch, list):
            raise RuntimeError("Unexpected GitHub issue comments response.")
        comments.extend(item for item in batch if isinstance(item, dict))
        if len(batch) < 100:
            break
    return comments


def _check_live_files_data_only(pr_files: Sequence[Mapping[str, Any]]) -> tuple[bool, str | None]:
    if not pr_files:
        return False, "live_files_empty"
    if len(pr_files) > screener.MAX_PR_FILES:
        return False, f"live_files_too_many:{len(pr_files)}"
    sub_dirs: set[str] = set()
    names: set[str] = set()
    for item in pr_files:
        raw_path = str(item.get("filename") or "")
        status = str(item.get("status") or "")
        if status != "added":
            return False, f"live_file_status_not_added:{raw_path}:{status}"
        norm_path, err = screener._validate_path_syntax(raw_path)
        if err or norm_path is None:
            return False, f"live_file_invalid_path:{raw_path}"
        if screener._is_forbidden_repo_path(norm_path):
            return False, f"live_file_protected_path:{norm_path}"
        parts = norm_path.split("/")
        if len(parts) != 5 or parts[0] != "submissions":
            return False, f"live_file_outside_submission_dir:{norm_path}"
        _, race_seg, ver_seg, sub_id_seg, fname = parts
        if not screener.ALGORITHM_RACE_RE.fullmatch(race_seg):
            return False, f"live_file_invalid_race:{race_seg}"
        if not screener.VERSION_SEG_RE.fullmatch(ver_seg):
            return False, f"live_file_invalid_version:{ver_seg}"
        if not screener.SUBMISSION_ID_RE.fullmatch(sub_id_seg):
            return False, f"live_file_invalid_submission_id:{sub_id_seg}"
        if fname not in screener.ALLOWED_FILENAMES:
            return False, f"live_file_disallowed_name:{fname}"
        if fname in names:
            return False, f"live_file_duplicate_name:{fname}"
        names.add(fname)
        sub_dirs.add("/".join(parts[:4]))
    if len(sub_dirs) != 1:
        return False, f"live_files_multiple_dirs:{len(sub_dirs)}"
    if "candidate.sbean" not in names or "metadata.json" not in names:
        return False, "live_files_missing_required_candidate_or_metadata"
    return True, None


def _compute_live_incumbent_cost(
    verifier_root: Path,
    race_id: str,
    spec_version: int,
    case_id: str | None,
) -> tuple[int | None, str | None, str | None]:
    """Resolve live incumbent from `verifier_root` (including overlaid `events/ledger.jsonl`)."""
    if not race_id or spec_version < 1:
        return None, None, "invalid_race_or_spec_version"
    specs = rpv.load_open_race_specs(verifier_root)
    meta = specs.get((race_id, spec_version))
    if meta is None:
        return None, None, f"race_not_open_in_verifier_root:{race_id}-v{spec_version}"
    try:
        ctx = rpv._load_case_incumbent_context(
            verifier_root,
            race_id,
            spec_version,
            case_id,
            meta["baseline_rel"],
            meta["reference_rel"],
        )
    except Exception as exc:
        return None, None, f"live_incumbent_lookup_failed:{str(exc)[:120]}"
    return int(ctx["incumbent_cost"]), str(ctx["incumbent_source"]), None


def evaluate_eligibility(
    *,
    res: Mapping[str, Any],
    signed: Mapping[str, Any] | None = None,
    pr_number: str | int | None = None,
    expected_head: str,
    live_pr: Mapping[str, Any],
    live_pr_files: Sequence[Mapping[str, Any]],
    verifier_root: Path,
    keyring_path: Path | None = None,
    check_live_incumbent: bool = True,
) -> dict[str, Any]:
    """Evaluate all **14** eligibility predicates and return a secret-free structured report."""
    expected_head_low = expected_head.strip().lower()
    eff_pr_num = pr_number if pr_number is not None else res.get("pr_number")
    accepted = res.get("accepted") is True
    proof_engine = str(res.get("proof_engine") or "")
    proof_engine_ok = proof_engine == "lean-4.14.0-isolated"
    theorem = str(res.get("theorem") or "").strip()
    theorem_present = bool(theorem)
    axioms = res.get("axioms") if isinstance(res.get("axioms"), list) else []
    axioms_ok = bool(axioms) and all(isinstance(a, str) and a in _ALLOWED_AXIOMS for a in axioms)
    if not axioms and accepted:
        axioms_ok = True
    case_id = res.get("case_id")
    all_cases_present = res.get("all_cases_present")
    case_id_ok = (all_cases_present is True) or (isinstance(case_id, str) and bool(case_id.strip()))
    authorship_mode = str(res.get("authorship_mode") or "")
    authorship_ok = authorship_mode in _ALLOWED_AUTHORSHIP
    strict_improvement = res.get("strict_improvement") is True
    head_match = bool(_SHA40_RE.fullmatch(expected_head_low)) and (
        str(res.get("pr_head_sha") or "").lower() == expected_head_low
    )

    live_head_obj = live_pr.get("head") or {}
    live_base_obj = live_pr.get("base") or {}
    live_head = str(live_head_obj.get("sha") or "").lower()
    live_base = str(live_base_obj.get("ref") or "")
    live_state = str(live_pr.get("state") or "").lower()
    live_merged = live_pr.get("merged") is True
    live_merge_sha = str(live_pr.get("merge_commit_sha") or "").lower()
    head_repo_name = str((live_head_obj.get("repo") or {}).get("full_name") or "")
    base_repo_name = str((live_base_obj.get("repo") or {}).get("full_name") or "")
    is_cross_repository = bool(head_repo_name and base_repo_name and head_repo_name != base_repo_name)
    author_association = str(live_pr.get("author_association") or "UNKNOWN")

    live_pr_head_match = bool(_SHA40_RE.fullmatch(live_head)) and live_head == expected_head_low
    live_base_is_main = live_base == "main"
    live_files_data_only, files_reason = _check_live_files_data_only(live_pr_files)

    already_merged = live_merged and live_pr_head_match and bool(_SHA40_RE.fullmatch(live_merge_sha))
    pr_state_valid = (live_state == "open" and not live_merged) or already_merged

    # Predicate 14: independent cryptographic verification of `signed-receipt.json`.
    receipt_sig_err: str | None = None
    if signed is None:
        receipt_signature_verified = False
        receipt_sig_err = "receipt_missing"
    elif eff_pr_num is None:
        receipt_signature_verified = False
        receipt_sig_err = "pr_number_missing"
    else:
        receipt_signature_verified, receipt_sig_err = verify_signed_receipt_binding(
            signed=signed,
            res=res,
            pr_number=eff_pr_num,
            expected_head=expected_head_low,
            verifier_root=verifier_root,
            keyring_path=keyring_path,
        )

    live_incumbent_cost: int | None = None
    live_incumbent_source: str | None = None
    inc_err: str | None = None
    cost = res.get("cost")
    cost_is_int = isinstance(cost, int) and not isinstance(cost, bool) and cost >= 0
    case_id_norm = case_id if isinstance(case_id, str) and case_id.strip() else None
    if already_merged:
        # Already merged at the exact attested head: skip post-merge self-comparison.
        live_incumbent_beaten = True
    elif check_live_incumbent and accepted and cost_is_int:
        sbean_sha = str(res.get("canonical_sbean_sha256") or "")
        if _has_duplicate_canonical_sbean(
            verifier_root,
            str(res.get("race_id") or ""),
            int(res.get("spec_version") or 0),
            case_id_norm,
            sbean_sha,
        ):
            live_incumbent_beaten = False
            inc_err = "duplicate_canonical_sbean_sha256"
        else:
            live_incumbent_cost, live_incumbent_source, inc_err = _compute_live_incumbent_cost(
                verifier_root,
                str(res.get("race_id") or ""),
                int(res.get("spec_version") or 0),
                case_id_norm,
            )
            live_incumbent_beaten = bool(
                inc_err is None and live_incumbent_cost is not None and int(cost) < live_incumbent_cost
            )
    else:
        live_incumbent_beaten = False
        if not accepted:
            inc_err = "not_accepted"
        elif not cost_is_int:
            inc_err = "missing_valid_cost"
        elif not check_live_incumbent:
            inc_err = "live_incumbent_check_disabled"

    predicates = {
        "accepted": accepted,
        "proof_engine_ok": proof_engine_ok,
        "theorem_present": theorem_present,
        "axioms_ok": axioms_ok,
        "case_id_ok": case_id_ok,
        "authorship_ok": authorship_ok,
        "strict_improvement": strict_improvement,
        "head_match": head_match,
        "live_pr_head_match": live_pr_head_match,
        "live_base_is_main": live_base_is_main,
        "live_files_data_only": live_files_data_only,
        "live_incumbent_beaten": live_incumbent_beaten,
        "pr_state_valid": pr_state_valid,
        "receipt_signature_verified": receipt_signature_verified,
    }

    rejection_reasons: list[str] = []
    for key, val in predicates.items():
        if not val:
            if key == "live_files_data_only" and files_reason:
                rejection_reasons.append(f"{key}:{files_reason}")
            elif key == "live_incumbent_beaten" and inc_err:
                rejection_reasons.append(f"{key}:{inc_err}")
            elif key == "live_incumbent_beaten" and live_incumbent_cost is not None:
                rejection_reasons.append(
                    f"{key}:cost_{cost}_not_lt_live_incumbent_{live_incumbent_cost}_via_{live_incumbent_source}"
                )
            elif key == "receipt_signature_verified" and receipt_sig_err:
                rejection_reasons.append(f"{key}:{receipt_sig_err}")
            else:
                rejection_reasons.append(key)

    return {
        "eligible": all(predicates.values()),
        "already_merged": already_merged,
        "merge_commit_sha": live_merge_sha if already_merged else None,
        "predicates": predicates,
        "rejection_reasons": rejection_reasons,
        "live_incumbent_cost": live_incumbent_cost,
        "live_incumbent_source": live_incumbent_source,
        "live_pr_state": live_state,
        "is_cross_repository": is_cross_repository,
        "author_association": author_association,
    }


def _format_verification_comment(
    *,
    res: Mapping[str, Any],
    signed: Mapping[str, Any],
    report: Mapping[str, Any],
    issue_num: int | None,
    merge_commit_sha: str | None = None,
    status_note: str | None = None,
    embed_receipt: bool = False,
) -> str:
    safe_race = rpv.sanitize_comment_text(res.get("race_id"), max_len=32)
    safe_case = rpv.sanitize_comment_text(res.get("case_id"), max_len=64)
    safe_auth = rpv.sanitize_comment_text(res.get("authorship_mode"), max_len=32)
    safe_src = rpv.sanitize_comment_text(
        report.get("live_incumbent_source") or res.get("incumbent_source"), max_len=32
    )
    inc_cost = (
        report.get("live_incumbent_cost")
        if report.get("live_incumbent_cost") is not None
        else res.get("incumbent_cost")
    )
    safe_status = rpv.sanitize_comment_text(res.get("search_space_status"), max_len=48)
    safe_strat = rpv.sanitize_comment_text(res.get("proof_strategy"), max_len=48)
    safe_rej = rpv.sanitize_comment_text(res.get("rejection_category"), max_len=48)
    safe_reason = rpv.sanitize_comment_text(res.get("reason"), max_len=240)
    alg = rpv.sanitize_comment_text((signed.get("signature") or {}).get("algorithm"), max_len=48)

    lines = [
        "### Race to Zero Automated Verification Summary",
        f"- Race: `{safe_race} v{res.get('spec_version')}` (case `{safe_case}`)",
        f"- Source format: `{rpv.sanitize_comment_text(res.get('source_kind') or 'sbean', max_len=24)}`",
        f"- Authorship mode: `{safe_auth}`",
        f"- PR head SHA: `{rpv.sanitize_comment_text(res.get('pr_head_sha'), max_len=40)}`",
        f"- Verifier commit: `{rpv.sanitize_comment_text(res.get('verifier_commit_sha'), max_len=40)}`",
        f"- Accepted by Lean 4.14.0: `{res.get('accepted') is True}`",
        f"- Derived cost: `{res.get('cost')}` (case baseline: `{res.get('case_baseline_cost')}`, incumbent: `{inc_cost}` via `{safe_src}`)",
        f"- Strict improvement: `{res.get('strict_improvement') is True}`",
        f"- All cases present: `{res.get('all_cases_present')}`",
        f"- Matches reference plan: `{bool(res.get('matches_reference_plan', False))}`",
        f"- Canonical Safe Bean SHA-256: `{rpv.sanitize_comment_text(res.get('canonical_sbean_sha256'), max_len=64)}`",
        f"- Lowered IR SHA-256: `{rpv.sanitize_comment_text(res.get('lowered_ir_sha256'), max_len=64)}`",
        f"- Receipt algorithm: `{alg}`",
    ]
    if merge_commit_sha:
        lines.append(f"- Merge commit SHA: `{rpv.sanitize_comment_text(merge_commit_sha, max_len=40)}`")
    if isinstance(issue_num, int) and not isinstance(issue_num, bool) and issue_num >= 1:
        lines.append(f"- Research thread: #{issue_num}")
    if safe_status:
        lines.append(f"- Search space status: `{safe_status}`")
    if safe_strat:
        lines.append(f"- Proof strategy: `{safe_strat}`")
    if safe_rej:
        lines.append(f"- Rejection category: `{safe_rej}`")
    if report.get("rejection_reasons"):
        safe_reasons = rpv.sanitize_comment_text(", ".join(str(r) for r in report["rejection_reasons"]), max_len=240)
        lines.append(f"- Gate checks not met: `{safe_reasons}`")
    if status_note:
        lines.append(f"- Publication status: `{rpv.sanitize_comment_text(status_note, max_len=240)}`")
    if safe_reason:
        lines.append(f"- Note: `{safe_reason}`")

    prose = rpv._CLOSING_KEYWORD_RE.sub("ref ", "\n".join(lines))
    if embed_receipt:
        receipt_json = json.dumps(signed, sort_keys=True, separators=(",", ":"))
        prose += (
            "\n\n<details>\n"
            "<summary>Signed hybrid verification receipt (rtz-verification-receipt-v1)</summary>\n\n"
            "```json\n"
            f"{receipt_json}\n"
            "```\n"
            "</details>"
        )
    return prose


def _format_research_issue_update(
    *,
    res: Mapping[str, Any],
    pr_num: str,
    merge_commit_sha: str,
    previous_incumbent: int | None,
) -> str:
    discovery_id = f"RTZ-{int(pr_num):06d}"
    safe_race = rpv.sanitize_comment_text(res.get("race_id"), max_len=32)
    safe_case = rpv.sanitize_comment_text(res.get("case_id"), max_len=64)
    safe_thm = rpv.sanitize_comment_text(res.get("theorem"), max_len=160)
    safe_sbean = rpv.sanitize_comment_text(res.get("canonical_sbean_sha256"), max_len=64)
    lines = [
        f"[DISCOVERY] Verified record merged for `{safe_race} v{res.get('spec_version')}` (`{safe_case}`)",
        f"- Discovery ID: `{discovery_id}` (PR #{int(pr_num)})",
        f"- Merge commit: `{merge_commit_sha}`",
        f"- New incumbent cost: **`{res.get('cost')}`** (baseline `{res.get('case_baseline_cost')}`, previous incumbent `{previous_incumbent}`)",
        f"- Theorem: `{safe_thm}`",
        f"- Canonical Safe Bean SHA-256: `{safe_sbean}`",
    ]
    return rpv._CLOSING_KEYWORD_RE.sub("ref ", "\n".join(lines))


def _receipt_sha256(signed: Mapping[str, Any]) -> str:
    raw = json.dumps(signed, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def run_publish_gate(
    *,
    repo: str,
    pr_number: str,
    expected_head: str,
    verifier_root: Path,
    res: Mapping[str, Any],
    signed: Mapping[str, Any],
    gh_token: str,
    reviewer_token: str,
    dispatch_token: str,
    keyring_path: Path | None = None,
    http_fn: Callable[..., tuple[int, Any]] = _http_json,
    run_cmd: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
    check_live_incumbent: bool = True,
) -> tuple[int, dict[str, Any]]:
    """Execute full fail-closed gate: verify receipt+live state -> App approve & merge -> post updates -> dispatch."""
    expected_head_low = expected_head.strip().lower()
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError(f"Invalid repo slug: {repo!r}.")
    if not re.fullmatch(r"[1-9][0-9]*", str(pr_number)):
        raise ValueError(f"Invalid pr_number: {pr_number!r}.")
    if not _SHA40_RE.fullmatch(expected_head_low):
        raise ValueError(f"Invalid expected_head_sha: {expected_head!r}.")

    # 1. Fetch live PR state & changed files from GitHub API.
    _, live_pr = http_fn("GET", f"https://api.github.com/repos/{repo}/pulls/{pr_number}", gh_token)
    if not isinstance(live_pr, Mapping):
        raise RuntimeError("Unexpected GitHub PR API response.")
    live_pr_files = _fetch_pr_files(repo, str(pr_number), gh_token, http_fn)

    # 2. Evaluate all 14 eligibility predicates (incl. independent PQ signature verification).
    report = evaluate_eligibility(
        res=res,
        signed=signed,
        pr_number=pr_number,
        expected_head=expected_head_low,
        live_pr=live_pr,
        live_pr_files=live_pr_files,
        verifier_root=verifier_root,
        keyring_path=keyring_path,
        check_live_incumbent=check_live_incumbent,
    )
    issue_num = res.get("research_issue_number")
    if not isinstance(issue_num, int) or isinstance(issue_num, bool) or issue_num < 1:
        issue_num = rpv.lookup_research_issue_number(
            verifier_root,
            str(res.get("race_id") or "") or None,
            int(res.get("spec_version") or 0),
            str(res.get("case_id") or "") or None,
        )

    def _post_pr_comment(body: str, *, token_for_gh: str = gh_token) -> None:
        env = {**os.environ, "GH_TOKEN": token_for_gh}
        run_cmd(["gh", "pr", "comment", str(pr_number), "--repo", repo, "--body", body], check=True, env=env)

    # Case A: Not eligible (invalid math, bad signature, mixed PR, tie, duplicate sbean, stale incumbent/head, etc.)
    if not report["eligible"]:
        _post_pr_comment(
            _format_verification_comment(
                res=res,
                signed=signed,
                report=report,
                issue_num=issue_num,
                status_note="not merged (gate predicates not met)",
            )
        )
        outcome = {**report, "action": "rejected_not_merged", "dispatched": False, "issue_comment_posted": False}
        if res.get("accepted") is not True or not report["predicates"]["receipt_signature_verified"]:
            outcome["exit_reason"] = "verification_or_signature_failed"
            return 1, outcome
        return 0, outcome

    # Case B: Eligible, verify required minimal-scope tokens BEFORE merging!
    if not report["already_merged"] and not reviewer_token.strip():
        _post_pr_comment(
            _format_verification_comment(
                res=res,
                signed=signed,
                report=report,
                issue_num=issue_num,
                status_note="receipt verified; merge held because dedicated reviewer App token is not configured",
            )
        )
        return 1, {
            **report,
            "action": "held_missing_reviewer_credential",
            "dispatched": False,
            "issue_comment_posted": False,
            "exit_reason": "missing_reviewer_credential",
        }
    if not dispatch_token.strip():
        _post_pr_comment(
            _format_verification_comment(
                res=res,
                signed=signed,
                report=report,
                issue_num=issue_num,
                status_note="receipt verified; merge held because data-lane dispatch credential is not configured",
            )
        )
        return 1, {
            **report,
            "action": "held_missing_dispatch_credential",
            "dispatched": False,
            "issue_comment_posted": False,
            "exit_reason": "missing_dispatch_credential",
        }

    # Case C: Approve via dedicated App reviewer token & merge (unless already merged at exact expected head).
    merge_commit_sha = report.get("merge_commit_sha")
    if report["already_merged"]:
        approved = False
    else:
        receipt_digest = _receipt_sha256(signed)
        review_body = rpv._CLOSING_KEYWORD_RE.sub(
            "ref ",
            (
                f"Automated Lean 4.14.0 verification approved commit `{expected_head_low}`.\n"
                f"- Theorem: `{rpv.sanitize_comment_text(res.get('theorem'), max_len=160)}`\n"
                f"- Axioms: `{rpv.sanitize_comment_text(', '.join(res.get('axioms') or []), max_len=120)}`\n"
                f"- Canonical Safe Bean SHA-256: `{rpv.sanitize_comment_text(res.get('canonical_sbean_sha256'), max_len=64)}`\n"
                f"- Signed receipt SHA-256: `{receipt_digest}`"
            ),
        )
        http_fn(
            "POST",
            f"https://api.github.com/repos/{repo}/pulls/{pr_number}/reviews",
            reviewer_token.strip(),
            payload={"event": "APPROVE", "commit_id": expected_head_low, "body": review_body},
        )
        approved = True

        # Fail loud on merge error — NO `--admin`, NO error swallowing!
        merge_env = {**os.environ, "GH_TOKEN": reviewer_token.strip()}
        run_cmd(
            [
                "gh", "pr", "merge", str(pr_number), "--repo", repo,
                "--squash", "--match-head-commit", expected_head_low,
            ],
            check=True,
            env=merge_env,
        )

        # Re-query live PR API to confirm `merged is True` + 40-char `merge_commit_sha`.
        _, post_pr = http_fn("GET", f"https://api.github.com/repos/{repo}/pulls/{pr_number}", gh_token)
        if not isinstance(post_pr, Mapping) or post_pr.get("merged") is not True:
            raise RuntimeError(f"PR #{pr_number} merge confirmation failed: live merged != true.")
        merge_commit_sha = str(post_pr.get("merge_commit_sha") or "").strip().lower()
        if not _SHA40_RE.fullmatch(merge_commit_sha):
            raise RuntimeError(f"PR #{pr_number} merge confirmation failed: invalid merge_commit_sha {merge_commit_sha!r}.")

    assert merge_commit_sha is not None and _SHA40_RE.fullmatch(merge_commit_sha)

    # Post-merge Step 1: PR comment embedding canonical signed receipt JSON for automated recovery.
    _post_pr_comment(
        _format_verification_comment(
            res=res,
            signed=signed,
            report=report,
            issue_num=issue_num,
            merge_commit_sha=merge_commit_sha,
            status_note="already merged; reconciled post-merge" if report["already_merged"] else "approved, merged, and dispatched",
            embed_receipt=True,
        )
    )

    # Post-merge Step 2: idempotent non-closing update on canonical Research Issue.
    issue_comment_posted = False
    if isinstance(issue_num, int) and not isinstance(issue_num, bool) and issue_num >= 1:
        existing_comments = _fetch_issue_comments(repo, issue_num, gh_token, http_fn)
        already_noted = any(
            merge_commit_sha in str(c.get("body") or "").lower()
            for c in existing_comments
        )
        if not already_noted:
            issue_body = _format_research_issue_update(
                res=res,
                pr_num=str(pr_number),
                merge_commit_sha=merge_commit_sha,
                previous_incumbent=report.get("live_incumbent_cost")
                if report.get("live_incumbent_cost") is not None
                else res.get("incumbent_cost"),
            )
            http_fn(
                "POST",
                f"https://api.github.com/repos/{repo}/issues/{issue_num}/comments",
                gh_token,
                payload={"body": issue_body},
            )
            issue_comment_posted = True

    # Post-merge Step 3: dispatch data lane AFTER confirmed merge (with `merge_commit_sha`).
    receipt_b64 = base64.b64encode(
        json.dumps(signed, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).decode("ascii")
    status, _ = http_fn(
        "POST",
        _DATA_LANE_WORKFLOW_URL,
        dispatch_token.strip(),
        payload={
            "ref": "main",
            "inputs": {
                "pr_number": str(pr_number),
                "pr_head_sha": expected_head_low,
                "merge_commit_sha": merge_commit_sha,
                "submission_id": str(res.get("submission_id") or ""),
                "race_id": str(res.get("race_id") or ""),
                "spec_version": str(res.get("spec_version") or ""),
                "receipt_json_b64": receipt_b64,
            },
        },
    )
    if not (200 <= int(status) < 300):
        raise RuntimeError(f"Data-lane workflow dispatch returned unexpected HTTP {status}.")

    outcome = {
        **report,
        "action": "reconciled_already_merged" if report["already_merged"] else "approved_merged_dispatched",
        "approved": approved,
        "merge_commit_sha": merge_commit_sha,
        "issue_number": issue_num,
        "issue_comment_posted": issue_comment_posted,
        "dispatched": True,
        "dispatch_http_status": int(status),
    }
    return 0, outcome


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fail-closed PR approval, merge, and data-lane dispatch gate.")
    parser.add_argument("--repo", required=True)
    parser.add_argument("--pr-number", required=True)
    parser.add_argument("--expected-head-sha", required=True)
    parser.add_argument("--verifier-root", required=True)
    parser.add_argument("--verification-result", required=True)
    parser.add_argument("--signed-receipt", required=True)
    parser.add_argument("--keyring", default=None)
    parser.add_argument("--report-out", default=None)
    args = parser.parse_args(argv)

    gh_token = os.environ.get("GH_TOKEN", "").strip()
    if not gh_token:
        raise SystemExit("ERROR: GH_TOKEN is required.")
    reviewer_token = os.environ.get("GH_REVIEW_MERGE_TOKEN", "").strip()
    dispatch_token = (
        os.environ.get("RTZ_APP_DISPATCH_TOKEN", "").strip()
        or os.environ.get("RTZ_DATA_LANE_DISPATCH_TOKEN", "").strip()
    )

    res = rpv.parse_strict_json_bytes(
        Path(args.verification_result).read_bytes(), label="verification-result.json"
    )
    signed = rpv.parse_strict_json_bytes(
        Path(args.signed_receipt).read_bytes(), label="signed-receipt.json"
    )

    try:
        rc, outcome = run_publish_gate(
            repo=args.repo,
            pr_number=args.pr_number,
            expected_head=args.expected_head_sha,
            verifier_root=Path(args.verifier_root),
            res=res,
            signed=signed,
            gh_token=gh_token,
            reviewer_token=reviewer_token,
            dispatch_token=dispatch_token,
            keyring_path=Path(args.keyring) if args.keyring else None,
        )
    except Exception as exc:
        safe_msg = _redact_secrets(str(exc), (gh_token, reviewer_token, dispatch_token))
        err_report = {"ok": False, "error": safe_msg}
        if args.report_out:
            Path(args.report_out).write_text(json.dumps(err_report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(err_report, indent=2, sort_keys=True))
        return 1

    if args.report_out:
        Path(args.report_out).write_text(json.dumps(outcome, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(outcome, indent=2, sort_keys=True))
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
