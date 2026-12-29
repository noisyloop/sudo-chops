# Advanced iOS research access

**For security researchers, on a device you own and can wipe. Not for ordinary
users.** If you just want to be rid of the Claude app, don't read this:
[use claude.ai in a browser](BROWSER.md) instead. Nothing here is needed for
that, and none of it removes the device-check code or shows whether it ran.

This repo is independent and not affiliated with Anthropic. We don't host,
endorse or support any of the tools below.

## Why a researcher might want this

Our other iPhone tools can't read the app's **code**, because App Store apps are
encrypted (see [IPHONE.md](IPHONE.md)). The only way to search the real code is
to get a **decrypted copy of the app binary**, and that needs deeper access to
the device than Apple normally allows.

With a decrypted `Payload/.../Claude` binary from a research device, our existing
checker works on it directly:

```sh
python3 tools/check_mobile_app.py Claude     # the decrypted Mach-O binary
```

That still only searches for the reported names. A match isn't proof the check
ran; no match isn't proof it's absent.

## Read the risks first

- This **defeats the phone's security**. Verified boot, app sandboxing and
  exploit protections are what the device check debate is partly about; turning
  them off to study it is a real trade-off.
- It can **brick the phone**, voids warranties, and may breach terms of service.
  Laws differ by country.
- **Never use a research phone for daily life** — no banking, no personal
  accounts, no SIM you rely on. Wipe it when done.
- Tools in this space are a frequent target for **fake downloads and malware**.
  Use only the official project pages, and verify what you download.
- A jailbroken device is **easier for any app to inspect**, so don't draw
  conclusions about "normal" behaviour from one.

## What actually exists (verified 29 December 2026)

Confirmed against each project's own pages. Support ranges move, so check the
official source before relying on them.

| Tool | What it really is | Scope | Official source |
|---|---|---|---|
| [Dopamine](https://github.com/opa334/Dopamine) | Rootless semi-untethered **jailbreak** (opa334) | iOS 15.0-16.5.1 (arm64e); 15.0-15.8.6 / 16.0-16.6.1 (arm64). Later versions reach some iOS 16.7-18 via the DarkSword/ClearSword kernel exploit on certain chips | github.com/opa334/Dopamine |
| [palera1n](https://github.com/palera1n/palera1n) | Tethered / semi-tethered **jailbreak** using the checkm8 bootrom bug | A8-A11 devices (and T2 Macs), iOS 15 through 18.x. Rootless or rootful via a flag | palera.in |

**TrollStore** (opa334) is **not a jailbreak.** It installs IPAs permanently
using a CoreTrust/AMFI signing bug, without touching the kernel. It's useful for
running your own decryption or inspection app, but gives less access than a
jailbreak. It covers iOS 14.0 beta 2 - 16.6.1, 16.7 RC and 17.0 only; Apple
fixed the bug in 17.0.1.
[Official source](https://github.com/opa334/TrollStore).

## Names to be careful with

You may see these mentioned. Here's what they actually are, so you don't chase
the wrong thing or a fake:

- **DarkSword** is a **kernel exploit** (CVE-2025-43520), not a tool you install.
  It's an *option inside* Dopamine 2.5+. It was patched around iOS 26.1-26.3.
  Dopamine 3.0's successor to it is called ClearSword.
- **Calif.io** is a **security research firm**, not a download. It demonstrated a
  reboot-persistent iOS 27.0.1 jailbreak at the Hexacon conference, but has said
  it won't release an end-user tool. (Of note here: Apple's iOS 27 security notes
  credit Calif.io "in collaboration with Claude and Anthropic Research" for two
  bugs.) Treat any "Calif.io jailbreak download" as fake.
- **Amethyst**: we **could not verify** a current iOS tool by this name. We're
  leaving it out rather than point you at something unconfirmed. If you mean a
  specific project, send the link and we'll check it.
- **Liter8** (sometimes written "Usbliter8"): a single GitHub repo describing a
  tethered iOS 27 jailbreak. We **could not verify** it beyond that one listing.
  Treat it as experimental and unproven, and read the code before running it.

## If you do get a decrypted binary

1. Copy it to your computer. Don't run study tools on the phone itself.
2. Run `tools/check_mobile_app.py` on the binary, and the usual
   [forensic tools](TOOLS.md) (`strings`, a disassembler) on a copy.
3. Please **report what you find** so others don't have to repeat it: the iOS
   version, device, how you got the binary, and the result. Don't upload the
   binary itself (it's Anthropic's code) or anything containing your own data.

See [CONTRIBUTING-style notes in the README](../README.md#contributing).
