# sudo-chops

Community research on "Umber Finch", an undisclosed device check that shipped
in Claude Desktop in December 2026, and the options for removing it.

This repo is for anyone who wants help, and for researchers who want to check
or correct the findings. It is independent and not affiliated with Anthropic*.

## The short version

*As of 29 December 2026, according to press and researcher reports:*

- Claude Desktop contained a hidden check that collected details about some
  users' computers. Anthropic says it was a fraud-prevention test.
- Anthropic says the test is off for everyone and the code is gone from
  current desktop versions.
- Similar code in the iPhone and Android apps is reported as switched off but
  **not yet removed**.
- Updating removes the code. It does not erase data already sent. Anthropic
  says it is deleting that data.

| Desktop channel | First version reported without the code |
|---|---|
| Stable (default) | 20.3155.2 |
| Latest | 20.9373.0 |
| Staggered | 19.39161.8 |

Compare versions within the same channel only. A higher number from another
channel doesn't prove a copy is fixed.

## What to do

| I want to... | Go to |
|---|---|
| Check or fix my computer myself | [docs/MANUAL-CHECK.md](docs/MANUAL-CHECK.md) |
| Have an AI assistant walk me through it | [PROMPT.md](PROMPT.md) |
| Use Claude on my phone without the app | [docs/BROWSER.md](docs/BROWSER.md) |
| Check a copy of the phone app, or research it | [docs/MOBILE.md](docs/MOBILE.md) |
| Find iPhone and Android forensic tools | [docs/TOOLS.md](docs/TOOLS.md) |
| Check an iPhone or iPad | [docs/IPHONE.md](docs/IPHONE.md) |
| Move to GrapheneOS or LineageOS | [docs/SWITCHING.md](docs/SWITCHING.md) |
| Deal with this as an organization or IT | [docs/ORG.md](docs/ORG.md) |
| Study the app's code (security researchers) | [docs/RESEARCH-IOS.md](docs/RESEARCH-IOS.md) |
| See the evidence and open questions | [docs/FINDINGS.md](docs/FINDINGS.md) |
| Useful repos for learning iOS Reverse Engineering: https://github.com/GhidraEnjoyr/iOS-Reverse-Engineering 
https://github.com/AzozzALFiras/iOS-Research 
https://github.com/interplains/Zero-Breach-Toolkit
https://github.com/mvt-project/mvt


If your work or school manages the device, ask its IT team first.

## Checking a phone

No tool can remove the code from the official phone app; only an app update can.
Tools can help you look. **[docs/TOOLS.md](docs/TOOLS.md) is the full list of
iPhone and Android forensic tools**, with what each can and can't show.

| Phone | Easiest option | For researchers |
|---|---|---|
| Android | PCAPdroid shows which servers an app contacts | Connect it to a Linux computer and run [our combined check](docs/TOOLS.md#our-combined-android-check) |
| iPhone/iPad | App Privacy Report, built in, shows which domains an app contacts | [Our iPhone tools](docs/IPHONE.md) read that report, check the app version and search your own backup. They can't search the encrypted code |

```sh
# Check the Claude app on a connected Android phone (changes nothing in the app)
python3 tools/check_android_phone.py

# iPhone: summarise an exported App Privacy Report, or check the app version
python3 tools/read_privacy_report.py App_Privacy_Report.ndjson
python3 tools/check_iphone_version.py

# Or search an app file you've already copied
python3 tools/check_mobile_app.py base.apk
```

- A match doesn't prove a check ran, and no match doesn't prove there isn't one.
- Connections to Anthropic are normal and aren't evidence of a device check.
- These have **not yet been run on a real phone or the Claude app**. If you try
  them, please share the result, not the app files.

[docs/TOOLS.md](docs/TOOLS.md) compares the other tools and explains their limits.
Security researchers who can wipe a spare device can go further with a
decrypted app binary: see [docs/RESEARCH-IOS.md](docs/RESEARCH-IOS.md).

## All documentation

Every page in this repo, in one place:

- [PROMPT.md](PROMPT.md) — a guided, read-only-first prompt for an AI assistant
- [docs/MANUAL-CHECK.md](docs/MANUAL-CHECK.md) — check and fix your own computer (Mac, Windows, Linux)
- [docs/BROWSER.md](docs/BROWSER.md) — use Claude without the phone app
- [docs/MOBILE.md](docs/MOBILE.md) — phones and tablets: what's reported, and reading version numbers
- [docs/TOOLS.md](docs/TOOLS.md) — the full list of iPhone and Android forensic tools
- [docs/IPHONE.md](docs/IPHONE.md) — iPhone and iPad: privacy report, version check and backup search
- [docs/SWITCHING.md](docs/SWITCHING.md) — moving to GrapheneOS or LineageOS
- [docs/RESEARCH-IOS.md](docs/RESEARCH-IOS.md) — advanced iOS research access (researchers only)
- [docs/ORG.md](docs/ORG.md) — for organizations and IT, and how to request the SOC 2 report
- [docs/FINDINGS.md](docs/FINDINGS.md) — the evidence, open questions and sources

## Contributing

Corrections and independent tests are welcome. Please include:

- the operating system, app version and channel
- where the app was downloaded from, and its SHA-256 hash if you have it
- what you ran and what you saw
- whether you saw it yourself or are citing someone else

Don't post tokens, settings files, device identifiers or unredacted logs, and
don't upload copies of the app or its code.

To test the phone checkers: `python3 -m unittest discover tests`

## License

Public domain. See [LICENSE](LICENSE).
