<#
.SYNOPSIS
  Checks a website the way a support analyst does: DNS -> TCP/443 -> HTTPS response
  -> TLS certificate expiry. Built for "my website is broken and I'm losing business."
.DESCRIPTION
  Why this order: if DNS fails, nothing else matters; if DNS works but HTTPS fails,
  that's the server/app; if HTTPS works but the cert expires next week, that's a
  future outage you can prevent today. READ-ONLY (only makes normal web requests).
.EXAMPLE
  .\Test-WebsiteHealth.ps1 -Url "https://www.example.com"
  .\Test-WebsiteHealth.ps1 -Url "example.com"   # https:// is added automatically
#>
#Requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Url
)
$ErrorActionPreference = 'Continue'
if ($Url -notmatch '^https?://') { $Url = "https://$Url" }
$uri  = [uri]$Url
$hostName = $uri.Host

$dnsRecords = @()
try { $dnsRecords = Resolve-DnsName $hostName -ErrorAction Stop |
        Where-Object { $_.Type -in 'A','AAAA','CNAME' } |
        ForEach-Object { $target = if ($_.IPAddress) { $_.IPAddress } else { $_.NameHost }; "$($_.Type) $target" } } catch { $dnsRecords = @() }

$status = 0; $statusText = ""; $certDays = $null; $certExpiry = $null
try {
    $req = [System.Net.HttpWebRequest]::Create($Url)
    $req.Method = 'GET'; $req.Timeout = 15000; $req.AllowAutoRedirect = $true
    $resp = $req.GetResponse()
    $status = [int]$resp.StatusCode; $statusText = $resp.StatusDescription
    $cert = $req.ServicePoint.Certificate2
    if ($cert) { $certExpiry = $cert.NotAfter; $certDays = [int]($cert.NotAfter - (Get-Date)).TotalDays }
    $resp.Close()
} catch {
    # A 4xx/5xx still comes back as an exception in .NET - read the status off it if present.
    if ($_.Exception.Response) { $status = [int]$_.Exception.Response.StatusCode }
    $statusText = $_.Exception.Message
}

[pscustomobject]@{
    Url               = $Url
    Host              = $hostName
    DnsOk             = (@($dnsRecords).Count -gt 0)
    DnsRecords        = @($dnsRecords)
    HttpsStatus       = $status
    HttpsStatusText   = $statusText
    CertificateExpiry = $certExpiry
    CertificateDaysLeft = $certDays
    Interpretation    = if (@($dnsRecords).Count -eq 0) { "FAIL at DNS: the name does not resolve. Check the record with the host/DNS provider. (Runbook 01)" }
                        elseif ($status -eq 200) { "Site answers 200 over HTTPS. Sister check: view-source/redirects in a browser, then check the app layer." }
                        elseif ($status -ge 400) { "DNS fine, site responding with HTTP $status - server/app issue. Capture exact status + time for the platform team." }
                        else { "No HTTPS response. Check hosting/server status with evidence (time, status, DNS result) attached." }
}

