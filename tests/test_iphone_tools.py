"""Uses made-up privacy reports and a stand-in for ideviceinstaller."""
import contextlib
import io
import json
import os
import plistlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import check_iphone_version as version  # noqa: E402
import read_privacy_report as privacy  # noqa: E402

FAKE = """#!{python}
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
phone = json.load(open(os.path.join(here, "phone.json")))
args = sys.argv[1:]
with open(os.path.join(here, "log"), "a") as log:
    log.write(json.dumps(args) + "\\n")
if args == ["--help"]:
    print("-l, --list-apps" if phone["old"] else "list  List installed apps")
elif phone["error"]:
    sys.exit(phone["error"])
elif args == (["-l", "-o", "xml"] if phone["old"] else ["list", "--xml", "-b", "com.anthropic.claude"]):
    sys.stdout.write(open(os.path.join(here, "apps.xml")).read())
else:
    sys.exit("ERROR: Invalid command")
"""


def network(domain, hits=1, app=privacy.APP, **more):
    return {"type": "networkActivity", "domain": domain, "hits": hits, "bundleID": app,
            "firstTimeStamp": "2026-12-20T01:02:03Z", "timeStamp": "2026-12-28T01:02:03Z", **more}


def access(category, kind, app=privacy.APP):
    return {"type": "access", "category": category, "kind": kind, "timeStamp": "2026-12-29T00:00:00Z",
            "accessor": {"identifier": app, "identifierType": "bundleID"}}


class Base(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    def path(self, name):
        return os.path.join(self.folder, name)

    def call(self, main, *arguments):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = main(list(arguments))
        return code, out.getvalue()


class PrivacyReportTests(Base):
    def report(self, *entries, name="r.ndjson"):
        with open(self.path(name), "w") as handle:
            for entry in entries:
                handle.write((entry if isinstance(entry, str) else json.dumps(entry)) + "\n")
        return self.path(name)

    def test_summary(self):
        path = self.report(network("api.anthropic.com", 5), network("API.anthropic.com", 2),
                           network("notclaude.ai", 3), access("camera", "intervalBegin"),
                           access("camera", "intervalEnd"), access("contacts", "event"))
        data = privacy.read(path, privacy.APP)
        self.assertEqual(data["domains"], {"api.anthropic.com": 7, "notclaude.ai": 3})
        self.assertEqual(data["access"], {"camera": 1, "contacts": 1})
        self.assertEqual((data["from"], data["to"]), ("2026-12-20", "2026-12-29"))
        code, text = self.call(privacy.main, path)
        self.assertEqual(code, 0)
        self.assertLess(text.index("Other domains"), text.index("notclaude.ai"))
        self.assertIn("can't show whether a device check ran", text)

    def test_other_apps_are_never_shown(self):
        path = self.report(network("claude.ai"), network("private.example", app="com.secret.app"),
                           access("location", "event", app="com.secret.app"),
                           network("claude.com", context="visited.example"))
        text = self.call(privacy.main, path)[1]
        for word in ("secret", "private.example", "location", "visited.example"):
            self.assertNotIn(word, text)
        code, text = self.call(privacy.main, self.report(network("x.example", app="com.secret.app")))
        self.assertEqual(code, 2)
        self.assertNotIn("secret", text)

    def test_odd_entries_are_reported(self):
        path = self.report(network("claude.ai", hits=None), "{broken", "[1]",
                           {"type": "new", "bundleID": privacy.APP}, network("a\x1b[31m.example"))
        code, text = self.call(privacy.main, path)
        self.assertEqual(code, 0)
        self.assertIn("2 unreadable line(s)", text)
        self.assertIn("1 Claude entry(ies)", text)
        self.assertNotIn("\x1b", text)

    def test_wrong_files(self):
        self.assertEqual(self.call(privacy.main, self.report("hello"))[0], 2)
        self.assertEqual(self.call(privacy.main, self.path("missing"))[0], 2)

    def test_compare(self):
        old = self.report(network("claude.ai"), network("gone.example"), name="old")
        new = self.report(network("claude.ai"), network("new.example"), name="new")
        text = self.call(privacy.main, "--compare", old, new)[1]
        self.assertIn("new domain: new.example", text)
        self.assertIn("no longer listed domain: gone.example", text)
        self.assertIn("same features", text)


class VersionTests(Base):
    def setUp(self):
        super().setUp()
        with open(self.path("ideviceinstaller"), "w") as handle:
            handle.write(FAKE.format(python=sys.executable))
        os.chmod(self.path("ideviceinstaller"), 0o755)
        patch = mock.patch.dict(os.environ, {"PATH": self.folder})
        patch.start()
        self.addCleanup(patch.stop)
        self.phone()

    def phone(self, old=True, error=None, number="1.2", apps=(version.APP, "com.secret.app")):
        with open(self.path("phone.json"), "w") as handle:
            json.dump({"old": old, "error": error}, handle)
        with open(self.path("apps.xml"), "wb") as handle:
            handle.write(plistlib.dumps([{"CFBundleIdentifier": a, "CFBundleVersion": "34",
                                          "CFBundleShortVersionString": number} for a in apps]))

    def test_both_tool_versions(self):
        for old in (True, False):
            self.phone(old=old)
            code, text = self.call(version.main)
            self.assertEqual(code, 0)
            self.assertIn("version 1.2 (build 34)", text)
            self.assertNotIn("secret", text)

    def test_only_lists_apps(self):
        self.call(version.main)
        with open(self.path("log")) as handle:
            self.assertEqual([json.loads(line) for line in handle], [["--help"], ["-l", "-o", "xml"]])

    def test_problems_are_explained(self):
        for error, words in (("No device found.", "No iPhone found"),
                             ("Could not connect to lockdownd: x. Exiting.", "tap Trust"),
                             ("odd", "Couldn't read the app list: odd")):
            self.phone(error=error)
            code, text = self.call(version.main)
            self.assertEqual(code, 2)
            self.assertIn(words, text)
        self.phone(apps=("com.secret.app",))
        code, text = self.call(version.main)
        self.assertEqual(code, 2)
        self.assertNotIn("secret", text)
        os.remove(self.path("ideviceinstaller"))
        self.assertIn("isn't installed", self.call(version.main)[1])

    def test_more_than_one_device(self):
        with open(self.path("idevice_id"), "w") as handle:
            handle.write(f"#!{sys.executable}\nprint('SERIAL1\\nSERIAL2')\n")
        os.chmod(self.path("idevice_id"), 0o755)
        code, text = self.call(version.main)
        self.assertEqual(code, 2)
        self.assertNotIn("SERIAL", text)

    def test_save_and_compare(self):
        saved = self.path("first.json")
        self.assertEqual(self.call(version.main, "--save", saved)[0], 0)
        self.assertIn("already exists", self.call(version.main, "--save", saved)[1])
        self.assertIn("Same version", self.call(version.main, "--compare", saved)[1])
        self.phone(number="1.3")
        self.assertIn("Changed from 1.2 (build 34)", self.call(version.main, "--compare", saved)[1])
        self.assertIn("Couldn't use", self.call(version.main, "--compare", self.path("log"))[1])


if __name__ == "__main__":
    unittest.main()
