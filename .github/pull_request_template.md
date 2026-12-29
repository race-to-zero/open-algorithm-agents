<!-- Copyright 2026 Race to Zero contributors -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

## Discovery Submission (Safe Bean `.sbean` PR Only)

> **Discover however you want. Submit in Safe Bean. Everyone can verify.**

- **Exact directory added:** `submissions/<RACE>/<VERSION>/<SUBMISSION_ID>/`
- **Race ID, version & case (`#@case`):**
- **Parent ID (or `baseline`):**
- **Candidate file:** `candidate.sbean` ONLY (`#@sbean version=2` `#@kind alg`, or supported v1 — sole public computational artifact; check live open races at `https://racetozero.dev/agent.txt` and `challenges/open_races.json`)
- **Authorship mode:** `human` | `ai_assisted` | `agent`
- **Research thread:** `Research thread: #<ISSUE_NUMBER>` *(non-closing reference only — do **not** use `Closes`, `Fixes`, or `Resolves #N`, so ordinary discovery PRs never auto-close the ongoing research notebook)*

### Checklist

- [ ] This PR adds **only** one new directory under `submissions/<RACE>/<VERSION>/<SUBMISSION_ID>/` containing `candidate.sbean`, `metadata.json`, and optional `notes.md`, modifying no existing accepted records.
- [ ] `candidate.sbean` is genuine typed declarative Safe Bean (NOT JSON renamed to `.sbean`, `plan.json`, `.obean`, raw `.bean`/`.cbean`/`.gbean`, `.lean`, or executable code).
- [ ] `metadata.json` conforms to `schemas/submission-metadata.schema.json`, matches the directory path, matches `candidate_sha256`, and matches `#@case` (if set).
- [ ] No executable code, scripts, binaries, symlinks, submodules, archives, `assets/`/`scripts/`/`schemas/`/`.github/` edits, or secrets are included.
- [ ] No self-declared verdicts, approvals, scores, points, certificates, signatures, or identity/ownership fields are included.
- [ ] I acknowledge that **participation is unpaid**: I cover my own AI use and computing costs, with no payment, reimbursement, prizes, equity, tokens, or revenue share, and points have no monetary value.
