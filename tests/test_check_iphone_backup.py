"""Builds small, genuinely encrypted fake backups. Contains no real phone data.

The full tests need iphone_backup_decrypt and are skipped without it.
"""
import contextlib
import hashlib
import io
import os
import plistlib
import sqlite3
import struct
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import check_iphone_backup as tool  # noqa: E402

try:
    import iphone_backup_decrypt  # noqa: F401
    from Crypto.Cipher import AES
except ImportError:
    AES = None

PASSWORD, CLAUDE = "correct horse", "AppDomain-com.anthropic.claude"


def encrypt(data, key):
    pad = 16 - len(data) % 16
    return AES.new(key, AES.MODE_CBC, iv=bytes(16)).encrypt(data + bytes([pad]) * pad)


def wrap(key, with_key):
    return AES.new(with_key, AES.MODE_KW).seal(key)


def make_backup(folder, files, encrypted=True):
    """files: list of (domain, path, contents)."""
    class_key = os.urandom(32)
    salt, first_salt = os.urandom(20), os.urandom(20)
    key = hashlib.pbkdf2_hmac("sha256", PASSWORD.encode(), first_salt, 10, 32)
    key = hashlib.pbkdf2_hmac("sha1", key, salt, 10, 32)
    number = lambda n: struct.pack(">L", n)  # noqa: E731
    keybag = b"".join(tag + number(len(value)) + value for tag, value in (
        (b"VERS", number(3)), (b"TYPE", number(1)), (b"UUID", bytes(16)), (b"WRAP", number(0)),
        (b"SALT", salt), (b"ITER", number(10)), (b"DPSL", first_salt), (b"DPIC", number(10)),
        (b"UUID", bytes(16)), (b"CLAS", number(3)), (b"WRAP", number(2)),
        (b"WPKY", wrap(class_key, key))))
    plain = os.path.join(folder, "plain.db")
    database = sqlite3.connect(plain)
    database.execute("CREATE TABLE Files (fileID TEXT, domain TEXT, relativePath TEXT,"
                     " flags INTEGER, file BLOB)")
    for domain, path, contents in files:
        file_id, file_key = hashlib.sha1(f"{domain}-{path}".encode()).hexdigest(), os.urandom(32)
        record = plistlib.dumps({"$top": {"root": plistlib.UID(1)}, "$objects": [
            "$null", {"Size": len(contents), "ProtectionClass": 3, "EncryptionKey": plistlib.UID(2)},
            {"NS.data": struct.pack("<l", 3) + wrap(file_key, class_key)}]}, fmt=plistlib.FMT_BINARY)
        database.execute("INSERT INTO Files VALUES (?,?,?,1,?)", (file_id, domain, path, record))
        os.makedirs(os.path.join(folder, file_id[:2]), exist_ok=True)
        with open(os.path.join(folder, file_id[:2], file_id), "wb") as handle:
            handle.write(encrypt(contents, file_key))
    database.commit()
    database.close()
    manifest_key = os.urandom(32)
    with open(plain, "rb") as handle, open(os.path.join(folder, "Manifest.db"), "wb") as out:
        out.write(encrypt(handle.read(), manifest_key))
    os.remove(plain)
    with open(os.path.join(folder, "Manifest.plist"), "wb") as handle:
        plistlib.dump({"IsEncrypted": encrypted, "BackupKeyBag": keybag,
                       "ManifestKey": struct.pack("<l", 3) + wrap(manifest_key, class_key)}, handle)


class DomainTests(unittest.TestCase):
    def test_only_claude_belongs(self):
        for domain in (CLAUDE, CLAUDE + ".widget", "AppDomainPlugin-com.anthropic.claude.share",
                       "AppDomainGroup-group.com.anthropic.claude"):
            self.assertTrue(tool.belongs(domain, tool.APP), domain)
        for domain in ("HomeDomain", "AppDomain-com.anthropic.claudette", "AppDomain-com.bank",
                       "AppDomainGroup-group.com.anthropical.x"):
            self.assertFalse(tool.belongs(domain, tool.APP), domain)

    def test_missing_or_unsafe_library(self):
        with mock.patch.dict(sys.modules, {"iphone_backup_decrypt": None}):
            self.assertRaisesRegex(tool.Stop, "isn't installed", tool.load_library)
        with mock.patch.dict(sys.modules, {"iphone_backup_decrypt": mock.Mock()}):
            with mock.patch("importlib.metadata.version", return_value="0.9.0"):
                self.assertRaisesRegex(tool.Stop, "security problem", tool.load_library)


@unittest.skipUnless(AES, "iphone_backup_decrypt isn't installed")
class BackupTests(unittest.TestCase):
    def setUp(self):
        for name in ("backup", "temp"):
            folder = tempfile.TemporaryDirectory()
            self.addCleanup(folder.cleanup)
            setattr(self, name, folder.name)
        patch = mock.patch.object(tempfile, "tempdir", self.temp)
        patch.start()
        self.addCleanup(patch.stop)

    def check(self, files, *more, password=PASSWORD, **settings):
        make_backup(self.backup, files, **settings)
        out = io.StringIO()
        with mock.patch("getpass.getpass", return_value=password), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = tool.main([self.backup, *more])
        self.assertEqual(os.listdir(self.temp), [], "decrypted files were left behind")
        return code, out.getvalue()

    def test_clean(self):
        code, text = self.check([(CLAUDE, "Library/chat.db", b"PRIVATE hello"),
                                 ("AppDomain-com.bank", "umber-finch", b"device_check_token")])
        self.assertEqual(code, 0)
        self.assertIn("Files saved by Claude: 1", text)
        for word in ("PRIVATE", "bank", "chat.db", self.backup):
            self.assertNotIn(word, text)

    def test_name_and_contents_are_kept_apart(self):
        code, text = self.check([(CLAUDE, "Library/umber-finch.json", b"x")])
        self.assertEqual(code, 1)
        self.assertIn("In file or folder names", text)
        self.assertNotIn("own chats", text)
        code, text = self.check([(CLAUDE, "Library/a.db", b"PRIVATE umber-finch")])
        self.assertEqual(code, 1)
        self.assertIn("own chats", text)
        self.assertNotIn("PRIVATE", text)

    def test_unreadable_file_is_unknown(self):
        def damage(*arguments, **more):
            raise ValueError("damaged")
        with mock.patch("iphone_backup_decrypt.EncryptedBackup.extract_file_as_bytes", damage):
            code, text = self.check([(CLAUDE, "Library/a.db", b"x")])
        self.assertEqual(code, 2)
        self.assertIn(tool.UNKNOWN, text)

    def test_problems_are_explained(self):
        files = [(CLAUDE, "a", b"x")]
        self.assertIn("password didn't work", self.check(files, password="wrong")[1])
        self.assertIn("isn't encrypted", self.check(files, encrypted=False)[1])
        self.assertIn("No saved data", self.check([("HomeDomain", "a", b"x")])[1])

    def test_list(self):
        self.assertIn("Library/chat.db", self.check([(CLAUDE, "Library/chat.db", b"x")], "--list")[1])


if __name__ == "__main__":
    unittest.main()
