# Job mapping — what this project evidences, job by job (honest version)

## Sierra Interactive — Support Analyst (applied 2026-12-29)
Real duties: SaaS website+CRM support for real-estate clients; troubleshoot technical
issues and document/fix with platform experts; write/maintain KB articles; phone/email/
form tickets; Windows + GSuite; HTML/CSS/JS, APIs/JSON and DNS familiarity.

| Requirement | Evidence in this repo |
|---|---|
| Troubleshoot websites, incl. "site down" with no details | Runbook 01 (DNS→HTTPS→cert order) + `Test-WebsiteHealth.ps1`; ticket INC-2601 |
| DNS / web fundamentals | Runbooks 01+04, `Test-NetworkPath.ps1`, CMD cheatsheet `nslookup` entries |
| APIs / integrations | Runbook 06A + ticket INC-2606 (stale sync → reproduce/isolate/escalate with evidence) |
| Ticket handling (phone/email/form), prioritisation | Sample queue across all channels, P1–P4 logic in `analyze_triage.py`, dashboard filters |
| KB/documentation writing | Six runbooks, each: symptom → checks → commands → customer wording → escalation criteria |
| Windows proficiency | Full PowerShell suite (5.1-compatible, read-only) + CMD cheatsheet |
| Pattern-spotting / process improvement | `sqlite_reports.py`: counts by category/status, avg resolution, open-P1/P2 list |
| **Gap to own honestly** | No real HubSpot/Jira/CRM or Sierra-product experience yet; HTML/CSS/JS is *familiarity via debugging checklists*, not professional dev. Say so, then show the debugging method. |

## Princeton Federal Credit Union — Technology Solutions Specialist (applied 2026-12-29)
Real posting (princetonfcu.org/careers): small 2-person team supporting ~30 staff;
Keystone core + integrated apps; **strong SQL**; **Java-based scripts**; end-user support;
troubleshoot app/integration/data issues to root cause; reporting/automation/AI interests;
project work from requirements→testing→implementation; $63–73k, hybrid Princeton.

| Requirement | Evidence / honest position |
|---|---|
| End-user & application support | Runbooks 02–04 + PowerShell diagnostics; Verizon support history on resume |
| Troubleshoot to root cause, document, test changes | Runbook 06C test discipline; generated evidence packs per ticket |
| SQL reporting | `sqlite_reports.py` + Runbook 06B: grouped counts, averages, filtered lists, CSV export, validated against manual counts. **SQLite dialect on fictional data — a foundation, not Keystone/core-banking SQL.** |
| Automation to remove manual work | `Start-Triage.ps1` one-command evidence pack; analyzer turns findings into tickets |
| **Gaps to own honestly** | No Corelation Keystone, Java, or financial-core experience; 3–5 yrs requested vs entry-level background. Frame: "early-career + proven learning speed (Watchtower SOC lab, ServiceNow PDI app); here is SQL/automation evidence and how I would ramp." Never imply core-processing experience. |

## Emergent Staffing — IT Support Technician (application on hold over holidays)
The earlier **RemoteDesk** project already targets this role (ticketing, onboarding/
offboarding, assets, IAM, phishing, automation). This toolkit complements it from the
diagnostics angle rather than duplicating it — send RemoteDesk there, not a pile-on
of two projects in one email.

## Senior IVR & Contact Center Engineer (NICE CXone / Genesys) — applied 2026-12-29
**What the job actually is:** senior contact-center/telecom platform engineering —
designing IVR voice/chat flows on NICE CXone/Genesys, Studio scripting, API/CRM
integrations, Tier-3 escalations. Postings ask for 5–10+ years and CXone Studio/C#/Java.
It is **neither entry IT support nor cybersecurity**.
**Position of this project:** `ivr_simulator.py` demonstrates the underlying concepts
(menu trees, DTMF path logging, agent handoff with context, flowcharting) as a
learning artifact. It does **not** qualify anyone for a senior CXone role, and the
outreach plan deliberately does **not** pitch it to that employer as qualification
evidence. If you keep that application alive, the honest line is interest + concepts
learned + support-floor experience (Verizon), with platform training as the plan.
