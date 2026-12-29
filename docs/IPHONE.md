# Check an iPhone or iPad

Three small tools help you look at the Claude app on an iPhone. **None can
remove code, or tell you whether a device check ran.** iPhone apps can't look
inside each other, and App Store code is normally encrypted.

**Testing status:** tested with made-up reports, a stand-in for a phone and small
encrypted backups we made ourselves. Not yet tried with a real iPhone, report or
backup, or in a-Shell.

On a work or school phone, ask IT first.

## 1. See where Claude connects

This reads Apple's own App Privacy Report. No computer is needed.

**Get the report**

1. Open **Settings > Privacy & Security > App Privacy Report** and turn it on.
2. Use Claude normally for a few days. It only records from when you turn it on.
3. Go back to that screen, tap the **Share** button and save the file.

**Read it on the iPhone**

1. Install [a-Shell](https://apps.apple.com/us/app/id1473805438), a free
   terminal app that includes Python. It isn't ours.
2. Save the report into the a-Shell folder in the Files app.
3. In a-Shell, download the script and run it, using your file's name:

```sh
curl -O https://raw.githubusercontent.com/noisyloop/sudo-chops/main/tools/read_privacy_report.py
python3 read_privacy_report.py App_Privacy_Report.ndjson
```

**Or read it on a computer**, from this repo's folder:

```sh
python3 tools/read_privacy_report.py App_Privacy_Report.ndjson

# See what changed between two reports
python3 tools/read_privacy_report.py --compare older.ndjson newer.ndjson
```

It lists the domains Claude contacted, and the phone features and data it used,
such as the camera. The script itself works offline and never names your other
apps.

**What it means**

- It shows where the app connected, **not what it sent**.
- Connections to Anthropic are normal. A device check could use the same
  servers as your chats, so you can't tell them apart here.
- Other domains aren't automatically suspicious. They may be sign-in, payment
  or links you opened.

**Keep the exported file private.** It covers all your apps, not just Claude.
Check the script's output too before sharing, as it can include links you
opened.

## 2. Check the app's version

This needs a Linux computer and a cable.

```sh
sudo apt install ideviceinstaller libimobiledevice-utils
python3 tools/check_iphone_version.py --save first.json
```

Unlock the phone and tap **Trust** when asked. After an app update:

```sh
python3 tools/check_iphone_version.py --compare first.json
```

It only asks for the app list and shows only Claude. As of 29 December 2026 we
found no fixed iPhone version named, so the number can't yet tell you whether
your copy is fixed. It will be useful once one is.

## 3. For researchers: search a backup

An encrypted iPhone backup holds data Claude saved on the phone. This looks for
the reported names in it.

**A backup doesn't contain the app's code**, and reportedly
[leaves out caches and temporary files](https://imazing.com/guides/ios-backupagent).
So finding nothing proves little.

**This is the most private option here.** An encrypted backup can hold messages,
saved passwords, Health data and your chats. Only do this on your own phone and
on a computer you trust, ideally one with an encrypted disk. Never share the
backup.

**Make the backup.** On a Mac or Windows PC, follow
[Apple's steps for an encrypted backup](https://support.apple.com/en-us/108353).
On Linux:

```sh
mkdir -p ~/iphone-backup
idevicebackup2 -i encryption on ~/iphone-backup
idevicebackup2 backup --full ~/iphone-backup
```

Keep the password safe. Turning on encryption is a setting on the phone, so it
stays on for later computer backups too.

**Install the library and run the check** from this repo's folder:

```sh
python3 -m venv ~/backup-check
~/backup-check/bin/pip install "iphone_backup_decrypt>=0.12.0"
~/backup-check/bin/python tools/check_iphone_backup.py ~/iphone-backup/DEVICE-FOLDER
```

`DEVICE-FOLDER` is the long-named folder containing `Manifest.db`. Unlocking can
take a minute or more.

| Result | Meaning |
|---|---|
| **FOUND**, in a file name | Claude saved something with a reported name. Worth a closer look, but not proof a check ran |
| **FOUND**, inside a file | May just be **your own chats** about this subject |
| **NOT FOUND** | No reported name in the saved data. The code could still be in the app |
| **COULDN'T TELL** | Some files couldn't be read |

It works offline, doesn't change the backup, and never shows file contents. Add
`--list` to see Claude's file names, but don't share that list.

Use version 0.10.0 or later of
[iphone_backup_decrypt](https://github.com/jsharkey13/iphone_backup_decrypt).
Older versions have a
[security problem](https://github.com/jsharkey13/iphone_backup_decrypt/security/advisories/GHSA-63p2-3674-32xw),
and our tool refuses to use them. If you install it from the Arch AUR instead,
check the version first.

**When you finish,** delete the backup if you don't need it.

### ifuse: a quick look at shared files

[ifuse](https://github.com/libimobiledevice/ifuse) shows an app's Documents
folder on a Linux computer, but only if the app allows it. Many don't, so an
error is normal. It can't show Claude's code.

```sh
mkdir -p ~/claude-docs
ifuse ~/claude-docs --documents com.anthropic.claude -o ro
ls ~/claude-docs
fusermount -u ~/claude-docs
```

These are the real files on your phone. `-o ro` asks for read-only access, but
still don't edit or delete anything. We haven't tested this on a phone.

## Reading the app's code (researchers only)

App Store apps are encrypted, so none of the tools above can search the Claude
app's code on a normal iPhone. Researchers with a device they can wipe can get a
decrypted binary and run our checker on it. This defeats the phone's security
and isn't for ordinary users: see [RESEARCH-IOS.md](RESEARCH-IOS.md).

## Arch Linux

```sh
sudo pacman -S usbmuxd libimobiledevice ideviceinstaller ifuse
```

If a package isn't found, search for it on
[archlinux.org/packages](https://archlinux.org/packages/). We tested on Ubuntu,
not Arch.

## If something goes wrong

All three tools assume the app is called `com.anthropic.claude`. If they can't find
it, use `--app` with the right name. If you report a problem, send the error
message, not your exported report or backup.

## Want certainty now?

[Use Claude without the app](BROWSER.md).
