# Runbook 04 — VPN and network connectivity ("the internet/VPN is down")

Work the layers bottom-up. Each check rules a whole layer in or out — do not start
by reinstalling the VPN client.

## The ping/DNS matrix
```powershell
.\Test-NetworkPath.ps1 -TargetHost portal.example.com
```
Or by hand — CMD:
```
ipconfig /all          :: your IP, gateway, DNS servers
ping <gateway>         :: (1) local network alive?
nslookup portal.example.com   :: (2) DNS resolving names?
ping 1.1.1.1           :: (3) internet by IP (bypasses DNS)
```
PowerShell: `Resolve-DnsName portal.example.com`, `Test-NetConnection portal.example.com -Port 443`.

| Gateway | DNS by name | Ping by IP | Meaning | Next move |
|---|---|---|---|---|
| ✗ | — | — | Not on the local network at all | Cable/Wi-Fi/adapter, airplane mode, switch port. Reconnect first. |
| ✓ | ✗ | ✓ | DNS failure | Wrong/dead DNS server in adapter settings; check `ipconfig /all` DNS line. |
| ✓ | ✓ | ✓ but VPN fails | App/auth layer | VPN client, MFA, account state, firewall port — escalate with matrix results attached. |
| ✓ | ✓ | ✓ and VPN works | Not a network ticket | Move to the app/runbook that matches the real symptom. |

## Home-worker variant (remote staff)
Ask: does *general browsing* work? Does *only the VPN* fail? Does it fail at
"connecting", "authenticating", or after connecting (then nothing loads)?
Those three moments point at tunnel, credentials/MFA, and DNS-inside-tunnel respectively.

## Ticket note example
`ipconfig: GW 192.168.1.1 reachable (2ms). nslookup portal OK. Test-NetConnection
443 = True. Failure is post-auth tunnel/DNS, not home broadband. Escalated with matrix.`
