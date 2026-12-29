<#
.SYNOPSIS
  One-command first pass for a help-desk ticket: system + network + events +
  security (+ optional website check), saved as JSON + HTML + readable text.
.DESCRIPTION
  This is the PowerShell equivalent of a service-desk "initial diagnostics" flow:
  instead of asking the user 12 questions on the phone, you run one script and
  attach its report to the ticket. The Python analyzer in this repo
  (python/analyze_triage.py) then turns the JSON into prioritised tickets.
  READ-ONLY by default. Nothing here installs, deletes, or changes settings.
.EXAMPLE
  # Interactive menu:
  powershell -ExecutionPolicy Bypass -File .\Start-Triage.ps1
  # Non-interactive full run + website check:
  .\Start-Triage.ps1 -Full -WebsiteUrl "https://www.example.com"
  # Quick run (system + network only):
  .\Start-Triage.ps1 -Quick
.NOTES
  Requires Windows PowerShell 5.1 or PowerShell 7+. Run from the repo's
  scripts\powershell folder, or pass -OutputDir for where reports go.
#>
#Requires -Version 5.1
[CmdletBinding()]
param(
    [switch]$Full,
    [switch]$Quick,
    [string]$WebsiteUrl,
    [string]$OutputDir = (Join-Path $PSScriptRoot "..\..\outputs")
)
$ErrorActionPreference = 'Continue'
$here = $PSScriptRoot

if (-not $Full -and -not $Quick) {
    Write-Host "`n=== Support Triage - choose a mode ===" -ForegroundColor Cyan
    Write-Host "  [1] Quick  (system + network)          - fastest first look"
    Write-Host "  [2] Full   (+ events, security, site)  - recommended for a new ticket"
    $choice = Read-Host "Enter 1 or 2 (default 2)"
    if ($choice -eq '1') { $Quick = $true } else { $Full = $true }
    if (-not $WebsiteUrl) {
        $WebsiteUrl = Read-Host "Optional: website URL to health-check (leave blank to skip)"
    }
}

function Invoke-ScriptSafe([string]$Name, [scriptblock]$Job) {
    Write-Host "`n--- $Name ---" -ForegroundColor Cyan
    try { & $Job } catch { Write-Warning "$Name failed: $($_.Exception.Message)"; $null }
}

$system   = Invoke-ScriptSafe "System snapshot"      { & (Join-Path $here 'Get-SystemSnapshot.ps1') }
$network  = Invoke-ScriptSafe "Network path"         { & (Join-Path $here 'Test-NetworkPath.ps1') }
$events   = $null; $security = $null; $website = $null
if ($Full) {
    $events   = Invoke-ScriptSafe "Event log summary (24h)" { & (Join-Path $here 'Get-EventLogSummary.ps1') }
    $security = Invoke-ScriptSafe "Security posture"        { & (Join-Path $here 'Get-SecurityPosture.ps1') }
    if ($WebsiteUrl) {
        $website = Invoke-ScriptSafe "Website health: $WebsiteUrl" { & (Join-Path $here 'Test-WebsiteHealth.ps1') -Url $WebsiteUrl }
    }
}

$report = [pscustomobject]@{
    ComputerName = $env:COMPUTERNAME
    GeneratedAt  = (Get-Date).ToString('s')
    Mode         = if ($Full) { 'Full' } else { 'Quick' }
    System       = $system
    Network      = $network
    Events       = $events
    Security     = $security
    Website      = $website
    NextStep     = "Attach this report to the ticket, then run: python python/analyze_triage.py <this-json> --csv outputs/tickets.csv --html outputs/report.html"
}

New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$jsonPath = Join-Path $OutputDir "triage-$stamp.json"
$htmlPath = Join-Path $OutputDir "triage-$stamp.html"
$txtPath  = Join-Path $OutputDir "triage-$stamp.txt"

$report | ConvertTo-Json -Depth 6 | Set-Content -Path $jsonPath -Encoding UTF8

$diskRows = ''
if ($system) { foreach ($d in $system.Disks) { $diskRows += "<tr><td>$($d.Drive)</td><td>$($d.UsedPercent)%</td><td>$($d.FreeGB) GB</td></tr>" } }
$netLine = if ($network) { "Gateway $($network.Gateway) reachable: $($network.GatewayReachable) | DNS OK: $($network.DnsOk) | HTTPS/443: $($network.Tcp443Reachable)<br><i>$($network.Interpretation)</i>" } else { 'n/a' }
$webLine = if ($website) { "DNS OK: $($website.DnsOk) | HTTPS status: $($website.HttpsStatus) | Cert days left: $($website.CertificateDaysLeft)<br><i>$($website.Interpretation)</i>" } else { 'Not checked (pass -WebsiteUrl for a Full run).' }
$html = @"
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Triage report $stamp</title>
<style>body{font-family:system-ui,Arial;max-width:900px;margin:32px auto;padding:0 20px;color:#17202a}
table{border-collapse:collapse}th,td{border:1px solid #ccd3dd;padding:8px 14px;text-align:left}
th{background:#1b2a4a;color:#fff}code{background:#eef2f7;padding:2px 6px;border-radius:4px}</style></head><body>
<h1>Support Triage Report</h1>
<p><b>Computer:</b> $env:COMPUTERNAME &nbsp;|&nbsp; <b>Generated:</b> $($report.GeneratedAt) &nbsp;|&nbsp; <b>Mode:</b> $($report.Mode)</p>
<h2>System</h2><p>OS: $($system.OS) | CPU: $($system.CPU) | RAM free: $($system.MemoryFreePercent)% | Uptime: $($system.UptimeDays) day(s) since $($system.LastBoot)</p>
<table><tr><th>Drive</th><th>Used</th><th>Free</th></tr>$diskRows</table>
<h2>Network</h2><p>$netLine</p>
<h2>Events (24h errors)</h2><p>System errors: $(if($events){$events.SystemErrors}else{'n/a'}) | Application errors: $(if($events){$events.AppErrors}else{'n/a'})</p>
<h2>Security</h2><p>Defender: $(if($security){$security.Defender}else{'n/a'}) | Pending reboot: $(if($security){$security.PendingReboot}else{'n/a'})</p>
<h2>Website</h2><p>$webLine</p>
<p><b>Next:</b> run the Python analyzer on <code>$jsonPath</code> to turn findings into tickets.</p>
</body></html>
"@
$html | Set-Content -Path $htmlPath -Encoding UTF8

# Human-readable copy for pasting straight into a ticket.
$lines = @(
    "SUPPORT TRIAGE REPORT - $env:COMPUTERNAME - $($report.GeneratedAt) (Mode: $($report.Mode))",
    ("OS: {0} | CPU: {1} | RAM free: {2}% | Uptime: {3} day(s)" -f $system.OS, $system.CPU, $system.MemoryFreePercent, $system.UptimeDays),
    "Disks: " + (($system.Disks | ForEach-Object { "$($_.Drive) $($_.UsedPercent)% used ($($_.FreeGB) GB free)" }) -join '; '),
    "Network: $($network.Interpretation)",
    $(if ($events)   { "Events: $($events.SystemErrors) system / $($events.AppErrors) app errors in 24h" } else { "Events: not checked (Quick mode)" }),
    $(if ($security) { "Security: Defender=$($security.Defender), pending reboot=$($security.PendingReboot)" } else { "Security: not checked (Quick mode)" }),
    $(if ($website)  { "Website: status=$($website.HttpsStatus), DNS OK=$($website.DnsOk), cert days left=$($website.CertificateDaysLeft)" } else { "Website: not checked" }),
    "Next step: python python/analyze_triage.py $jsonPath --csv outputs/tickets.csv --html outputs/report.html"
)
$lines | Set-Content -Path $txtPath -Encoding UTF8
$lines | ForEach-Object { Write-Host $_ }

Write-Host "`nSaved:`n  $jsonPath`n  $htmlPath`n  $txtPath" -ForegroundColor Green


