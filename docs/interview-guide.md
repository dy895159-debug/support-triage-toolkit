# Interview guide — presenting this project (and fixing the weak spots)

## The 60-second story
"At Verizon I learned structured troubleshooting under pressure — reproduce, identify,
fix or escalate, document, follow through. My SOC lab (Project Watchtower) taught me
to investigate from logs instead of guesses. This toolkit combines both: one PowerShell
command collects a read-only evidence pack from a Windows PC, a small Python analyzer
turns it into prioritised tickets, six runbooks cover the tickets I see most — website
down, MFA lockouts, VPN, slow laptops, phishing, and reporting requests — and a SQL
module shows how I replace manual spreadsheet counts with a saved, re-runnable query.
Everything is fictional sample data; the scripts are real and run on Windows."

## Walk-through order (screen-share friendly)
1. `Test-WebsiteHealth.ps1` on a real URL → explain DNS→HTTPS→cert order. *(Sierra gold.)*
2. Runbooks 01 §7 — read your own first-response template aloud. *(Communication gold.)*
3. `sqlite_reports.py` output → "here's the open P1/P2 list a manager actually wants."
4. Dashboard screenshot → filters, priorities, escalation count.
5. `ivr_simulator.py --demo 3,1` → only if IVR/contact-center comes up; concepts, not claims.

## Questions you should expect — honest answers win these
**"Tell me about a hard troubleshooting scenario."**
Use a runbook: symptom → first checks → what each result ruled out → resolution →
what you documented. INC-2603 (disk 96%→71% with before/after readings) is a clean one.

**"How do you prioritise when everything is urgent?"**
Impact × urgency, stated out loud: service down for many (P1) > single user blocked
from work (P2) > degraded but working (P3) > request/report (P4). Show the dashboard's
open-P1/P2 card. Acknowledge first, fix in priority order, update comms at set intervals.

**"A customer says the website is down. What do you do?"**
Runbook 01 verbatim: empathise + timeframe, reproduce yourself, DNS→HTTPS→cert→app,
four questions (when/what/error/recent changes), escalate only with evidence packet.

**"What SQL can you actually do?"**
"Grouped counts, filtered lists and averages in SQLite against a ticket table —
`GROUP BY` status/category, `WHERE` open P1s, `AVG` resolution by category, CSV export.
I validate totals against a manual count. I'm learning production/core-platform SQL
dialects now; the query *discipline* transfers." *(Never claim Keystone or Java.)*

**"Why PowerShell read-only scripts?"**
"Because Tier-1's job is evidence before changes. Read-only collection is safe on a
user's machine, repeatable, and attachable to a ticket. Fixes happen with the user
present, smallest change first — see Runbook 03 cleanup order."

**"What don't you know yet?"** (they will ask — answer first, briefly)
No HubSpot/Jira/ServiceNow-admin production experience (ServiceNow PDI practice only) ·
No SaaS product support · No NICE CXone/Genesys (simulator = concepts only) ·
Security+ in study, **not certified**. Then pivot: "Here's how I've closed gaps before:
Watchtower, RemoteDesk, this toolkit — build it, document it, screenshot it."

## Resume fixes (do these before sending anything)
1. **One phone number everywhere.** Your PDFs currently show two different numbers
   (640-… vs 609-…). Pick the real one; make resume, LinkedIn, applications identical.
2. **Fix the Workable/Sierra summary line** that says "CompTIA Security+ certified".
   Your resumes correctly say "studying (not yet certified)" — the application(summary)
   contradicts them. Correct it in Workable/your profile copy. Accuracy > embellishment;
   getting caught on this costs the interview, not the typo.
3. **Add this project** with the bullets in `resume-bullets.md` — with the GitHub link
   only *after* the repo is live and your Windows screenshots are in it.
4. **Verizon metrics:** add honest numbers only (calls/day range, types handled,
   QA/commends if any). A truthful range beats an invented exact figure.
5. Keep Watchtower on SOC-targeted resumes; lead with this toolkit + RemoteDesk
   references on support-targeted ones. Tailor per application — you already do this well.
