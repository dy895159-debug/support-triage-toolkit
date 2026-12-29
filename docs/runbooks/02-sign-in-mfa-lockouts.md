# Runbook 02 — Sign-in problems, MFA codes, and lockouts

Applies to: employee Microsoft 365 / Google Workspace sign-in, member online/mobile
banking sign-in (credit-union context), any MFA-protected app.

## The rule that protects everyone
**Verify identity before you reset anything.** Being "helpful" by skipping
verification is how accounts get taken over. In regulated/financial settings this
is procedure, not preference.

## Diagnostic questions (in this order)
1. Exact error text? (Screenshot beats paraphrase.)
2. Password, MFA code, device, or lockout message? Each has a different fix.
3. New phone/device recently? (Authenticator enrolment doesn't follow you automatically.)
4. Work password fine but app rejects? → token/session or conditional-access issue (escalate, don't guess).

## Steps
| Symptom | Likely layer | Do this |
|---|---|---|
| "Code never arrives" (SMS/authenticator) | Enrolment / new device | Verify identity → guide re-enrolment → supervised test login. See ticket INC-2602. |
| Account locked after typos | Lockout policy | Confirm lockout state in the admin tool you are authorised to use; unlock per procedure; user resets password. |
| Correct password rejected everywhere today | Password expired/changed, sync lag | Check last password change; try sign-in page (not cached app session); escalate if IdP-side. |
| Works on phone, not laptop (or vice versa) | Device trust / app token | Sign out/in on the single app; clear cached token only with user watching; escalate persistent cases. |
| MFA prompt loops | Token/session corruption | Revoke sessions is an admin action — escalate with evidence, don't improvise. |

PowerShell (read-only local checks — IdP admin consoles are the source of truth):
```powershell
Get-LocalUser | Select-Object Name, Enabled, LastLogon   # local account state on this PC
hostname; whoami                                          # confirm which machine/account you are on
```
CMD equivalents: `whoami`, `net user <username>` (local machine only).

## Never do
- Ask the user to read you their MFA code, password, or one-time PIN. Ever.
- Reset access for someone you have not verified through the approved channel.
- Screenshot/store codes or personal data on a ticket.

## Closing message template
> You're signed in again and I confirmed a fresh test login with you on the line.
> Your new sign-in method is enrolled on this device only — if you replace your
> phone again, contact us first so we can move it over securely.
