import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "app"))
import analyze_triage, sqlite_reports, ivr_simulator

def sample():
    return json.loads((ROOT/"sample-data"/"triage-sample.json").read_text())

def test_disk_critical_flagged():
    f = analyze_triage.flags_of(sample())
    assert any("nearly full" in t and s=="CRITICAL" for s,t,_,_ in f)

def test_clean_report_has_no_critical():
    d = sample(); d["disks"][0]["used_percent"]=40; d["events"]["errors_24h"]=2; d["security"]["pending_reboot"]=False
    assert [x for x in analyze_triage.flags_of(d) if x[0]=="CRITICAL"] == []

def test_firewall_off_is_p1():
    d = sample(); d["security"]["firewall_on"]=False
    assert any(p=="P1" and "Firewall" in t for _,t,_,p in analyze_triage.flags_of(d))

def test_sql_reports_counts():
    con = sqlite_reports.build_db()
    res = sqlite_reports.run_reports(con)
    total = sum(r[1] for r in res["by_status"][2])
    assert total == 8
    assert any(r[0].startswith("INC-2601") for r in res["open_high_priority"][2])

def test_ivr_demo_path_and_mermaid():
    out=[]
    visited, taken, ending = ivr_simulator.run_path(["1","1"], print_fn=out.append)
    assert ending == "end_mfa" and taken == ["1","1"]
    m = ivr_simulator.mermaid()
    assert "flowchart TD" in m and "end_handoff" in m

def test_flask_dashboard_and_health():
    import main as web
    c = web.app.test_client()
    assert c.get("/healthz").get_json()["status"] == "ok"
    page = c.get("/").get_data(as_text=True)
    assert "INC-2601" in page and "Open P1" in page
    assert c.get("/ticket/INC-2605").status_code == 200
    assert c.get("/ticket/NOPE").status_code == 404
