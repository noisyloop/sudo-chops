#!/usr/bin/env python3
"""Show what an iPhone's App Privacy Report says about the Claude app.

    python3 read_privacy_report.py App_Privacy_Report.ndjson
    python3 read_privacy_report.py --compare older.ndjson newer.ndjson

Works on a computer, or on the iPhone in a terminal app that has Python. It
works offline, changes nothing and ignores your other apps.

The report shows where the app connected, NOT what it sent. This can't tell
you whether a device check ran.

Exit codes: 0 report shown, 2 couldn't read it or Claude isn't in it.
"""
import argparse
import json
import sys

APP = "com.anthropic.claude"
ANTHROPIC = ("anthropic.com", "claude.ai", "claude.com", "claudeusercontent.com")


class Stop(Exception):
    """A problem to explain to the user in plain words."""


def clean(text, limit=100):
    """Text in the report is untrusted; keep control characters off screen."""
    return "".join(c if c.isprintable() else "?" for c in str(text)[:limit])


def day(value):
    return value[:10] if isinstance(value, str) else ""


def read(path, app):
    """Summarise one app's entries. Other apps are only counted, never named."""
    domains, access, dates = {}, {}, []
    entries = unreadable = unknown = 0
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as handle:
            for line in handle:
                if not line.strip():
                    continue
                try:
                    entry = json.loads(line)
                except (ValueError, RecursionError):
                    entry = None
                if not isinstance(entry, dict):
                    unreadable += 1
                    continue
                entries += 1
                accessor = entry.get("accessor")
                owner = entry.get("bundleID")
                if isinstance(accessor, dict):
                    owner = accessor.get("identifier")
                if owner != app:
                    continue
                kind = entry.get("type")
                if kind == "networkActivity" and isinstance(entry.get("domain"), str):
                    hits = entry.get("hits")
                    name = entry["domain"].lower().rstrip(".")
                    domains[name] = domains.get(name, 0) + (hits if type(hits) is int else 0)
                    dates += [day(entry.get("firstTimeStamp")), day(entry.get("timeStamp"))]
                elif isinstance(entry.get("category"), str):
                    # One use can be logged as a start and an end; count it once.
                    if entry.get("kind") != "intervalEnd":
                        name = entry["category"]
                        access[name] = access.get(name, 0) + 1
                    dates.append(day(entry.get("timeStamp")))
                else:
                    unknown += 1
    except OSError as error:
        raise Stop(f"Couldn't open the report: {error.strerror}")
    if not entries:
        raise Stop("This isn't an App Privacy Report. Export it from Settings and try again.")
    dates = sorted(d for d in dates if d)
    return {"domains": domains, "access": access, "unreadable": unreadable, "unknown": unknown,
            "from": dates[0] if dates else "unknown", "to": dates[-1] if dates else "unknown"}


def is_anthropic(domain):
    return any(domain == known or domain.endswith("." + known) for known in ANTHROPIC)


def show_domains(title, domains):
    print(f"\n{title}")
    for name, hits in sorted(domains.items(), key=lambda item: (-item[1], item[0])):
        print(f"  {hits:>6}  {clean(name)}")
    if not domains:
        print("  none")


def show(report):
    print(f"Claude app activity, {clean(report['from'])} to {clean(report['to'])}")
    ours = {n: h for n, h in report["domains"].items() if is_anthropic(n)}
    show_domains("Anthropic domains (contacts, name)", ours)
    show_domains("Other domains (contacts, name)",
                 {n: h for n, h in report["domains"].items() if n not in ours})
    print("\nPhone features and data used (times)")
    for name, count in sorted(report["access"].items()):
        print(f"  {count:>6}  {clean(name)}")
    if not report["access"]:
        print("  none listed")
    if report["unreadable"] or report["unknown"]:
        print(f"\nIncomplete: {report['unreadable']} unreadable line(s) in the file, "
              f"{report['unknown']} Claude entry(ies) of an unknown kind.")


def show_changes(old, new):
    print("\nCompared with the older report")
    for title, key in (("domain", "domains"), ("feature", "access")):
        for name in sorted(set(new[key]) - set(old[key])):
            print(f"  new {title}: {clean(name)}")
        for name in sorted(set(old[key]) - set(new[key])):
            print(f"  no longer listed {title}: {clean(name)}")
        if set(old[key]) == set(new[key]):
            print(f"  same {title}s")
    print("  Changes may only mean you used the app differently.")


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("report", help="the exported .ndjson file")
    parser.add_argument("--compare", metavar="OLDER", help="an older exported report")
    parser.add_argument("--app", default=APP, help=f"app to show (default {APP})")
    options = parser.parse_args(arguments)
    try:
        report = read(options.report, options.app)
        if not report["domains"] and not report["access"] and not report["unknown"]:
            raise Stop(f"{clean(options.app)} isn't in this report. Turn the report on, use "
                       "Claude for a while, then export again. If you did, the app's name "
                       "may differ; see --app.")
        old = read(options.compare, options.app) if options.compare else None
    except Stop as problem:
        print(f"Stopped: {problem}", file=sys.stderr)
        return 2
    show(report)
    if old:
        show_changes(old, report)
    print("\nThis shows where the app connected, not what it sent. Anthropic domains are"
          "\nnormal, and other domains may be sign-in, payment or links you opened."
          "\nIt can't show whether a device check ran.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
