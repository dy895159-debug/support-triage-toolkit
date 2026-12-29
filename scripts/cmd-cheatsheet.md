# CMD cheatsheet — the same triage, without PowerShell

For machines/users where you start in Command Prompt. Every command below is
read-only unless marked ⚠️. Pair with `docs/runbooks/` for what the output *means*.

| Goal | CMD command | Read the output like this |
|---|---|---|
| IP, gateway, DNS servers | `ipconfig /all` | Gateway line = path off your network. DNS lines = who resolves names. |
| Quick network summary | `ipconfig` | Note IPv4 + Default Gateway, then ping the gateway. |
| Reach the router? | `ping <gateway>` | Replies = local network OK. Timeouts = cable/Wi-Fi/adapter first. |
| Reach internet by IP (skip DNS) | `ping 1.1.1.1` | Works + names fail (below) = DNS problem, not "no internet". |
| Resolve a name | `nslookup example.com` | Answer IP shown = DNS healthy for that name. |
| Full path hops | `tracert example.com` | Where replies stop = where the path dies. Slow, but decisive. |
| Listening/open connections | `netstat -ano` | Look for the app's port + PID, then `tasklist /FI "PID eq <pid>"`. |
| System overview | `systeminfo` | OS, RAM, boot time. Long output — `systeminfo \| findstr /C:"Boot Time"` for one line. |
| Running tasks | `tasklist` · sort in PS instead (Runbook 03) | A single hog usually explains "slow". |
| Disk free space | `dir C:\` (last line) | Free Bytes — convert/1GB mentally (≈1,073,741,824). |
| Local users | `net user` · `net localgroup administrators` | Who exists on *this* PC — different from domain/IdP accounts. |
| Services | `sc query` · `services.msc` | Stopped critical service + event error = classic ticket. |
| Event viewer (GUI) | `eventvwr` | Windows Logs → System/Application, filter Level = Error. |
| Repair system files | ⚠️ admin: `sfc /scannow` | Run only as a deliberate fix step, tell the user it takes a while. |
| Reset network stack | ⚠️ admin: `ipconfig /flushdns` (DNS cache only — safe, common) | `netsh winsock reset` is the heavy version — last resort, needs reboot, document it. |
| Driver list | `driverquery` | Confirm the device/driver story before blaming hardware. |

Rules that apply in either shell: run read-only checks freely; anything with
`reset`, `delete`, `format`, `shutdown` gets explained to the user first and
written on the ticket before you press Enter.
