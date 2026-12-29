# Findings

Last updated: 29 December 2026.

> **How solid is this?** It was compiled from search summaries of the pages
> below. The full pages, including Anthropic's support article, could not be
> opened while writing. No copy of the app was examined. Check the originals
> before citing any of this.

## What Anthropic is reported to have said

- It was a fraud-prevention test, aimed at bulk fake accounts and resellers. [1][2]
- It ran 15-27 December 2026 and reached fewer than 10% of Free, Pro, Max and
  Ultra accounts using the desktop app. [3]
- Team, Enterprise and API accounts, and Claude Code in the terminal, were
  not included. [3]
- The code "was broader than the test required, and could have allowed for
  access to data that we did not collect." [2]
- It is off for everyone, and the collected data is being deleted unless the
  law requires keeping it. One report notes no end date was given. [4][5]
- The iOS and Android apps had code for a similar test. It is disabled, and
  updates will remove it. [1] See [MOBILE.md](MOBILE.md).
- Fixed desktop versions: Stable 20.3155.2, Latest 20.9373.0, Staggered
  19.39161.8. [1]

## What researchers and press reported

- **The file:** `umber-finch.bin`, encrypted, packed inside `app.asar`. It was
  reported in builds 19.39161.4 and 20.3155.1. [6][7]
- **How it ran:** the app asked Anthropic's servers for permission. The reply
  held a key and a list of checks. The app then decrypted and ran a
  WebAssembly module. [8]
- **How much it could collect:** an offline test made 153 system queries and
  produced a 136-field report. That shows what the code could do, not what was
  sent from any real computer. [8]
- **Types of data:** hardware, antivirus, disk encryption, VPN or proxy use,
  and signs of remote management or access. [9]
- **Input activity:** Objective-See's analysis of an earlier build says it
  could count keyboard and mouse events in Claude's main view for five
  seconds. Counting events is not recording what was typed; one researcher
  reportedly found no evidence of that. [10]
- **Linux (unconfirmed):** Tom's Hardware reports that evidence of the code was
  found in an earlier Linux release. Neither the LiteLoaderCC researchers nor
  Anthropic is reported to have confirmed it. We don't know which version. [11]
- **Removal:** testing reportedly found 20.3155.2 clean on Windows and Mac. [9]

## Open questions

- Has anyone independently checked 20.9373.0 or 19.39161.8?
- Which Linux version is reported to have contained the code, who found it, and
  can anyone confirm it?
- Which iOS and Android versions contain the code, which remove it, and what
  did it collect?
- What was actually sent from real devices, as opposed to what could be?
- When will deletion finish, and can anyone outside Anthropic confirm it?
- Do current builds contain similar checks under another name? A name search
  can't answer this.

## For organizations

Team, Enterprise and API accounts were reportedly excluded; the exposure is
personal accounts on work devices. See [ORG.md](ORG.md) for what IT can check
and how to request the SOC 2 report.

## Sources

Anthropic's article is the primary source: "Removing a fraud prevention test
from Claude". Its reported address, which we could not open, is
<https://support.claude.com/en/articles/19289096-removing-a-fraud-prevention-test-from-claude>.

1. [The Hacker News](https://thehackernews.com/2026/12/anthropic-removes-hidden-claude-desktop.html)
2. [Yahoo Finance](https://ca.finance.yahoo.com/news/anthropic-axes-claude-desktop-fraud-prevention-test-amid-privacy-criticism-175927406.html) and [ANI](https://www.aninews.in/news/business/anthropic-withdraws-claude-fraud-prevention-test-amid-privacy-concerns-says-data-will-be-deleted20261229111151/)
3. [The Factum](https://thefactum.ai/articles/63873e74-8c64-41e8-9eae-888210345471)
4. [Digital Trends](https://www.digitaltrends.com/computing/anthropic-pulls-the-plug-on-claudes-system-checks/)
5. [yoDEV](https://www.yodev.dev/t/que-es-umber-finch-que-datos-recogio-claude-desktop-y-que-version-lo-elimina-yodev-tested/6472)
6. [How2Shout](https://news.how2shout.com/claude-desktop-umber-finch-removed/)
7. [Medium: Chinmay Shringi](https://medium.com/@chinmayshringi4/claude-desktop-device-check-umber-finch-is-gone-from-builds-19-39161-8-and-20-3155-2-01a2444a0aef)
8. [Security Affairs](https://securityaffairs.com/206760/ai/claude-desktop-secretly-collected-136-device-data-fields-researchers-find.html), [Security Online](https://securityonline.info/claude-desktop-device-check-umber-finch/) and [TechBytes](https://techbytes.app/posts/claude-desktop-for-windows-device-checks-an-analysis-of-umber/)
9. [Android Authority](https://www.androidauthority.com/claude-desktop-hidden-device-scanner-removed-3750308/)
10. [Objective-See](https://objective-see.org/blog/blog_0x8B.html)
11. [Tom's Hardware](https://www.tomshardware.com/tech-industry/artificial-intelligence/anthropic-disables-hidden-claude-desktop-device-inspection-test-following-spyware-accusations-umber-finch-component-could-tally-keypresses-check-open-ports-and-scan-hardware-to-detect-misuse)

The search summaries combined several pages at once, so a citation may point
to the wrong page in its group. Corrections are welcome.
