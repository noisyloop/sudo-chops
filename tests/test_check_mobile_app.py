"""Run with: python3 -m unittest discover tests

Every app file here is a small fake. None contains real app code.
"""
import contextlib
import io
import os
import plistlib
import struct
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import check_mobile_app as tool  # noqa: E402

DEX = b"dex\n035\0Landroid/app/Activity;\0"


def macho(cryptid, extra=b""):
    header = struct.pack("<8I", 0xFEEDFACF, 0, 0, 0, 1, 24, 0, 0)
    return header + struct.pack("<6I", 0x2C, 24, 0, 0, cryptid, 0) + extra


def fat(*parts):
    head, body, at = struct.pack(">II", 0xCAFEBABE, len(parts)), b"", 8 + 20 * len(parts)
    for part in parts:
        head += struct.pack(">5I", 0, 0, at + len(body), len(part), 0)
        body += part
    return head + body


def zipped(files):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    return out.getvalue()


def ipa(binary, **more):
    info = plistlib.dumps({"CFBundleShortVersionString": "1.2", "CFBundleVersion": "3",
                           "CFBundleIdentifier": "example.app"}, fmt=plistlib.FMT_BINARY)
    return zipped({"Payload/A.app/Info.plist": info, "Payload/A.app/A": binary, **more})


class CheckTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    def save(self, data, name="app.zip"):
        path = os.path.join(self.folder, name)
        with open(path, "wb") as handle:
            handle.write(data)
        return path

    def result(self, data):
        return tool.check(self.save(data)).result

    def test_android(self):
        self.assertEqual(self.result(zipped({"classes.dex": DEX})), tool.NOT_FOUND)
        for text in (b"device_check_token", b"umber-finch", b"UmberFinch", b"umber_finch",
                     "umber-finch".encode("utf-16-le")):
            with self.subTest(text=text):
                data = zipped({"classes.dex": DEX, "classes2.dex": DEX + text})
                self.assertEqual(self.result(data), tool.FOUND)

    def test_name_of_a_file_inside_the_app(self):
        data = zipped({"classes.dex": DEX, "assets/umber-finch.bin": b"\x01"})
        self.assertEqual(self.result(data), tool.FOUND)

    def test_similar_words_do_not_match(self):
        data = zipped({"classes.dex": DEX + b"number finches deviceCheckToken"})
        self.assertEqual(self.result(data), tool.NOT_FOUND)

    def test_bundle_of_apks(self):
        clean, dirty = zipped({"classes.dex": DEX}), zipped({"classes.dex": DEX + b"umber-finch"})
        self.assertEqual(self.result(zipped({"base.apk": clean})), tool.NOT_FOUND)
        self.assertEqual(self.result(zipped({"base.apk": dirty})), tool.FOUND)

    def test_split_without_code_is_unknown(self):
        self.assertEqual(self.result(zipped({"res/icon.png": b"x"})), tool.UNKNOWN)

    def test_damaged_files_are_unknown(self):
        self.assertEqual(self.result(b"not an app"), tool.UNKNOWN)
        self.assertEqual(self.result(zipped({"classes.dex": b"junk"})), tool.UNKNOWN)
        stored = io.BytesIO()
        with zipfile.ZipFile(stored, "w") as archive:
            archive.writestr("classes.dex", DEX)
        self.assertEqual(self.result(stored.getvalue().replace(b"Activity", b"Activitx")), tool.UNKNOWN)
        self.assertEqual(tool.check(os.path.join(self.folder, "missing")).result, tool.UNKNOWN)

    def test_oversized_is_unknown(self):
        limit, tool.MAX_MEMBER = tool.MAX_MEMBER, 100
        self.addCleanup(setattr, tool, "MAX_MEMBER", limit)
        data = zipped({"classes.dex": DEX, "big": b"0" * 101})
        self.assertEqual(self.result(data), tool.UNKNOWN)

    def test_iphone(self):
        self.assertEqual(self.result(ipa(macho(0))), tool.NOT_FOUND)
        self.assertEqual(self.result(ipa(macho(0, b"umber-finch"))), tool.FOUND)
        self.assertEqual(self.result(ipa(macho(1))), tool.UNKNOWN)
        self.assertEqual(self.result(ipa(fat(macho(0), macho(0)))), tool.NOT_FOUND)
        self.assertEqual(self.result(ipa(fat(macho(0), macho(1)))), tool.UNKNOWN)
        self.assertEqual(self.result(ipa(macho(0)[:36])), tool.UNKNOWN)

    def test_iphone_encrypted_but_name_visible(self):
        data = ipa(macho(1), **{"Payload/A.app/umber-finch.bin": b"x"})
        self.assertEqual(self.result(data), tool.FOUND)

    def test_iphone_version(self):
        report = tool.check(self.save(ipa(macho(0))))
        self.assertIn("Version: 1.2 (build 3), example.app", report.info)

    def test_standard_services_are_not_findings(self):
        report = tool.check(self.save(ipa(macho(0, b"DCAppAttestService"))))
        self.assertEqual(report.result, tool.NOT_FOUND)
        self.assertEqual(report.standard, {"Apple App Attest"})

    def test_exit_codes_and_unchanged_input(self):
        clean = self.save(zipped({"classes.dex": DEX}), "clean.apk")
        dirty = self.save(zipped({"classes.dex": DEX + b"umber-finch"}), "dirty.apk")
        bad = self.save(b"x", "bad.apk")
        before = tool.check(dirty).info
        with contextlib.redirect_stdout(io.StringIO()):
            codes = [tool.main(p) for p in ([clean], [dirty], [bad], [dirty, clean], [dirty, bad])]
        self.assertEqual(codes, [0, 1, 2, 1, 2])
        self.assertEqual(tool.check(dirty).info, before)

    def test_hostile_names_are_cleaned(self):
        self.assertEqual(tool._printable("a\x1b[31m\nb"), "a?[31m?b")


if __name__ == "__main__":
    unittest.main()
