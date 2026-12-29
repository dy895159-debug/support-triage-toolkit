<#
.SYNOPSIS
  Summarises Windows System + Application ERROR events from the last N hours,
  grouped by source, so one huge log becomes a short "top offenders" list.
.DESCRIPTION
  Technician use: nobody reads 10,000 event rows. You group them, read the top 5
  sources, and only then open raw events. READ-ONLY.
.EXAMPLE
  .\Get-EventLogSummary.ps1
  .\Get-EventLogSummary.ps1 -Hours 48 -Top 5
#>
#Requires -Version 5.1
[CmdletBinding()]
param(
    [int]$Hours = 24,
    [int]$Top   = 10
)
$ErrorActionPreference = 'Continue'
$since = (Get-Date).AddHours(-$Hours)

function Get-GroupedErrors ([string]$LogName) {
    try {
        $events = Get-WinEvent -FilterHashtable @{ LogName=$LogName; Level=2; StartTime=$since } -ErrorAction Stop
        $groups = $events | Group-Object ProviderName | Sort-Object Count -Descending | Select-Object -First $Top |
            ForEach-Object { [pscustomobject]@{ Source=$_.Name; Count=$_.Count } }
        return @{ Total=@($events).Count; TopSources=@($groups) }
    } catch {
        # Get-WinEvent throws when there are zero matching events - that is a result, not a crash.
        return @{ Total=0; TopSources=@() }
    }
}

$system = Get-GroupedErrors 'System'
$app    = Get-GroupedErrors 'Application'

[pscustomobject]@{
    ComputerName   = $env:COMPUTERNAME
    WindowHours    = $Hours
    SystemErrors   = $system.Total
    SystemTop      = $system.TopSources
    AppErrors      = $app.Total
    AppTop         = $app.TopSources
    Guidance       = "Read the top source first. A single repeating error (e.g. one failing service) is a ticket; 200 one-offs is usually noise from one bad hour."
}

