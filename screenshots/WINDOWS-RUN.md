# Windows run - 2026-12-29 (author PC)

- Machine: A5_PRO, Windows 11 Pro, PowerShell 5.1, AMD Ryzen 7 5825U
- Command: .\Start-Triage.ps1 -Full -WebsiteUrl "https://www.example.com"
- Results: network healthy end-to-end; website status 200, DNS OK;
  C: 54% used; 84 system errors/24h; Defender reported OFF by
  Get-MpComputerStatus (verify per Runbook 05/security posture guidance);
  pending reboot = True. Real triage findings, not script errors.
- Screenshots: 08-my-windows-triage.png (terminal), 09-my-html-report.png

## Bugs found by Windows testing (Linux parse-check missed all three)
1. Encoding: UTF-8 em dashes misread by PowerShell 5.1 ANSI fallback
   (0x94 byte reads as a smart quote, ending strings early).
   Fix: hyphens only, files are pure ASCII now.
2. Start-Triage.ps1: -Url was inside Join-Path(...) so it bound to the
   wrong command. Fix: parenthesis moved.
3. Test-NetworkPath.ps1: first DNS record for www.microsoft.com is a
   CNAME alias with no IP, causing a false DNS-failure verdict.
   Fix: request Type A and filter non-null IPAddress.

Lesson: parse-validated is not runtime-tested. Test on the target
platform (Windows PowerShell 5.1) before calling it done.
