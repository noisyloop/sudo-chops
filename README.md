# sudo-chops

Community research on "Umber Finch", an undisclosed device check that shipped
in Claude Desktop in December 2026, and the options for removing it.

This repo is for anyone who wants help, and for researchers who want to check
or correct the findings. It is independent and not affiliated with Anthropic.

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
| See the evidence and open questions | [docs/FINDINGS.md](docs/FINDINGS.md) |

If your work or school manages the device, ask its IT team first.

## Contributing

Corrections and independent tests are welcome. Please include:

- the operating system, app version and channel
- where the app was downloaded from, and its SHA-256 hash if you have it
- what you ran and what you saw
- whether you saw it yourself or are citing someone else

Don't post tokens, settings files, device identifiers or unredacted logs, and
don't upload copies of the app or its code.

To test the phone app checker: `python3 -m unittest discover tests`

## License

Public domain. See [LICENSE](LICENSE).
