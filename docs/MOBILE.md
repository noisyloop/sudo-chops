# Phones and tablets: research and options

Last updated: 29 December 2026. **Work in progress.** Compiled from search
summaries; the full pages were not opened and no real phone or app was tested.

## Is there a fix?

**Not one you can apply yourself.** iOS and Android stop one app from changing
another, so no ordinary app or forensic tool can remove code from the Claude
app. Modified copies and rooting or jailbreaking create bigger risks.

What you can do:

1. Install official updates. Anthropic is reported to have said the code is
   off and that updates will remove it. [1] We found no fixed version number.
2. Or [delete the app and use claude.ai in a browser](BROWSER.md).

Neither erases data already sent.

## What has been reported

These come from independent analyses, not from Anthropic, and we haven't
confirmed them.

| | Android | iPhone/iPad |
|---|---|---|
| Version studied | 1.261218.19 | 1.261123.51 |
| Method | Reading the app's code, no live traffic | Reading the App Store app file |
| Reported features | Android ID, VPN/proxy status, signs of rooting, emulation or debugging, an encrypted `device_check_token` component, Play Integrity | Apple's App Attest and DeviceCheck |

- Reports disagree on whether the Android ID is sent raw or hashed. [2][3]
- Play Integrity, App Attest and DeviceCheck are standard Google and Apple
  services that many apps use. Finding them is **not** proof of the
  disputed test.
- DeviceCheck is reported to store two bits per device. App Attest keys are
  reported not to survive uninstalling, though a separate Apple risk metric
  can. [3]

## Tools researchers can use

These tools can **look**, not **fix**. Use them only on your own device, or
with its owner's permission.

| Tool | Runs on | Useful for | Limits |
|---|---|---|---|
| `adb` | Linux, Mac, Windows | App version, copying the installed app file | Needs USB debugging; turn it off afterwards |
| jadx, apktool | Linux, Mac, Windows | Reading Android app code | Shows what code could do, not what ran |
| App Privacy Report | iPhone/iPad, iOS 15.2+ | Which domains an app contacted; can be exported [4] | Only records after you turn it on; doesn't show what was sent |
| AndroidQF + MVT | Linux and others | Looking for signs of spyware compromise [5] | **Wrong tool for this question.** Not designed to detect this code |

The `adb`, jadx and apktool rows are from general knowledge, not sources
checked for this page. iPhone app files are normally encrypted, so reading
their code is much harder.

**Privacy warning:** AndroidQF output, phone backups and privacy reports can
hold very personal data. Never post them here.

## Check a copy of the app

[`tools/check_mobile_app.py`](../tools/check_mobile_app.py) searches a copied
app file for the reported names `umber-finch` and `device_check_token`. It
doesn't change or run the app, uses no network, and needs only Python 3.8+.
**It finds names; it doesn't remove anything.**

**Testing status:** tested on small fake app files only, not a real Claude app.
The `adb` steps are also untested.

```sh
# One file, or an older and newer version to compare
python3 tools/check_mobile_app.py base.apk
python3 tools/check_mobile_app.py old-base.apk new-base.apk
```

| Result | Meaning |
|---|---|
| **FOUND** | A reported name is in the file. It doesn't prove a check ran |
| **NOT FOUND** | All the files were read and no name matched. It could still be renamed, encrypted or downloaded later |
| **COULDN'T TELL** | Some of the app couldn't be read, so don't draw a conclusion |

On iPhone, `device_check_token` could also be ordinary use of Apple's
DeviceCheck service, so treat that match as a clue only.

### Getting the Android file

Use your own phone. Turn on USB debugging, and turn it off again afterwards.
The package name `com.anthropic.claude` is an assumption, which the first
command checks.

```sh
# Confirm the package name, then note the version
adb shell pm list packages | grep -i anthropic
adb shell dumpsys package com.anthropic.claude | grep versionName

# List the app's files, then copy each one shown
adb shell pm path com.anthropic.claude
adb pull /path/shown/above/base.apk
```

Check `base.apk` first, as it normally holds the main code. The others may be
"splits" without code, which give COULDN'T TELL.

### iPhone: expect "couldn't tell"

App Store apps are normally encrypted, and iPhones don't offer a simple way to
copy one out. If you lawfully have an `.ipa` file, the checker reads its
version and searches the unencrypted parts. When the main code is encrypted
and nothing matches, it says COULDN'T TELL. It doesn't break the encryption,
and we don't recommend jailbreaking or downloading unofficial copies.

For most people, [App Privacy Report](https://support.apple.com/102188) is more
practical. Turn it on in **Settings > Privacy & Security > App Privacy
Report**. It shows which domains the app contacts from then on, but not what it
sent, so it can't confirm or rule out a device check.

## Could Rattle provide a fix?

[Rattle](https://thenewstack.io/anthropic-rattle-verified-language/) is an
experimental, Rust-like language Anthropic is reported to have released in
December 2026. It lets programmers prove that code meets a written
specification.

**It can't fix the phone apps.** The barrier is the phone's app isolation, not
the language. Being low level doesn't get around that. In addition:

- Its [official README](https://github.com/anthropics/rattle/blob/main/rattle/README.md)
  reportedly says it supports only x86-64 Linux. Phones mostly use ARM chips.
- It is reported to be an unmaintained research preview with no security
  audit, and part of its compiler is unverified. [6]

The checker above is written in Python instead, so more people can read and run
it. A Rattle version could prove parts of the search are correct, but it still
couldn't remove anything or prove an app has no device checks.

## Help wanted

- The first iOS and Android versions without the code
- Checker results from a real app, with its version and SHA-256 hash
- App Privacy Report domain lists, with personal details removed
- Independent confirmation of the reported features

## Sources

1. [The Hacker News](https://thehackernews.com/2026/12/anthropic-removes-hidden-claude-desktop.html) and [Clash Report](https://clashreport.com/world/articles/anthropic-admits-claude-ios-and-android-apps-also-contained-device-check-code-2py433ifgi)
2. [LiteLoaderCC report](https://github.com/LiteLoaderCC/claude-risk-control-report)
3. [love98ooo telemetry audit](https://github.com/love98ooo/claude-telemetry-audit) and its [iOS audit](https://github.com/love98ooo/claude-telemetry-audit/pull/1)
4. [Apple: Inspecting app activity data](https://developer.apple.com/documentation/network/inspecting-app-activity-data.md) and [About App Privacy Report](https://support.apple.com/102188)
5. [MVT documentation](https://docs.mvt.re/en/latest/android/methodology/) and [AndroidQF](https://github.com/mvt-project/androidqf)
6. [The New Stack](https://thenewstack.io/anthropic-rattle-verified-language/) and [DevOps.com](https://devops.com/anthropic-releases-rattle-a-rust-like-language-that-proves-code-correct-down-to-the-machine)

The search summaries didn't always say which page a detail came from, so check
the original before citing it.
