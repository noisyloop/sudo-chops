#!/usr/bin/env python3
"""Search a COPY of a phone app file for reported device-check names.

    python3 check_mobile_app.py app.apk
    python3 check_mobile_app.py old.ipa new.ipa

Reads .apk, .xapk, .apks, .apkm and .ipa files. It never changes or runs the
app, uses no network and needs only Python 3.8 or later.

A name match does not prove a check ran. No match does not prove the app has
no device check: names can be changed, encrypted or downloaded later.

Exit codes: 0 not found, 1 found, 2 couldn't tell. With several files, the
code is 2 if any couldn't be judged, otherwise 1 if any matched.
"""
import hashlib
import io
import plistlib
import re
import struct
import sys
import zipfile

FOUND, NOT_FOUND, UNKNOWN = "FOUND", "NOT FOUND", "COULDN'T TELL"
MAX_MEMBER = 1 << 30  # skip anything that unpacks to more than 1 GiB
MAX_TOTAL = 4 << 30
NO_CODE = "no app code in this file (for Android, use base.apk)"
APP_EXTENSIONS = (".apk", ".ipa")


def _both_encodings(name, separators=b""):
    """Match a name as plain text or UTF-16. '?' marks an optional separator."""
    plain, wide = b"", b""
    for ch in name:
        if ch == "?":
            plain += b"[" + separators + b"]?"
            wide += b"(?:[" + separators + b"]\\x00)?"
        else:
            plain += re.escape(ch.encode())
            wide += re.escape(ch.encode()) + b"\\x00"
    return re.compile(plain + b"|" + wide, re.I)


REPORTED = {
    # No space allowed between the words, or "number finches" would match.
    "umber-finch": _both_encodings("umber?finch", rb"\-_."),
    "device_check_token": _both_encodings("device_check_token"),
}
# Ordinary Google and Apple services. Shown for context, never as a finding.
STANDARD = {
    "Google Play Integrity": re.compile(rb"com[./]google[./]android[./]play[./]core[./]integrity"),
    "Apple App Attest": re.compile(rb"DCAppAttestService"),
    "Apple DeviceCheck": re.compile(rb"DCDevice\b|DeviceCheck\.framework"),
}


class Report:
    def __init__(self):
        self.matches = set()   # (name, where)
        self.standard = set()
        self.problems = []     # reasons the search was incomplete
        self.info = []
        self.dex = self.ios_code = 0
        self.unpacked = 0

    @property
    def result(self):
        if self.matches:
            return FOUND
        return UNKNOWN if self.problems else NOT_FOUND


def macho_encrypted(data):
    """True/False for an Apple program file, or None if it isn't one.

    Raises ValueError or struct.error if it is one but is malformed.
    """
    magic = data[:4]
    if magic in (b"\xca\xfe\xba\xbe", b"\xca\xfe\xba\xbf"):  # several CPU types
        wide = magic[3] == 0xBF
        count = struct.unpack_from(">I", data, 4)[0]
        if not 0 < count <= 32:
            raise ValueError("bad program header")
        states = []
        for i in range(count):
            if wide:
                offset, size = struct.unpack_from(">QQ", data, 8 + i * 32 + 8)
            else:
                offset, size = struct.unpack_from(">II", data, 8 + i * 20 + 8)
            if offset + size > len(data):
                raise ValueError("bad program header")
            states.append(macho_encrypted(data[offset:offset + size]))
        return any(states)
    if magic not in (b"\xcf\xfa\xed\xfe", b"\xce\xfa\xed\xfe"):
        return None
    commands = struct.unpack_from("<I", data, 16)[0]
    at = 32 if magic[0] == 0xCF else 28
    for _ in range(commands):
        kind, size = struct.unpack_from("<II", data, at)
        if size < 8:
            raise ValueError("bad program header")
        if kind in (0x21, 0x2C) and struct.unpack_from("<I", data, at + 16)[0]:
            return True
        at += size
    return False


def _search(data, where, report):
    for name, pattern in REPORTED.items():
        if pattern.search(data):
            report.matches.add((name, where))
    for name, pattern in STANDARD.items():
        if pattern.search(data):
            report.standard.add(name)


def _scan(source, report, prefix="", depth=0):
    with zipfile.ZipFile(source) as archive:
        for entry in archive.infolist():
            if entry.is_dir():
                continue
            where = prefix + entry.filename
            _search(entry.filename.encode("utf-8", "replace"), where, report)
            if entry.file_size > MAX_MEMBER or report.unpacked + entry.file_size > MAX_TOTAL:
                report.problems.append(f"too large to read: {where}")
                continue
            try:
                data = archive.read(entry)  # also verifies the checksum
            except Exception as error:  # damaged, password-protected, unsupported
                report.problems.append(f"couldn't read {where}: {error}")
                continue
            report.unpacked += len(data)
            _search(data, where, report)

            lower = entry.filename.lower()
            if lower.endswith(APP_EXTENSIONS):
                if depth >= 2:
                    report.problems.append(f"nested too deeply: {where}")
                    continue
                try:
                    _scan(io.BytesIO(data), report, where + " > ", depth + 1)
                except zipfile.BadZipFile:
                    report.problems.append(f"not a readable app file: {where}")
            elif re.fullmatch(r"classes\d*\.dex", entry.filename):
                if data[:4] == b"dex\n":
                    report.dex += 1
                else:
                    report.problems.append(f"unreadable Android code: {where}")
            elif lower.startswith("payload/"):
                _check_ios(entry.filename, where, data, report)


def _check_ios(filename, where, data, report):
    if re.fullmatch(r"Payload/[^/]+\.app/Info\.plist", filename):
        try:
            info = plistlib.loads(data)
            report.info.append("Version: {} (build {}), {}".format(
                info.get("CFBundleShortVersionString", "unknown"),
                info.get("CFBundleVersion", "unknown"),
                info.get("CFBundleIdentifier", "unknown app")))
        except Exception:
            report.info.append("Version: couldn't read")
    try:
        encrypted = macho_encrypted(data)
    except (ValueError, struct.error, RecursionError):
        encrypted = None
        report.problems.append(f"unreadable iPhone code: {where}")
    if encrypted is not None:
        report.ios_code += 1
        if encrypted:
            report.problems.append(f"encrypted by the App Store: {where}")


def check(path):
    report = Report()
    try:
        digest = hashlib.sha256()
        with open(path, "rb") as handle:
            for block in iter(lambda: handle.read(1 << 20), b""):
                digest.update(block)
        report.info.append(f"SHA-256: {digest.hexdigest()}")
        _scan(path, report)
    except (OSError, zipfile.BadZipFile) as error:
        report.problems.append(f"couldn't open the file: {error}")
        return report
    # Without app code there was nothing meaningful to search.
    if not report.dex and not report.ios_code:
        report.problems.append(NO_CODE)
    return report


def _printable(text):
    """Names inside an app file are untrusted; keep them off the terminal raw."""
    return "".join(c if c.isprintable() else "?" for c in str(text))


def _list(title, items):
    print(title)
    for item in items[:10]:
        print("  - " + _printable(item))
    if len(items) > 10:
        print(f"  - ...and {len(items) - 10} more")


def show(path, report):
    print(f"\n{_printable(path)}\nResult: {report.result}")
    for line in report.info:
        print(_printable(line))
    print(f"Code files: {report.dex} Android, {report.ios_code} iPhone")
    if report.matches:
        _list("Names found:", [f"{n} in {w}" for n, w in sorted(report.matches)])
    if report.problems:
        _list("Not fully searched:", report.problems)
    if report.standard:
        print("Also present (ordinary services, not a finding): "
              + ", ".join(sorted(report.standard)))


def main(paths):
    if not paths or paths[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if paths else 2
    reports = [(path, check(path)) for path in paths]
    for path, report in reports:
        show(path, report)
    if len(reports) > 1:
        print("\nComparison")
        for name in REPORTED:
            print(f"  {name}")
            for path, report in reports:
                hit = any(n == name for n, _ in report.matches)
                state = FOUND if hit else (UNKNOWN if report.problems else NOT_FOUND)
                print(f"    {state:<14} {_printable(path)}")
    print("\nFound doesn't prove a check ran. Not found doesn't prove there isn't one.")
    results = [report.result for _, report in reports]
    return 2 if UNKNOWN in results else 1 if FOUND in results else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
