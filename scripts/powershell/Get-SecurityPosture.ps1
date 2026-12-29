<#
.SYNOPSIS
  Quick endpoint security posture: firewall profiles, Defender status, pending reboot.
.DESCRIPTION
  Technician use: before you close any ticket on a user's machine, confirm the basics
  are on - firewall on, antivirus/Defender healthy, no update reboot being ignored.
  READ-ONLY. On machines without Defender tooling this reports "unknown" instead of failing.
.EXAMPLE
  .\Get-SecurityPosture.ps1
#>
#Requires -Version 5.1
[CmdletBinding()]
param()
$ErrorActionPreference = 'Continue'

$firewall = Get-NetFirewallProfile -ErrorAction SilentlyContinue |
    ForEach-Object { [pscustomobject]@{ Profile=$_.Name; Enabled=$_.Enabled } }

$defender = "unknown"
try {
    $mp = Get-MpComputerStatus -ErrorAction Stop
    $defender = if ($mp.RealTimeProtectionEnabled) { "on" } else { "OFF - investigate" }
} catch { $defender = "unknown (Get-MpComputerStatus unavailable on this machine)" }

$pendingReboot = $false
try {
    $pendingReboot = [bool](Test-Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending') -or
                     [bool](Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired' -ErrorAction SilentlyContinue)
} catch { $pendingReboot = $false }

[pscustomobject]@{
    ComputerName  = $env:COMPUTERNAME
    Firewall      = @($firewall)
    Defender      = $defender
    PendingReboot = $pendingReboot
    Guidance      = if ($pendingReboot) { "A reboot is pending: warn the user and schedule it - do not force-restart someone's machine mid-work." }
                    else { "No pending reboot recorded." }
}

