#!/usr/bin/env python3
"""Analyze a triage-report JSON (produced on Windows by Start-Triage.ps1, or the
included simulated sample) and turn findings into help-desk tickets.

Usage:
  python python/analyze_triage.py sample-data/triage-sample.json
  python python/analyze_triage.py sample-data/triage-sample.json --csv outputs/tickets.csv --html outputs/report.html
"""
import argparse, csv, html, json, sys
from pathlib import Path

def flags_of(d):
    """Return list of (severity, title, detail, priority). Rules are deliberately
    simple, explainable thresholds a Tier-1 analyst can defend in an interview."""
    out = []
    for disk in d.get("disks", []):
        u = disk.get("used_percent", 0)
        if u >= 95:
            out.append(("CRITICAL", f"Disk {disk.get('drive')} nearly full ({u}% used)",
                        f"Only {disk.get('free_gb')} GB free. Slowdowns, update and app failures likely. See Runbook 03.", "P2"))
        elif u >= 85:
            out.append(("WARNING", f"Disk {disk.get('drive')} filling up ({u}% used)", "Plan cleanup before it becomes an outage. See Runbook 03.", "P3"))
    net = d.get("network", {})
    if not net.get("gateway_reachable", True):
        out.append(("CRITICAL", "Local gateway unreachable", "Device cannot reach the local network. See Runbook 04.", "P1"))
    elif not net.get("dns_ok", True) and net.get("internet_ok"):
        out.append(("CRITICAL", "Internet reachable but DNS failing", "Classic DNS problem: ping by IP works, names do not resolve. See Runbooks 01/04.", "P1"))
    elif not net.get("internet_ok", True):
        out.append(("WARNING", "Internet connectivity check failed", "Work Runbook 04 ping/DNS matrix from the bottom layer up.", "P2"))
    web = d.get("website", {})
    if web:
        if not web.get("dns_ok", True):
            out.append(("CRITICAL", "Website hostname does not resolve (DNS)", "Check A/CNAME records and recent DNS changes first. See Runbook 01.", "P1"))
        elif web.get("https_status", 200) >= 400 or web.get("https_status", 200) == 0:
            out.append(("CRITICAL", f"Website HTTPS check failing (status {web.get('https_status')})", "Site is resolving but not serving correctly. See Runbook 01.", "P1"))
        days = web.get("cert_days_remaining", 999)
        if days is not None and days < 10:
            out.append(("CRITICAL", f"TLS certificate expires in {days} days", "Renew now — expiry will take the site down for every visitor.", "P1"))
        elif days is not None and days < 30:
            out.append(("WARNING", f"TLS certificate expires in {days} days", "Open a renewal ticket before it becomes an outage. See Runbook 01.", "P3"))
    ev = d.get("events", {})
    if ev.get("errors_24h", 0) >= 25:
        top = ", ".join(f"{s.get('source')} ({s.get('count')})" for s in ev.get("top_sources", [])[:2])
        out.append(("WARNING", f"{ev.get('errors_24h')} system errors in last 24h", f"Top sources: {top or 'n/a'}. Correlate before closing as 'noise'.", "P3"))
    sec = d.get("security", {})
    if sec and not sec.get("firewall_on", True):
        out.append(("CRITICAL", "Windows Firewall is OFF", "Endpoint exposed. Re-enable and investigate why it was disabled.", "P1"))
    if sec and not sec.get("defender_on", True):
        out.append(("CRITICAL", "Microsoft Defender protection appears OFF", "Verify real-time protection status; escalate if tampering is suspected.", "P1"))
    if sec.get("pending_reboot"):
        out.append(("INFO", "A reboot is pending", "Updates may be waiting. Schedule with the user — do not force it.", "P4"))
    return out

def tickets_from(d, flags):
    return [{"ticket_title": t, "severity": s, "priority": p, "detail": det,
             "computer": d.get("computer_name", "unknown"),
             "generated_at": d.get("generated_at", "")} for s, t, det, p in flags]

def render_html(d, flags):
    rows = "".join(
        f"<tr><td><span class='sev sev-{s.lower()}'>{html.escape(s)}</span></td>"
        f"<td><b>{html.escape(t)}</b><br><small>{html.escape(det)}</small></td><td>{html.escape(p)}</td></tr>"
        for s, t, det, p in flags) or "<tr><td colspan='3'>No findings — all checks passed.</td></tr>"
    return f"""<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>
<title>Triage report — {html.escape(str(d.get('computer_name','')))}</title>
<style>body{{font-family:system-ui,Arial;max-width:900px;margin:32px auto;padding:0 20px;color:#17202a}}
table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d5d8dc;padding:10px;text-align:left;vertical-align:top}}
th{{background:#1b2a4a;color:#fff}} .sev{{font-weight:700}} .sev-critical{{color:#b03a2e}}
.sev-warning{{color:#b7950b}} .sev-info{{color:#2471a3}} code{{background:#eef2f7;padding:2px 6px;border-radius:4px}}
footer{{color:#666;font-size:.85em;margin-top:24px}}</style></head><body>
<h1>Support Triage Report</h1>
<p><b>Computer:</b> {html.escape(str(d.get('computer_name','')))} &nbsp;|&nbsp; <b>Generated:</b> {html.escape(str(d.get('generated_at','')))}</p>
<p><b>OS:</b> {html.escape(str(d.get('os',{}).get('caption','n/a')))}</p>
<h2>Findings → tickets</h2>
<table><tr><th>Severity</th><th>Finding</th><th>Priority</th></tr>{rows}</table>
<footer>Generated by python/analyze_triage.py from a PowerShell triage JSON report.
Sample report shown in the repo uses simulated data; on Windows, Start-Triage.ps1 collects live data from the user's own PC.</footer>
</body></html>"""

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("report", help="Path to triage JSON (e.g. sample-data/triage-sample.json)")
    ap.add_argument("--csv", help="Write tickets to this CSV path")
    ap.add_argument("--html", help="Write an HTML report to this path")
    a = ap.parse_args(argv)
    data = json.loads(Path(a.report).read_text(encoding="utf-8"))
    flags = flags_of(data)
    print(f"Triage analysis for {data.get('computer_name','unknown')} ({data.get('generated_at','')})")
    print("=" * 78)
    if not flags:
        print("No findings — all checks passed.")
    for sev, title, det, pri in flags:
        print(f"[{sev:<8}] {pri}  {title}\n           {det}")
    print("=" * 78)
    print(f"{len(flags)} finding(s).")
    if a.csv:
        p = Path(a.csv); p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["ticket_title","severity","priority","detail","computer","generated_at"])
            w.writeheader(); w.writerows(tickets_from(data, flags))
        print(f"Tickets CSV written: {p}")
    if a.html:
        p = Path(a.html); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(render_html(data, flags), encoding="utf-8")
        print(f"HTML report written: {p}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
