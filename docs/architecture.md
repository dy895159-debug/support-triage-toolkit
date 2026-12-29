# Architecture

```
User's Windows PC
  scripts/powershell/Start-Triage.ps1 ──calls──▶ Get-SystemSnapshot.ps1
        │                                        Test-NetworkPath.ps1
        │                                        Get-EventLogSummary.ps1
        │                                        Get-SecurityPosture.ps1
        │                                        Test-WebsiteHealth.ps1 (optional)
        ▼
  outputs/triage-<timestamp>.{json,html,txt}      (read-only evidence pack)
        │
        ▼
  python/analyze_triage.py ──rules──▶ tickets (.csv) + HTML report
        ▲
        │ same JSON shape, simulated sample for the demo:
  sample-data/triage-sample.json

  sample-data/tickets.json ──▶ python/sqlite_reports.py ──▶ SQL reports + CSVs
                            └─▶ app/main.py (Flask dashboard, fictional queue)
  python/ivr_simulator.py ──▶ menu tree + interaction log + Mermaid flow (learning lab)
  docs/runbooks/01-06 ── the human procedure each automated check feeds into
```

**Design choices worth being able to explain:**
- **Read-only first.** Every PowerShell script only measures. Fixing is a separate,
  user-agreed step documented in the runbooks. That habit is what production IT runs on.
- **JSON as the contract.** PowerShell (Windows) and Python (any OS) only meet through
  one JSON report shape — so the pipeline is testable on Linux and usable on Windows.
- **Rules over magic.** The analyzer's thresholds (disk ≥85/95%, cert <30 days, ≥25
  errors/24h) are printed in the output with the runbook reference. A Tier-1 analyst
  must be able to defend every ticket they create.
- **Simulated means simulated.** No real company systems, accounts, or data are touched.
  IdP/CRM/help-desk platforms appear in runbooks as *procedures*, not integrations.
- **Deliberately boring stack.** PowerShell 5.1-compatible, Python stdlib + Flask,
  SQLite via the standard library. Boring = runs anywhere, reviewed easily, no licence cost.
