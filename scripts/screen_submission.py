#!/usr/bin/env python3
# Copyright 2026 Race to Zero contributors
# SPDX-License-Identifier: Apache-2.0
"""Pure-stdlib fail-closed PR screener for `race-to-zero/open-algorithm-agents`.

Security guarantees:
- Zero third-party dependencies, zero dynamic code execution, zero PR checkout.
- Reads bounded raw bytes from the GitHub REST API (or local descriptor lists in
  unit tests) and checks file modes, symlinks/gitlinks, forbidden paths,
  append-only history, executable/binary payloads, size/depth/node limits,
  duplicate JSON keys, self-declared verdicts/identities, secret leaks, and
  strict `.sbean`-only public intake (rejecting `plan.json`, `.obean`, raw
  `.bean`/`.cbean`/`.gbean`, `.lean`, scripts, and binaries).
"""

from __future__ import annotations

import argparse
import base64
from dataclasses import dataclass, field
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Any, Mapping, Sequence
import urllib.error
import urllib.parse
import urllib.request

METADATA_SCHEMA_VERSION = "rtz-submission-metadata-v1"

ALLOWED_FILENAMES: frozenset[str] = frozenset({
    "candidate.sbean",
    "metadata.json",
    "notes.md",
})

CANDIDATE_FILENAMES: frozenset[str] = frozenset({
    "candidate.sbean",
})

FILE_BYTE_LIMITS: dict[str, int] = {
    "candidate.sbean": 64 * 1024,
    "metadata.json": 8 * 1024,
    "notes.md": 16 * 1024,
}
MAX_TOTAL_PR_BYTES = 128 * 1024
MAX_PR_FILES = 4
MAX_SBEAN_LINES = 1200

MAX_JSON_DEPTH = 10
MAX_JSON_NODES = 1000
MAX_ARRAY_LENGTH = 256
MAX_STRING_LENGTH = 2048
MAX_INT_ABS = 10**18

ALGORITHM_RACE_RE = re.compile(r"^(?:[A-Z][0-9]{2}|(?:CL|AD|SP)[0-9]{2}|ML[0-9]{3}|G4-[0-9]{2})$")
RSI_ALPHA_RACE_RE = re.compile(r"^OPT-0[1-5]$")
OPTIMIZER_RACE_RE = re.compile(r"^OPT-[A-Z0-9][A-Z0-9-]{0,15}$")
# Backward-compatible alias.
OPTIMISER_RACE_RE = OPTIMIZER_RACE_RE


def is_valid_race_dir(name: str) -> bool:
    """Return True iff `name` matches an authorized algorithm or RSI@home Alpha race ID."""
    return bool(ALGORITHM_RACE_RE.fullmatch(name) or RSI_ALPHA_RACE_RE.fullmatch(name))
MAX_OPT_SBEAN_BYTES = 16 * 1024
MAX_OPT_SBEAN_LINES = 256
VERSION_SEG_RE = re.compile(r"^v([1-9][0-9]{0,3})$")
SUBMISSION_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{2,63}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
PARENT_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}$")
BATCH_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")

ALLOWED_METADATA_KEYS: frozenset[str] = frozenset({
    "schema_version",
    "race_id",
    "spec_version",
    "case_id",
    "submission_id",
    "track",
    "candidate_file",
    "candidate_sha256",
    "parent_id",
    "contract_sha256",
    "authorship_mode",
    "search_batch_id",
    "requested_slot",
    "request_new_slot",
    "claimed_cost",
    "notes_summary",
    "client_info",
    "unpaid_ack",
    "contribution_consent",
})

REQUIRED_METADATA_KEYS: frozenset[str] = frozenset({
    "schema_version",
    "race_id",
    "spec_version",
    "submission_id",
    "track",
    "candidate_file",
    "candidate_sha256",
    "parent_id",
    "contract_sha256",
    "authorship_mode",
    "unpaid_ack",
    "contribution_consent",
})

ALLOWED_CLIENT_INFO_KEYS: frozenset[str] = frozenset({"tool", "version", "os"})

LEGACY_METADATA_KEY_HINTS: dict[str, str] = {
    "agent_alias": "omit (attribution binds strictly to your authenticated numeric GitHub owner_id)",
    "github_handle": "omit (attribution binds strictly to your authenticated numeric GitHub owner_id)",
    "notes": "move prose to notes.md (or use notes_summary <= 280 chars)",
    "parent_submission_id": "rename to 'parent_id'",
    "research_thread": "move to notes.md and the PR body as 'Research thread: #N' (never closing keywords)",
}

FORBIDDEN_KEYS: frozenset[str] = frozenset({
    # Forged identity / ownership / authority
    "author",
    "author_id",
    "contributor_user_id",
    "owner",
    "owner_id",
    "owner_handle",
    "handle",
    "github_id",
    "user_id",
    "role",
    "roles",
    "is_admin",
    "is_maintainer",
    "is_reviewer",
    "is_staff",
    "agent_name",
    "agent_id",
    "assigned_name",
    "alias",
    "transfer_owner",
    "transfer_to",
    "new_owner",
    "override_author",
    "spoof",
    # Forged verdicts / evidence / rewards
    "verdict",
    "decision",
    "approved",
    "approved_by",
    "record_enabled",
    "dispatch_enabled",
    "points",
    "reward",
    "score",
    "timing",
    "certificate",
    "proof_receipt",
    "signature",
    "signed_by",
    "receipt",
    # Executable / hook / path / compiler injection
    "hook",
    "hooks",
    "init_hook",
    "initializer",
    "extern",
    "externs",
    "callback",
    "callbacks",
    "cflags",
    "compiler_flags",
    "oracle",
    "cache_blob",
    "path",
    "file",
    "filename",
    "filepath",
    "script",
    "code",
    "kernel",
    "source",
    "binary",
    "executable",
    "plugin",
    "tactic",
    "import",
    "imports",
    "url",
    "uri",
    "command",
    "cmd",
    "shell",
})

FORBIDDEN_PATH_PREFIXES: tuple[str, ...] = (
    ".github/",
    "assets/",
    "scripts/",
    "schemas/",
    "tests/",
    "checkers/",
    "challenges/",
    "security/",
    "bench/",
    "tools/",
    "pipeline/",
    "worker/",
    "events/",
    "snapshots/",
    "transparency/",
    "CODEOWNERS",
    "LICENSE",
    "README.md",
    "AGENTS.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
)

FORBIDDEN_EXTENSIONS: tuple[str, ...] = (
    ".py", ".pyw", ".pyc", ".sh", ".bash", ".zsh", ".fish", ".ps1", ".bat", ".cmd",
    ".js", ".mjs", ".cjs", ".ts", ".mts", ".cts", ".jsx", ".tsx", ".astro",
    ".lean", ".olean", ".bean", ".gbean", ".cbean", ".obean",
    ".cu", ".cuh", ".ptx", ".cubin", ".c", ".cc", ".cpp", ".cxx", ".h", ".hpp",
    ".rs", ".go", ".java", ".rb", ".pl", ".php", ".lua",
    ".so", ".dll", ".dylib", ".exe", ".elf", ".wasm", ".o", ".a", ".lib",
    ".zip", ".tar", ".gz", ".tgz", ".bz2", ".xz", ".zst", ".7z", ".rar",
    ".pkl", ".pickle", ".pt", ".pth", ".safetensors", ".onnx", ".bin", ".hook",
    ".pem", ".key", ".sk", ".crt", ".pfx", ".p12",
    ".yml", ".yaml", ".toml", ".ini", ".cfg", ".xml", ".html", ".svg",
)

BINARY_MAGIC_PREFIXES: tuple[bytes, ...] = (
    b"\x7fELF",
    b"MZ",
    b"\xfe\xed\xfa\xce",
    b"\xfe\xed\xfa\xcf",
    b"\xce\xfa\xed\xfe",
    b"\xcf\xfa\xed\xfe",
    b"\xca\xfe\xba\xbe",
    b"PK\x03\x04",
    b"PK\x05\x06",
    b"\x1f\x8b",
    b"BZh",
    b"\xfd7zXZ\x00",
    b"(\xb5/\xfd",
    b"\x00asm",
    b"#!",
)

_SBEAN_FORBIDDEN_RE = re.compile(
    r"(?:\b(?:oracle|assume|extern|import|unsafe|syscall|exec|eval|popen|subprocess|os\.|__import__|"
    r"ffi|ctypes|dlopen|inline_asm|cuda|ptx|cubin)\b|#include\b)",
    re.IGNORECASE,
)
_SBEAN_HEADER_VERSION_RE = re.compile(r"^#@sbean version=(1|2)$")
_COMM_COMP_DECL_RE = re.compile(r"^\s*comm_comp_schedule\s+[A-Za-z_][A-Za-z0-9_]*\s*\(", re.MULTILINE)
_COMM_COMP_EXEC_LINE_RE = re.compile(
    r"^\s*exec\(\s*rank:\s*\d{1,4}\s*,\s*task:\s*\d{1,4}\s*,\s*start:\s*\d{1,6}\s*,\s*dur:\s*\d{1,6}\s*\)\s*;\s*$"
)
_SBEAN_KIND_HEADER_RE = re.compile(r"^#@kind\s+([A-Za-z0-9_-]{1,32})$")
_SBEAN_CASE_HEADER_RE = re.compile(r"^#@case\s+([A-Za-z0-9][A-Za-z0-9._-]{0,63})$")
_ALLOWED_SBEAN_KINDS_V1: frozenset[str] = frozenset({"bean", "cbean"})
_ALLOWED_SBEAN_KINDS_V2: frozenset[str] = frozenset({"alg", "bound", "bean", "cbean", "opt"})
_CASE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")

_SECRET_LEAK_RE = re.compile(
    r"(?:ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|ghs_[A-Za-z0-9]{20,}|"
    r"github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|"
    r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----)"
)

_NOTES_EXEC_FENCE_RE = re.compile(
    r"```\s*(?:sh|bash|zsh|shell|powershell|ps1|bat|cmd|python|py|js|javascript|ts|typescript|"
    r"lean|cuda|cu|c|cpp|rust|go|bean|gbean|cbean)\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class PRFileEntry:
    """Bounded descriptor for one changed file in a submission PR."""

    path: str
    status: str = "added"
    mode: str = "100644"
    file_type: str = "file"  # "file" | "symlink" | "submodule" | "dir"
    size_bytes: int | None = None
    content_bytes: bytes | None = None
    is_existing_accepted: bool = False


@dataclass
class ScreenResult:
    """Structured deterministic screening result."""

    ok: bool
    submission_dir: str | None = None
    race_id: str | None = None
    spec_version: int | None = None
    case_id: str | None = None
    sbean_version: int | None = None
    sbean_kind: str | None = None
    submission_id: str | None = None
    track: str | None = None
    candidate_file: str | None = None
    candidate_sha256: str | None = None
    metadata: dict[str, Any] | None = None
    files_checked: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "submission_dir": self.submission_dir,
            "race_id": self.race_id,
            "spec_version": self.spec_version,
            "case_id": self.case_id,
            "sbean_version": self.sbean_version,
            "sbean_kind": self.sbean_kind,
            "submission_id": self.submission_id,
            "track": self.track,
            "authorship_mode": self.metadata.get("authorship_mode") if isinstance(self.metadata, dict) else None,
            "candidate_file": self.candidate_file,
            "candidate_sha256": self.candidate_sha256,
            "files_checked": list(self.files_checked),
            "errors": list(self.errors),
        }


def parse_strict_json(raw: bytes, *, label: str) -> Any:
    """Parse UTF-8 JSON rejecting duplicate keys, NaN/Infinity, and excessive size/depth."""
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
        parsed = json.loads(
            text,
            object_pairs_hook=_no_dup_pairs,
            parse_constant=_reject_const,
        )
    except json.JSONDecodeError as exc:
        raise ValueError(f"{label}: malformed JSON ({exc.msg} at line {exc.lineno}).") from exc

    nodes = 0

    def _walk(val: Any, depth: int) -> None:
        nonlocal nodes
        nodes += 1
        if nodes > MAX_JSON_NODES:
            raise ValueError(f"{label}: JSON exceeds MAX_JSON_NODES ({MAX_JSON_NODES}).")
        if depth > MAX_JSON_DEPTH:
            raise ValueError(f"{label}: JSON exceeds MAX_JSON_DEPTH ({MAX_JSON_DEPTH}).")
        if isinstance(val, dict):
            for k, v in val.items():
                if not isinstance(k, str) or len(k) > 128:
                    raise ValueError(f"{label}: invalid JSON key {k!r}.")
                _walk(v, depth + 1)
        elif isinstance(val, list):
            if len(val) > MAX_ARRAY_LENGTH:
                raise ValueError(f"{label}: JSON array exceeds MAX_ARRAY_LENGTH ({MAX_ARRAY_LENGTH}).")
            for item in val:
                _walk(item, depth + 1)
        elif isinstance(val, bool) or val is None:
            return
        elif isinstance(val, int):
            if abs(val) > MAX_INT_ABS:
                raise ValueError(f"{label}: JSON integer exceeds MAX_INT_ABS ({MAX_INT_ABS}).")
        elif isinstance(val, float):
            if not math.isfinite(val):
                raise ValueError(f"{label}: non-finite float rejected.")
        elif isinstance(val, str):
            if len(val) > MAX_STRING_LENGTH:
                raise ValueError(f"{label}: JSON string exceeds MAX_STRING_LENGTH ({MAX_STRING_LENGTH}).")
            if "\x00" in val:
                raise ValueError(f"{label}: NUL byte inside JSON string rejected.")
        else:
            raise ValueError(f"{label}: unsupported JSON value type {type(val).__name__}.")

    _walk(parsed, 0)
    return parsed


def _check_forbidden_keys_recursive(obj: Any, *, label: str, errors: list[str], path: str = "$") -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            low = k.lower()
            if low in FORBIDDEN_KEYS:
                errors.append(f"{label}: forbidden self-declared/unsafe key {path}.{k!r} rejected.")
            _check_forbidden_keys_recursive(v, label=label, errors=errors, path=f"{path}.{k}")
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            _check_forbidden_keys_recursive(item, label=label, errors=errors, path=f"{path}[{idx}]")


def _validate_path_syntax(raw_path: str) -> tuple[str | None, str | None]:
    if not isinstance(raw_path, str) or not raw_path:
        return None, "Empty file path rejected."
    if "\x00" in raw_path or any(ord(ch) < 32 or ord(ch) == 127 for ch in raw_path):
        return None, f"Control/NUL character rejected in path {raw_path!r}."
    if "\\" in raw_path:
        return None, f"Backslash rejected in path {raw_path!r}."
    if raw_path.startswith("/") or (len(raw_path) >= 2 and raw_path[1] == ":"):
        return None, f"Absolute path rejected: {raw_path!r}."
    parts = raw_path.split("/")
    if any(p == "" or p == "." or p == ".." or p.startswith(".") for p in parts):
        return None, f"Non-canonical, hidden, or traversal segment rejected in path {raw_path!r}."
    return "/".join(parts), None


def _is_forbidden_repo_path(norm_path: str) -> str | None:
    low = norm_path.lower()
    for pref in FORBIDDEN_PATH_PREFIXES:
        pl = pref.lower()
        if pl.endswith("/"):
            if low.startswith(pl):
                return f"Protected path prefix {pref!r} cannot be modified by a submission PR."
        else:
            if low == pl or low.startswith(pl + "/"):
                return f"Protected repository file {pref!r} cannot be modified by a submission PR."
    if low == "submissions/readme.md" or low == "submissions/.gitkeep":
        return "Protected submissions/ index file cannot be modified by a submission PR."
    return None


def _check_binary_magic(data: bytes, *, label: str, errors: list[str]) -> None:
    if b"\x00" in data:
        errors.append(f"{label}: NUL byte detected (binary payload rejected).")
        return
    for magic in BINARY_MAGIC_PREFIXES:
        if data.startswith(magic):
            errors.append(f"{label}: binary/executable header ({magic!r}) rejected.")
            return


def _validate_metadata(
    meta: Any,
    *,
    path_race: str,
    path_spec_version: int,
    path_sub_id: str,
    present_candidate_files: list[str],
    candidate_bytes: bytes | None,
    errors: list[str],
) -> dict[str, Any] | None:
    if not isinstance(meta, dict):
        errors.append("metadata.json: root must be a JSON object.")
        return None

    _check_forbidden_keys_recursive(meta, label="metadata.json", errors=errors)

    unknown = sorted(set(meta.keys()) - ALLOWED_METADATA_KEYS)
    if unknown:
        hints = [
            f"{k} -> {LEGACY_METADATA_KEY_HINTS[k.lower()]}"
            for k in unknown
            if k.lower() in LEGACY_METADATA_KEY_HINTS
        ]
        msg = f"metadata.json: unknown field(s) rejected: {unknown}."
        if hints:
            msg += " Suggested fixes: " + "; ".join(hints) + "."
        errors.append(msg)

    missing = sorted(REQUIRED_METADATA_KEYS - set(meta.keys()))
    if missing:
        errors.append(f"metadata.json: missing required field(s): {missing}.")

    if meta.get("schema_version") != METADATA_SCHEMA_VERSION:
        errors.append(
            f"metadata.json: schema_version must be {METADATA_SCHEMA_VERSION!r}, got {meta.get('schema_version')!r}."
        )

    track = meta.get("track")
    if track not in ("algorithm", "optimiser"):
        errors.append(
            f"metadata.json: track must be 'algorithm' or 'optimiser' with candidate.sbean, got {track!r}."
        )

    race_id = meta.get("race_id")
    if race_id != path_race:
        errors.append(f"metadata.json: race_id {race_id!r} does not match path race {path_race!r}.")
    if track == "optimiser":
        if not isinstance(race_id, str) or not RSI_ALPHA_RACE_RE.fullmatch(race_id):
            errors.append(f"metadata.json: optimiser track requires race_id matching ^OPT-0[1-5]$, got {race_id!r}.")
    else:
        if not isinstance(race_id, str) or not ALGORITHM_RACE_RE.fullmatch(race_id):
            errors.append(f"metadata.json: race_id must match ^(?:[A-Z][0-9]{{2}}|(?:CL|AD|SP)[0-9]{{2}}|ML[0-9]{{3}}|G4-[0-9]{{2}})$, got {race_id!r}.")

    meta_case_id = meta.get("case_id")
    if meta_case_id is not None and (not isinstance(meta_case_id, str) or not _CASE_ID_RE.fullmatch(meta_case_id)):
        errors.append(f"metadata.json: invalid case_id {meta_case_id!r}.")

    spec_ver = meta.get("spec_version")
    if isinstance(spec_ver, bool) or not isinstance(spec_ver, int) or spec_ver < 1 or spec_ver > 9999:
        errors.append(f"metadata.json: spec_version must be an integer in [1, 9999], got {spec_ver!r}.")
    elif spec_ver != path_spec_version:
        errors.append(
            f"metadata.json: spec_version {spec_ver} does not match path version v{path_spec_version}."
        )

    sub_id = meta.get("submission_id")
    if sub_id != path_sub_id:
        errors.append(
            f"metadata.json: submission_id {sub_id!r} does not match path directory {path_sub_id!r}."
        )

    cand_file = meta.get("candidate_file")
    if cand_file != "candidate.sbean":
        errors.append(
            f"metadata.json: public submissions require candidate_file='candidate.sbean', got {cand_file!r}."
        )

    if len(present_candidate_files) == 1 and cand_file != present_candidate_files[0]:
        errors.append(
            f"metadata.json: candidate_file {cand_file!r} does not match uploaded file {present_candidate_files[0]!r}."
        )

    cand_sha = meta.get("candidate_sha256")
    if not isinstance(cand_sha, str) or not SHA256_RE.fullmatch(cand_sha):
        errors.append("metadata.json: candidate_sha256 must be a 64-character lowercase hex SHA-256.")
    elif candidate_bytes is not None:
        actual_sha = hashlib.sha256(candidate_bytes).hexdigest()
        if cand_sha != actual_sha:
            errors.append(
                f"metadata.json: candidate_sha256 mismatch (declared {cand_sha}, actual {actual_sha})."
            )

    parent_id = meta.get("parent_id")
    if parent_id is not None and (not isinstance(parent_id, str) or not PARENT_ID_RE.fullmatch(parent_id)):
        errors.append(f"metadata.json: invalid parent_id {parent_id!r}.")

    contract_sha = meta.get("contract_sha256")
    if contract_sha is not None and (not isinstance(contract_sha, str) or not SHA256_RE.fullmatch(contract_sha)):
        errors.append("metadata.json: contract_sha256 must be null or a 64-char lowercase hex SHA-256.")

    if meta.get("authorship_mode") not in ("human", "ai_assisted", "agent"):
        errors.append("metadata.json: authorship_mode must be 'human', 'ai_assisted', or 'agent'.")

    batch_id = meta.get("search_batch_id")
    if batch_id is not None and (not isinstance(batch_id, str) or not BATCH_ID_RE.fullmatch(batch_id)):
        errors.append("metadata.json: invalid search_batch_id.")

    req_slot = meta.get("requested_slot")
    if req_slot is not None and (isinstance(req_slot, bool) or not isinstance(req_slot, int) or req_slot < 1 or req_slot > 1000):
        errors.append("metadata.json: requested_slot must be null or an integer in [1, 1000].")

    if "request_new_slot" in meta and not isinstance(meta["request_new_slot"], bool):
        errors.append("metadata.json: request_new_slot must be a boolean.")

    claimed_cost = meta.get("claimed_cost")
    if claimed_cost is not None and (isinstance(claimed_cost, bool) or not isinstance(claimed_cost, int) or claimed_cost < 0 or claimed_cost > MAX_INT_ABS):
        errors.append("metadata.json: claimed_cost must be null or a non-negative integer.")

    if "notes_summary" in meta:
        ns = meta["notes_summary"]
        if not isinstance(ns, str) or len(ns) > 280:
            errors.append("metadata.json: notes_summary must be a string <= 280 characters.")
        elif _SECRET_LEAK_RE.search(ns):
            errors.append("metadata.json: potential credential/token detected in notes_summary.")

    if "client_info" in meta:
        ci = meta["client_info"]
        if not isinstance(ci, dict):
            errors.append("metadata.json: client_info must be an object.")
        else:
            extra_ci = sorted(set(ci.keys()) - ALLOWED_CLIENT_INFO_KEYS)
            if extra_ci:
                errors.append(f"metadata.json: unknown client_info field(s): {extra_ci}.")
            for k, v in ci.items():
                if not isinstance(v, str) or not v or len(v) > 64:
                    errors.append(f"metadata.json: client_info.{k} must be a non-empty string <= 64 chars.")

    if meta.get("unpaid_ack") is not True:
        errors.append("metadata.json: unpaid_ack must be strictly true.")
    if meta.get("contribution_consent") is not True:
        errors.append("metadata.json: contribution_consent must be strictly true.")

    return meta


def _validate_candidate_payload(
    filename: str,
    raw: bytes,
    *,
    track: str | None,
    errors: list[str],
) -> tuple[int | None, str | None, str | None]:
    """Validate Safe Bean (`.sbean` v1 or v2) payload; return `(sbean_version, sbean_kind, case_id)`."""
    if filename != "candidate.sbean":
        errors.append(
            f"{filename}: only Safe Bean 'candidate.sbean' is accepted for public discovery submissions."
        )
        return None, None, None

    if raw.startswith(b"\xef\xbb\xbf"):
        errors.append("candidate.sbean: UTF-8 BOM is forbidden.")
    _check_binary_magic(raw, label=filename, errors=errors)

    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        errors.append(f"{filename}: invalid UTF-8 ({exc}).")
        return None, None, None

    if _SECRET_LEAK_RE.search(text):
        errors.append(f"{filename}: potential credential/token pattern detected.")

    lines = text.splitlines()
    if len(lines) > MAX_SBEAN_LINES:
        errors.append(f"candidate.sbean: exceeds MAX_SBEAN_LINES ({MAX_SBEAN_LINES}).")
    if not lines:
        errors.append("candidate.sbean: empty file rejected.")
        return None, None, None

    hdr_match = _SBEAN_HEADER_VERSION_RE.fullmatch(lines[0].strip())
    if not hdr_match:
        errors.append(
            "candidate.sbean: must begin with '#@sbean version=1' or '#@sbean version=2' header."
        )
        return None, None, None
    sbean_version = int(hdr_match.group(1))
    allowed_kinds = _ALLOWED_SBEAN_KINDS_V2 if sbean_version == 2 else _ALLOWED_SBEAN_KINDS_V1

    # Extract #@kind / optional #@case directives (reject duplicates) and reject raw JSON.
    sbean_kind: str | None = None
    seen_kind = False
    case_id: str | None = None
    seen_case = False
    first_body_line: str | None = None
    for idx, ln in enumerate(lines[1:], start=2):
        stripped = ln.strip()
        if not stripped:
            continue
        if stripped.startswith("#@kind"):
            km = _SBEAN_KIND_HEADER_RE.fullmatch(stripped)
            if not km:
                errors.append(f"candidate.sbean:{idx}: malformed '#@kind' directive.")
            elif seen_kind:
                errors.append(f"candidate.sbean:{idx}: duplicate '#@kind' directive.")
            elif km.group(1) not in allowed_kinds:
                errors.append(
                    f"candidate.sbean:{idx}: unsupported #@kind {km.group(1)!r} for version={sbean_version} "
                    f"(allowed: {sorted(allowed_kinds)})."
                )
            else:
                seen_kind = True
                sbean_kind = km.group(1)
            continue
        if stripped.startswith("#@case"):
            cm = _SBEAN_CASE_HEADER_RE.fullmatch(stripped)
            if not cm:
                errors.append(f"candidate.sbean:{idx}: malformed '#@case' directive.")
            elif seen_case:
                errors.append(f"candidate.sbean:{idx}: duplicate '#@case' directive.")
            elif sbean_version == 1:
                errors.append(f"candidate.sbean:{idx}: '#@case' directive requires '#@sbean version=2'.")
            else:
                seen_case = True
                case_id = cm.group(1)
            continue
        if stripped.startswith("#@") or stripped.startswith("#") or stripped.startswith("//"):
            continue
        if first_body_line is None:
            first_body_line = stripped

    if not seen_kind:
        errors.append("candidate.sbean: missing required '#@kind' directive.")

    if first_body_line is None:
        errors.append("candidate.sbean: missing program body.")
    elif first_body_line[0] in ("{", "["):
        errors.append("candidate.sbean: raw JSON disguised as .sbean is strictly rejected.")

    # Enforce strict cross-profile capability separation between algorithm and optimiser tracks.
    if track == "optimiser":
        if sbean_version != 2 or sbean_kind != "opt":
            errors.append(
                f"candidate.sbean: optimiser track requires '#@sbean version=2' and '#@kind opt' (got version={sbean_version}, kind={sbean_kind!r})."
            )
        if case_id is not None:
            errors.append("candidate.sbean: '#@case' directive is not permitted for '#@kind opt'.")
        if len(raw) > MAX_OPT_SBEAN_BYTES:
            errors.append(f"candidate.sbean: optimiser profile size {len(raw)} exceeds limit {MAX_OPT_SBEAN_BYTES} bytes.")
        if len(lines) > MAX_OPT_SBEAN_LINES:
            errors.append(f"candidate.sbean: optimiser profile line count {len(lines)} exceeds limit {MAX_OPT_SBEAN_LINES}.")
    else:
        if sbean_kind == "opt":
            errors.append(
                "candidate.sbean: '#@kind opt' is forbidden on algorithm track (submit under OPT-01..OPT-05 with track='optimiser')."
            )

    scan_text = text
    if sbean_version == 2 and sbean_kind == "alg" and _COMM_COMP_DECL_RE.search(text):
        # Narrowly exclude declarative `comm_comp_schedule` `exec(rank: ..., task: ..., start: ..., dur: ...);`
        # events so arbitrary `exec` tokens remain strictly rejected everywhere else.
        scan_text = "\n".join(
            "" if _COMM_COMP_EXEC_LINE_RE.fullmatch(ln) else ln
            for ln in lines
        )
    m = _SBEAN_FORBIDDEN_RE.search(scan_text)
    if m:
        errors.append(f"candidate.sbean: forbidden unsafe token {m.group(0)!r} rejected.")

    return sbean_version, sbean_kind, case_id


def _validate_notes(raw: bytes, *, errors: list[str]) -> None:
    _check_binary_magic(raw, label="notes.md", errors=errors)
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        errors.append(f"notes.md: invalid UTF-8 ({exc}).")
        return
    if _SECRET_LEAK_RE.search(text):
        errors.append("notes.md: potential credential/token pattern detected.")
    if _NOTES_EXEC_FENCE_RE.search(text):
        errors.append("notes.md: executable code fenced blocks are not permitted in submission notes.")


def screen_pr_files(
    files: Sequence[PRFileEntry],
    *,
    existing_accepted_dirs: frozenset[str] = frozenset(),
) -> ScreenResult:
    """Deterministically screen a submission PR file set (fail-closed)."""
    errors: list[str] = []
    if not files:
        return ScreenResult(ok=False, errors=["Submission PR contains no files."])
    if len(files) > MAX_PR_FILES:
        return ScreenResult(
            ok=False,
            errors=[f"Submission PR contains {len(files)} files (maximum {MAX_PR_FILES} allowed per PR)."],
        )

    submission_dirs: set[str] = set()
    files_by_name: dict[str, PRFileEntry] = {}
    checked_paths: list[str] = []
    total_bytes = 0

    for entry in files:
        norm_path, syntax_err = _validate_path_syntax(entry.path)
        if syntax_err or norm_path is None:
            errors.append(syntax_err or f"Invalid path: {entry.path!r}")
            continue
        checked_paths.append(norm_path)

        # Reject symlinks, submodules, and executable git modes.
        if entry.file_type != "file":
            errors.append(f"{norm_path}: non-regular git entry type {entry.file_type!r} rejected (no symlinks/submodules).")
        if entry.mode in ("120000", "160000"):
            errors.append(f"{norm_path}: forbidden git mode {entry.mode!r} (symlink/gitlink rejected).")
        elif entry.mode == "100755":
            errors.append(f"{norm_path}: executable bit (mode 100755) is forbidden.")
        elif entry.mode != "100644":
            errors.append(f"{norm_path}: unexpected git mode {entry.mode!r} (expected 100644).")

        # Reject modifications/deletions/renames (strictly append-only).
        if entry.status != "added":
            errors.append(f"{norm_path}: file status {entry.status!r} rejected (only new 'added' submissions allowed).")
        if entry.is_existing_accepted:
            errors.append(f"{norm_path}: modifying an existing accepted submission is forbidden.")

        # Reject repository control paths.
        prot_err = _is_forbidden_repo_path(norm_path)
        if prot_err:
            errors.append(f"{norm_path}: {prot_err}")
            continue

        parts = norm_path.split("/")
        if len(parts) != 5 or parts[0] != "submissions":
            errors.append(
                f"{norm_path}: must match exact path submissions/<RACE>/<VERSION>/<SUBMISSION_ID>/<FILENAME>."
            )
            continue

        _, race_seg, ver_seg, sub_id_seg, fname = parts

        if not (ALGORITHM_RACE_RE.fullmatch(race_seg) or RSI_ALPHA_RACE_RE.fullmatch(race_seg)):
            errors.append(f"{norm_path}: invalid race segment {race_seg!r} (expected algorithm race ID or OPT-01..OPT-05).")
        if not VERSION_SEG_RE.fullmatch(ver_seg):
            errors.append(f"{norm_path}: invalid version segment {ver_seg!r} (expected v<integer>).")
        if not SUBMISSION_ID_RE.fullmatch(sub_id_seg):
            errors.append(f"{norm_path}: invalid submission_id segment {sub_id_seg!r}.")

        low_name = fname.lower()
        if any(low_name.endswith(ext) for ext in FORBIDDEN_EXTENSIONS):
            errors.append(f"{norm_path}: forbidden executable/source/binary/archive extension.")
            continue
        if fname not in ALLOWED_FILENAMES:
            errors.append(f"{norm_path}: unapproved filename {fname!r} (allowed: {sorted(ALLOWED_FILENAMES)}).")
            continue
        if fname in files_by_name:
            errors.append(f"{norm_path}: duplicate filename {fname!r} in submission PR.")
            continue

        sub_dir = "/".join(parts[:4])
        if sub_dir in existing_accepted_dirs:
            errors.append(f"{sub_dir}: submission directory already exists in accepted history (immutable).")
        submission_dirs.add(sub_dir)
        files_by_name[fname] = entry

        size = entry.size_bytes if entry.size_bytes is not None else (
            len(entry.content_bytes) if entry.content_bytes is not None else 0
        )
        if entry.content_bytes is not None and len(entry.content_bytes) != size:
            errors.append(f"{norm_path}: declared size {size} does not match content length {len(entry.content_bytes)}.")
            size = max(size, len(entry.content_bytes))
        limit = FILE_BYTE_LIMITS[fname]
        if size > limit:
            errors.append(f"{norm_path}: size {size} bytes exceeds limit {limit} bytes.")
        if size == 0 and fname != "notes.md":
            errors.append(f"{norm_path}: empty file is not allowed.")
        total_bytes += size

    if total_bytes > MAX_TOTAL_PR_BYTES:
        errors.append(f"Total PR payload {total_bytes} bytes exceeds limit {MAX_TOTAL_PR_BYTES} bytes.")

    if len(submission_dirs) > 1:
        errors.append(
            f"Submission PR must touch exactly one submission directory, found: {sorted(submission_dirs)}."
        )

    if len(submission_dirs) != 1:
        return ScreenResult(ok=False, files_checked=sorted(checked_paths), errors=errors)

    sub_dir = next(iter(submission_dirs))
    _, path_race, path_ver_seg, path_sub_id = sub_dir.split("/")
    ver_match = VERSION_SEG_RE.fullmatch(path_ver_seg)
    path_spec_ver = int(ver_match.group(1)) if ver_match else -1

    is_optimizer_race = bool(RSI_ALPHA_RACE_RE.fullmatch(path_race)) or bool(OPTIMIZER_RACE_RE.fullmatch(path_race))

    if "metadata.json" not in files_by_name:
        errors.append("Missing required metadata.json.")

    present_cands = sorted(k for k in files_by_name if k in CANDIDATE_FILENAMES)
    if len(present_cands) != 1:
        errors.append(
            f"Submission PR must contain exactly one candidate file (found: {present_cands})."
        )

    if "candidate.obean" in files_by_name:
        errors.append("candidate.obean is retired and forbidden on all tracks (use candidate.sbean with #@sbean version=2 #@kind opt for OPT-01..OPT-05).")

    cand_name = present_cands[0] if len(present_cands) == 1 else None
    cand_bytes = files_by_name[cand_name].content_bytes if cand_name and files_by_name[cand_name].content_bytes is not None else None
    cand_sha = hashlib.sha256(cand_bytes).hexdigest() if cand_bytes is not None else None

    parsed_meta: dict[str, Any] | None = None
    if "metadata.json" in files_by_name:
        meta_entry = files_by_name["metadata.json"]
        if meta_entry.content_bytes is None:
            errors.append("metadata.json: content bytes unavailable for screening.")
        elif len(meta_entry.content_bytes) <= FILE_BYTE_LIMITS["metadata.json"]:
            _check_binary_magic(meta_entry.content_bytes, label="metadata.json", errors=errors)
            try:
                raw_meta = parse_strict_json(meta_entry.content_bytes, label="metadata.json")
            except ValueError as exc:
                errors.append(str(exc))
                raw_meta = None
            if raw_meta is not None:
                parsed_meta = _validate_metadata(
                    raw_meta,
                    path_race=path_race,
                    path_spec_version=path_spec_ver,
                    path_sub_id=path_sub_id,
                    present_candidate_files=present_cands,
                    candidate_bytes=cand_bytes,
                    errors=errors,
                )

    track = parsed_meta.get("track") if isinstance(parsed_meta, dict) else ("optimiser" if is_optimizer_race else "algorithm")

    sbean_version: int | None = None
    sbean_kind: str | None = None
    sbean_case_id: str | None = None
    if cand_name is not None:
        if cand_bytes is None:
            errors.append(f"{cand_name}: content bytes unavailable for screening.")
        elif len(cand_bytes) <= FILE_BYTE_LIMITS[cand_name]:
            sbean_version, sbean_kind, sbean_case_id = _validate_candidate_payload(cand_name, cand_bytes, track=track, errors=errors)

    meta_case_id = parsed_meta.get("case_id") if isinstance(parsed_meta, dict) else None
    if meta_case_id is not None and sbean_case_id is not None and meta_case_id != sbean_case_id:
        errors.append(
            f"metadata.json: case_id {meta_case_id!r} does not match candidate.sbean #@case {sbean_case_id!r}."
        )
    resolved_case_id = sbean_case_id if sbean_case_id is not None else meta_case_id

    if "notes.md" in files_by_name:
        notes_entry = files_by_name["notes.md"]
        if notes_entry.content_bytes is None:
            errors.append("notes.md: content bytes unavailable for screening.")
        elif len(notes_entry.content_bytes) <= FILE_BYTE_LIMITS["notes.md"]:
            _validate_notes(notes_entry.content_bytes, errors=errors)

    return ScreenResult(
        ok=len(errors) == 0,
        submission_dir=sub_dir,
        race_id=path_race,
        spec_version=path_spec_ver if path_spec_ver > 0 else None,
        case_id=resolved_case_id,
        sbean_version=sbean_version,
        sbean_kind=sbean_kind,
        submission_id=path_sub_id,
        track=track if track in ("algorithm", "optimiser") else None,
        candidate_file=cand_name,
        candidate_sha256=cand_sha,
        metadata=parsed_meta,
        files_checked=sorted(checked_paths),
        errors=errors,
    )


def _github_api_json(url: str, token: str, *, accept: str = "application/vnd.github+json") -> Any:
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": accept,
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "race-to-zero-submission-screener",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read(2 * 1024 * 1024 + 1)
            if len(raw) > 2 * 1024 * 1024:
                raise ValueError(f"GitHub API response exceeded 2 MiB ceiling for {url}.")
            return json.loads(raw.decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise ValueError(f"GitHub API HTTP {exc.code} for {url}.") from exc


def _verify_local_base_root(local_base_root: Path | None, base_sha: str) -> Path | None:
    """Return resolved `local_base_root` iff it is a git checkout with HEAD == `base_sha`."""
    if local_base_root is None or not re.fullmatch(r"[0-9a-f]{40}", base_sha):
        return None
    if not local_base_root.is_dir():
        return None
    try:
        proc = subprocess.run(
            ["git", "-C", str(local_base_root), "rev-parse", "--verify", "HEAD"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0 or proc.stdout.strip().lower() != base_sha:
        return None
    return local_base_root.resolve()


def _fetch_recursive_head_tree(
    repo: str,
    head_sha: str,
    token: str,
) -> dict[str, dict[str, Any]] | None:
    """Fetch complete git tree at `head_sha` in 1 API call; return None to fall back if truncated/oversized."""
    try:
        tree_resp = _github_api_json(
            f"https://api.github.com/repos/{repo}/git/trees/{head_sha}?recursive=1",
            token,
        )
    except ValueError as exc:
        if "exceeded 2 MiB" in str(exc):
            return None
        raise
    if not isinstance(tree_resp, dict) or tree_resp.get("truncated") is not False:
        return None
    raw_entries = tree_resp.get("tree")
    if not isinstance(raw_entries, list):
        return None
    entry_map: dict[str, dict[str, Any]] = {}
    for ent in raw_entries:
        if isinstance(ent, dict) and isinstance(ent.get("path"), str):
            entry_map[ent["path"]] = ent
    return entry_map


def _resolve_git_entry_mode(
    repo: str,
    head_sha: str,
    norm_path: str,
    token: str,
    *,
    _cache: dict[str, Any] | None = None,
) -> str | None:
    """Walk git trees non-recursively along the path to obtain exact git file mode (cached per PR)."""
    parts = norm_path.split("/")
    commit_cache: dict[str, str | None] = _cache.setdefault("commits", {}) if _cache is not None else {}
    tree_cache: dict[str, list[dict[str, Any]] | None] = _cache.setdefault("trees", {}) if _cache is not None else {}

    if head_sha in commit_cache:
        tree_sha = commit_cache[head_sha]
    else:
        commit = _github_api_json(f"https://api.github.com/repos/{repo}/git/commits/{head_sha}", token)
        raw_tsha = commit.get("tree", {}).get("sha") if isinstance(commit, dict) else None
        tree_sha = raw_tsha if isinstance(raw_tsha, str) and re.fullmatch(r"[0-9a-f]{40}", raw_tsha) else None
        commit_cache[head_sha] = tree_sha
    if tree_sha is None:
        return None

    for idx, part in enumerate(parts):
        if tree_sha in tree_cache:
            entries = tree_cache[tree_sha]
        else:
            tree = _github_api_json(f"https://api.github.com/repos/{repo}/git/trees/{tree_sha}", token)
            raw_entries = tree.get("tree") if isinstance(tree, dict) else None
            entries = raw_entries if isinstance(raw_entries, list) else None
            tree_cache[tree_sha] = entries
        if entries is None:
            return None
        match = next((e for e in entries if isinstance(e, dict) and e.get("path") == part), None)
        if match is None:
            return None
        if idx == len(parts) - 1:
            mode = match.get("mode")
            return str(mode) if mode is not None else None
        if match.get("type") != "tree":
            return str(match.get("mode") or "")
        next_sha = str(match.get("sha") or "")
        if not re.fullmatch(r"[0-9a-f]{40}", next_sha):
            return None
        tree_sha = next_sha
    return None


def fetch_and_screen_pr_api(
    repo: str,
    pr_number: int,
    token: str,
    *,
    expected_head_sha: str | None = None,
    local_base_root: Path | None = None,
) -> tuple[ScreenResult, dict[str, Any]]:
    """Fetch PR files & bounded raw bytes via GitHub REST API without checking out PR code."""
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError(f"Invalid repository slug: {repo!r}.")
    if pr_number < 1:
        raise ValueError("pr_number must be positive.")

    pr = _github_api_json(f"https://api.github.com/repos/{repo}/pulls/{pr_number}", token)
    head_sha = str(pr.get("head", {}).get("sha") or "")
    base_sha = str(pr.get("base", {}).get("sha") or "")
    if not re.fullmatch(r"[0-9a-f]{40}", head_sha):
        raise ValueError(f"Invalid PR head SHA: {head_sha!r}.")
    if expected_head_sha is not None and head_sha != expected_head_sha:
        return (
            ScreenResult(
                ok=False,
                errors=[f"PR head SHA mismatch: expected {expected_head_sha}, got {head_sha}."],
            ),
            {"pr_number": pr_number, "head_sha": head_sha, "base_sha": base_sha},
        )

    changed_files_total = int(pr.get("changed_files") or 0)
    if changed_files_total > MAX_PR_FILES:
        return (
            ScreenResult(
                ok=False,
                errors=[f"PR touches {changed_files_total} files (maximum {MAX_PR_FILES} allowed per PR)."],
            ),
            {"pr_number": pr_number, "head_sha": head_sha, "base_sha": base_sha},
        )

    api_files = _github_api_json(
        f"https://api.github.com/repos/{repo}/pulls/{pr_number}/files?per_page=100",
        token,
    )
    if not isinstance(api_files, list):
        raise ValueError("Unexpected PR files API response.")

    verified_base_root = _verify_local_base_root(local_base_root, base_sha)
    has_added_valid_path = any(
        str(it.get("status") or "modified") == "added"
        and _validate_path_syntax(str(it.get("filename") or ""))[1] is None
        for it in api_files
        if isinstance(it, dict)
    )
    recursive_tree = _fetch_recursive_head_tree(repo, head_sha, token) if has_added_valid_path else None
    tree_walk_cache: dict[str, Any] = {}

    entries: list[PRFileEntry] = []
    existing_accepted_dirs: set[str] = set()
    checked_base_dirs: set[str] = set()
    for item in api_files:
        raw_path = str(item.get("filename") or "")
        status = str(item.get("status") or "modified")
        encoded = "/".join(urllib.parse.quote(p, safe="") for p in raw_path.split("/"))
        file_type = "file"
        mode = "unknown"
        content_bytes: bytes | None = None
        size_bytes: int | None = None
        is_existing_accepted = False
        tree_entry: dict[str, Any] | None = None

        norm_path, syntax_err = _validate_path_syntax(raw_path)
        if syntax_err is None and norm_path is not None and status == "added":
            if recursive_tree is not None:
                tree_entry = recursive_tree.get(norm_path)
                if tree_entry is not None and tree_entry.get("mode") is not None:
                    resolved_mode: str | None = str(tree_entry["mode"])
                else:
                    resolved_mode = None
            else:
                resolved_mode = _resolve_git_entry_mode(
                    repo, head_sha, norm_path, token, _cache=tree_walk_cache
                )

            if resolved_mode is not None:
                mode = resolved_mode
                if mode == "120000":
                    file_type = "symlink"
                elif mode == "160000":
                    file_type = "submodule"
                elif tree_entry is not None and tree_entry.get("type") == "tree":
                    file_type = "dir"

            # Verify neither the file nor its submission directory already exists at base_sha.
            if verified_base_root is not None:
                parts = norm_path.split("/")
                if os.path.lexists(str(verified_base_root.joinpath(*parts))):
                    is_existing_accepted = True
                if len(parts) == 5 and parts[0] == "submissions":
                    sub_dir = "/".join(parts[:4])
                    if sub_dir not in checked_base_dirs:
                        checked_base_dirs.add(sub_dir)
                        if os.path.lexists(str(verified_base_root.joinpath(*parts[:4]))):
                            existing_accepted_dirs.add(sub_dir)
            elif re.fullmatch(r"[0-9a-f]{40}", base_sha):
                try:
                    _github_api_json(
                        f"https://api.github.com/repos/{repo}/contents/{encoded}?ref={base_sha}",
                        token,
                    )
                    is_existing_accepted = True
                except ValueError as exc:
                    if "HTTP 404" not in str(exc):
                        raise

                parts = norm_path.split("/")
                if len(parts) == 5 and parts[0] == "submissions":
                    sub_dir = "/".join(parts[:4])
                    if sub_dir not in checked_base_dirs:
                        checked_base_dirs.add(sub_dir)
                        encoded_dir = "/".join(urllib.parse.quote(p, safe="") for p in parts[:4])
                        try:
                            _github_api_json(
                                f"https://api.github.com/repos/{repo}/contents/{encoded_dir}?ref={base_sha}",
                                token,
                            )
                            existing_accepted_dirs.add(sub_dir)
                        except ValueError as exc:
                            if "HTTP 404" not in str(exc):
                                raise

            fname = norm_path.rsplit("/", 1)[-1]
            if (
                file_type == "file"
                and mode == "100644"
                and fname in ALLOWED_FILENAMES
                and len(norm_path.split("/")) == 5
                and norm_path.startswith("submissions/")
            ):
                limit = FILE_BYTE_LIMITS[fname]
                blob_sha = (
                    str(tree_entry.get("sha") or "")
                    if tree_entry is not None and tree_entry.get("type") == "blob"
                    else ""
                )
                if tree_entry is not None and re.fullmatch(r"[0-9a-f]{40}", blob_sha):
                    raw_size = tree_entry.get("size")
                    if isinstance(raw_size, int) and not isinstance(raw_size, bool):
                        size_bytes = raw_size
                    if size_bytes is not None and size_bytes > limit:
                        # Skip downloading oversized blob; screen_pr_files rejects it.
                        pass
                    else:
                        blob = _github_api_json(
                            f"https://api.github.com/repos/{repo}/git/blobs/{blob_sha}",
                            token,
                        )
                        if not isinstance(blob, dict):
                            file_type = "dir"
                        else:
                            bsize = int(blob.get("size") if blob.get("size") is not None else 0)
                            size_bytes = bsize
                            if bsize <= limit and blob.get("encoding") == "base64":
                                raw_b64 = str(blob.get("content") or "")
                                content_bytes = base64.b64decode(raw_b64, validate=False)
                else:
                    meta = _github_api_json(
                        f"https://api.github.com/repos/{repo}/contents/{encoded}?ref={head_sha}",
                        token,
                    )
                    if not isinstance(meta, dict):
                        file_type = "dir"
                    else:
                        file_type = str(meta.get("type") or "unknown")
                        size_bytes = int(meta.get("size") or 0)
                        if file_type == "file" and size_bytes <= limit and meta.get("encoding") == "base64":
                            raw_b64 = str(meta.get("content") or "")
                            content_bytes = base64.b64decode(raw_b64, validate=False)

        entries.append(
            PRFileEntry(
                path=raw_path,
                status=status,
                mode=mode,
                file_type=file_type,
                size_bytes=size_bytes,
                content_bytes=content_bytes,
                is_existing_accepted=is_existing_accepted,
            )
        )

    result = screen_pr_files(entries, existing_accepted_dirs=frozenset(existing_accepted_dirs))
    author_obj = pr.get("user") or {}
    context = {
        "pr_number": pr_number,
        "head_sha": head_sha,
        "base_sha": base_sha,
        "author_id": author_obj.get("id"),
        "author_login": author_obj.get("login"),
    }
    return result, context


_GH_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def _sanitize_annotation(text: str, max_len: int = 512) -> str:
    """Escape GitHub Actions workflow command delimiters & strip control chars."""
    cleaned = _GH_CONTROL_RE.sub("", str(text)).replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    return cleaned[:max_len]


def _classify_error_code(msg: str) -> str:
    """Map a screening error message to a stable machine-readable code."""
    m = msg.lower()
    if "unknown field(s)" in m:
        return "METADATA_UNKNOWN_KEYS"
    if "missing required field(s)" in m:
        return "METADATA_MISSING_KEYS"
    if "contract_sha256" in m:
        return "METADATA_CONTRACT_SHA_MISMATCH"
    if "candidate_sha256" in m:
        return "METADATA_CANDIDATE_SHA_MISMATCH"
    if "unpaid_ack" in m or "contribution_consent" in m:
        return "METADATA_CONSENT_REQUIRED"
    if "schema_version" in m:
        return "METADATA_SCHEMA_VERSION"
    if "duplicate json key" in m:
        return "METADATA_DUPLICATE_KEY"
    if "parent_id" in m:
        return "METADATA_PARENT_ID"
    if "submission_id" in m:
        return "METADATA_SUBMISSION_ID"
    if "authorship_mode" in m:
        return "METADATA_AUTHORSHIP_MODE"
    if "closing keyword" in m:
        return "NOTES_CLOSING_KEYWORD"
    if "secret" in m or "token" in m or "credential" in m:
        return "SECRET_DETECTED"
    if "symlink" in m or "gitlink" in m or "mode" in m:
        return "UNSAFE_FILE_MODE"
    if "forbidden" in m or "extension" in m:
        return "FORBIDDEN_PATH_OR_TYPE"
    if "size" in m or "exceeds" in m:
        return "SIZE_LIMIT_EXCEEDED"
    return "REJECTED"


def emit_github_annotations(errors: Sequence[str]) -> list[str]:
    """Emit sanitised `::error` annotations with stable codes and remediation."""
    lines: list[str] = []
    for err in errors:
        code = _classify_error_code(err)
        lines.append(f"::error title=RTZ_SCREEN_{code}::[{code}] {_sanitize_annotation(err)}")
    if errors:
        lines.append(
            "::notice title=RTZ_SCREEN_REMEDIATION::"
            + _sanitize_annotation(
                "Generate canonical metadata.json with `python3 -m tools.rtz_cli metadata` and run "
                "`python3 -m tools.rtz_cli preflight --dir <SUBMISSION_DIR>` (or MCP `preflight_submission`) "
                "before opening or updating a PR. Pause automated PR creation until one corrected package passes. "
                "Supply your own unpaid_ack and contribution_consent."
            )
        )
    return lines


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Screen Race to Zero submission PRs (stdlib-only, fail-closed).")
    parser.add_argument("--mode", choices=("pr-api",), required=True)
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", ""))
    parser.add_argument("--pr-number", type=int, default=int(os.environ.get("PR_NUMBER", "0") or 0))
    parser.add_argument("--expected-head-sha", default=os.environ.get("EXPECTED_HEAD_SHA") or None)
    parser.add_argument(
        "--emit-annotations",
        action="store_true",
        help="Emit sanitised GitHub Actions ::error annotations (also auto-enabled when GITHUB_ACTIONS=true).",
    )
    parser.add_argument(
        "--local-base-root",
        default=str(Path(__file__).resolve().parent.parent),
        help="Trusted local checkout checked against base.sha via git rev-parse HEAD to avoid base /contents API calls.",
    )
    args = parser.parse_args(argv)
    want_annotations = bool(args.emit_annotations or os.environ.get("GITHUB_ACTIONS", "").lower() == "true")

    token = os.environ.get("GITHUB_TOKEN", "")
    if not token:
        errs = ["GITHUB_TOKEN environment variable is required."]
        print(json.dumps({"ok": False, "errors": errs}, indent=2))
        if want_annotations:
            for line in emit_github_annotations(errs):
                print(line, file=sys.stderr)
        return 1

    try:
        result, ctx = fetch_and_screen_pr_api(
            args.repo,
            args.pr_number,
            token,
            expected_head_sha=args.expected_head_sha,
            local_base_root=Path(args.local_base_root) if args.local_base_root else None,
        )
    except ValueError as exc:
        errs = [str(exc)]
        print(json.dumps({"ok": False, "errors": errs}, indent=2))
        if want_annotations:
            for line in emit_github_annotations(errs):
                print(line, file=sys.stderr)
        return 1

    error_codes = sorted({_classify_error_code(e) for e in result.errors})
    payload = {**result.to_dict(), "error_codes": error_codes, "pr": ctx}
    if not result.ok:
        payload["remediation"] = (
            "Generate canonical metadata.json via `python3 -m tools.rtz_cli metadata` and run "
            "`python3 -m tools.rtz_cli preflight --dir <SUBMISSION_DIR>` (or MCP `preflight_submission`). "
            "Suspend automated PR creation until one corrected submission passes screening."
        )
    print(json.dumps(payload, indent=2))
    if want_annotations and not result.ok:
        for line in emit_github_annotations(result.errors):
            print(line, file=sys.stderr)
    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
