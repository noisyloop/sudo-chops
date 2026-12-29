# Check an iPhone or iPad

Two small tools help you look at the Claude app on an iPhone. **Neither can
remove code, or tell you whether a device check ran.** iPhone apps can't look
inside each other, and App Store code is normally encrypted.

**Testing status:** tested with made-up reports and a stand-in for a phone.
Not yet tried with a real iPhone, a real exported report or a-Shell.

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

## If something goes wrong

Both tools assume the app is called `com.anthropic.claude`. If they can't find
it, use `--app` with the right name. If you report a problem, send the error
message, not your exported report.

## Want certainty now?

[Use Claude without the app](BROWSER.md).
