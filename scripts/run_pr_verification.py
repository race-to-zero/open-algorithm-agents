#!/usr/bin/env python3
# Copyright 2026 Race to Zero contributors
# SPDX-License-Identifier: Apache-2.0
"""Isolated Lean 4.14.0 PR verification and hybrid PQ receipt signer.

Pure Python 3.12+ stdlib (imports pinned `race-to-zero-engine` modules from
`--verifier-root`). Never executes contributor-supplied code.

Subcommands:
- `download-pr`: Fetch screened PR candidate files via GitHub REST API into an
  isolated directory (verifying regular file type, mode 100644, byte limits, and
  SHA-256 against `screen-report.json`).
- `verify`: Run semantic + Lean 4.14.0 replay + axiom audit inside a
  resource-bounded, secret-free subprocess (`resource.setrlimit`) against open
  races loaded dynamically from `challenges/open_races.json` and write
  `verification-result.json`.
- `sign-receipt`: (Job 2 ONLY) Read `RTZ_VERIFIER_ED25519_PRIVATE_KEY_PEM` and
  `RTZ_VERIFIER_ML_DSA_65_PRIVATE_KEY_PEM` from env into `0600` temp files,
  sign an `rtz-verification-receipt-v1` with `hybrid-ed25519-ml-dsa-65`
  (OpenSSL >= 3.5), verify against `verifier/transparency/keyring.json`, and
  shred temp key files immediately.
"""

from __future__ import annotations

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import shutil
import subprocess
import sys
import tempfile
from typing import Any, Mapping, Sequence
import urllib.error
import urllib.parse
import urllib.request

ED25519_KEY_ID = "rtz-ci-verifier-ed25519-v1"
MLDSA65_KEY_ID = "rtz-ci-verifier-mldsa65-v1"
HYBRID_ALGORITHM = "hybrid-ed25519-ml-dsa-65"
RESULT_SCHEMA_VERSION = "rtz-pr-verification-result-v1"
ENGINE_REPO_ID = 1515109377
FLAGSHIP_REPO_ID = 1515721584

ALLOWED_AXIOMS: frozenset[str] = frozenset({
    "propext",
    "Classical.choice",
    "Quot.sound",
})

ALLOWED_AUTHORSHIP_MODES: frozenset[str] = frozenset({
    "human",
    "ai_assisted",
    "agent",
})

# Only formally cleared, clean-room CPU races may run competitive verification.
SUPPORTED_OPEN_RACES: dict[tuple[str, int], dict[str, Any]] = {
    ("N03", 2): {
        "replay_race_id": "n03-competitive-v2",
        "baseline_rel": "challenges/N03/v2/baseline.json",
        "reference_rel": "challenges/N03/v2/examples/improved_candidate.json",
        "contract_rel": "challenges/N03/v2/challenge.toml",
        "expected_theorem": "RaceToZero.N03Competitive.checkCase_sound",
        "use_semantic_checker": True,
    },
    ("O02", 1): {
        "replay_race_id": "o02-topk-v1",
        "baseline_rel": "challenges/O02/v1/baseline.json",
        "reference_rel": "challenges/O02/v1/examples/improved_candidate.json",
        "contract_rel": "challenges/O02/v1/challenge.toml",
        "expected_theorem": "RaceToZero.O02TopK.checkO02Case_sound",
        "use_semantic_checker": True,
    },
}


def load_open_race_specs(verifier_root: Path) -> dict[tuple[str, int], dict[str, Any]]:
    """Load open race specs dynamically from `verifier_root/challenges/open_races.json`.

    Always preserves `SUPPORTED_OPEN_RACES` (`N03 v2`, `O02 v1`) backwards-compatibly.
    """
    specs: dict[tuple[str, int], dict[str, Any]] = {k: dict(v) for k, v in SUPPORTED_OPEN_RACES.items()}
    reg_path = verifier_root / "challenges" / "open_races.json"
    if not reg_path.is_file():
        return specs
    doc = parse_strict_json_bytes(reg_path.read_bytes(), label="open_races.json")
    if not isinstance(doc, Mapping) or doc.get("schema_version") != "rtz-open-races-v1":
        raise ValueError("Invalid open_races.json schema_version; expected 'rtz-open-races-v1'.")
    for r in doc.get("races") or []:
        if not isinstance(r, Mapping):
            continue
        rid = str(r.get("race_id") or "")
        ver = r.get("spec_version")
        if not rid or isinstance(ver, bool) or not isinstance(ver, int) or ver < 1:
            continue
        key = (rid, ver)
        if r.get("activation_status") != "open":
            specs.pop(key, None)
            continue
        pkg = str(r.get("package_path") or "").rstrip("/")
        if not pkg:
            continue
        existing = specs.get(key)
        entry: dict[str, Any] = {
            "replay_race_id": str(r.get("slug") or f"{rid.lower()}-v{ver}"),
            "baseline_rel": f"{pkg}/baseline.json",
            "reference_rel": f"{pkg}/examples/improved_candidate.json",
            "contract_rel": f"{pkg}/challenge.toml",
            "expected_theorem": str(r.get("lean_theorem") or ""),
            "use_semantic_checker": bool(existing.get("use_semantic_checker")) if existing else False,
            "checker_family": r.get("checker_family"),
            "alg_block": r.get("alg_block"),
            "alg_submode": r.get("alg_submode"),
            "scope_disclaimer": r.get("scope_disclaimer"),
            "source": r.get("source"),
            "open_races_case_map": {
                str(c["case_id"]): c
                for c in (r.get("cases") or [])
                if isinstance(c, Mapping) and c.get("case_id")
            },
        }
        if existing:
            for k_keep in ("replay_race_id", "baseline_rel", "reference_rel", "contract_rel", "expected_theorem"):
                entry[k_keep] = existing[k_keep]
        specs[key] = entry
    return specs


def lookup_research_issue_number(
    verifier_root: Path,
    race_id: str | None,
    spec_version: int,
    case_id: str | None,
) -> int | None:
    """Resolve canonical non-closing GitHub Issue number strictly by immutable ID tuple."""
    if not race_id:
        return None
    reg_path = verifier_root / "community" / "research_issues.json"
    if not reg_path.is_file():
        return None
    try:
        doc = parse_strict_json_bytes(reg_path.read_bytes(), label="research_issues.json")
    except ValueError:
        return None
    if not isinstance(doc, Mapping) or doc.get("repository_id") != FLAGSHIP_REPO_ID:
        return None
    exact_match: int | None = None
    race_match: int | None = None
    for item in doc.get("issues") or []:
        if not isinstance(item, Mapping):
            continue
        if item.get("race_id") != race_id or int(item.get("spec_version") or 0) != spec_version:
            continue
        num = item.get("issue_number")
        if isinstance(num, bool) or not isinstance(num, int) or num < 1:
            continue
        item_case = item.get("case_id")
        if case_id is not None and item_case == case_id:
            exact_match = num
            break
        if item_case is None:
            race_match = num
    return exact_match if exact_match is not None else race_match

_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_SHA1_RE = re.compile(r"^[0-9a-f]{40}$")
_MAX_DOWNLOAD_BYTES = 128 * 1024


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compute_verification_cache_key(
    *,
    verifier_commit_sha: str,
    race_id: str,
    spec_version: int,
    case_id: str | None,
    canonical_sbean_sha256: str,
) -> str:
    """Deterministic content-addressed cache key for identical verification tuples.

    Key binds exact pinned verifier commit, race, version, case, and canonical
    `.sbean` digest. Cache entries are strictly informational / reuse-safe ONLY
    for identical non-winning duplicate/rejected evaluations and must NEVER
    bypass live Lean 4.14.0 verification for a novel or winning candidate.
    """
    vsha = str(verifier_commit_sha or "").strip().lower()
    csha = str(canonical_sbean_sha256 or "").strip().lower()
    rid = str(race_id or "").strip()
    if not _SHA1_RE.fullmatch(vsha):
        raise ValueError(f"Invalid verifier_commit_sha for cache key: {verifier_commit_sha!r}")
    if not rid:
        raise ValueError("race_id must be non-empty for cache key.")
    if isinstance(spec_version, bool) or not isinstance(spec_version, int) or spec_version < 1:
        raise ValueError(f"Invalid spec_version for cache key: {spec_version!r}")
    if case_id is not None and not str(case_id).strip():
        raise ValueError("case_id must be None or non-empty string for cache key.")
    if not _SHA256_RE.fullmatch(csha):
        raise ValueError(f"Invalid canonical_sbean_sha256 for cache key: {canonical_sbean_sha256!r}")
    payload = json.dumps(
        {
            "canonical_sbean_sha256": csha,
            "case_id": None if case_id is None else str(case_id).strip(),
            "race_id": rid,
            "spec_version": spec_version,
            "verifier_commit_sha": vsha,
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return _sha256_bytes(payload)


def lookup_reusable_non_winning_cache(
    cache_dir: Path | None,
    cache_key: str,
) -> dict[str, Any] | None:
    """Read a cached non-winning result only; NEVER bypasses Lean for winning candidates."""
    if cache_dir is None or not _SHA256_RE.fullmatch(str(cache_key or "").strip().lower()):
        return None
    entry_path = Path(cache_dir) / f"{cache_key.lower()}.json"
    if not entry_path.is_file() or entry_path.is_symlink():
        return None
    try:
        doc = parse_strict_json_bytes(entry_path.read_bytes(), label=entry_path.name)
    except (OSError, ValueError):
        return None
    if not isinstance(doc, Mapping) or doc.get("cache_key") != cache_key.lower():
        return None
    # Hard invariant: never short-circuit accepted/winning candidates from cache.
    if doc.get("accepted") is True or doc.get("strict_improvement") is True:
        return None
    return dict(doc)


def parse_strict_json_bytes(raw: bytes, *, label: str = "<json>") -> Any:
    """Strictly parse UTF-8 JSON rejecting duplicate keys and NaN/Infinity."""
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError(f"{label}: invalid UTF-8 ({exc}).") from exc

    def _no_dup_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        obj: dict[str, Any] = {}
        for k, v in pairs:
            if k in obj:
                raise ValueError(f"{label}: duplicate JSON key {k!r}.")
            obj[k] = v
        return obj

    def _reject_const(token: str) -> Any:
        raise ValueError(f"{label}: non-finite JSON constant {token!r} rejected.")

    try:
        return json.loads(
            text,
            object_pairs_hook=_no_dup_pairs,
            parse_constant=_reject_const,
        )
    except json.JSONDecodeError as exc:
        raise ValueError(f"{label}: malformed JSON ({exc.msg}).") from exc


_CLOSING_KEYWORD_RE = re.compile(
    r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s*:?\s*"
    r"(?=(?:https?://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/issues/|"
    r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+#|gh-|#)[0-9]+\b)",
    re.IGNORECASE,
)


def sanitize_comment_text(value: Any, *, max_len: int = 240) -> str:
    """Strip backticks, newlines, control chars, and PR closing keywords; cap length."""
    if value is None:
        return ""
    text = str(value)
    cleaned = "".join(
        " " if (ch in ("`", "\r", "\n") or ord(ch) < 32 or ord(ch) == 127) else ch
        for ch in text
    )
    cleaned = _CLOSING_KEYWORD_RE.sub("ref ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:max_len]


def find_merged_workflow_run_pr(
    closed_prs: Sequence[Mapping[str, Any]],
    *,
    head_sha: str,
    head_repo: str,
    head_branch: str,
    base_ref: str = "main",
) -> Mapping[str, Any] | None:
    """Return the unique **merged** PR matching the exact 4-tuple, or ``None``.

    Fails closed (raises ``ValueError``) on invalid inputs or ambiguous
    duplicate matches. Closed-but-unmerged PRs are ignored so only genuine
    post-merge ``workflow_run`` echoes are eligible for a harmless skip.
    """
    if not _SHA1_RE.fullmatch(head_sha):
        raise ValueError(f"Invalid head_sha: {head_sha!r}.")
    if not head_repo or not head_branch:
        raise ValueError("head_repo and head_branch are required to resolve a workflow_run PR safely.")

    matches: list[tuple[str, int, Mapping[str, Any]]] = []
    for item in closed_prs:
        if not isinstance(item, Mapping):
            continue
        state = item.get("state")
        if state is not None and state != "closed":
            continue
        merged_at = item.get("merged_at")
        if not isinstance(merged_at, str) or not merged_at.strip():
            continue
        base_obj = item.get("base") or {}
        head_obj = item.get("head") or {}
        head_repo_obj = head_obj.get("repo") or {}
        if base_obj.get("ref") != base_ref:
            continue
        if head_obj.get("sha") != head_sha:
            continue
        if head_repo_obj.get("full_name") != head_repo:
            continue
        if head_obj.get("ref") != head_branch:
            continue
        num = item.get("number")
        if isinstance(num, int) and not isinstance(num, bool) and num >= 1:
            matches.append((str(item.get("created_at") or ""), num, item))

    matches.sort(key=lambda triple: (triple[0], triple[1]))
    if len(matches) > 1:
        raise ValueError(
            f"Expected at most 1 merged PR matching base={base_ref}, repo={head_repo}, "
            f"branch={head_branch}, head_sha={head_sha}; found {len(matches)}."
        )
    return matches[0][2] if matches else None


def fetch_paginated_closed_prs_for_head(
    repo: str,
    token: str,
    *,
    head_repo: str,
    head_branch: str,
    max_pages: int = 3,
) -> list[dict[str, Any]]:
    """Fetch closed PRs filtered by ``head=<owner>:<branch>`` (bounded to ``max_pages * 100``)."""
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError(f"Invalid repo slug: {repo!r}.")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", head_repo):
        raise ValueError(f"Invalid head_repo slug: {head_repo!r}.")
    if not head_branch:
        raise ValueError("head_branch is required.")
    owner = head_repo.split("/", 1)[0]
    head_param = urllib.parse.quote(f"{owner}:{head_branch}", safe=":")
    all_prs: list[dict[str, Any]] = []
    for page in range(1, max_pages + 1):
        batch = _github_api_json(
            f"https://api.github.com/repos/{repo}/pulls?state=closed&head={head_param}"
            f"&sort=updated&direction=desc&per_page=100&page={page}",
            token,
        )
        if not isinstance(batch, list):
            raise ValueError("Unexpected GitHub pulls API response.")
        all_prs.extend(item for item in batch if isinstance(item, dict))
        if len(batch) < 100:
            break
    return all_prs


def resolve_workflow_run_pr_or_merged_skip(
    open_prs: Sequence[Mapping[str, Any]],
    *,
    head_sha: str,
    head_repo: str,
    head_branch: str,
    base_ref: str = "main",
    repo: str | None = None,
    token: str | None = None,
    closed_prs: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Resolve an open PR for a ``workflow_run``, or return a harmless skip if already merged.

    Security invariants preserved:
    - Still matches ALL 4 fields: ``base.ref``, ``head.sha``, ``head.repo.full_name``, ``head.ref``.
    - Only skips when a **merged** PR (non-empty ``merged_at``) uniquely matches that exact 4-tuple.
    - Closed-but-unmerged PRs, unknown refs, missing auth/API errors, and duplicate matches raise ``ValueError``.
    """
    if not _SHA1_RE.fullmatch(head_sha):
        raise ValueError(f"Invalid head_sha: {head_sha!r}.")
    if not head_repo or not head_branch:
        raise ValueError("head_repo and head_branch are required to resolve a workflow_run PR safely.")

    matches: list[tuple[str, int]] = []
    for item in open_prs:
        if not isinstance(item, Mapping):
            continue
        base_obj = item.get("base") or {}
        head_obj = item.get("head") or {}
        head_repo_obj = head_obj.get("repo") or {}
        if base_obj.get("ref") != base_ref:
            continue
        if head_obj.get("sha") != head_sha:
            continue
        if head_repo_obj.get("full_name") != head_repo:
            continue
        if head_obj.get("ref") != head_branch:
            continue
        num = item.get("number")
        if isinstance(num, int) and not isinstance(num, bool) and num >= 1:
            matches.append((str(item.get("created_at") or ""), num))

    matches.sort(key=lambda pair: (pair[0], pair[1]))
    if len(matches) == 1:
        return {
            "status": "open",
            "pr_number": matches[0][1],
            "pr_is_open": True,
            "skipped": False,
            "reason": None,
        }
    if len(matches) > 1:
        raise ValueError(
            f"Expected exactly 1 open PR matching base={base_ref}, repo={head_repo}, "
            f"branch={head_branch}, head_sha={head_sha}; found {len(matches)}."
        )

    # 0 open PRs matched — check if a merged PR already exists for this exact 4-tuple.
    candidate_closed: Sequence[Mapping[str, Any]] | None = closed_prs
    if candidate_closed is None and repo and token:
        candidate_closed = fetch_paginated_closed_prs_for_head(
            repo,
            token,
            head_repo=head_repo,
            head_branch=head_branch,
        )
    if candidate_closed is not None:
        merged_pr = find_merged_workflow_run_pr(
            candidate_closed,
            head_sha=head_sha,
            head_repo=head_repo,
            head_branch=head_branch,
            base_ref=base_ref,
        )
        if merged_pr is not None:
            pr_num = int(merged_pr["number"])
            return {
                "status": "skipped_already_merged",
                "pr_number": pr_num,
                "pr_is_open": False,
                "skipped": True,
                "merged_at": merged_pr.get("merged_at"),
                "merge_commit_sha": merged_pr.get("merge_commit_sha"),
                "reason": (
                    f"Skipping post-merge workflow_run echo: PR #{pr_num} already merged for "
                    f"base={base_ref}, repo={head_repo}, branch={head_branch}, head_sha={head_sha}."
                ),
            }

    raise ValueError(
        f"Expected exactly 1 open PR matching base={base_ref}, repo={head_repo}, "
        f"branch={head_branch}, head_sha={head_sha}; found 0."
    )


def resolve_workflow_run_pr(
    open_prs: Sequence[Mapping[str, Any]],
    *,
    head_sha: str,
    head_repo: str,
    head_branch: str,
    base_ref: str = "main",
    repo: str | None = None,
    token: str | None = None,
    closed_prs: Sequence[Mapping[str, Any]] | None = None,
) -> int:
    """Deterministically resolve the single matching open PR for a `workflow_run`.

    Fails closed unless `len(matches) == 1` matching ALL of:
    - `base.ref == base_ref` (default `"main"`)
    - `head.sha == head_sha`
    - `head.repo.full_name == head_repo`
    - `head.ref == head_branch`
    """
    outcome = resolve_workflow_run_pr_or_merged_skip(
        open_prs,
        head_sha=head_sha,
        head_repo=head_repo,
        head_branch=head_branch,
        base_ref=base_ref,
        repo=repo,
        token=token,
        closed_prs=closed_prs,
    )
    if outcome.get("status") != "open":
        raise ValueError(str(outcome.get("reason") or "No open PR matched workflow_run."))
    return int(outcome["pr_number"])


def fetch_paginated_open_prs(repo: str, token: str, *, max_pages: int = 10) -> list[dict[str, Any]]:
    """Fetch open PRs across pages (bounded to `max_pages * 100`)."""
    all_prs: list[dict[str, Any]] = []
    for page in range(1, max_pages + 1):
        batch = _github_api_json(
            f"https://api.github.com/repos/{repo}/pulls?state=open&sort=created&direction=asc&per_page=100&page={page}",
            token,
        )
        if not isinstance(batch, list):
            raise ValueError("Unexpected GitHub pulls API response.")
        all_prs.extend(item for item in batch if isinstance(item, dict))
        if len(batch) < 100:
            break
    return all_prs


def _shred_file(path: Path) -> None:
    """Overwrite a temporary secret file with zeros and unlink it."""
    try:
        if path.is_file():
            size = max(1, path.stat().st_size)
            with path.open("r+b") as fh:
                fh.write(b"\x00" * size)
                fh.flush()
                os.fsync(fh.fileno())
            path.unlink()
    except OSError:
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass


def _write_secret_temp(dirpath: Path, name: str, content: str) -> Path:
    path = dirpath / name
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(content if content.endswith("\n") else content + "\n")
            fh.flush()
            os.fsync(fh.fileno())
    except Exception:
        _shred_file(path)
        raise
    return path


def _github_api_json(url: str, token: str) -> Any:
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "race-to-zero-pr-verifier",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read(2 * 1024 * 1024 + 1)
            if len(raw) > 2 * 1024 * 1024:
                raise ValueError(f"GitHub API response exceeded 2 MiB for {url}.")
            return json.loads(raw.decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise ValueError(f"GitHub API HTTP {exc.code} for {url}.") from exc


def download_screened_candidate(
    *,
    repo: str,
    head_sha: str,
    screen_report: Mapping[str, Any],
    out_dir: Path,
    token: str,
) -> dict[str, Any]:
    """Download screened PR candidate + metadata via REST API with digest binding."""
    if screen_report.get("ok") is not True:
        raise ValueError("Refusing to download candidate: screen-report.json did not pass.")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError(f"Invalid repo slug: {repo!r}.")
    if not _SHA1_RE.fullmatch(head_sha):
        raise ValueError(f"Invalid head_sha: {head_sha!r}.")

    sub_dir = str(screen_report.get("submission_dir") or "")
    cand_file = str(screen_report.get("candidate_file") or "")
    expected_sha = str(screen_report.get("candidate_sha256") or "")
    if not sub_dir.startswith("submissions/") or not cand_file or not _SHA256_RE.fullmatch(expected_sha):
        raise ValueError("screen-report.json is missing submission_dir, candidate_file, or candidate_sha256.")

    out_dir.mkdir(parents=True, exist_ok=True)
    downloaded: list[str] = []
    total = 0
    for name in (cand_file, "metadata.json"):
        rel_path = f"{sub_dir}/{name}"
        encoded = "/".join(urllib.parse.quote(p, safe="") for p in rel_path.split("/"))
        meta = _github_api_json(
            f"https://api.github.com/repos/{repo}/contents/{encoded}?ref={head_sha}",
            token,
        )
        if not isinstance(meta, dict) or meta.get("type") != "file" or meta.get("encoding") != "base64":
            raise ValueError(f"Refusing non-regular file from GitHub API: {rel_path}.")
        raw = base64.b64decode(str(meta.get("content") or ""), validate=False)
        total += len(raw)
        if total > _MAX_DOWNLOAD_BYTES:
            raise ValueError("Downloaded candidate payload exceeds 128 KiB ceiling.")
        if name == cand_file:
            actual = _sha256_bytes(raw)
            if actual != expected_sha:
                raise ValueError(f"Candidate SHA-256 mismatch: expected {expected_sha}, got {actual}.")
        (out_dir / name).write_bytes(raw)
        downloaded.append(name)

    return {"ok": True, "submission_dir": sub_dir, "files": downloaded, "candidate_sha256": expected_sha}


def _apply_worker_rlimits(cpu_seconds: int = 120, mem_bytes: int = 8 * 1024 * 1024 * 1024) -> None:
    resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds))
    resource.setrlimit(resource.RLIMIT_FSIZE, (64 * 1024 * 1024, 64 * 1024 * 1024))
    resource.setrlimit(resource.RLIMIT_AS, (mem_bytes, mem_bytes))


def _extract_case_cost(case_obj: Any) -> int | None:
    """Extract strict integer cost from a baseline/reference case object."""
    if not isinstance(case_obj, Mapping):
        return None
    for key in ("compare_exchanges", "total_cost", "cost"):
        val = case_obj.get(key)
        if isinstance(val, int) and not isinstance(val, bool) and val >= 0:
            return val
    return None


def _canonicalize_case_plan(race_id: str, plan_obj: Any) -> dict[str, Any] | None:
    """Extract structural plan fields for reference-plan equality comparison."""
    if not isinstance(plan_obj, Mapping):
        return None
    if race_id == "O02":
        if "wires" not in plan_obj:
            return None
        return {
            "wires": plan_obj.get("wires"),
            "cert_nodes": plan_obj.get("cert_nodes"),
        }
    if race_id == "N03":
        if "order" not in plan_obj:
            return None
        return {"order": plan_obj.get("order")}
    out = {k: v for k, v in plan_obj.items() if k not in ("case_id", "total_cost", "cost", "parent_id", "inputs", "outputs", "width", "top_k")}
    if isinstance(out.get("script"), list):
        out["script"] = [
            f"{op[0]}({op[1]})" if isinstance(op, list) and len(op) == 2 else op
            for op in out["script"]
        ]
    return out


def _load_case_incumbent_context(
    verifier_root: Path,
    race_id: str,
    spec_version: int,
    case_id: str | None,
    baseline_rel: str,
    reference_rel: str,
) -> dict[str, Any]:
    """Resolve per-case baseline, verified reference floor, and active competitive incumbent.

    NEVER falls back to an aggregate multi-case baseline (e.g. 663) when `case_id` is set.
    """
    base_path = verifier_root / baseline_rel
    cases_ref_cost: int | None = None
    if base_path.is_file():
        base_doc = parse_strict_json_bytes(base_path.read_bytes(), label=baseline_rel)
        base_cases = base_doc.get("cases") if isinstance(base_doc, Mapping) else None
        is_multi_case_race = isinstance(base_cases, Mapping) and len(base_cases) > 1

        if case_id is not None:
            if not isinstance(base_cases, Mapping) or case_id not in base_cases:
                raise ValueError(f"Unknown case_id {case_id!r} for ({race_id}, v{spec_version}) in {baseline_rel}.")
            case_baseline_cost = _extract_case_cost(base_cases[case_id])
            if case_baseline_cost is None:
                raise ValueError(f"Missing valid integer baseline cost for case {case_id!r} in {baseline_rel}.")
        else:
            if is_multi_case_race:
                raise ValueError(f"Multi-case race ({race_id}, v{spec_version}) requires explicit case_id.")
            top_cost = base_doc.get("total_cost") if isinstance(base_doc, Mapping) else None
            case_baseline_cost = top_cost if isinstance(top_cost, int) and not isinstance(top_cost, bool) else None
            if case_baseline_cost is None:
                raise ValueError(f"Missing valid integer baseline cost in {baseline_rel}.")
    else:
        cases_path = base_path.parent / "cases.json"
        if not cases_path.is_file():
            raise ValueError(f"Frozen baseline file missing: {baseline_rel}")
        cases_doc = parse_strict_json_bytes(cases_path.read_bytes(), label=str(cases_path.relative_to(verifier_root)))
        cases_list = cases_doc.get("cases") if isinstance(cases_doc, Mapping) else None
        if not isinstance(cases_list, list) or not cases_list:
            raise ValueError(f"Invalid or empty cases list in {cases_path.relative_to(verifier_root)}.")
        is_multi_case_race = len(cases_list) > 1
        target_case: Mapping[str, Any] | None = None
        if case_id is not None:
            for item in cases_list:
                if isinstance(item, Mapping) and item.get("case_id") == case_id:
                    target_case = item
                    break
            if target_case is None:
                raise ValueError(
                    f"Unknown case_id {case_id!r} for ({race_id}, v{spec_version}) in "
                    f"{cases_path.relative_to(verifier_root)}."
                )
        else:
            if is_multi_case_race:
                raise ValueError(f"Multi-case race ({race_id}, v{spec_version}) requires explicit case_id.")
            target_case = cases_list[0] if isinstance(cases_list[0], Mapping) else None
            if target_case is None:
                raise ValueError(f"Invalid case entry in {cases_path.relative_to(verifier_root)}.")
        bc = target_case.get("baseline_cost")
        if isinstance(bc, bool) or not isinstance(bc, int) or bc < 0:
            raise ValueError(
                f"Missing valid integer baseline_cost for case {case_id!r} in "
                f"{cases_path.relative_to(verifier_root)}."
            )
        case_baseline_cost = bc
        rc = target_case.get("reference_cost")
        if not isinstance(rc, bool) and isinstance(rc, int) and rc >= 0:
            cases_ref_cost = rc

    all_cases_present = not (is_multi_case_race and bool(case_id))

    # Load verified zero-point reference floor (if present).
    reference_incumbent_cost: int | None = cases_ref_cost
    reference_case_plan: dict[str, Any] | None = None
    ref_path = verifier_root / reference_rel
    if ref_path.is_file():
        ref_doc = parse_strict_json_bytes(ref_path.read_bytes(), label=reference_rel)
        ref_cases = ref_doc.get("cases") if isinstance(ref_doc, Mapping) else None
        if case_id is not None and isinstance(ref_cases, Mapping) and case_id in ref_cases:
            ref_obj = ref_cases[case_id]
            reference_incumbent_cost = _extract_case_cost(ref_obj)
            reference_case_plan = _canonicalize_case_plan(race_id, ref_obj)
        elif case_id is None and isinstance(ref_doc, Mapping):
            v = ref_doc.get("total_cost")
            if isinstance(v, int) and not isinstance(v, bool) and v >= 0:
                reference_incumbent_cost = v
    else:
        ref_sbean_path = (
            base_path.parent / "examples" / f"reference_{case_id}.sbean"
            if case_id is not None
            else base_path.parent / "reference.sbean"
        )
        if ref_sbean_path.is_file():
            old_sys_path = list(sys.path)
            try:
                if str(verifier_root) not in sys.path:
                    sys.path.insert(0, str(verifier_root))
                from checkers.bean import sbean as _sbean_mod  # type: ignore[import-not-found]
                open_races_path = verifier_root / "challenges" / "open_races.json"
                lres = _sbean_mod.lower_sbean_to_race_ir(
                    ref_sbean_path.read_bytes(),
                    open_races_path=open_races_path if open_races_path.is_file() else None,
                )
                raw_ref_plan = lres.ir_dict.get("plan") if isinstance(lres.ir_dict, Mapping) and isinstance(lres.ir_dict.get("plan"), Mapping) else lres.ir_dict
                reference_case_plan = _canonicalize_case_plan(race_id, raw_ref_plan)
            finally:
                sys.path[:] = old_sys_path

    # Load active competitive ledger incumbent strictly matching `entry.get("case_id") == case_id`.
    ledger_incumbent_cost: int | None = None
    snap_path = verifier_root / "snapshots" / "public" / "snapshot.json"
    if snap_path.is_file():
        snap = parse_strict_json_bytes(snap_path.read_bytes(), label="snapshot.json")
        for entry in snap.get("entries", []) or []:
            if not isinstance(entry, Mapping):
                continue
            if entry.get("race_id") != race_id or int(entry.get("spec_version") or 0) != spec_version:
                continue
            if entry.get("decision") != "accepted_record":
                continue
            if entry.get("status") in ("withdrawn", "suspended", "rejected"):
                continue
            if case_id is not None:
                if entry.get("case_id") != case_id:
                    continue
            elif entry.get("case_id") is not None:
                continue
            cost = entry.get("work_cost")
            if isinstance(cost, int) and not isinstance(cost, bool) and cost >= 0:
                ledger_incumbent_cost = cost if ledger_incumbent_cost is None else min(ledger_incumbent_cost, cost)

    # Also overlay live `events/ledger.jsonl` (e.g. fetched from `origin/competition-data`).
    ledger_lower_bound: int | None = None
    ledger_path = verifier_root / "events" / "ledger.jsonl"
    if ledger_path.is_file() and ledger_path.stat().st_size > 0:
        replayed_via_engine = False
        if (verifier_root / "tools" / "scoring.py").is_file():
            try:
                old_sys_path = list(sys.path)
                if str(verifier_root) not in sys.path:
                    sys.path.insert(0, str(verifier_root))
                from tools import scoring as eng_scoring

                events = eng_scoring.load_events_jsonl(ledger_path)
                if events:
                    replay_state = eng_scoring.replay_events(events, mode="production")
                    inc = (
                        replay_state.case_incumbents.get((race_id, spec_version, case_id))
                        if case_id is not None
                        else replay_state.incumbents.get((race_id, spec_version))
                    )
                    if inc is not None:
                        c = inc.get("work_cost")
                        if isinstance(c, int) and not isinstance(c, bool) and c >= 0:
                            ledger_incumbent_cost = c if ledger_incumbent_cost is None else min(ledger_incumbent_cost, c)
                    # Extract strongest non-withdrawn lower bound for exact (race, version, case).
                    lb_map = (
                        getattr(replay_state, "lower_bound_incumbents", None)
                        or getattr(replay_state, "case_lower_bounds", None)
                        or getattr(replay_state, "lower_bounds", None)
                    )
                    if isinstance(lb_map, Mapping):
                        lb_rec = (
                            lb_map.get((race_id, spec_version, case_id))
                            if case_id is not None
                            else lb_map.get((race_id, spec_version))
                        )
                        if isinstance(lb_rec, Mapping):
                            lbv = lb_rec.get("lower_bound")
                            if isinstance(lbv, int) and not isinstance(lbv, bool) and lbv >= 0:
                                ledger_lower_bound = lbv
                replayed_via_engine = True
            except Exception as exc:
                raise ValueError(f"Failed to replay overlaid events/ledger.jsonl: {exc}") from exc
            finally:
                sys.path[:] = old_sys_path
        if not replayed_via_engine:
            revoked_entries: set[str] = set()
            revoked_bounds: set[str] = set()
            parsed_events: list[dict[str, Any]] = []
            for lineno, raw_line in enumerate(ledger_path.read_bytes().splitlines(), start=1):
                if not raw_line.strip():
                    continue
                ev = parse_strict_json_bytes(raw_line, label=f"events/ledger.jsonl:{lineno}")
                if isinstance(ev, dict):
                    parsed_events.append(ev)
                    if ev.get("type") in ("entry_withdrawn", "entry_suspended", "entry_reversed", "entry_rejected"):
                        eid = ev.get("entry_id") or ev.get("target_entry_id")
                        if isinstance(eid, str) and eid:
                            revoked_entries.add(eid)
                    if ev.get("type") == "bound_withdrawn":
                        bid = ev.get("bound_id") or ev.get("target_bound_id")
                        if isinstance(bid, str) and bid:
                            revoked_bounds.add(bid)
            for ev in parsed_events:
                if ev.get("type") == "lower_bound_evaluated":
                    if ev.get("race_id") != race_id or int(ev.get("spec_version") or 0) != spec_version:
                        continue
                    if ev.get("bound_id") in revoked_bounds:
                        continue
                    if ev.get("decision") not in (None, "accepted_lower_bound"):
                        continue
                    if ev.get("accepted") is False:
                        continue
                    if case_id is not None:
                        if ev.get("case_id") != case_id:
                            continue
                    elif ev.get("case_id") is not None:
                        continue
                    lbv = ev.get("lower_bound")
                    if isinstance(lbv, int) and not isinstance(lbv, bool) and lbv >= 0:
                        ledger_lower_bound = lbv if ledger_lower_bound is None else max(ledger_lower_bound, lbv)
                    continue
                if ev.get("type") != "plan_evaluated":
                    continue
                if ev.get("race_id") != race_id or int(ev.get("spec_version") or 0) != spec_version:
                    continue
                if ev.get("entry_id") in revoked_entries:
                    continue
                if ev.get("decision") not in (None, "accepted_record"):
                    continue
                if ev.get("accepted") is False:
                    continue
                if case_id is not None:
                    if ev.get("case_id") != case_id:
                        continue
                elif ev.get("case_id") is not None:
                    continue
                cost = ev.get("work_cost") if ev.get("work_cost") is not None else ev.get("cost")
                if isinstance(cost, int) and not isinstance(cost, bool) and cost >= 0:
                    ledger_incumbent_cost = cost if ledger_incumbent_cost is None else min(ledger_incumbent_cost, cost)

    candidates: list[tuple[int, str]] = [(case_baseline_cost, "frozen_baseline")]
    if reference_incumbent_cost is not None:
        candidates.append((reference_incumbent_cost, "verified_reference"))
    if ledger_incumbent_cost is not None:
        candidates.append((ledger_incumbent_cost, "competitive_record"))

    incumbent_cost = min(c for c, _ in candidates)
    # Source priority on ties: competitive_record > verified_reference > frozen_baseline.
    priority = {"competitive_record": 0, "verified_reference": 1, "frozen_baseline": 2}
    incumbent_source = min(
        (src for c, src in candidates if c == incumbent_cost),
        key=lambda s: priority[s],
    )

    return {
        "case_baseline_cost": case_baseline_cost,
        "reference_incumbent_cost": reference_incumbent_cost,
        "reference_case_plan": reference_case_plan,
        "ledger_incumbent_cost": ledger_incumbent_cost,
        "incumbent_cost": incumbent_cost,
        "incumbent_source": incumbent_source,
        "lower_bound": ledger_lower_bound,
        "all_cases_present": all_cases_present,
        "is_multi_case_race": is_multi_case_race,
    }


def _build_result_payload(
    *,
    pr_number: int,
    pr_head_sha: str,
    verifier_commit_sha: str,
    race_id: str,
    spec_version: int,
    submission_id: str,
    submission_dir: str,
    source_sha256: str,
    spec_sha256: str,
    accepted: bool,
    derived_cost: int | None,
    incumbent_cost: int | None,
    strict_improvement: bool,
    theorem: str | None,
    axioms: Sequence[str],
    lean_version: str | None,
    canonical_plan_sha256: str | None,
    case_id: str | None,
    reason: str | None,
    proof_engine: str = "lean-4.14.0-isolated",
    case_baseline_cost: int | None = None,
    reference_incumbent_cost: int | None = None,
    incumbent_source: str | None = None,
    all_cases_present: bool | None = None,
    authorship_mode: str | None = None,
    matches_reference_plan: bool = False,
    canonical_sbean_sha256: str | None = None,
    lowered_ir_sha256: str | None = None,
    canonical_network_sha256: str | None = None,
    proof_strategy: str | None = None,
    search_space_status: str | None = None,
    research_issue_number: int | None = None,
    parser_mode: str | None = None,
    rejection_category: str | None = None,
    sbean_kind: str = "alg",
    submission_outcome: str | None = None,
    verified_lower_bound: int | None = None,
    incumbent_lower_bound: int | None = None,
    admissible_space: str | None = None,
    proof_replayed: bool = False,
) -> dict[str, Any]:
    return {
        "schema_version": RESULT_SCHEMA_VERSION,
        "pr_number": pr_number,
        "pr_head_sha": pr_head_sha,
        "verifier_repo_id": ENGINE_REPO_ID,
        "verifier_commit_sha": verifier_commit_sha,
        "race_id": race_id,
        "spec_version": spec_version,
        "case_id": case_id,
        "search_space_status": search_space_status,
        "research_issue_number": research_issue_number,
        "submission_id": submission_id,
        "submission_dir": submission_dir,
        "source_kind": "sbean",
        "sbean_kind": sbean_kind,
        "submission_outcome": submission_outcome,
        "source_sha256": source_sha256,
        "canonical_sbean_sha256": canonical_sbean_sha256,
        "lowered_ir_sha256": lowered_ir_sha256,
        "canonical_network_sha256": canonical_network_sha256,
        "spec_sha256": spec_sha256,
        "canonical_plan_sha256": lowered_ir_sha256 or canonical_plan_sha256,
        "parser_mode": parser_mode,
        "proof_engine": proof_engine,
        "proof_strategy": proof_strategy,
        "lean_version": lean_version,
        "accepted": accepted,
        "rejection_category": rejection_category,
        "cost": derived_cost,
        "verified_lower_bound": verified_lower_bound,
        "incumbent_lower_bound": incumbent_lower_bound,
        "admissible_space": admissible_space,
        "proof_replayed": bool(proof_replayed),
        "case_baseline_cost": case_baseline_cost,
        "reference_incumbent_cost": reference_incumbent_cost,
        "incumbent_cost": incumbent_cost,
        "incumbent_source": incumbent_source,
        "strict_improvement": strict_improvement,
        "all_cases_present": all_cases_present,
        "authorship_mode": authorship_mode,
        "matches_reference_plan": bool(matches_reference_plan),
        "theorem": theorem,
        "axioms": sorted(set(axioms)),
        "reason": reason,
        "llm_judgement_used": False,
        "verified_at_utc": _utc_now(),
    }


def _invoke_isolated_sbean_pipeline(
    *,
    verifier_root: Path,
    sbean_bytes: bytes,
    replay_race_id: str,
    expected_race: str,
    expected_spec_version: int,
    replay_lean: bool,
    use_semantic_checker: bool = True,
    timeout_seconds: int = 150,
) -> dict[str, Any]:
    """Validate, canonicalize, lower, and Lean-verify `.sbean` inside a secret-free rlimit subprocess."""
    worker_code = """
import json, pathlib, sys
verifier_root, replay_race_id, exp_race, exp_ver_s, replay_lean_flag, use_sem_flag = sys.argv[1:7]
exp_ver = int(exp_ver_s)
replay_lean_b = replay_lean_flag == "1"
use_sem_b = use_sem_flag == "1"
sys.path.insert(0, verifier_root)
from checkers.bean import sbean
from checkers import semantic as sem_checker
from checkers import replay as replay_mod

open_races_p = pathlib.Path(verifier_root) / "challenges" / "open_races.json"
open_races_arg = open_races_p if open_races_p.is_file() else None

raw = sys.stdin.buffer.read()
try:
    doc = sbean.parse_sbean(raw)
except sbean.SBeanError as exc:
    print(json.dumps({
        "stage_ok": False,
        "accepted": False,
        "math_ok": False,
        "rejection_category": getattr(exc, "rejection_category", None) or "invalid_syntax",
        "detail": f"line {getattr(exc, 'line', '?')}:{getattr(exc, 'col', '?')}: {exc}",
    }))
    raise SystemExit(0)

if doc.header.kind == "bound":
    if doc.header.race != exp_race or int(doc.header.spec_version) != exp_ver:
        print(json.dumps({
            "stage_ok": False,
            "accepted": False,
            "math_ok": False,
            "sbean_kind": "bound",
            "case_id": doc.header.case,
            "rejection_category": "invalid_syntax",
            "detail": f"Bound header race/version ({doc.header.race}, v{doc.header.spec_version}) does not match path ({exp_race}, v{exp_ver}).",
        }))
        raise SystemExit(0)
    gate = sbean.evaluate_bound_gate(doc, replay_lean=replay_lean_b)
    accepted_b = bool(gate.get("accepted"))
    print(json.dumps({
        "stage_ok": accepted_b,
        "accepted": accepted_b,
        "math_ok": accepted_b,
        "sbean_kind": "bound",
        "case_id": doc.header.case,
        "canonical_sbean_sha256": gate.get("canonical_sbean_sha256"),
        "verified_lower_bound": gate.get("verified_lower_bound") if accepted_b else None,
        "theorem": gate.get("theorem") if accepted_b else None,
        "axioms": gate.get("axioms") if accepted_b else None,
        "lean_version": gate.get("lean_version"),
        "admissible_space": gate.get("admissible_space"),
        "strategy": gate.get("strategy"),
        "proof_replayed": bool(gate.get("proof_replayed", False)),
        "rejection_category": None if accepted_b else (gate.get("rejection_category") or "lower_bound_verifier_disabled"),
        "detail": gate.get("reason") or "Lower-bound verifier is disabled pending independently reviewed verifier.",
    }))
    raise SystemExit(0)

if doc.header.race != exp_race or int(doc.header.spec_version) != exp_ver:
    print(json.dumps({
        "stage_ok": False,
        "accepted": False,
        "math_ok": False,
        "rejection_category": "invalid_syntax",
        "detail": f"Header race/version ({doc.header.race}, v{doc.header.spec_version}) does not match path ({exp_race}, v{exp_ver}).",
    }))
    raise SystemExit(0)

try:
    _, canon_sha = sbean.canonicalize_sbean(doc)
    ir = sbean.lower_sbean_to_race_ir(doc, open_races_path=open_races_arg)
except sbean.SBeanError as exc:
    print(json.dumps({
        "stage_ok": False,
        "accepted": False,
        "math_ok": False,
        "case_id": doc.header.case,
        "rejection_category": getattr(exc, "rejection_category", None) or "invalid_syntax",
        "detail": f"line {getattr(exc, 'line', '?')}:{getattr(exc, 'col', '?')}: {exc}",
    }))
    raise SystemExit(0)

if use_sem_b:
    if ir.race_id != replay_race_id:
        print(json.dumps({
            "stage_ok": False,
            "accepted": False,
            "math_ok": False,
            "case_id": ir.case_id,
            "canonical_sbean_sha256": canon_sha,
            "lowered_ir_sha256": ir.lowered_ir_sha256,
            "rejection_category": "invalid_syntax",
            "detail": f"Lowered IR race_id {ir.race_id!r} does not match expected {replay_race_id!r}.",
        }))
        raise SystemExit(0)

    res = sem_checker.verify_race_semantics(replay_race_id, raw, replay_lean=replay_lean_b)
    receipt = res.replay_receipt or {}
    print(json.dumps({
        "stage_ok": True,
        "status": res.status,
        "sbean_kind": doc.header.kind,
        "case_id": res.case_id or ir.case_id,
        "canonical_sbean_sha256": getattr(res, "canonical_sbean_sha256", None) or canon_sha,
        "lowered_ir_sha256": getattr(res, "lowered_ir_sha256", None) or ir.lowered_ir_sha256,
        "canonical_network_sha256": getattr(res, "canonical_network_sha256", None) or getattr(ir, "canonical_network_sha256", None),
        "proof_strategy": getattr(res, "proof_strategy", None) or receipt.get("proof_strategy"),
        "lowered_plan": ir.ir_dict.get("plan"),
        "parser_mode": getattr(res, "parser_mode", None) or "sbean_v2_alg",
        "math_ok": bool(res.math_ok),
        "derived_cost": res.derived_cost,
        "theorem": res.theorem or receipt.get("theorem"),
        "lean_version": res.lean_version or receipt.get("lean_version"),
        "axioms": list(res.axioms or receipt.get("axioms") or []),
        "canonical_plan_sha256": receipt.get("canonical_plan_sha256") or ir.lowered_ir_sha256,
        "accepted": bool(receipt.get("accepted")) if replay_lean_b else bool(res.math_ok),
        "rejection_category": getattr(res, "rejection_category", None) or receipt.get("rejection_category"),
        "detail": res.detail or receipt.get("error") or "",
    }))
    raise SystemExit(0)

# Data-driven path for all open races registered in challenges/open_races.json.
if replay_lean_b:
    receipt = replay_mod.replay_open_race(ir, open_races_path=open_races_arg)
    accepted_b = bool(receipt.get("accepted"))
    print(json.dumps({
        "stage_ok": True,
        "status": "verified" if accepted_b else "rejected",
        "sbean_kind": doc.header.kind,
        "case_id": receipt.get("case_id") or ir.case_id,
        "canonical_sbean_sha256": receipt.get("canonical_sbean_sha256") or canon_sha,
        "lowered_ir_sha256": receipt.get("lowered_ir_sha256") or ir.lowered_ir_sha256,
        "canonical_network_sha256": receipt.get("canonical_network_sha256") or getattr(ir, "canonical_network_sha256", None),
        "proof_strategy": receipt.get("proof_strategy"),
        "lowered_plan": ir.ir_dict.get("plan"),
        "parser_mode": receipt.get("parser_mode") or "sbean_v2_alg",
        "math_ok": accepted_b,
        "derived_cost": receipt.get("cost"),
        "theorem": receipt.get("theorem"),
        "lean_version": receipt.get("lean_version"),
        "axioms": list(receipt.get("axioms") or []),
        "canonical_plan_sha256": receipt.get("canonical_plan_sha256") or ir.lowered_ir_sha256,
        "accepted": accepted_b,
        "rejection_category": receipt.get("rejection_category"),
        "detail": receipt.get("error") or "",
    }))
else:
    open_reg = replay_mod._load_open_race_registry(open_races_arg)
    entry = open_reg.get(exp_race)
    if entry is None:
        print(json.dumps({
            "stage_ok": False,
            "accepted": False,
            "math_ok": False,
            "case_id": ir.case_id,
            "canonical_sbean_sha256": canon_sha,
            "lowered_ir_sha256": ir.lowered_ir_sha256,
            "rejection_category": "race_not_open",
            "detail": f"Race {exp_race!r} is not open in open_races.json.",
        }))
        raise SystemExit(0)
    try:
        ok, cost, plan_err, _snippet, _req_thms, master_thm = replay_mod._build_open_race_snippet(
            entry, ir.ir_dict["plan"]
        )
    except Exception as exc:
        print(json.dumps({
            "stage_ok": False,
            "accepted": False,
            "math_ok": False,
            "case_id": ir.case_id,
            "canonical_sbean_sha256": canon_sha,
            "lowered_ir_sha256": ir.lowered_ir_sha256,
            "rejection_category": "invalid_syntax",
            "detail": str(exc),
        }))
        raise SystemExit(0)
    print(json.dumps({
        "stage_ok": True,
        "status": "checked_python" if ok else "rejected",
        "sbean_kind": doc.header.kind,
        "case_id": ir.case_id,
        "canonical_sbean_sha256": canon_sha,
        "lowered_ir_sha256": ir.lowered_ir_sha256,
        "canonical_network_sha256": getattr(ir, "canonical_network_sha256", None),
        "proof_strategy": entry.get("alg_submode") or entry.get("alg_block"),
        "lowered_plan": ir.ir_dict.get("plan"),
        "parser_mode": "sbean_v2_alg",
        "math_ok": bool(ok),
        "derived_cost": int(cost) if ok else None,
        "theorem": master_thm,
        "lean_version": None,
        "axioms": [],
        "canonical_plan_sha256": ir.lowered_ir_sha256,
        "accepted": bool(ok),
        "rejection_category": None if ok else "mathematically_incorrect",
        "detail": plan_err or "",
    }))
"""
    clean_env = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "HOME": os.environ.get("HOME", "/tmp"),
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
    }
    proc = subprocess.run(
        [
            sys.executable, "-c", worker_code,
            str(verifier_root), replay_race_id, expected_race, str(expected_spec_version),
            "1" if replay_lean else "0",
            "1" if use_semantic_checker else "0",
        ],
        input=sbean_bytes,
        capture_output=True,
        env=clean_env,
        timeout=timeout_seconds,
        preexec_fn=_apply_worker_rlimits,
        check=False,
    )
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout).decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"Isolated verifier subprocess exited {proc.returncode}: {err[:500]}")
    return parse_strict_json_bytes(proc.stdout, label="isolated_sbean_output")


def run_verify(
    *,
    verifier_root: Path,
    screen_report: Mapping[str, Any],
    candidate_dir: Path,
    pr_number: int,
    pr_head_sha: str,
    verifier_commit_sha: str,
    replay_lean: bool = True,
) -> dict[str, Any]:
    """Verify a screened PR submission against open-race contracts & Lean 4.14.0."""
    if screen_report.get("ok") is not True:
        raise ValueError("Cannot verify submission that failed screening.")
    race_id = str(screen_report.get("race_id") or "")
    spec_version = int(screen_report.get("spec_version") or 0)
    sub_id = str(screen_report.get("submission_id") or "")
    sub_dir = str(screen_report.get("submission_dir") or "")
    cand_file = str(screen_report.get("candidate_file") or "")
    expected_sha = str(screen_report.get("candidate_sha256") or "")

    open_specs = load_open_race_specs(verifier_root)
    meta_info = open_specs.get((race_id, spec_version))
    spec_path = verifier_root / meta_info["contract_rel"] if meta_info else None
    spec_sha = _sha256_bytes(spec_path.read_bytes()) if (spec_path and spec_path.is_file()) else "0" * 64

    # Enforce live snapshot open-race gate (never verifies closed/draft/gm-held races!).
    snap_path = verifier_root / "snapshots" / "public" / "snapshot.json"
    if not snap_path.is_file():
        return _build_result_payload(
            pr_number=pr_number, pr_head_sha=pr_head_sha, verifier_commit_sha=verifier_commit_sha,
            race_id=race_id, spec_version=spec_version, submission_id=sub_id, submission_dir=sub_dir,
            source_sha256=expected_sha, spec_sha256=spec_sha, accepted=False, derived_cost=None,
            incumbent_cost=None, strict_improvement=False, theorem=None, axioms=[], lean_version=None,
            canonical_plan_sha256=None, case_id=None,
            reason="Verifier snapshot.json missing; failing closed.",
        )

    snap = parse_strict_json_bytes(snap_path.read_bytes(), label="snapshot.json")
    if snap.get("intake_paused") is not False:
        return _build_result_payload(
            pr_number=pr_number, pr_head_sha=pr_head_sha, verifier_commit_sha=verifier_commit_sha,
            race_id=race_id, spec_version=spec_version, submission_id=sub_id, submission_dir=sub_dir,
            source_sha256=expected_sha, spec_sha256=spec_sha, accepted=False, derived_cost=None,
            incumbent_cost=None, strict_improvement=False, theorem=None, axioms=[], lean_version=None,
            canonical_plan_sha256=None, case_id=None,
            reason="intake_paused is true in snapshot.json.",
        )

    open_races_by_key = {
        (str(r.get("id") or r.get("race_id") or ""), int(r.get("spec_version") or 0)): r
        for r in (snap.get("open_races") or [])
        if isinstance(r, Mapping) and str(r.get("status") or "open") == "open"
    }
    open_race_entry = open_races_by_key.get((race_id, spec_version))
    if open_race_entry is None or meta_info is None:
        return _build_result_payload(
            pr_number=pr_number, pr_head_sha=pr_head_sha, verifier_commit_sha=verifier_commit_sha,
            race_id=race_id, spec_version=spec_version, submission_id=sub_id, submission_dir=sub_dir,
            source_sha256=expected_sha, spec_sha256=spec_sha, accepted=False, derived_cost=None,
            incumbent_cost=None, strict_improvement=False, theorem=None, axioms=[], lean_version=None,
            canonical_plan_sha256=None, case_id=None,
            reason=f"race_not_open_for_competitive_verification: ({race_id}, v{spec_version}).",
        )

    def _lookup_search_space_status(cid: str | None) -> str | None:
        if cid:
            for c_entry in open_race_entry.get("cases") or []:
                if isinstance(c_entry, Mapping) and c_entry.get("case_id") == cid:
                    val = c_entry.get("search_space_status")
                    if isinstance(val, str) and val.strip():
                        return val.strip()
        val = open_race_entry.get("search_space_status")
        return val.strip() if isinstance(val, str) and val.strip() else None

    if cand_file != "candidate.sbean":
        return _build_result_payload(
            pr_number=pr_number, pr_head_sha=pr_head_sha, verifier_commit_sha=verifier_commit_sha,
            race_id=race_id, spec_version=spec_version, submission_id=sub_id, submission_dir=sub_dir,
            source_sha256=expected_sha, spec_sha256=spec_sha, accepted=False, derived_cost=None,
            incumbent_cost=None, strict_improvement=False, theorem=None, axioms=[], lean_version=None,
            canonical_plan_sha256=None, case_id=None,
            rejection_category="invalid_syntax",
            reason=f"Unsupported candidate_file {cand_file!r}: only Safe Bean 'candidate.sbean' is accepted.",
        )

    cand_path = candidate_dir / cand_file
    if cand_path.is_symlink() or not cand_path.is_file():
        raise ValueError(f"Candidate file missing or symlink: {cand_path}.")
    cand_bytes = cand_path.read_bytes()
    actual_sha = _sha256_bytes(cand_bytes)
    if actual_sha != expected_sha:
        raise ValueError(f"Candidate SHA-256 mismatch: expected {expected_sha}, got {actual_sha}.")

    # Read and cross-check authorship_mode from BOTH screen_report and candidate_dir/metadata.json.
    meta_path = candidate_dir / "metadata.json"
    if meta_path.is_symlink() or not meta_path.is_file():
        raise ValueError(f"metadata.json missing or symlink: {meta_path}.")
    meta_obj = parse_strict_json_bytes(meta_path.read_bytes(), label="metadata.json")
    if not isinstance(meta_obj, Mapping):
        raise ValueError("metadata.json root must be an object.")
    meta_authorship = meta_obj.get("authorship_mode")
    if meta_authorship not in ALLOWED_AUTHORSHIP_MODES:
        raise ValueError(f"Invalid or missing metadata.json authorship_mode: {meta_authorship!r}.")
    report_authorship = screen_report.get("authorship_mode")
    if report_authorship is not None and report_authorship != meta_authorship:
        raise ValueError(
            f"authorship_mode mismatch: screen_report={report_authorship!r} != metadata.json={meta_authorship!r}."
        )
    authorship_mode = str(meta_authorship)

    replay_out = _invoke_isolated_sbean_pipeline(
        verifier_root=verifier_root,
        sbean_bytes=cand_bytes,
        replay_race_id=str(meta_info["replay_race_id"]),
        expected_race=race_id,
        expected_spec_version=spec_version,
        replay_lean=replay_lean,
        use_semantic_checker=bool(meta_info.get("use_semantic_checker", False)),
    )
    case_id = replay_out.get("case_id") or screen_report.get("case_id")
    search_space_status = _lookup_search_space_status(case_id)
    if search_space_status is None and case_id:
        c_meta = (meta_info.get("open_races_case_map") or {}).get(case_id)
        if isinstance(c_meta, Mapping) and isinstance(c_meta.get("search_space_status"), str):
            search_space_status = c_meta["search_space_status"].strip() or None
    research_issue_number = lookup_research_issue_number(verifier_root, race_id, spec_version, case_id)
    canon_sbean_sha = replay_out.get("canonical_sbean_sha256")
    lowered_ir_sha = replay_out.get("lowered_ir_sha256")
    canon_net_sha = replay_out.get("canonical_network_sha256")
    proof_strategy = replay_out.get("proof_strategy")
    parser_mode = replay_out.get("parser_mode")
    rej_cat = replay_out.get("rejection_category")
    detail_text = str(replay_out.get("detail") or "")
    detail_low = detail_text.lower()
    if any(m in detail_low for m in ("std::bad_alloc", "exit 134", "exit 137", "timed out")):
        rej_cat = "resource_limit"

    if replay_out.get("stage_ok") is not True:
        return _build_result_payload(
            pr_number=pr_number, pr_head_sha=pr_head_sha, verifier_commit_sha=verifier_commit_sha,
            race_id=race_id, spec_version=spec_version, submission_id=sub_id, submission_dir=sub_dir,
            source_sha256=actual_sha, spec_sha256=spec_sha, accepted=False, derived_cost=None,
            incumbent_cost=None, strict_improvement=False, theorem=None, axioms=[], lean_version=None,
            canonical_plan_sha256=lowered_ir_sha, case_id=case_id,
            reason=str(replay_out.get("detail") or "Safe Bean validation/lowering failed."),
            authorship_mode=authorship_mode,
            canonical_sbean_sha256=canon_sbean_sha,
            lowered_ir_sha256=lowered_ir_sha,
            canonical_network_sha256=canon_net_sha,
            proof_strategy=proof_strategy,
            search_space_status=search_space_status,
            research_issue_number=research_issue_number,
            parser_mode=parser_mode,
            rejection_category=rej_cat or "invalid_syntax",
        )

    try:
        inc_ctx = _load_case_incumbent_context(
            verifier_root,
            race_id,
            spec_version,
            case_id,
            meta_info["baseline_rel"],
            meta_info["reference_rel"],
        )
    except Exception as exc:
        return _build_result_payload(
            pr_number=pr_number, pr_head_sha=pr_head_sha, verifier_commit_sha=verifier_commit_sha,
            race_id=race_id, spec_version=spec_version, submission_id=sub_id, submission_dir=sub_dir,
            source_sha256=actual_sha, spec_sha256=spec_sha, accepted=False, derived_cost=None,
            incumbent_cost=None, strict_improvement=False, theorem=None, axioms=[], lean_version=None,
            canonical_plan_sha256=lowered_ir_sha, case_id=case_id, reason=str(exc),
            authorship_mode=authorship_mode,
            canonical_sbean_sha256=canon_sbean_sha,
            lowered_ir_sha256=lowered_ir_sha,
            canonical_network_sha256=canon_net_sha,
            proof_strategy=proof_strategy,
            search_space_status=search_space_status,
            research_issue_number=research_issue_number,
            parser_mode=parser_mode,
            rejection_category="invalid_syntax",
        )

    case_baseline_cost = inc_ctx["case_baseline_cost"]
    reference_incumbent_cost = inc_ctx["reference_incumbent_cost"]
    incumbent_cost = inc_ctx["incumbent_cost"]
    incumbent_source = inc_ctx["incumbent_source"]
    all_cases_present = inc_ctx["all_cases_present"]
    ref_plan_canon = inc_ctx["reference_case_plan"]
    cand_plan_canon = _canonicalize_case_plan(race_id, replay_out.get("lowered_plan"))
    if race_id in ("N03", "O02"):
        matches_reference_plan = bool(
            cand_plan_canon is not None
            and ref_plan_canon is not None
            and json.dumps(cand_plan_canon, sort_keys=True, separators=(",", ":"))
            == json.dumps(ref_plan_canon, sort_keys=True, separators=(",", ":"))
        )
    else:
        matches_reference_plan = bool(
            cand_plan_canon is not None
            and ref_plan_canon is not None
            and all(
                k in cand_plan_canon
                and json.dumps(cand_plan_canon[k], sort_keys=True, separators=(",", ":"))
                == json.dumps(v, sort_keys=True, separators=(",", ":"))
                for k, v in ref_plan_canon.items()
            )
        )

    axioms = list(replay_out.get("axioms") or [])
    disallowed = [a for a in axioms if a not in ALLOWED_AXIOMS]

    # Distinct typed pipeline for `#@kind bound` lower-bound / optimality certificates.
    if replay_out.get("sbean_kind") == "bound":
        verified_lb = replay_out.get("verified_lower_bound")
        admissible_space = replay_out.get("admissible_space")
        prev_lb = inc_ctx.get("lower_bound")
        proof_replayed = bool(replay_out.get("proof_replayed"))
        accepted = bool(
            replay_out.get("accepted")
            and replay_out.get("math_ok")
            and not disallowed
            and isinstance(verified_lb, int)
            and not isinstance(verified_lb, bool)
            and verified_lb >= 0
        )
        # Never treat a registry lookup without fresh Lean replay as authoritative.
        if replay_lean and accepted and not proof_replayed:
            accepted = False
            reason = "Lower-bound theorem matched registry but lacks fresh Lean replay receipt."
            rej_cat = "missing_fresh_lean_replay"
            outcome = "rejected"
            strict_imp = False
        elif disallowed:
            accepted = False
            reason = f"Disallowed Lean axioms observed: {disallowed}."
            rej_cat = "certificate_mismatch"
            outcome = "rejected"
            strict_imp = False
        elif not accepted:
            reason = str(replay_out.get("detail") or "Lower-bound verification failed.")
            rej_cat = rej_cat or "lower_bound_verifier_disabled"
            outcome = "rejected"
            strict_imp = False
        elif incumbent_cost is not None and int(verified_lb) > int(incumbent_cost):
            accepted = False
            reason = (
                f"Integrity hold: verified lower bound ({verified_lb}) exceeds feasible incumbent ({incumbent_cost})."
            )
            rej_cat = "lower_bound_contradicts_incumbent"
            outcome = "integrity_hold"
            strict_imp = False
        else:
            is_strict_lb = prev_lb is None or int(verified_lb) > int(prev_lb)
            is_opt_cert = (
                is_strict_lb
                and admissible_space == "full_admissible_space"
                and incumbent_cost is not None
                and int(verified_lb) == int(incumbent_cost)
            )
            strict_imp = is_strict_lb
            if is_opt_cert:
                outcome = "optimality_certification"
                reason = None
            elif is_strict_lb:
                outcome = "lower_bound_discovery"
                reason = None
            else:
                outcome = "tie"
                reason = (
                    f"Verified lower bound {verified_lb} does not strictly exceed existing "
                    f"lower bound {prev_lb} (no duplicate discovery award)."
                )
            rej_cat = None

        return _build_result_payload(
            pr_number=pr_number,
            pr_head_sha=pr_head_sha,
            verifier_commit_sha=verifier_commit_sha,
            race_id=race_id,
            spec_version=spec_version,
            submission_id=sub_id,
            submission_dir=sub_dir,
            source_sha256=actual_sha,
            spec_sha256=spec_sha,
            accepted=accepted,
            derived_cost=None,
            incumbent_cost=incumbent_cost,
            strict_improvement=strict_imp,
            theorem=replay_out.get("theorem"),
            axioms=axioms,
            lean_version=replay_out.get("lean_version"),
            canonical_plan_sha256=canon_sbean_sha,
            case_id=case_id,
            reason=reason,
            proof_engine="lean-4.14.0-isolated" if proof_replayed else "trusted-theorem-registry-pending-replay",
            case_baseline_cost=case_baseline_cost,
            reference_incumbent_cost=reference_incumbent_cost,
            incumbent_source=incumbent_source,
            all_cases_present=all_cases_present,
            authorship_mode=authorship_mode,
            matches_reference_plan=False,
            canonical_sbean_sha256=canon_sbean_sha,
            lowered_ir_sha256=lowered_ir_sha,
            canonical_network_sha256=canon_net_sha,
            proof_strategy=replay_out.get("strategy") or proof_strategy,
            search_space_status=search_space_status,
            research_issue_number=research_issue_number,
            parser_mode=parser_mode or "sbean_v2_bound",
            rejection_category=rej_cat,
            sbean_kind="bound",
            submission_outcome=outcome,
            verified_lower_bound=int(verified_lb) if (accepted and isinstance(verified_lb, int)) else None,
            incumbent_lower_bound=int(prev_lb) if isinstance(prev_lb, int) else None,
            admissible_space=str(admissible_space) if admissible_space else None,
            proof_replayed=proof_replayed,
        )

    accepted = bool(replay_out.get("accepted") and replay_out.get("math_ok") and not disallowed)
    cost = replay_out.get("derived_cost")
    if accepted and (isinstance(cost, bool) or not isinstance(cost, int) or cost < 0):
        accepted = False
    strict_imp = bool(accepted and (incumbent_cost is None or int(cost) < incumbent_cost))

    if disallowed:
        reason: str | None = f"Disallowed Lean axioms observed: {disallowed}."
        rej_cat = "certificate_mismatch"
        cand_outcome = "rejected"
    elif not accepted:
        reason = str(replay_out.get("detail") or "Verification failed.")
        rej_cat = rej_cat or "mathematically_incorrect"
        cand_outcome = "rejected"
    elif not strict_imp:
        cand_outcome = "tie" if int(cost) == incumbent_cost else "non_improving"
        case_lbl = case_id or f"{race_id}-v{spec_version}"
        if int(cost) == incumbent_cost:
            reason = (
                f"Ties existing {incumbent_source} incumbent for case {case_lbl} "
                f"(cost {cost} == incumbent {incumbent_cost}; frozen baseline {case_baseline_cost}). "
                f"Must achieve < {incumbent_cost} to earn a new record."
            )
        else:
            reason = (
                f"Exceeds existing {incumbent_source} incumbent for case {case_lbl} "
                f"(cost {cost} > incumbent {incumbent_cost}; frozen baseline {case_baseline_cost}). "
                f"Must achieve < {incumbent_cost} to earn a new record."
            )
        rej_cat = None
    else:
        cand_outcome = "candidate_discovery"
        reason = None
        rej_cat = None

    return _build_result_payload(
        pr_number=pr_number,
        pr_head_sha=pr_head_sha,
        verifier_commit_sha=verifier_commit_sha,
        race_id=race_id,
        spec_version=spec_version,
        submission_id=sub_id,
        submission_dir=sub_dir,
        source_sha256=actual_sha,
        spec_sha256=spec_sha,
        accepted=accepted,
        derived_cost=int(cost) if (accepted and isinstance(cost, int)) else None,
        incumbent_cost=incumbent_cost,
        strict_improvement=strict_imp,
        theorem=replay_out.get("theorem") or meta_info["expected_theorem"],
        axioms=axioms,
        lean_version=replay_out.get("lean_version"),
        canonical_plan_sha256=replay_out.get("canonical_plan_sha256") or lowered_ir_sha,
        case_id=case_id,
        reason=reason,
        proof_engine="lean-4.14.0-isolated" if replay_lean else "python-semantic-non-authoritative",
        case_baseline_cost=case_baseline_cost,
        reference_incumbent_cost=reference_incumbent_cost,
        incumbent_source=incumbent_source,
        all_cases_present=all_cases_present,
        authorship_mode=authorship_mode,
        matches_reference_plan=matches_reference_plan,
        canonical_sbean_sha256=canon_sbean_sha,
        lowered_ir_sha256=lowered_ir_sha,
        canonical_network_sha256=canon_net_sha,
        proof_strategy=proof_strategy,
        search_space_status=search_space_status,
        research_issue_number=research_issue_number,
        parser_mode=parser_mode,
        rejection_category=rej_cat,
        sbean_kind="alg",
        submission_outcome=cand_outcome,
        proof_replayed=bool(replay_lean and accepted),
    )


def sign_verification_result(
    *,
    verifier_root: Path,
    verification_result: Mapping[str, Any],
    ed25519_key_pem: str,
    mldsa65_key_pem: str,
    keyring_path: Path | None = None,
    ed_key_id: str = ED25519_KEY_ID,
    pq_key_id: str = MLDSA65_KEY_ID,
    expected_pr_number: int | None = None,
    expected_head_sha: str | None = None,
    expected_verifier_sha: str | None = None,
    verify_against_keyring: bool = True,
) -> dict[str, Any]:
    """Sign `verification-result.json` with `hybrid-ed25519-ml-dsa-65` (Job 2 ONLY)."""
    if not ed25519_key_pem.strip() or not mldsa65_key_pem.strip():
        raise ValueError("Both Ed25519 and ML-DSA-65 private keys are required for hybrid receipt signing.")
    if verification_result.get("schema_version") != RESULT_SCHEMA_VERSION:
        raise ValueError("Unexpected verification-result schema_version.")
    if verification_result.get("llm_judgement_used", False) is not False:
        raise ValueError("Zero-LLM invariant violated in verification result.")

    pr_num = int(verification_result["pr_number"])
    res_head = str(verification_result.get("pr_head_sha") or "")
    res_verifier = str(verification_result.get("verifier_commit_sha") or "")
    if expected_pr_number is not None and pr_num != expected_pr_number:
        raise ValueError(
            f"Pre-signing binding mismatch: result pr_number={pr_num} != expected {expected_pr_number}."
        )
    if expected_head_sha is not None and res_head != expected_head_sha:
        raise ValueError(
            f"Pre-signing binding mismatch: result pr_head_sha={res_head!r} != expected {expected_head_sha!r}."
        )
    if expected_verifier_sha is not None and res_verifier != expected_verifier_sha:
        raise ValueError(
            f"Pre-signing binding mismatch: result verifier_commit_sha={res_verifier!r} != expected {expected_verifier_sha!r}."
        )

    if str(verifier_root) not in sys.path:
        sys.path.insert(0, str(verifier_root))
    from transparency import signing as t_signing

    if not t_signing.supports_ml_dsa_65():
        raise RuntimeError(t_signing.ML_DSA_65_REQUIRED_MSG)

    discovery_id = f"RTZ-{pr_num:06d}"
    is_bound_res = verification_result.get("sbean_kind") == "bound"
    eff_cost = (
        verification_result.get("verified_lower_bound")
        if is_bound_res
        else verification_result.get("cost")
    )
    assumptions_list = [
        f"pr_number={pr_num}",
        f"pr_head_sha={res_head}",
        f"verifier_repo_id={ENGINE_REPO_ID}",
        f"verifier_commit_sha={res_verifier}",
        f"submission_id={verification_result.get('submission_id')}",
        f"strict_improvement={verification_result['strict_improvement']}",
        f"incumbent_cost={verification_result.get('incumbent_cost')}",
        f"case_id={verification_result.get('case_id')}",
        f"case_baseline_cost={verification_result.get('case_baseline_cost')}",
        f"incumbent_source={verification_result.get('incumbent_source')}",
        f"all_cases_present={verification_result.get('all_cases_present')}",
        f"authorship_mode={verification_result.get('authorship_mode')}",
        f"canonical_sbean_sha256={verification_result.get('canonical_sbean_sha256')}",
        f"lowered_ir_sha256={verification_result.get('lowered_ir_sha256') or verification_result.get('canonical_sbean_sha256')}",
        f"rejection_category={verification_result.get('rejection_category')}",
        f"sbean_kind={verification_result.get('sbean_kind') or 'alg'}",
        f"submission_outcome={verification_result.get('submission_outcome')}",
        f"proof_replayed={verification_result.get('proof_replayed', False)}",
    ]
    if is_bound_res:
        assumptions_list.extend([
            f"verified_lower_bound={verification_result.get('verified_lower_bound')}",
            f"admissible_space={verification_result.get('admissible_space')}",
            f"proof_strategy={verification_result.get('proof_strategy')}",
        ])
    receipt = t_signing.build_verification_receipt(
        discovery_id=discovery_id,
        race_id=str(verification_result["race_id"]),
        spec_version=int(verification_result["spec_version"]),
        spec_sha256=str(verification_result["spec_sha256"]),
        source_kind="sbean",
        source_sha256=str(verification_result["source_sha256"]),
        proof_engine=str(verification_result["proof_engine"]),
        accepted=bool(verification_result["accepted"]),
        cost=eff_cost,
        theorem=verification_result.get("theorem"),
        axioms=list(verification_result.get("axioms") or []),
        lean_version=str(verification_result.get("lean_version") or "unknown"),
        assumptions=assumptions_list,
        verifier_key_id=ed_key_id,
        timestamp_utc=str(verification_result.get("verified_at_utc") or _utc_now()),
        canonical_plan_sha256=(
            verification_result.get("lowered_ir_sha256")
            or verification_result.get("canonical_plan_sha256")
            or verification_result.get("canonical_sbean_sha256")
        ),
    )

    with tempfile.TemporaryDirectory(prefix="rtz_keys_") as td:
        key_dir = Path(td)
        os.chmod(key_dir, 0o700)
        ed_path = _write_secret_temp(key_dir, "ed25519.pem", ed25519_key_pem)
        pq_path = _write_secret_temp(key_dir, "mldsa65.pem", mldsa65_key_pem)
        try:
            signed = t_signing.sign_receipt(
                receipt,
                ed_path,
                ed_key_id,
                algorithm=HYBRID_ALGORITHM,
                pq_private_key_path=pq_path,
                pq_key_id=pq_key_id,
            )
        finally:
            _shred_file(ed_path)
            _shred_file(pq_path)

    if verify_against_keyring:
        kr_path = keyring_path or (verifier_root / "transparency" / "keyring.json")
        keyring = t_signing.load_keyring(kr_path)
        ok, err = t_signing.verify_receipt_signature(signed, keyring, "verifier")
        if not ok:
            raise RuntimeError(f"Signed hybrid receipt failed keyring verification: {err}")

    return signed


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Isolated PR verifier and hybrid PQ receipt signer.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_dl = sub.add_parser("download-pr")
    p_dl.add_argument("--repo", required=True)
    p_dl.add_argument("--head-sha", required=True)
    p_dl.add_argument("--screen-report", required=True)
    p_dl.add_argument("--out-dir", required=True)

    p_ver = sub.add_parser("verify")
    p_ver.add_argument("--verifier-root", required=True)
    p_ver.add_argument("--screen-report", required=True)
    p_ver.add_argument("--candidate-dir", required=True)
    p_ver.add_argument("--pr-number", type=int, required=True)
    p_ver.add_argument("--pr-head-sha", required=True)
    p_ver.add_argument("--verifier-commit-sha", required=True)
    p_ver.add_argument("--out", required=True)

    p_sig = sub.add_parser("sign-receipt")
    p_sig.add_argument("--verifier-root", required=True)
    p_sig.add_argument("--verification-result", required=True)
    p_sig.add_argument("--keyring", default=None)
    p_sig.add_argument("--expected-pr-number", type=int, required=True)
    p_sig.add_argument("--expected-head-sha", required=True)
    p_sig.add_argument("--expected-verifier-sha", required=True)
    p_sig.add_argument("--out", required=True)

    args = parser.parse_args(argv)
    if args.command == "download-pr":
        token = os.environ.get("GITHUB_TOKEN", "")
        if not token:
            raise SystemExit("GITHUB_TOKEN is required for download-pr.")
        report = parse_strict_json_bytes(Path(args.screen_report).read_bytes(), label="screen-report.json")
        out = download_screened_candidate(
            repo=args.repo,
            head_sha=args.head_sha,
            screen_report=report,
            out_dir=Path(args.out_dir),
            token=token,
        )
        print(json.dumps(out, indent=2))
        return 0

    if args.command == "verify":
        report = parse_strict_json_bytes(Path(args.screen_report).read_bytes(), label="screen-report.json")
        res = run_verify(
            verifier_root=Path(args.verifier_root),
            screen_report=report,
            candidate_dir=Path(args.candidate_dir),
            pr_number=args.pr_number,
            pr_head_sha=args.pr_head_sha,
            verifier_commit_sha=args.verifier_commit_sha,
            replay_lean=True,
        )
        Path(args.out).write_text(json.dumps(res, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(res, indent=2, sort_keys=True))
        return 0

    if args.command == "sign-receipt":
        ed_pem = os.environ.get("RTZ_VERIFIER_ED25519_PRIVATE_KEY_PEM", "")
        pq_pem = os.environ.get("RTZ_VERIFIER_ML_DSA_65_PRIVATE_KEY_PEM", "")
        v_res = parse_strict_json_bytes(
            Path(args.verification_result).read_bytes(),
            label="verification-result.json",
        )
        signed = sign_verification_result(
            verifier_root=Path(args.verifier_root),
            verification_result=v_res,
            ed25519_key_pem=ed_pem,
            mldsa65_key_pem=pq_pem,
            keyring_path=Path(args.keyring) if args.keyring else None,
            expected_pr_number=args.expected_pr_number,
            expected_head_sha=args.expected_head_sha,
            expected_verifier_sha=args.expected_verifier_sha,
            verify_against_keyring=True,
        )
        Path(args.out).write_text(json.dumps(signed, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({"ok": True, "algorithm": signed["signature"]["algorithm"], "discovery_id": signed["discovery_id"]}))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
