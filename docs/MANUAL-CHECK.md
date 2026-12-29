# Check and fix it yourself

These check commands only read files, and download nothing. On a work or school
device, ask IT first.

**Testing status:** the Linux search was tested on a fake app archive, not a
real Claude install. The Mac and Windows commands have **not been tested**.
Please report what works.

## How to read the result

Each section runs two searches. The second looks for `package.json`, which
should be in the app, to prove the search works.

| `umber-finch` search | `package.json` search | Meaning |
|---|---|---|
| Lists a file | Lists a file | **Found** in that copy |
| Lists nothing | Lists a file | **Not found** in that copy |
| Lists nothing | Lists nothing, or errors | **Couldn't tell** |

"Found" doesn't prove the check ran. "Not found" doesn't prove an earlier
version never had it, or that the same code isn't there under another name.

## Mac

If Claude isn't in Applications, change the path.

```sh
# Version
defaults read /Applications/Claude.app/Contents/Info CFBundleShortVersionString

# Search
grep -rlai "umber-finch" /Applications/Claude.app

# Prove the search works
grep -rlai "package.json" /Applications/Claude.app
```

## Windows (PowerShell)

This looks in two likely install locations. It can take a few minutes.

```powershell
# Find installed copies
$places = @("$env:LOCALAPPDATA\AnthropicClaude")
$places += (Get-AppxPackage *Claude*).InstallLocation
$places = $places | Where-Object { $_ -and (Test-Path $_) }
$places

# Versions
Get-AppxPackage *Claude* | Select-Object Name, Version
Get-ChildItem $places -Recurse -Filter claude.exe |
  ForEach-Object { "$($_.FullName)  $($_.VersionInfo.ProductVersion)" }

# Search
$files = Get-ChildItem $places -Recurse -Filter app.asar
$files | Where-Object { Select-String -LiteralPath $_.FullName -SimpleMatch "umber-finch" -Quiet } |
  Select-Object FullName

# Prove the search works
$files | Where-Object { Select-String -LiteralPath $_.FullName -SimpleMatch "package.json" -Quiet } |
  Select-Object FullName
```

If `$places` prints nothing, stop: Claude wasn't found in those locations, so
the answer is "couldn't tell". Several `app-...` folders can mean older
versions were left behind by updates.

## Linux (apt)

This assumes the package is called `claude-desktop`. The first command shows
the real name; change the others if yours differs.

```sh
# Name and version
dpkg -l | grep -i claude

# Search
dpkg -L claude-desktop | tr '\n' '\0' | xargs -0 grep -lais -d skip "umber-finch"

# Prove the search works
dpkg -L claude-desktop | tr '\n' '\0' | xargs -0 grep -lais -d skip "package.json"
```

## Fix options

Don't edit or delete files inside the app; that can break it or its updates.
Avoid third-party "removal tools".

**Back up first.** Copy Claude's settings folder somewhere private. It may
contain passwords or tokens, so don't share or upload it.

| Option | How | What it doesn't do |
|---|---|---|
| Update | **Windows/Mac:** use the app's updater, or Anthropic's installer from claude.ai. Fully quit and reopen. **Linux:** `sudo apt update`, then `sudo apt install --only-upgrade claude-desktop` | Erase data already sent |
| Uninstall | Use your system's normal uninstall, then use claude.ai in a browser | Erase data already sent, or necessarily remove your settings |
| Do nothing | Anthropic says the test is off | Remove the code from an old version |

After updating, run the check again. Compare your version with the
[fixed versions](../README.md#the-short-version) for your channel.

## Phones and tablets

You can't usefully inspect these apps on the device itself. Don't jailbreak,
root or install modified apps to try. Researchers can see [MOBILE.md](MOBILE.md).

As of 29 December 2026, similar code is reported as switched off but still
present, and we found no fixed version number. You can:

- keep the app, and install updates from the App Store or Google Play, or
- [delete the app and use claude.ai in a browser](BROWSER.md).
