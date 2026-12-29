# Support Triage Toolkit

**PowerShell diagnostics, help-desk runbooks, SQL reporting & a ticket analyzer — a working sample of how a Tier-1/support analyst actually works a ticket: reproduce → isolate → evidence → fix or escalate → communicate.**

Built by [Daniel Young](https://github.com/dy895159-debug) · Hightstown, NJ ·
Customer/technical support at Verizon · Google IT Support Professional Certificate ·
Companion projects: [Project Watchtower](https://github.com/dy895159-debug/project-watchtower) (SOC lab) and RemoteDesk (IT support lab)

> **Why this exists:** My resume shows support experience; this repo shows the
> *method* behind it. It was built for Support Analyst / Technology Solutions-
> style roles (SaaS website & CRM support; small-team end-user + application
> support with SQL reporting and automation), and every claim below is backed
> by code, tests, or a screenshot in this repository.

![Help-desk dashboard (simulated queue)](screenshots/04-dashboard.png)

## What it does

```
Windows PC ── Start-Triage.ps1 ──▶ system / network / events / security / website evidence (JSON+HTML+TXT)
                                        │
                                        ▼
                              python/analyze_triage.py ──▶ prioritised tickets (CSV) + HTML report
sample-data/tickets.json ──▶ python/sqlite_reports.py ──▶ SQL reports + CSVs   (counts, averages, open-P1/P2 list)
                         └──▶ app/main.py (Flask) ──▶ searchable dashboard + ticket pages + runbook index
                              python/ivr_simulator.py ──▶ call-menu simulator + interaction log + Mermaid flow (learning lab)
```

| Piece | What it proves |
|---|---|
| `scripts/powershell/` (6 scripts) | Windows troubleshooting with read-only, PowerShell 5.1-compatible automation: system snapshot, network-path matrix, event-log summary, security posture, website health (DNS→HTTPS→TLS cert), one-command orchestrator. |
| `docs/runbooks/01–06` | The human skill: website-down triage, MFA/sign-in, slow laptop/disk, VPN matrix, phishing response, app/integration + SQL reporting — each with commands, expected output, interpretation, customer reply templates, and escalation criteria. |
| `scripts/cmd-cheatsheet.md` | The same diagnostics from Command Prompt (`ipconfig`, `nslookup`, `netstat -ano`, …) with "how to read the output" notes. |
| `python/analyze_triage.py` | Turning evidence into tickets with explainable thresholds (disk ≥85/95%, cert <30 days, DNS-fail patterns), CSV + HTML output. |
| `python/sqlite_reports.py` | Read-only SQL reporting that replaces manual counts: by status/category, avg. resolution, open-P1/P2 watchlist → CSV. |
| `app/main.py` (Flask) | A small internal-style dashboard over a fictional queue: stats cards, search/filter, ticket detail, runbook index. |
| `python/ivr_simulator.py` | Contact-center *concepts* lab: menu tree, DTMF path logging, agent-handoff-with-context, Mermaid flowchart. **Not** NICE CXone/Genesys — see Limitations. |
| `tests/` | 6 automated tests (analyzer rules, SQL reports, IVR path, Flask routes). |

## Screenshots

Terminal images are faithful renderings of the exact output saved beside them
(`*-terminal.txt`) — see `screenshots/README.md` for provenance of every image.

**Analyzer: simulated triage JSON → prioritised findings**
![Analyzer terminal output](screenshots/01-analyzer-terminal.png)

**SQL reports: where is the repeat work, what is still open?**
![SQL reports terminal output](screenshots/02-sql-reports-terminal.png)

**IVR simulator: caller path 3,1 logged like an interaction record**
![IVR simulator terminal output](screenshots/03-ivr-simulator-terminal.png)

**HTML triage report (generated from the simulated sample)**
![HTML triage report](screenshots/07-html-triage-report.png)

**Runbook index**
![Runbooks page](screenshots/06-runbooks.png)

## Quick start

### Windows — the headline demo (PowerShell)
```powershell
cd scripts\powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned   # once, your account only
.\Start-Triage.ps1 -Full -WebsiteUrl "https://www.example.com"
# → outputs\triage-<timestamp>.{json,html,txt}
python ..\..\python\analyze_triage.py ..\..\outputs\triage-<timestamp>.json --csv ..\..\outputs\my-tickets.csv
```
Full step-by-step (including your first real Windows screenshots): [`docs/setup-windows.md`](docs/setup-windows.md).

### Any OS — Python demo
```bash
pip install -r requirements.txt
python python/analyze_triage.py sample-data/triage-sample.json --csv outputs/tickets.csv --html outputs/report.html
python python/sqlite_reports.py --export outputs/sql-reports
python python/ivr_simulator.py --demo 3,1
python -m pytest tests/ -q      # 6 passed
python app/main.py              # http://127.0.0.1:5000
```

## Example: the "website is broken" ticket, worked
`INC-2601` in the sample queue is a real Support Analyst application scenario.
Runbook 01 works it in order: acknowledge + ask when/what/error/recent-changes →
`Resolve-DnsName` → `Test-WebsiteHealth.ps1` (status + cert days) → hosting/app
evidence packet → escalate *with timestamps and status codes* → verify (200 + form
test) → plain-English resolution message. Full text: [`docs/runbooks/01-website-down.md`](docs/runbooks/01-website-down.md).

## Testing — what was actually run
- ✅ `pytest`: **6 passed** — analyzer thresholds, firewall-off = P1, SQL totals (8 tickets), IVR path + Mermaid, Flask health/dashboard/ticket/404 routes.
- ✅ PowerShell **parser** validation: all 6 scripts parse cleanly (PowerShell 7.4 parser).
- ✅ Analyzer / SQL / IVR / Flask / HTML report: executed; outputs and screenshots in `screenshots/` + `outputs/`.
- ⚠️ PowerShell scripts are **Windows-only at runtime** (e.g. `Resolve-DnsName`,
  `Get-NetFirewallProfile`). They are parse-validated and written for PowerShell 5.1+,
  but the live Windows run + screenshots are completed on the author's PC per
  `docs/setup-windows.md` — not faked here.

## Limitations (stated plainly)
- All sample data is **fictional**. No real company systems, accounts, or customer data are connected.
- The Flask dashboard is a reporting demo, not a replacement for ServiceNow/HubSpot/Jira.
- SQL here is SQLite on fictional tickets — query *discipline* (read-only, validated, saved) transfers; production/core-platform dialects are a learning step, not claimed experience.
- The IVR simulator teaches menu/routing/logging concepts only. It is **not** NICE CXone Studio or Genesys, and no telephony expertise is claimed from it.

## Docs
- [`docs/architecture.md`](docs/architecture.md) — how the pieces connect and why
- [`docs/setup-windows.md`](docs/setup-windows.md) — Windows CMD/PowerShell setup, screenshots, GitHub publishing
- [`docs/job-mapping.md`](docs/job-mapping.md) — skill-by-skill mapping to Support Analyst & Technology Solutions postings, gaps included
- [`docs/interview-guide.md`](docs/interview-guide.md) — 60-second story, walk-through order, tough-question answers
- [`docs/resume-bullets.md`](docs/resume-bullets.md) — copy-ready resume lines (use after the repo is live)
- `docs/runbooks/` + `scripts/cmd-cheatsheet.md` — the procedures themselves

## Tech stack
PowerShell 5.1+ (Windows) · Python 3.10+ stdlib (argparse/csv/json/sqlite3) · Flask · pytest · HTML/CSS

## License
MIT — see [`LICENSE`](LICENSE).
