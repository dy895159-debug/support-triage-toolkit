<#
.SYNOPSIS
  Collects a read-only snapshot of this Windows PC (OS, CPU/RAM, disks, uptime).
.DESCRIPTION
  Technician use: the first thing you run when someone says "my laptop is slow /
  something is wrong". It turns a vague complaint into facts you can put on a ticket:
  How full is the disk? How much RAM is free? How long since it last rebooted?
  READ-ONLY: changes nothing. Safe on a user's machine.
.EXAMPLE
  .\Get-SystemSnapshot.ps1
  .\Get-SystemSnapshot.ps1 | ConvertTo-Json -Depth 4
#>
#Requires -Version 5.1
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
try {
    $os   = Get-CimInstance Win32_OperatingSystem
    $cs   = Get-CimInstance Win32_ComputerSystem
    $cpu  = Get-CimInstance Win32_Processor | Select-Object -First 1
    $disks = Get-PSDrive -PSProvider FileSystem | Where-Object { $_.Used -ne $null } | ForEach-Object {
        $usedPct = if (($_.Used + $_.Free) -gt 0) { [math]::Round(100 * $_.Used / ($_.Used + $_.Free), 1) } else { 0 }
        [pscustomobject]@{
            Drive       = $_.Root
            UsedPercent = $usedPct
            FreeGB      = [math]::Round($_.Free / 1GB, 1)
        }
    }
    [pscustomobject]@{
        ComputerName       = $env:COMPUTERNAME
        User               = $env:USERNAME
        OS                 = $os.Caption
        OSVersion          = $os.Version
        CPU                = $cpu.Name.Trim()
        TotalRAM_GB        = [math]::Round($cs.TotalPhysicalMemory / 1GB, 1)
        MemoryFreePercent  = [math]::Round(100 * $os.FreePhysicalMemory / $os.TotalVisibleMemorySize, 1)
        LastBoot           = $os.LastBootUpTime
        UptimeDays         = [math]::Round(((Get-Date) - $os.LastBootUpTime).TotalDays, 1)
        Disks              = @($disks)
    }
} catch {
    Write-Warning "Get-SystemSnapshot failed: $($_.Exception.Message)"
    throw
}

