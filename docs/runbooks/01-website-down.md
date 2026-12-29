# Runbook 01 — "My website is broken and I'm losing business"

> This is the exact opening scenario from a real Support Analyst application
> (Sierra Interactive, Dec 2026): a client writes in with no details. This runbook
> is the diagnostic sequence behind that answer — and why order matters.

## 1. First response (same hour, even before you know the cause)
Acknowledge impact, set expectations, ask 4 questions, start checking yourself:
- When did you first notice it? Entire site down, or some pages/features?
- What exactly do you see (error message / screenshot)?
- Did anything change recently (new page, plugin, DNS, hosting, campaign launch)?
- Who else is affected — just you, or customers too?

Template first reply: see §7.

## 2. Diagnostic order — bottom layer first
| Step | Check | PowerShell / CMD | What each result means |
|---|---|---|---|
| 1 | Does the name resolve? | `Resolve-DnsName example.com` (PS) · `nslookup example.com` (CMD) | No A/CNAME answer = DNS/hosting problem. Nothing else matters yet. |
| 2 | Can YOU reach it? | `.\Test-WebsiteHealth.ps1 -Url https://example.com` | Reproduces outside the client's network — rules out "their office Wi-Fi/DNS". |
| 3 | HTTPS status | same script reports 200/4xx/5xx | 200 = site serves; 5xx = server/app error; 4xx = routing/permissions. Record status + exact time. |
| 4 | Certificate expiry | script reports days left | <30 days = prevent today's ticket from becoming tomorrow's outage. |
| 5 | Redirects/www vs non-www | `curl.exe -I https://example.com` (Windows 10/11 CMD/PS) | Redirect loops or http→https downgrade break forms, logins, SEO. |
| 6 | Behind a login / app feature? | Ask for URL + browser + screenshot; check status in a private window | Separates "public site down" from "my account/feature broken". |

## 3. Common causes, in the order to eliminate them
1. **DNS change or expiry** — recent record edit, domain renewal lapsed.
2. **Hosting/server or deployment incident** — correlate the reported start time with platform status/host.
3. **Certificate expiry** — every visitor sees a scary browser warning at the same minute.
4. **App/plugin update** — white screen / 500 after a change = roll-forward or roll-back decision with platform team.
5. **Client-side only** — their DNS cache, ISP, VPN or office firewall. (Step 2 proves/disproves this.)

## 4. Escalation criteria (with evidence attached, never just "site down")
Escalate to platform/hosting when: DNS is correct AND your own HTTPS check fails AND
you have timestamp + status code + DNS result. That packet saves the next team 30 minutes.

## 5. Resolution checks
Site loads on desktop + mobile, HTTPS padlock clean, contact/lead form test-submitted,
no redirect loop. Tell the client what you verified — not just "fixed".

## 6. Ticket notes to write
`Reported 09:12 by email. Reproduced: nslookup OK (A 203.0.113.10), HTTPS 503 at
09:20 UTC from support network. Cert valid 41 days. No client-side fault.
Escalated to platform with timestamps. Client updated 09:35.`

## 7. Customer reply templates
**First response:**
> I'm sorry you're experiencing this, especially while it's affecting business — I'll
> make this a priority. I've started checking the site myself to confirm whether the
> whole site is affected or only certain pages/features. To narrow it down faster:
> when did you first notice it, and are you seeing an error message (a screenshot
> helps)? I'll update you as soon as I have a confirmed cause.

**Resolution:**
> Good news — the site is responding normally again (verified HTTPS 200 + form test
> at [time]). The cause was [plain-English cause]. To reduce repeat risk we've
> [action]. Please hard-refresh (Ctrl+F5) and let me know if anything still looks off.
