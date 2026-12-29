"""Uses a stand-in for adb and apksigner. No phone is needed."""
import contextlib
import io
import json
import os
import stat
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import check_android_phone as tool  # noqa: E402
from test_check_mobile_app import DEX, zipped  # noqa: E402

SERIAL = "SECRETSERIAL123"
FAKE_ADB = """#!{python}
import json, os, shutil, sys
here = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
with open(os.path.join(here, "log"), "a") as log:
    log.write(json.dumps(args) + "\\n")
phone = json.load(open(os.path.join(here, "phone.json")))
if args == ["devices"]:
    print("List of devices attached")
    for state in phone["states"]:
        print("{serial}\\t" + state)
elif args[:3] == ["shell", "pm", "path"]:
    for name in phone["files"]:
        print("package:/data/app/~~RANDOM==/x/" + name, end="\\r\\n")
    sys.exit(0 if phone["files"] else 1)
elif args[:3] == ["shell", "dumpsys", "package"]:
    print("    versionCode=77 minSdk=30\\n    versionName=" + phone["version"])
elif args[0] == "pull" and not phone.get("broken"):
    shutil.copy(os.path.join(here, "files", os.path.basename(args[1])), args[2])
else:
    sys.exit(1)
"""
FAKE_SIGNER = """#!{python}
import json, os
here = os.path.dirname(os.path.abspath(__file__))
print("Signer #1 certificate SHA-256 digest: " + json.load(open(os.path.join(here, "phone.json")))["signer"] * 64)
"""


class PhoneTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.bin, self.work = (os.path.join(folder.name, n) for n in ("bin", "work"))
        os.makedirs(os.path.join(self.bin, "files"))
        os.mkdir(self.work)
        for name, text in (("adb", FAKE_ADB), ("apksigner", FAKE_SIGNER)):
            path = os.path.join(self.bin, name)
            with open(path, "w") as handle:
                handle.write(text.format(python=sys.executable, serial=SERIAL))
            os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)
        patch = mock.patch.dict(os.environ, {"PATH": self.bin})
        patch.start()
        self.addCleanup(patch.stop)
        self.phone()

    def phone(self, files=None, **settings):
        files = {"base.apk": zipped({"classes.dex": DEX})} if files is None else files
        for name, data in files.items():
            if "/" not in name:
                with open(os.path.join(self.bin, "files", name), "wb") as handle:
                    handle.write(data)
        state = {"states": ["device"], "version": "1.2.3", "signer": "a", "files": list(files)}
        with open(os.path.join(self.bin, "phone.json"), "w") as handle:
            json.dump({**state, **settings}, handle)

    def check(self, folder="out", *more):
        path, out = os.path.join(self.work, folder), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = tool.main(["--output", path, *more])
        saved = os.path.join(path, "report.json")
        if not os.path.exists(saved):
            return code, out.getvalue(), None
        with open(saved) as handle:
            return code, out.getvalue(), json.load(handle)

    def test_clean_app_with_settings_parts(self):
        self.phone({"base.apk": zipped({"classes.dex": DEX}),
                    "split_config.fr.apk": zipped({"res/a": b"x"})})
        code, _, report = self.check()
        self.assertEqual((code, report["result"]), (0, tool.NOT_FOUND))
        self.assertEqual((report["version"], report["version_code"]), ("1.2.3", "77"))
        self.assertEqual(report["signer_sha256"], ["a" * 64])

    def test_name_in_any_part_is_found(self):
        self.phone({"base.apk": zipped({"classes.dex": DEX}),
                    "split_extra.apk": zipped({"classes.dex": DEX + b"device_check_token"})})
        code, _, report = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(report["names"], {"umber-finch": tool.NOT_FOUND,
                                           "device_check_token": tool.FOUND})

    def test_unreadable_or_codeless_app_is_unknown(self):
        for number, data in enumerate((b"junk", zipped({"res/a": b"x"}))):
            self.phone({"base.apk": data})
            self.assertEqual(self.check(f"out{number}")[0], 2)

    def test_report_hides_device_details(self):
        self.phone({"base.apk": zipped({"classes.dex": DEX}),
                    "split_config.fr.apk": zipped({"umber-finch": b"x"}),
                    "split_config.de.apk": b"junk"})
        _, _, report = self.check()
        text = json.dumps(report)
        for secret in (SERIAL, "RANDOM", "config.fr", "config.de", self.work):
            self.assertNotIn(secret, text)

    def test_only_reads_from_the_phone(self):
        self.check()
        with open(os.path.join(self.bin, "log")) as handle:
            calls = [json.loads(line) for line in handle]
        for call in calls:
            self.assertIn(call[:3] if call[0] == "shell" else call[:1],
                          (["devices"], ["pull"], ["shell", "pm", "path"],
                           ["shell", "dumpsys", "package"]))

    def test_connection_problems_are_explained(self):
        for states, words in (([], "No phone"), (["unauthorized"], "accept the prompt"),
                              (["offline"], "isn't ready"), (["device"] * 2, "More than one")):
            with self.subTest(states=states):
                self.phone(states=states)
                code, text, report = self.check()
                self.assertEqual((code, report), (2, None))
                self.assertIn(words, text)
                self.assertNotIn(SERIAL, text)

    def test_stops_safely(self):
        self.phone({})
        self.assertIn("isn't installed", self.check()[1])
        self.phone({"x;rm -rf.apk": b""})
        self.assertIn("unexpected", self.check()[1])
        self.assertIn("valid", self.check("out", "--package", "a.b;reboot")[1])
        self.phone(broken=True)
        self.assertIn("Couldn't copy", self.check()[1])
        self.phone()
        self.assertIn("already exists", self.check()[1])
        os.remove(os.path.join(self.bin, "adb"))
        self.assertIn("adb isn't installed", self.check("new")[1])

    def test_missing_apksigner_still_searches(self):
        os.remove(os.path.join(self.bin, "apksigner"))
        code, _, report = self.check()
        self.assertEqual((code, report["signer_sha256"]), (0, None))

    def test_compare(self):
        self.phone({"base.apk": zipped({"classes.dex": DEX + b"device_check_token"})})
        self.check("old")
        earlier = os.path.join(self.work, "old", "report.json")
        self.phone(version="2.0", signer="b")
        code, text, _ = self.check("new", "--compare", earlier)
        self.assertEqual(code, 0)
        self.assertIn("Version: 1.2.3 -> 2.0", text)
        self.assertIn("Signer: DIFFERENT", text)
        self.assertIn("device_check_token: FOUND -> NOT FOUND", text)
        self.assertIn("Couldn't read", self.check("x", "--compare", os.path.join(self.bin, "log"))[1])


if __name__ == "__main__":
    unittest.main()
