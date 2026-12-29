# For organizations and IT

If a team or company is worried about the Umber Finch device check, this page
has what to check and how to get answers on the record. It's compiled from
reports and public pages, not from Anthropic. Verify it before acting.

Last updated: 29 December 2026.

## Was our organization in the test?

Reports say the desktop test **excluded Team, Enterprise and API accounts**, and
Claude Code in the terminal. ([coverage](https://www.moring.ai/blogs/claude-desktop-device-check/))

The exposure for an organization is different:

- **Personal accounts on work devices.** Anthropic reportedly says you could
  have been included if you used a *personal* plan, even on a work computer. So
  the risk isn't your managed accounts, it's staff signing into personal Claude
  on company hardware.
- **One unverified contradiction:** some admins reportedly said they found the
  signed module on Team Windows (MSIX) endpoints. This **isn't confirmed** and
  contradicts the exclusion claim. If your org is the concern, treat it as a
  thing to check directly, not a fact.

## What IT can do now

This is general guidance from reports, not instructions from Anthropic:

1. **Inventory.** Find Claude Desktop across managed computers, with version and
   account type. Your device-management tool can usually list this.
2. **Update** to the fixed version for your channel (Stable 20.3155.2; see the
   [main page](../README.md#the-short-version)). On Linux and managed fleets,
   updates aren't automatic.
3. **Check account types.** Find out whether staff used personal Claude accounts
   on work devices, which is the main exposure.
4. **Set policy.** If company policy is company-accounts-only, device management
   can restrict the desktop app. Note that blocking the app doesn't block
   claude.ai in a browser.
5. **Don't install third-party "removal" tools.** Update through official
   channels instead.

## Who audits Claude's security

Worth being precise about, because the pieces are easy to confuse:

- **Vanta** runs Anthropic's trust center (trust.anthropic.com). Vanta is
  compliance-automation software: it gathers and monitors evidence. **It is not
  an auditor and doesn't issue the SOC 2 report.**
- The **SOC 2 report is signed by an independent CPA firm.** Its name is on the
  report's first page ("Independent Service Auditor's Report"). As of this date
  we found nothing public naming Anthropic's firm.
- A SOC 2 pass tests the controls **in scope**. It isn't a promise that every
  feature was disclosed to users, so "it passed SOC 2" and "an undisclosed check
  shipped" aren't necessarily in conflict.

## Get answers on the record

An informal email gets an informal reply. For an organization, request the
report and send vendor-security questions through the proper channel:

1. **Request the SOC 2 Type II report** at
   [trust.anthropic.com](https://trust.anthropic.com/) (usually an NDA
   click-through). The report names the auditor and the scope.
2. **Report a security concern** through Anthropic's
   [public vulnerability reporting process](https://support.claude.com/en/articles/11427875-public-vulnerability-reporting),
   not a cold email.
3. **Use your existing vendor-security or DPA contact** if you have a Team or
   Enterprise agreement, so answers are in writing.

### Questions worth asking

- Who was the SOC 2 auditor, and what was in scope for the current report?
- Was the device-check mechanism within the scope of any audit or assessment?
- What was collected from **personal** accounts used on managed devices, and is
  any of it tied to our organization?
- When will the deletion of collected data be complete, and how is it confirmed?
- Was a replacement mechanism introduced in current builds?
- Is there an admin control to prevent personal-account sign-in on managed
  devices?

## This isn't legal advice

This repo is independent and not affiliated with Anthropic. Nothing here is a
statement from the company or legal advice. For real exposure, your security,
privacy and legal teams decide, using the report and written answers above.
