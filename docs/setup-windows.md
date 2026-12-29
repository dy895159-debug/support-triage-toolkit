# Setup guide — Windows (Command Prompt / PowerShell)

Everything here is free. You will: install Python + Git (if needed), clone the repo,
run the PowerShell triage on **your own PC**, run the Python demo, take real
screenshots, then publish to GitHub. Follow top to bottom; each step says what
"success" looks like.

## 0. Open the right windows
- **PowerShell**: press `Win`, type `PowerShell`, open *Windows PowerShell*.
- **Command Prompt**: `Win` → type `cmd` → Enter.
Either works for the Git/Python parts. PowerShell is needed for the `.ps1` scripts.

## 1. Check Python and Git are installed
PowerShell:
```powershell
python --version
git --version
```
- If you see version numbers (Python 3.10+), skip to step 3.
- If you see "not recognized": install Python from https://www.python.org/downloads/
  (**tick "Add python.exe to PATH"** during setup), then install Git from
  https://git-scm.com/download/win. Close and reopen PowerShell, re-run the checks.

## 2. Allow your own scripts to run (one time, your account only)
PowerShell default policy blocks downloaded scripts. Set it for your user only:
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```
Type `Y` when asked. This is the standard, safe setting for your own scripts.
(Alternative without changing anything: run one-off with
`powershell -ExecutionPolicy Bypass -File .\Start-Triage.ps1`.)

## 3. Get the project
```powershell
cd $HOME\Desktop
git clone https://github.com/dy895159-debug/support-triage-toolkit.git
cd support-triage-toolkit
```
> **Already have this folder unzipped?** Skip the clone: `cd` into the unzipped
> `support-triage-toolkit` folder instead, then run `git init` (step 8) before pushing.

## 4. Run the PowerShell triage on your PC (the headline demo)
```powershell
cd scripts\powershell
.\Start-Triage.ps1 -Full -WebsiteUrl "https://www.example.com"
```
Success = a menu-free run that ends with three saved files under `outputs\`
(`triage-<date>.json/.html/.txt`) and the summary lines printed on screen.
To include a site you know: use any real URL you have permission to check,
e.g. your own GitHub profile page URL. *(The automated test of this repo could
only parse-check the scripts on Linux — Windows-only cmdlets like
`Resolve-DnsName` need a real Windows PC, which is you. That is exactly why
your screenshot matters.)*

## 5. Turn the report into tickets (Python)
From the repo root:
```powershell
cd ..\..
python python\analyze_triage.py sample-data\triage-sample.json --csv outputs\tickets.csv --html outputs\report.html
python python\analyze_triage.py outputs\triage-<your-date>.json --csv outputs\my-tickets.csv
```
Success = severity lines printed (CRITICAL disk etc. on the sample) + CSV/HTML written.
The second command analyses **your real PC report** from step 4 — keep both outputs.

## 6. SQL reports + IVR simulator (Python demo)
```powershell
python python\sqlite_reports.py --export outputs\sql-reports
python python\ivr_simulator.py --demo 3,1
python python\ivr_simulator.py          # interactive: type menu numbers
```

## 7. Dashboard + tests
```powershell
pip install -r requirements.txt
python -m pytest tests\ -q     # expect: 6 passed
python app\main.py             # then open http://127.0.0.1:5000 in your browser (Ctrl+C to stop)
```

## 8. Take YOUR screenshots (15 minutes, huge payoff)
1. Re-run step 4, screenshot the final PowerShell window (`Win+Shift+S`, drag over it).
2. Open `outputs\triage-<date>.html`, screenshot it.
3. Screenshot the dashboard (step 7) and one ticket page.
4. Save them into `screenshots\` as `08-my-windows-triage.png`, `09-my-html-report.png`,
   `10-my-dashboard.png` (keep the repo's provided screenshots too — yours prove the
   Windows run, the repo's prove the cross-platform demo).
5. Optional authenticity touch: include the `.txt` outputs the scripts generate.

## 9. Publish to GitHub
```powershell
cd $HOME\Desktop\support-triage-toolkit   # your actual repo path
git add .
git status                                # sanity-check: no passwords/keys/files you didn't mean to share
git commit -m "Support Triage Toolkit: PowerShell diagnostics, ticket runbooks, SQL reports, IVR simulator"
git branch -M main
git remote add origin https://github.com/dy895159-debug/support-triage-toolkit.git   # skip if clone already set it
git push -u origin main
```
Create the empty repo at github.com first (New repository → name it exactly
`support-triage-toolkit` → do NOT tick "add a README" if pushing an existing repo).
After pushing, open the repo page, click each screenshot, and confirm they render.

## Troubleshooting the setup itself
| Error | Fix |
|---|---|
| `running scripts is disabled` | Step 2, or run with `-ExecutionPolicy Bypass -File ...` |
| `'python' is not recognized` | Reinstall Python with "Add to PATH", reopen the window |
| `Resolve-DnsName` not found | You're in PowerShell 7 on non-Windows, or old module — run in Windows PowerShell 5.1 on Windows |
| Port 5000 busy | `python app\main.py` after closing the other app using 5000 |
| Push asks for password | GitHub uses tokens/browser sign-in now — push via GitHub Desktop, or use a Personal Access Token (never commit it) |
