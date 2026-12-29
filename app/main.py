#!/usr/bin/env python3
"""Support Triage Toolkit — small help-desk dashboard (Flask + SQLite-free JSON).

Run:  python app/main.py     then open http://127.0.0.1:5000
Data: sample-data/tickets.json (entirely fictional). In a real team this front
end would sit on top of the existing help-desk system (ServiceNow, HubSpot,
Jira...); here it demonstrates the reporting/triage layer only.
"""
import json
from collections import Counter
from pathlib import Path
from flask import Flask, render_template, request, abort

ROOT = Path(__file__).resolve().parent.parent
app = Flask(__name__)

def load_tickets():
    return json.loads((ROOT / "sample-data" / "tickets.json").read_text(encoding="utf-8"))

RUNBOOKS = [
    ("01", "Website down / losing business", "DNS → HTTPS → cert → app, in that order. Matches the Sierra Interactive application scenario."),
    ("02", "Sign-in and MFA lockouts", "Identity-proof first, then reset/re-enrol. Never skip verification to be 'helpful'."),
    ("03", "Slow laptop / disk full", "Prove it with disk % and top processes before clearing anything."),
    ("04", "VPN and network connectivity", "The ping/DNS matrix: gateway, DNS name, IP, port 443 — each result rules layers in or out."),
    ("05", "Phishing email reports", "Preserve, do not click, assess, contain, escalate with headers."),
    ("06", "App/integration problems + SQL reports", "Reproduce, check logs/APIs, use read-only SQL for reporting requests."),
]

@app.route("/")
def index():
    tickets = load_tickets()
    q = (request.args.get("q") or "").strip().lower()
    cat = request.args.get("category") or ""
    if q:
        tickets = [t for t in tickets if q in (t["title"] + t["summary"] + t["id"]).lower()]
    if cat:
        tickets = [t for t in tickets if t["category"] == cat]
    all_t = load_tickets()
    stats = {
        "total": len(all_t),
        "open": sum(1 for t in all_t if t["status"] in ("Open", "In Progress")),
        "p1p2_open": sum(1 for t in all_t if t["priority"] in ("P1", "P2") and t["status"] != "Resolved"),
        "resolved": sum(1 for t in all_t if t["status"] == "Resolved"),
        "escalated": sum(1 for t in all_t if t["status"] == "Escalated"),
    }
    return render_template("index.html", tickets=tickets, stats=stats, q=q, cat=cat,
                           categories=sorted({t["category"] for t in all_t}),
                           by_priority=Counter(t["priority"] for t in all_t))

@app.route("/ticket/<tid>")
def ticket(tid):
    for t in load_tickets():
        if t["id"] == tid:
            return render_template("ticket.html", t=t)
    abort(404)

@app.route("/runbooks")
def runbooks():
    return render_template("runbooks.html", runbooks=RUNBOOKS)

@app.route("/healthz")
def healthz():
    return {"status": "ok", "tickets": len(load_tickets())}

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
