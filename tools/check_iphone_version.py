#!/usr/bin/env python3
"""Show which version of Claude is on a connected iPhone or iPad.

    python3 check_iphone_version.py
    python3 check_iphone_version.py --save first.json
    python3 check_iphone_version.py --compare first.json

Only asks the phone for its app list. It changes nothing and can't search the
app's code. Needs Python 3.8+ and ideviceinstaller. Use only on your own phone.

Exit codes: 0 version shown, 2 couldn't check.
"""
import argparse
import datetime
import json
import plistlib
import shutil
import subprocess
import sys

APP = "com.anthropic.claude"


class Stop(Exception):
    """A problem to explain to the user in plain words."""


def clean(text, limit=200):
    return "".join(c if c.isprintable() else "?" for c in str(text)[:limit])


def run(command):
    try:
        return subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, timeout=120)
    except subprocess.TimeoutExpired:
        raise Stop("The phone took too long to answer. Unlock it and try again.")
    except OSError as error:
        raise Stop(f"Couldn't run {command[0]}: {error.strerror}")


def explain(message):
    lower = message.lower()
    if "no device found" in lower:
        return "No iPhone found. Connect it by cable, unlock it and tap Trust."
    if "lockdown" in lower or "pair" in lower or "password" in lower:
        return "The iPhone hasn't allowed this computer. Unlock it, tap Trust and try again."
    return "Couldn't read the app list: " + (clean(message.strip()) or "no reason given")


def installed(app):
    tool = shutil.which("ideviceinstaller")
    if not tool:
        raise Stop("ideviceinstaller isn't installed. On Ubuntu or Debian: "
                   "sudo apt install ideviceinstaller libimobiledevice-utils")
    lister = shutil.which("idevice_id")
    if lister:
        listed = run([lister, "-l"])
        if not listed.returncode and len(set(listed.stdout.split())) > 1:
            raise Stop("More than one device is connected. Leave only the one you want to check.")
    # The options changed between versions of ideviceinstaller.
    usage = run([tool, "--help"])
    old_style = b"--list-apps" in usage.stdout + usage.stderr
    command = ["-l", "-o", "xml"] if old_style else ["list", "--xml", "-b", app]
    result = run([tool] + command)
    if result.returncode:
        raise Stop(explain(result.stderr.decode("utf-8", "replace")
                           or result.stdout.decode("utf-8", "replace")))
    try:
        apps = plistlib.loads(result.stdout[result.stdout.index(b"<?xml"):])
        found = [a for a in apps if a.get("CFBundleIdentifier") == app]
    except Exception:
        raise Stop("Couldn't understand the app list from ideviceinstaller.")
    if not found:
        raise Stop(f"{app} isn't in the phone's app list. If Claude is installed, "
                   "its name may differ; see --app.")
    return {"app": app, "version": str(found[0].get("CFBundleShortVersionString", "unknown")),
            "build": str(found[0].get("CFBundleVersion", "unknown"))}


def load(path, app):
    try:
        with open(path, encoding="utf-8") as handle:
            old = json.load(handle)
        if old["app"] != app or not all(isinstance(old[k], str) for k in ("version", "build")):
            raise ValueError
        return old
    except (OSError, ValueError, KeyError, TypeError):
        raise Stop("Couldn't use the earlier file. It must be one saved by this tool "
                   "for the same app.")


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--save", metavar="FILE", help="save the result to a new file")
    parser.add_argument("--compare", metavar="FILE", help="a file saved earlier")
    parser.add_argument("--app", default=APP, help=f"app to check (default {APP})")
    options = parser.parse_args(arguments)
    try:
        old = load(options.compare, options.app) if options.compare else None
        now = installed(options.app)
        print(f"{clean(now['app'])} version {clean(now['version'])} (build {clean(now['build'])})")
        if old:
            same = (old["version"], old["build"]) == (now["version"], now["build"])
            print("Same version as before." if same else
                  f"Changed from {clean(old['version'])} (build {clean(old['build'])}).")
        if options.save:
            now["date"] = datetime.date.today().isoformat()
            try:
                with open(options.save, "x", encoding="utf-8") as handle:
                    json.dump(now, handle, indent=2)
                    handle.write("\n")
            except FileExistsError:
                raise Stop(f"{options.save} already exists. Choose another name.")
            except OSError as error:
                raise Stop(f"Couldn't save the file: {error.strerror}")
            print(f"Saved: {options.save}")
    except Stop as problem:
        print(f"Stopped: {problem}", file=sys.stderr)
        return 2
    print("A version number alone doesn't show whether the device-check code is present."
          "\nSee docs/MOBILE.md for whether a fixed version has been named.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
