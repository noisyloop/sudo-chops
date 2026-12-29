#!/usr/bin/env python3
"""Search the Claude app's part of your own encrypted iPhone backup.

    python3 check_iphone_backup.py PATH_TO_BACKUP
    python3 check_iphone_backup.py PATH_TO_BACKUP --list

Looks for the reported names in files Claude saved on the phone. A backup holds
the app's data, NOT the app's code, so this can't show whether the device-check
code is present or whether it ran.

It works offline, doesn't change the backup and never shows file contents. Your
backup password is asked for privately and isn't saved. While it runs, a
decrypted list of the backup's file names is kept in a private temporary folder,
then deleted.

Needs Python 3.9+ and iphone_backup_decrypt 0.10.0 or later. Use only on a
backup of your own phone.

Exit codes: 0 not found, 1 found, 2 couldn't tell or couldn't finish.
"""
import argparse
import contextlib
import getpass
import importlib.metadata
import io
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_mobile_app as checker  # noqa: E402

APP = "com.anthropic.claude"
SAFE_VERSION = (0, 10, 0)  # fixes security advisory GHSA-63p2-3674-32xw
MAX_FILE = 512 << 20
FOUND, NOT_FOUND, UNKNOWN = checker.FOUND, checker.NOT_FOUND, checker.UNKNOWN
clean = checker._printable


class Stop(Exception):
    """A problem to explain to the user in plain words."""


def load_library():
    try:
        import iphone_backup_decrypt as library
        version = importlib.metadata.version("iphone_backup_decrypt")
    except ImportError:  # includes PackageNotFoundError
        raise Stop("iphone_backup_decrypt isn't installed. See docs/IPHONE.md.")
    if tuple(int(n) for n in re.findall(r"\d+", version)[:3]) < SAFE_VERSION:
        raise Stop(f"iphone_backup_decrypt {version} has a known security problem. "
                   "Update it to 0.10.0 or later.")
    return library


def belongs(domain, app):
    """Is this part of the backup the app itself, its add-ons or its shared data?"""
    maker = ".".join(app.split(".")[:2])
    return (domain == f"AppDomain-{app}"
            or domain.startswith((f"AppDomain-{app}.", f"AppDomainPlugin-{app}."))
            or domain == f"AppDomainGroup-group.{maker}"
            or domain.startswith(f"AppDomainGroup-group.{maker}."))


def names_in(data):
    return [name for name, pattern in checker.REPORTED.items() if pattern.search(data)]


def search(backup, folder, app):
    """Return (file paths, matches in names, matches in contents, problems)."""
    with backup.manifest_db_cursor() as cursor:
        cursor.execute("SELECT fileID, domain, relativePath, flags FROM Files "
                       "WHERE domain LIKE 'AppDomain%' ORDER BY domain, relativePath")
        rows = [row for row in cursor.fetchall()
                if isinstance(row[1], str) and belongs(row[1], app)]
    paths, in_names, in_contents, problems = [], [], [], []
    for file_id, domain, path, flags in rows:
        path = str(path)
        where = f"{domain}/{path}"
        in_names += [(name, where) for name in names_in(path.encode("utf-8", "replace"))]
        if flags != 1:  # folders and links have no contents
            continue
        paths.append(where)
        try:
            if not re.fullmatch(r"[0-9a-f]{40}", str(file_id)):
                raise ValueError("unexpected file ID")
            size = os.path.getsize(os.path.join(folder, file_id[:2], file_id))
            if not size:
                continue
            if size > MAX_FILE:
                raise ValueError("too large")
            # The library prints harmless size notes; keep them off screen.
            with contextlib.redirect_stdout(io.StringIO()):
                data = backup.extract_file_as_bytes(path, domain_like=domain)
        except Exception as error:  # one unreadable file shouldn't end the search
            problems.append(f"{where}: {type(error).__name__}")
            continue
        in_contents += [(name, where) for name in names_in(data)]
    return paths, in_names, in_contents, problems


def check(options):
    folder = os.path.abspath(options.backup)
    if not os.path.isfile(os.path.join(folder, "Manifest.db")):
        raise Stop("That folder isn't an iPhone backup. Choose the one containing Manifest.db.")
    library = load_library()
    password = getpass.getpass("Backup password (nothing will appear as you type): ")
    print("Unlocking the backup. This can take a minute or more ...")

    old_temp, old_mask = tempfile.tempdir, os.umask(0o077)
    try:
        # Everything decrypted stays in here and is deleted at the end.
        with tempfile.TemporaryDirectory(prefix="claude-backup-") as private:
            tempfile.tempdir = private
            backup = None
            try:
                backup = library.EncryptedBackup(backup_directory=folder, passphrase=password)
                backup.test_decryption()
                paths, in_names, in_contents, problems = search(backup, folder, options.app)
            except Stop:
                raise
            except Exception as error:
                kind = type(error).__name__
                raise Stop({
                    "IncorrectPassphraseError": "That backup password didn't work.",
                    "BackupNotEncryptedError": "This backup isn't encrypted. This tool only "
                                               "reads encrypted backups.",
                    "UnsafeBackupError": "This backup looks unsafe, so it wasn't opened.",
                }.get(kind, f"Couldn't read the backup ({kind})."))
            finally:
                del password, backup  # closes and deletes the library's own copy
                tempfile.tempdir = old_temp
    finally:
        os.umask(old_mask)

    if not paths and not in_names:
        raise Stop(f"No saved data for {clean(options.app)} in this backup. Claude may not be "
                   "installed, may not back up its data, or may use another name; see --app.")
    result = FOUND if in_names or in_contents else UNKNOWN if problems else NOT_FOUND
    print(f"\nFiles saved by Claude: {len(paths)}\nResult: {result}")
    if in_names:
        checker._list("In file or folder names:", [f"{n} in {w}" for n, w in in_names])
    if in_contents:
        checker._list("Inside files:", [f"{n} in {w}" for n, w in in_contents])
        print("  If you've chatted with Claude about this subject, this may only be your"
              "\n  own chats. Don't treat it as evidence without looking closer.")
    if problems:
        checker._list("Couldn't read:", problems)
    if options.list:
        print("\nAll files (private: names may identify your chats)")
        for path in paths:
            print("  " + clean(path))
    print("\nA backup holds saved data, not the app's code. This can't show whether the"
          "\ncode is present or ran. The backup itself is still on this computer.")
    return {NOT_FOUND: 0, FOUND: 1}.get(result, 2)


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("backup", help="the backup folder containing Manifest.db")
    parser.add_argument("--list", action="store_true", help="also list Claude's file names")
    parser.add_argument("--app", default=APP, help=f"app to check (default {APP})")
    try:
        return check(parser.parse_args(arguments))
    except Stop as problem:
        print(f"Stopped: {problem}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\nStopped.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
