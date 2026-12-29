# Runbook 06 — Application/integration problems and SQL reporting requests
## (the bridge runbook for Technology Solutions Specialist-style work)

Two everyday requests that look "technical" but follow one method:
**reproduce → isolate (app? integration/API? data?) → evidence → fix or escalate with evidence.**

## A. "The app/integration shows wrong/stale data"
1. Reproduce yourself first (which account, which record, screenshot with time).
2. Narrow the layer: client-side only / single record / everybody / since when?
3. Integration/API symptoms (stale listings, INC-2606): check retry/last-sync time,
   error shown by the integration, and whether the source-of-truth data changed.
   Tier-1 usually escalates here — with the reproduction packet, not a guess.
4. Never "fix" data by editing production records unless authorised and trained to.

## B. "Can you pull a report / count?" — read-only SQL
Request pattern: restate exactly what "done" means (which rows, which dates,
what a ticket/record counts as), confirm with the requester, then query **read-only**.

This repo's `python/sqlite_reports.py` demonstrates the habit on fictional data:
counts by status/category, average resolution time, and the open-P1/P2 list.
The transferable SQL ideas:
```sql
SELECT status, COUNT(*) AS tickets FROM tickets GROUP BY status ORDER BY tickets DESC;
SELECT category, ROUND(AVG(resolution_hours),1) AS avg_hours
FROM tickets WHERE status = 'Resolved' GROUP BY category;
SELECT id, title, priority FROM tickets
WHERE status <> 'Resolved' AND priority IN ('P1','P2') ORDER BY created;
```
Validate before you send: do totals match the dashboard? Run the manual count once
and compare (ticket INC-2607). Save the final query next to its output so the next
person can re-run it — a report nobody can reproduce is an anecdote, not a report.

## C. Testing a change like an analyst
Write the test in the ticket before the fix: steps, expected result, who confirms it.
"Works on my machine" is QA of one. Include the boring cases: empty result, month-end
dates, duplicate names. Financial-services work lives or dies on those edges.
