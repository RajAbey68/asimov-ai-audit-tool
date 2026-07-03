# Data Protection Impact Assessment (DPIA) — ASIMOV AI Audit Tool

**Status: DRAFT — for owner / named-partner review. Not a completed assessment.**
Prepared 2026-07-03. Every section marked `[TO CONFIRM]` requires a decision by
the controller before this DPIA can be signed off.

## 0. Why a DPIA

UK GDPR **Article 35(1)**: a DPIA is required where processing "is likely to
result in a high risk to the rights and freedoms of natural persons",
in particular when using new technologies. The tool processes client audit
material (descriptions of AI systems, uploaded evidence documents, assessor
free-text) and sends portions of it to a third-party LLM API for evaluation —
systematic processing with novel technology touching potentially sensitive
organisational and personal data. Art. 35(3)(a) (systematic and extensive
evaluation based on automated processing) is plausibly engaged.
Note also the UK Data (Use and Access) Act 2025 changes to automated
decision-making (UK GDPR Arts. 22A–22D, in force 5 Feb 2026) — the LLM
"evidence evaluation" feature should be assessed against them `[TO CONFIRM]`.

## 1. What data enters the tool

| Data category | Where it lands (SQLite: `audit_controls.db`) | Personal data risk |
|---|---|---|
| Audit session metadata (session name, org context, filters) | `audit_sessions`, `better_audit_sessions` | Low — may identify client org and engagement |
| AI system descriptions / assessor responses & free-text | `responses`, `audit_responses` | Medium — free text can contain names, roles, incidents |
| Evidence uploads (PDF, DOCX) and URLs | `evidence_files` (path + file on disk), `evidence_urls` | **High — uncontrolled**: uploads can contain anything the client puts in them |
| LLM-bound excerpts | transient; sent to the configured LLM endpoint (`llm_config.py`) | High — leaves the controller's infrastructure |

## 2. Parties and roles

- **Controller:** `[TO CONFIRM — owner entity]`
- **Processor(s):** LLM API provider per `LLM_BASE_URL` (default OpenAI;
  DeepSeek configurable). International transfer analysis required per
  provider, incl. transfers outside the UK adequacy zone `[TO CONFIRM]`.
- **Hosting:** Vercel (per `vercel.json`) or self-hosted `[TO CONFIRM]`.
  Note: the SQLite DB is currently **committed to the git repository** —
  any client data written to it must never be pushed; see §6 risk R3.

## 3. Lawful basis

`[TO CONFIRM]` — candidate: Art. 6(1)(b) contract (delivery of the audit
engagement) for client data; Art. 6(1)(f) legitimate interests for product
telemetry, if any (LIA needed). If evidence uploads may contain special
category data, an Art. 9 condition must be identified or uploads must be
contractually restricted.

## 4. Retention — tied to `retention_expiry`

Every client-data table now carries a `retention_expiry` TEXT column
(ISO-8601 date; added by `migrations.py`, 2026-07-03):
`audit_sessions`, `better_audit_sessions`, `audit_responses`, `responses`,
`evidence_files`, `evidence_urls`.

Policy skeleton:
1. On creation of an audit session, set `retention_expiry` on the session and
   cascade the same date to its responses/evidence rows.
   Default period: `[TO CONFIRM — e.g. engagement end + 12 months]`.
2. A scheduled job (not yet implemented) deletes or anonymises rows where
   `retention_expiry < today`, and removes the corresponding uploaded files
   from disk (`evidence_files.file_path`).
3. Deletion is logged (row counts + date, no content) for accountability
   (Art. 5(2)).

**Gap:** enforcement is not implemented; the column exists so the policy can
be recorded per row now and enforced by a follow-up change with tests.

## 5. Deletion procedure (client request / end of engagement)

1. Identify all `session_id`s for the client.
2. Delete from `audit_responses`, `responses`, `evidence_urls`; delete
   `evidence_files` rows **and** their files on disk; delete the session rows.
3. Confirm no copies remain in: git history (see R3), backups
   `[TO CONFIRM — backup regime]`, and the LLM provider (per provider data
   retention terms — zero-retention endpoints where available).
4. Written confirmation to the client within one month (Art. 12(3)).

## 6. Key risks (severity × likelihood, ISACA-style scoring `[TO SCORE]`)

| ID | Risk | Notes / mitigation |
|---|---|---|
| R1 | Client evidence sent to third-party LLM without client's knowledge | Disclose in engagement letter; allow per-engagement LLM opt-out (`USE_AI_EVALUATION` already degrades gracefully when no key set) |
| R2 | Uploaded evidence contains personal / special-category data | Contractual upload restrictions + intake warning text; consider local redaction pass before LLM submission |
| R3 | `audit_controls.db` is tracked in git — client rows could be pushed to GitHub | Separate the control catalogue (shippable) from client data (never committed); add the client DB path to `.gitignore` `[FOLLOW-UP CHANGE]` |
| R4 | No retention enforcement | §4 job to be implemented with tests |
| R5 | LLM-generated evaluations treated as authoritative (Arts. 22A–22D) | Keep human assessor sign-off mandatory in the workflow; label AI output as advisory |

## 7. Sign-off

| Role | Name | Date | Verdict |
|---|---|---|---|
| Owner / controller | `[PENDING]` | | |
| Named partner / second reviewer (four-eyes) | `[PENDING]` | | |
| DPO or privacy advisor (if appointed) | `[PENDING]` | | |

*This document is a skeleton produced to structure the assessment. Facts about
regulatory obligations cite UK GDPR Art. 35 and the DUAA 2025 changes; all
engagement-specific determinations are deliberately left open for the
controller.*
