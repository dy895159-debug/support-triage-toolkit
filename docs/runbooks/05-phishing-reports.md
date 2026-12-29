# Runbook 05 — Phishing email reports and suspicious sign-ins

How a good report gets handled matters more than catching every phish. The user who
reports without clicking is the win — make sure they hear that first.

## 1. Receive and reassure
"Thank you for reporting this before opening links — that's exactly right." Confirm:
did anyone click, enter credentials, download an attachment, or approve an MFA prompt?

## 2. Assess without touching the malicious content yourself
- Sender address (real domain, not display name), Reply-To mismatch.
- Links: hover/don't click in the live mailbox — ask security/platform how they want
  URLs extracted. Look for lookalike domains (`rnicrosoft-support.com`).
- Attachment type: .html, .iso/.img, macro documents and "invoice.pdf.exe" are classic.
- Urgency + secrecy + payment/credential asks ("verify payroll details" — see INC-2605).

## 3. Contain (per your organisation's procedure — typical Tier-1 actions)
1. Preserve the message + headers; do not forward it around the office.
2. If credentials were entered: force password reset + revoke sessions via the IdP
   process (admin action — escalate immediately if you cannot), check sign-in logs for
   impossible travel/new device.
3. If an MFA prompt was approved unexpectedly: treat as compromise until security clears it.
4. Search/report follow organisational phishing workflow (report button, SOC mailbox).

## 4. Escalate when
Anyone clicked AND entered credentials · MFA approved · malware ran · payment details
changed · same message hit many staff. Escalation packet = headers, timestamps, who
clicked what, devices involved. No speculation, no "probably fine".

## 5. Close the loop with the reporter
Tell them the outcome in plain language and one habit: *go to the site/app yourself
instead of using email links; use the report button; when in doubt, ask before you click.*
