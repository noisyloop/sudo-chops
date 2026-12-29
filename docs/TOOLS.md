# Phone forensic tools

Last updated: 29 December 2026.

These tools help you **look** at the Claude phone app. None can remove code
from it. We found no ready-made tool for this specific check, so these are
general tools that can help answer parts of the question.

Use them only on your own phone, or with the owner's permission. On a work or
school phone, ask IT first.

## Which one should I use?

| I want to know... | Android | iPhone/iPad |
|---|---|---|
| Is a reported name in the app? | [Our combined check](#our-combined-android-check) | Our checker, but expect "couldn't tell" |
| Which version do I have? | `adb` | [Our version check](IPHONE.md#2-check-the-apps-version) |
| Which servers does it contact? | PCAPdroid | App Privacy Report, with [our reader](IPHONE.md#1-see-where-claude-connects) |
| Is my copy signed by the same developer as another? | `apksigner` | Not covered |
| What did the app save on the phone? | Not covered | [Our backup check](IPHONE.md#3-for-researchers-search-a-backup) |
| What could the code do? | jadx, apktool | Very limited unless you have a decrypted binary ([researchers](RESEARCH-IOS.md)) |
| What exactly did it send about me? | No simple tool | No simple tool |

**Not technical?** App Privacy Report (iPhone) and PCAPdroid (Android) work on
the phone itself. Or skip the detective work and
[use Claude without the app](BROWSER.md).

## Testing status

- **Tested here:** we ran it on real open-source Android apps from the F-Droid
  project, on Ubuntu 24.04.
- **Installs:** it installs and starts, but we had no phone to connect.
- **Not tested:** described from its documentation or articles.

Nothing has been tested on the Claude app itself.

## Tools for a Linux computer

Ubuntu and Debian users can install these from the standard library:

```sh
sudo apt install adb aapt apksigner apktool yara ideviceinstaller libimobiledevice-utils
```

On Arch, use `sudo pacman -S android-tools` for `adb`, and see the
[iPhone tools for Arch](IPHONE.md#arch-linux). `apksigner` comes with Android's
SDK build tools; our Android check works without it, but can't check the signer.

| Tool | Phone | What it does | Status |
|---|---|---|---|
| [adb](https://developer.android.com/studio/releases/platform-tools) | Android | Shows the app version and copies the app file to your computer | Installs |
| `aapt` | Android | Shows a copied app's name, version and permissions | Tested here |
| `apksigner` | Android | Shows who signed a copied app | Tested here |
| [apktool](https://ibotpeaches.github.io/Apktool/) | Android | Unpacks an app so its low-level code can be searched | Tested here |
| [YARA](https://virustotal.github.io/yara/) | Both | Searches files for patterns. See the warning below | Tested here |
| [jadx](https://github.com/skylot/jadx) | Android | Turns app code into more readable Java. Not every part converts | Not tested |
| [MobSF](https://github.com/MobSF/Mobile-Security-Framework-MobSF) | Both | Automatic security report on an app file. Can raise false alarms | Not tested |
| [ideviceinstaller](https://www.libimobiledevice.org/) | iPhone | Lists installed apps and versions | Installs |
| [iphone_backup_decrypt](https://github.com/jsharkey13/iphone_backup_decrypt) | iPhone | Opens your own encrypted backup. Used by our backup check | Its code was tested on backups we made |
| [ifuse](https://github.com/libimobiledevice/ifuse) | iPhone | Shows files an app chooses to share | Not tested |
| [pymobiledevice3](https://github.com/doronz88/pymobiledevice3) | iPhone | Lists apps and reads device information | Not tested |

## Tools on the phone

| Tool | Phone | What it does | Limits |
|---|---|---|---|
| [App Privacy Report](https://support.apple.com/102188) | iPhone | Shows which domains apps contact. Built in | Starts only when you turn it on. Doesn't show what was sent |
| [PCAPdroid](https://github.com/emanuele-f/PCAPdroid) | Android | Shows an app's connections, without rooting | Uses Android's VPN slot, so the app may see a VPN. Contents are normally encrypted |
| [Exodus Privacy](https://exodus-privacy.eu.org/en/page/what) | Android | Lists known advertising trackers and permissions | Looks for known trackers, so it may not notice this check |

We haven't tested these. **Seeing a connection to Anthropic is normal**: the
app needs it to work, so it isn't evidence of a device check.

## Tools that answer a different question

[MVT](https://docs.mvt.re/en/latest/) and
[AndroidQF](https://github.com/mvt-project/androidqf) look for signs that a
phone was compromised by spyware. They're respected tools, but a clean result
says **nothing** about this check. If you think you're being targeted, contact
a digital security helpline.

## Commands

Replace `base.apk` with your copied file.
[How to copy it](MOBILE.md#getting-the-android-file).

```sh
# Name, version and permissions
aapt dump badging base.apk | grep -E "^package|^uses-permission"

# Who signed it. Compare with another copy you trust
apksigner verify --print-certs base.apk

# Unpack it, then search the readable code
apktool d -r -o unpacked base.apk
grep -rnE "device_check_token|umber.?finch" unpacked

# iPhone: plug in, unlock and tap Trust
ideviceinstaller -l
```

Newer versions use `ideviceinstaller list` instead of `-l`. The number shown by
`-l` can be a build number, so [our version check](IPHONE.md#2-check-the-apps-version)
shows both.

**Commands to avoid**

- `ideviceinstaller` can also install and remove apps. Only use the list
  option.
- `idevicecrashreport` **moves** crash reports off the phone unless you add
  `--keep`.

### Warning: don't search an app file directly

App files are compressed. In our test, YARA found a name in an unpacked app but
**missed it** in the original `.apk`. A plain `grep` can miss it for the same
reason. Unpack first, or use our checker, which does it for you.

## Stay safe

- Download tools only from their official pages or your system's library.
- Don't root or jailbreak a phone you rely on, or install modified apps.
- Turn off USB debugging when you finish.
- Uploading files to an online scanner shares them. Keep phone backups, network
  captures and privacy reports private; they can hold very personal data.

## Our combined Android check

[`tools/check_android_phone.py`](../tools/check_android_phone.py) does the whole
Android check in one command, on top of `adb`, `apksigner` and our checker.
**It looks; it doesn't remove anything.** It's made for Linux.

**Testing status:** tested with a stand-in for a phone, plus the real
`apksigner` on a real open-source app. It has **not been run on a real phone or
the Claude app**.

1. Get this repo onto your computer and open a terminal in its folder.
2. Install the tools: `sudo apt install adb apksigner`
3. On the phone, turn on
   [USB debugging](https://developer.android.com/studio/debug/dev-options).
4. Connect it by USB, unlock it and accept the prompt.
5. Run:

```sh
python3 tools/check_android_phone.py
```

After an app update, compare with your earlier report:

```sh
python3 tools/check_android_phone.py --compare claude-check-OLDVERSION/report.json
```

It reads the version, copies the app files into a new `claude-check-...` folder,
checks who signed them, searches them and saves `report.json`. It doesn't
install, change or delete anything on the phone, or read your chats.

| Result | Meaning |
|---|---|
| **FOUND** | A reported name is in the app. It doesn't prove a check ran |
| **NOT FOUND** | Every file was read and no name matched. It could still be renamed, encrypted or downloaded later |
| **COULDN'T TELL** | Some of the app couldn't be read, so don't draw a conclusion |

**Sharing results:** `report.json` leaves out the phone's serial number and file
paths, and hides file names that reveal settings such as language. Read it
before you share it, and never share the `.apk` files.

**When you finish:** turn off USB debugging. If the signer is reported as
DIFFERENT from an earlier copy, don't trust the app until you know why.

It assumes the app is called `com.anthropic.claude`; use `--package` if that's
wrong. It checks the phone's main profile, so it may miss a copy in a work
profile. On iPhone, App Store encryption prevents the same search, but
[our iPhone tools](IPHONE.md) can show other useful clues.

## Sources

Tool descriptions come from the packages we installed and search summaries of
the linked pages. We read Apple's App Privacy Report page directly.
Other sources: [PCAPdroid limits](https://learn.secbyte.org/tools/pcapdroid),
[Exodus FAQ](https://exodus-privacy.eu.org/en/page/faq),
[mobile testing overview](https://www.vervali.com/blog/open-source-mobile-app-security-testing-mobsf-qark-and-the-mastg-toolchain-2026/).
