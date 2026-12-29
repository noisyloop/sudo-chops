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
2. Or delete the app and use claude.ai in a browser.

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

## Android: check a copy of the app on Linux

This copies the app file to your computer and searches the copy. It changes
nothing in the app and doesn't touch your chats. The search was tested on a
fake app file only; the `adb` steps are **untested**. The package name
`com.anthropic.claude` is an assumption, which the first command checks.

```sh
# Confirm the package name, then the version
adb shell pm list packages | grep -i anthropic
adb shell dumpsys package com.anthropic.claude | grep versionName

# See the app's files, then copy the one ending in base.apk
adb shell pm path com.anthropic.claude
adb pull /path/shown/above/base.apk

# Search the code. It is compressed, so searching base.apk directly misses it.
unzip -p base.apk 'classes*.dex' | grep -aoiE "umber.?finch|device_check_token" | sort | uniq -c

# Prove the search works: this should be more than 0
unzip -p base.apk 'classes*.dex' | grep -aoF "Landroid/" | wc -l
```

A match means that name is in the app, not that the code ran. No match doesn't
prove the code is absent: it may be renamed, encrypted or in another file.

## Could Rattle provide a fix?

[Rattle](https://thenewstack.io/anthropic-rattle-verified-language/) is an
experimental, Rust-like language Anthropic is reported to have released in
December 2026. It lets programmers prove that code meets a written
specification.

**It can't fix the phone apps.** The barrier is the phone's app isolation, not
the language. Being low level doesn't get around that. In addition:

- Its machine model is reported to cover x86 and Linux processes. Phones
  mostly use ARM chips, and we found no evidence of iOS or Android support.
- It is reported to be an unmaintained research preview with no security
  audit, and part of its compiler is unverified. [6]

**Where it might help:** a small, read-only Linux checker that searches a
copied app file. The useful things to prove would be:

- it reports "found" exactly when the searched bytes contain the name
- it never reads outside the file's data
- it reports "couldn't tell" if the file can't be fully read

Even a proven checker only answers "is this name here?", not "is this app
free of device checks?".

**Status: no Rattle code has been written.** Next steps are to read the
official repository, confirm the supported platforms, and get the compiler
running, so that anything published here has been compiled and tested.

## Help wanted

- The first iOS and Android versions without the code
- Results from the Android commands above on a real app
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
