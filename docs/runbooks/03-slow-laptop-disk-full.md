# Runbook 03 — Slow laptop / disk full

Golden rule: **measure before you clean.** "Slow" has at least four different causes;
each needs a different fix, and deleting files at random helps none of them for long.

## Measure (2 minutes, read-only)
```powershell
.\Get-SystemSnapshot.ps1            # disk %, RAM free %, uptime — the facts for the ticket
Get-Process | Sort-Object CPU -Descending | Select-Object -First 8 Name, CPU, WS
Get-Process | Sort-Object WS -Descending | Select-Object -First 8 Name, @{n='MB';e={[math]::Round($_.WS/1MB)}}
```
CMD: `systeminfo | findstr /C:"Total Physical Memory"`, `dir C:\ /s` is slow — prefer the script.

## Interpret
| Finding | Likely cause | Fix path |
|---|---|---|
| Disk ≥95% (sample ticket INC-2603) | Temp files, downloads, one giant folder/file | Find the hog first: `Get-ChildItem C:\Users -Recurse -File -EA SilentlyContinue \| Sort Length -Desc \| Select -First 10 FullName,@{n='GB';e={[math]::Round($_.Length/1GB,2)}}` then agree deletions **with the user** |
| RAM free <10%, one app huge | App leak / too many tabs/apps | Restart the app (user confirms unsaved work saved); update if known issue |
| CPU pegged by one process | Stuck app, update, or malware-looking behaviour | Identify process owner/publisher; kill only with user agreement; escalate if unsigned/odd |
| Everything fine but still slow | Ageing disk, thermals, too many startup apps | Startup tab review; check `Get-CimInstance Win32_DiskDrive` health; escalate for hardware ticket |

## Safe cleanup order (user present/aware)
1. Restart once if uptime is measured in weeks (pending-reboot check in Get-SecurityPosture).
2. Recycle Bin + Downloads review **with the owner**.
3. Windows Storage Sense / Disk Cleanup for temp files.
4. Uninstall only programs the user recognises and confirms.
Never touch: other users' profiles, line-of-business data folders, or anything you cannot explain.

## Close the loop
Re-run Get-SystemSnapshot, paste both readings on the ticket ("96% → 71%, 11.2 GB → 68 GB free"),
and tell the user what will fill it again and when to call back.
