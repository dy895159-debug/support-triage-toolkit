<#
.SYNOPSIS
  Answers the four network questions every ticket needs, in order:
  (1) Can I reach the local gateway/router?  (2) Can I resolve names (DNS)?
  (3) Can I reach the internet by IP?       (4) Can I reach a website over HTTPS/443?
.DESCRIPTION
  Technician use: "the internet is down" vs "the VPN is down" vs "one app is down"
  look identical to a user. These four checks separate them in under a minute.
  READ-ONLY. Test-NetConnection to port 443 can take a few seconds - that is normal.
.EXAMPLE
  .\Test-NetworkPath.ps1
  .\Test-NetworkPath.ps1 -TargetHost "portal.example.com"
#>
#Requires -Version 5.1
[CmdletBinding()]
param(
    [string]$TargetHost = "www.microsoft.com",
    [string]$DnsServer  = "1.1.1.1"
)
$ErrorActionPreference = 'Continue'

$ipConfig = Get-NetIPConfiguration | Where-Object { $_.IPv4DefaultGateway -ne $null } | Select-Object -First 1
$gateway  = if ($ipConfig) { $ipConfig.IPv4DefaultGateway.NextHop } else { $null }

function Test-PingQuiet ([string]$HostName) {
    if (-not $HostName) { return $false }
    return (Test-Connection -ComputerName $HostName -Count 2 -Quiet -ErrorAction SilentlyContinue)
}

$gatewayOk  = Test-PingQuiet $gateway
$dnsAnswer  = $null
try { $dnsAnswer = (Resolve-DnsName $TargetHost -Type A -ErrorAction Stop | Where-Object { $_.IPAddress } | Select-Object -First 1).IPAddress } catch { $dnsAnswer = $null }
$ipOk       = Test-PingQuiet $DnsServer
$port443    = $null
try { $port443 = (Test-NetConnection -ComputerName $TargetHost -Port 443 -InformationLevel Quiet -WarningAction SilentlyContinue) } catch { $port443 = $false }

[pscustomobject]@{
    ComputerName      = $env:COMPUTERNAME
    Gateway           = $gateway
    GatewayReachable  = $gatewayOk
    TargetHost        = $TargetHost
    ResolvedIPAddress = $dnsAnswer
    DnsOk             = ($null -ne $dnsAnswer)
    InternetByIP_Ok   = $ipOk
    Tcp443Reachable   = $port443
    Interpretation    = if (-not $gatewayOk) { "Device cannot reach local network - check cable/Wi-Fi/adapter before anything else. (Runbook 04)" }
                        elseif (-not $dnsAnswer -and $ipOk) { "Classic DNS failure: IP works, names do not. Check DNS settings/server. (Runbooks 01/04)" }
                        elseif (-not $port443) { "DNS works but HTTPS path fails - app/server/firewall problem, not basic connectivity." }
                        else { "Network path looks healthy end-to-end. Move up to the app/VPN layer." }
}


