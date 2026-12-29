#!/usr/bin/env python3
"""Turn the simulated ticket list into a small SQLite database and run the
kind of read-only SQL reports a Technology Solutions Specialist is asked for:
'what is stuck, what is ageing, where is the repeat work?'

Usage:
  python python/sqlite_reports.py                 # print all reports
  python python/sqlite_reports.py --export outputs/   # also write CSVs
Read-only by design: this script never UPDATEs business data.
"""
import argparse, csv, json, sqlite3, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

QUERIES = {
    "by_status": ("Tickets by status",
        "SELECT status, COUNT(*) AS tickets FROM tickets GROUP BY status ORDER BY tickets DESC"),
    "by_category": ("Tickets by category",
        "SELECT category, COUNT(*) AS tickets FROM tickets GROUP BY category ORDER BY tickets DESC"),
    "avg_resolution_by_category": ("Average resolution hours by category (resolved only)",
        """SELECT category, COUNT(*) AS resolved,
                  ROUND(AVG(resolution_hours),1) AS avg_hours
           FROM tickets WHERE status='Resolved' GROUP BY category ORDER BY avg_hours DESC"""),
    "open_high_priority": ("Open / in-progress P1-P2 needing attention",
        """SELECT id, title, priority, status, created FROM tickets
           WHERE status != 'Resolved' AND priority IN ('P1','P2') ORDER BY created"""),
}

def build_db(tickets_path=ROOT / "sample-data" / "tickets.json", db_path=":memory:"):
    tickets = json.loads(Path(tickets_path).read_text(encoding="utf-8"))
    con = sqlite3.connect(db_path)
    con.execute("""CREATE TABLE IF NOT EXISTS tickets (
        id TEXT PRIMARY KEY, title TEXT, requester TEXT, category TEXT,
        priority TEXT, status TEXT, channel TEXT, assignee TEXT,
        created TEXT, resolution_hours REAL, summary TEXT, notes TEXT)""")
    con.executemany(
        "INSERT OR REPLACE INTO tickets VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        [(t["id"],t["title"],t["requester"],t["category"],t["priority"],t["status"],
          t["channel"],t["assignee"],t["created"],t["resolution_hours"],t["summary"],t["notes"]) for t in tickets])
    con.commit()
    return con

def run_reports(con):
    results = {}
    for key, (title, q) in QUERIES.items():
        cur = con.execute(q)
        cols = [c[0] for c in cur.description]
        results[key] = (title, cols, cur.fetchall())
    return results

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--export", help="Directory to write one CSV per report")
    a = ap.parse_args(argv)
    con = build_db()
    results = run_reports(con)
    for key, (title, cols, rows) in results.items():
        print(f"\n== {title} ==")
        print(" | ".join(cols))
        for r in rows:
            print(" | ".join(str(x) for x in r))
        if a.export:
            out = Path(a.export); out.mkdir(parents=True, exist_ok=True)
            with (out / f"{key}.csv").open("w", newline="", encoding="utf-8") as f:
                w = csv.writer(f); w.writerow(cols); w.writerows(rows)
    if a.export:
        print(f"\nCSVs written to {a.export}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
