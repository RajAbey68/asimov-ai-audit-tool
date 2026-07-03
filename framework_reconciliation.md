# Framework Reconciliation Inventory — 2026-07-03

Source of regulatory truth: `~/asimov-ai/Integrity/research/2026-07-03-regulatory-fact-sheet.md`
(independent research agent, verification legend [V]/[C]/UNVERIFIED). This document
is an **inventory of drift**, not a rewrite: the 251 controls are intentionally
untouched. New DB columns `framework_version` / `source_url` /
`provenance_verified_date` (see `migrations.py`) exist to record reconciliation
outcomes control-by-control when the owner signs them off.

## 1. The five frameworks the tool claims vs current status

| # | Framework claimed | Where claimed | Current status (fact sheet, 3 Jul 2026) | Drift |
|---|---|---|---|---|
| 1 | EU AI Act | 251/251 controls cite "EU AI Law: Article/Recital …"; `framework_mapping` row labels it "EU AI Act (2023)" | Reg (EU) 2024/1689, **as amended by the June 2026 Digital Omnibus on AI** (EP vote 16 Jun 2026, Council 29 Jun 2026, OJ pending). Annex III stand-alone high-risk: ~~2 Aug 2026~~ → **2 Dec 2027**. Art. 6(1) product-embedded high-risk: ~~2 Aug 2027~~ → **2 Aug 2028**. Art. 50 transparency still 2 Aug 2026. New 2 Dec 2026 prohibition (AI CSAM / NCII). | Label "(2023)" is wrong (act is 2024); no control cites an article version; deadline logic is pre-Omnibus (see §3). |
| 2 | NIST AI RMF | `frameworks` table row 1; `framework_mapping` maps label "NIST AI RMF" to pattern `%NIST 800-%` | AI RMF 1.0 (NIST AI 100-1, 26 Jan 2023) current but **under revision** post-Jul-2025 AI Action Plan. GenAI Profile NIST-AI-600-1 (26 Jul 2024) current/canonical. COSAiS SP 800-53 AI overlays: draft, final expected late 2026–2027. | **Misattribution**: all 251 controls actually cite **NIST SP 800-53** control IDs (SI-3, RA-5 …), not the AI RMF. 0 controls cite AI 100-1, 600-1, or "AI RMF". The UI filter "NIST AI RMF" silently matches 800-53 text. |
| 3 | ISO/IEC | 40/251 controls mention ISO; `framework_mapping` has "ISO 42001" and "ISO/IEC 42001" | ISO/IEC 42001:2023 (Dec 2023, certifiable), ISO/IEC 23894:2023, **ISO/IEC 42005:2025** (AI impact assessment, May 2025 — month UNVERIFIED). `frameworks` table also lists ISO/IEC 23053. | 0 controls cite "42001" or "23894" explicitly; no control references 42005 (impact assessment) at all. `regulatory_timeline.py` says 42001 published 15 Jun 2023 — actual publication Dec 2023. |
| 4 | GDPR | `framework_mapping` rows "GDPR" / "GDPR for AI" | Still current EU-side. UK-side: Data (Use and Access) Act 2025 replaced UK GDPR Art. 22 with Arts. 22A–22D, **in force 5 Feb 2026**; ICO AI & ADM Code of Practice duty from 12 May 2026. | Only **2/251** controls (IDs **17, 161**) mention GDPR — the filter is near-empty. No control reflects the UK Art. 22A–22D change. |
| 5 | SCF (Secure Controls Framework) | 250/251 controls cite SCF control IDs | SCF is versioned continuously (not covered by the fact sheet — no tier-one status line available). | No control records which SCF release its IDs come from; `framework_version` column now exists to fix this. **Gap raised, not invented** (P1): SCF version status needs its own tier-one check. |

## 2. Superseded-date scan of the 251 controls (the requested inventory)

Method: regex scan of every text column of `controls` and `controls_updated`
(251 rows each) in `audit_controls.db`, plus `audit_controls.csv` and
`audit_controls.json`, for: `2 August 2026`, `August 2, 2026`, `Aug(ust) 2026`,
`\b2026\b`, `2 August 2027`, `\b2027\b`, `\b2025\b`.

**Result: 0 of 251 controls contain any compliance date string.**

| Pattern | controls | controls_updated | CSV | JSON |
|---|---|---|---|---|
| "2 August 2026" (any format) | 0 | 0 | 0 | 0 |
| "Aug/August 2026" | 0 | 0 | 0 | 0 |
| any "2025"/"2026"/"2027" | 0 | 0 | 0 | 0 |

So **no control text cites a superseded date** — the control set is
date-free by construction. The drift is structural instead:

- **251 controls** cite "EU AI Law" articles/recitals with **no act version**
  (pre- vs post-Omnibus article numbering is now materially different for
  Annex III / Art. 6(1) timing). Affected IDs: all, 1–251.
- **251 controls** cite NIST **800-53** while the tool's UI/labels claim
  **NIST AI RMF** (misattribution, see §1 row 2). Affected IDs: all, 1–251.
- **250 controls** cite SCF IDs with no SCF release version. (All except one;
  the single exception is a control whose text lacks an SCF block.)
- **2 controls** carry the entire GDPR claim: IDs **17, 161**.
- **40 controls** mention ISO family text without a standard number/year pin.
  Example IDs: 3, 7, 8, 11, 32, 34, 39, 41, 51, 62 (full list reproducible via
  the scan in this doc's method note).

## 3. Where superseded dates DO live: `regulatory_timeline.py` (reachable code)

`regulatory_timeline.py` is imported by the live app chain and generates
user-facing "This control becomes mandatory under … by <date>" messages. Its
hardcoded table is **pre-Omnibus and partly wrong even against the base act**:

| Line | Hardcoded value | Problem |
|---|---|---|
| 27 | EU AI Act `general_application` = 2026-08-02 | Still true for Art. 50 transparency, but the code applies it to ALL non-high-risk controls; Annex III high-risk is now **2 Dec 2027** |
| 28 | `high_risk_systems` = **2025-08-02** | Wrong under the base act (Annex III was 2 Aug 2026) and doubly wrong post-Omnibus (**2 Dec 2027**); 2 Aug 2025 was the GPAI/governance date |
| 31 | `foundation_models` = 2025-02-02 | GPAI obligations applied 2 Aug 2025, not 2 Feb 2025 (2 Feb 2025 = prohibitions + AI literacy) |
| 36 | NIST AI RMF `v2_0_expected` = 2025-06-01 | Fabricated: no v2.0 exists; RMF 1.0 is current with a revision underway, date unannounced |
| 39 | ISO 42001 `published` = 2023-06-15 | ISO/IEC 42001:2023 was published Dec 2023 |
| 40 | ISO 42001 `expected_adoption` = 2025-06-15 | Invented "industry adoption" date, no source |
| 184 | "fines up to 7% of global annual turnover" | 7% tier applies to prohibited-practice violations (Art. 99); high-risk non-compliance tier is 3% — message overstates for most controls |

**Recommendation (not implemented here — separate change with tests):** replace
the hardcoded table with the fact-sheet dates, keyed by obligation type
(transparency vs Annex III vs Art. 6(1)), and record
`provenance_verified_date = 2026-07-03` when done. Until then, timeline
messages about high-risk deadlines should be treated as unreliable.

## 4. Reproduction

```python
# scan used for §2 (run from repo root)
import sqlite3, re
c = sqlite3.connect("audit_controls.db"); c.row_factory = sqlite3.Row
pats = [r"2\s+August\s+2026", r"Aug(?:ust)?\s+2026", r"\b2025\b", r"\b2026\b", r"\b2027\b"]
for t in ("controls", "controls_updated"):
    cols = [r[1] for r in c.execute(f"PRAGMA table_info({t})")]
    for r in c.execute(f"SELECT * FROM {t}"):
        blob = " ".join(str(r[x] or "") for x in cols)
        for p in pats:
            assert not re.search(p, blob, re.I), (t, r["id"], p)
print("clean: no date strings in any control")
```
