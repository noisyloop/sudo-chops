#!/usr/bin/env python3
"""Check the Claude app on a connected Android phone for reported names.

    python3 check_android_phone.py
    python3 check_android_phone.py --compare claude-check-1.2.3/report.json

Reads the app's version, copies its app files to a new folder on this
computer, checks who signed them, searches them, and saves a report without
device identifiers. It changes nothing in the app and doesn't read chats.

Needs Python 3.8+ and adb. apksigner is optional. Use only on your own phone.

A name match does not prove a check ran. No match does not prove the app has
no device check.

Exit codes: 0 not found, 1 found, 2 couldn't tell or couldn't finish.
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_mobile_app as checker  # noqa: E402

PACKAGE = "com.anthropic.claude"
FOUND, NOT_FOUND, UNKNOWN = checker.FOUND, checker.NOT_FOUND, checker.UNKNOWN


class Stop(Exception):
    """A problem to explain to the user in plain words."""


def run(command, timeout=60):
    try:
        return subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, timeout=timeout,
                              encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        raise Stop("The phone or a tool took too long to answer. Unlock the phone and try again.")
    except OSError as error:
        raise Stop(f"Couldn't run {os.path.basename(command[0])}: {error}")


def find_phone(adb):
    result = run([adb, "devices"])
    if result.returncode:
        raise Stop("adb couldn't look for phones: " + result.stderr.strip()[:200])
    states = [line.split("\t")[1].strip() for line in result.stdout.splitlines() if "\t" in line]
    if not states:
        raise Stop("No phone found. Connect it by USB, unlock it and turn on USB debugging.")
    if len(states) > 1:
        raise Stop("More than one device is connected. Leave only the phone you want to check.")
    if states[0] == "unauthorized":
        raise Stop("The phone hasn't allowed this computer. Unlock it and accept the prompt.")
    if states[0] != "device":
        raise Stop(f"The phone isn't ready ({states[0]}). Reconnect it and try again.")


def app_paths(adb, package):
    result = run([adb, "shell", "pm", "path", package])
    paths = [line.strip()[len("package:"):] for line in result.stdout.splitlines()
             if line.startswith("package:")]
    if not paths:
        if result.stderr.strip():
            raise Stop("Couldn't ask the phone about the app: " + result.stderr.strip()[:200])
        raise Stop(f"{package} isn't installed in the phone's main profile.")
    names = [path.rsplit("/", 1)[-1] for path in paths]
    for path, name in zip(paths, names):
        if not path.startswith("/") or not re.fullmatch(r"\w[\w.\-]*\.apk", name, re.A):
            raise Stop("The phone gave an unexpected app file name, so nothing was copied.")
    if len(set(names)) != len(names):
        raise Stop("The phone listed two app files with the same name, so nothing was copied.")
    return dict(zip(names, paths))


def app_version(adb, package):
    text = run([adb, "shell", "dumpsys", "package", package]).stdout
    name = re.search(r"^\s*versionName=(\S+)", text, re.M)
    code = re.search(r"\bversionCode=(\d+)", text)
    return (name.group(1) if name else "unknown", code.group(1) if code else "unknown")


def signer(apksigner, path):
    """Certificate fingerprints, or None if they couldn't be checked."""
    if not apksigner:
        return None
    result = run([apksigner, "verify", "--print-certs", path], timeout=180)
    if result.returncode:
        return None
    found = re.findall(r"^Signer .*certificate SHA-256 digest: ([0-9a-f]{64})\s*$",
                       result.stdout, re.M)
    return sorted(set(found)) or None


def examine(folder, names, apksigner):
    """Search every file, and describe them without revealing phone settings."""
    files, matches, problems, standard, signers = [], [], [], set(), []
    reports = {name: checker.check(os.path.join(folder, name)) for name in names}
    has_code = any(report.dex for report in reports.values())
    config = 0
    for name in sorted(names, key=lambda n: (n != "base.apk", n)):
        report = reports[name]
        # Names such as "split_config.fr.apk" reveal the phone's language.
        private = "config." in name
        config += private
        label = f"settings part {config}" if private else name
        if not private:
            files.append({"name": label, "sha256": report.info[0].split(": ")[1]
                          if report.info else "unknown"})
        matches += [{"name": n, "where": f"{label} > {w}"} for n, w in sorted(report.matches)]
        for problem in report.problems:
            # Parts that hold only pictures or text are normal if others have code.
            if problem != checker.NO_CODE or not has_code:
                problems.append(f"{label}: {problem.replace(folder, '')}")
        standard |= report.standard
        signers.append(signer(apksigner, os.path.join(folder, name)))
    if None in signers:
        signed = None
    else:
        signed = signers[0] if all(s == signers[0] for s in signers) else "files don't match"
    return {
        "result": FOUND if matches else UNKNOWN if problems else NOT_FOUND,
        "names": {name: FOUND if any(m["name"] == name for m in matches)
                  else UNKNOWN if problems else NOT_FOUND for name in checker.REPORTED},
        "matches": matches,
        "not_fully_searched": problems,
        "ordinary_services": sorted(standard),
        "signer_sha256": signed,
        "files": files,
        "settings_parts_not_listed": config,
    }


def load_report(path):
    try:
        with open(path, encoding="utf-8") as handle:
            old = json.load(handle)
        if not all(isinstance(old[key], str) for key in ("package", "version")):
            raise ValueError
        if not isinstance(old["names"], dict) or "signer_sha256" not in old:
            raise ValueError
        return old
    except (OSError, ValueError, KeyError, TypeError):
        raise Stop("Couldn't read the earlier report. Use a report.json made by this tool.")


def compare(old, new):
    lines = [f"Version: {old['version']} -> {new['version']}"]
    if not old["signer_sha256"] or not new["signer_sha256"]:
        lines.append("Signer: couldn't compare")
    elif old["signer_sha256"] == new["signer_sha256"]:
        lines.append("Signer: same as before")
    else:
        lines.append("Signer: DIFFERENT. Don't trust this copy until you know why")
    for name, now in new["names"].items():
        lines.append(f"{name}: {old['names'].get(name, 'not checked')} -> {now}")
    return lines


def show(report, comparison):
    say = lambda text: print(checker._printable(text))  # noqa: E731
    print()
    say(f"App: {report['package']} {report['version']} (code {report['version_code']})")
    say(f"Result: {report['result']}")
    for name, state in report["names"].items():
        say(f"  {name}: {state}")
    signed = report["signer_sha256"]
    say("Signer: " + (", ".join(signed) if isinstance(signed, list)
                      else signed or "couldn't check (is apksigner installed?)"))
    for title, key in (("Not fully searched:", "not_fully_searched"),):
        if report[key]:
            checker._list(title, report[key])
    if report["matches"]:
        checker._list("Names found:", [f"{m['name']} in {m['where']}" for m in report["matches"]])
    if comparison:
        print("\nCompared with the earlier report")
        for line in comparison:
            say("  " + line)
    print("\nFound doesn't prove a check ran. Not found doesn't prove there isn't one.")


def check_phone(options):
    if not re.fullmatch(r"[A-Za-z]\w*(\.[A-Za-z]\w*)+", options.package, re.A):
        raise Stop("That isn't a valid Android package name.")
    adb = shutil.which("adb")
    if not adb:
        raise Stop("adb isn't installed. On Ubuntu or Debian: sudo apt install adb")
    old = load_report(options.compare) if options.compare else None
    if old and old["package"] != options.package:
        raise Stop("The earlier report is for a different app.")

    find_phone(adb)
    paths = app_paths(adb, options.package)
    version, code = app_version(adb, options.package)
    folder = options.output or "claude-check-" + (re.sub(r"[^\w.\-]", "_", version, flags=re.A))
    try:
        os.mkdir(folder, 0o700)
    except FileExistsError:
        raise Stop(f"The folder {folder} already exists. Choose another with --output.")
    except OSError as error:
        raise Stop(f"Couldn't create the folder {folder}: {error}")

    print(f"Copying {len(paths)} app file(s) to {folder} ...")
    for name, path in paths.items():
        target = os.path.join(folder, name)
        result = run([adb, "pull", path, target], timeout=600)
        if result.returncode or not os.path.isfile(target):
            raise Stop(f"Couldn't copy {name}. The folder {folder} is incomplete; "
                       "delete it before trying again.")
    if app_paths(adb, options.package) != paths:
        raise Stop(f"The app updated while it was being copied. Delete {folder} and try again.")

    print("Searching ...")
    report = {"report": "sudo-chops Android check", "format": 1,
              "date": datetime.date.today().isoformat(), "package": options.package,
              "version": version, "version_code": code}
    report.update(examine(folder, list(paths), shutil.which("apksigner")))
    saved = os.path.join(folder, "report.json")
    with open(saved, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    show(report, compare(old, report) if old else None)
    print(f"\nReport saved: {saved}\nRead it before sharing. Don't share the .apk files."
          "\nYou can turn off USB debugging now.")
    return {NOT_FOUND: 0, FOUND: 1}.get(report["result"], 2)


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--compare", metavar="REPORT", help="an earlier report.json")
    parser.add_argument("--output", metavar="FOLDER", help="new folder for the copies and report")
    parser.add_argument("--package", default=PACKAGE, help=f"app to check (default {PACKAGE})")
    try:
        return check_phone(parser.parse_args(arguments))
    except Stop as problem:
        print("Stopped: " + checker._printable(problem), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
