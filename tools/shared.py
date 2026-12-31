#!/usr/bin/env python3
"""Which repos still have to check their code against the shared policy text, and the record of those that did.

    python3 tools/shared.py owed [app]         # list the shared blocks each app has not confirmed as they read now
    python3 tools/shared.py confirm <app> <sha>  # record that the app's code at commit <sha> does what they say now

apps.json lists every repo the policies depend on. An app's shared blocks are the @include lines of its
src/<app>/policy.md; a repo with no page of its own names them in "shared". A block is known by a hash of its text
(not its updated: date), so any change of wording makes every app that relies on it owe a check again.
"""
import hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APPS = ROOT / "apps.json"
# Says how to reach us and that a page can change: nothing in an app's code can make it false.
NO_CLAIMS = {"closing"}


def digest(name):
    body = (ROOT / "src" / "_shared" / f"{name}.md").read_text().split("---\n", 2)[2]
    return hashlib.sha256(body.strip().encode()).hexdigest()[:12]


def blocks(app, entry):
    policy = ROOT / "src" / app / "policy.md"
    names = re.findall(r"^@include (\S+)$", policy.read_text(), re.M) if policy.exists() else entry["shared"]
    return [n for n in names if n not in NO_CLAIMS]


def owed(app, entry):
    return [n for n in blocks(app, entry) if entry["confirmed"].get(n) != digest(n)]


def main(argv):
    apps = json.loads(APPS.read_text())
    cmd, args = (argv[0] if argv else ""), argv[1:]
    if not (cmd == "owed" and len(args) <= 1 or cmd == "confirm" and len(args) == 2):
        sys.exit(__doc__)
    if args and args[0] not in apps:
        sys.exit(f"shared: no '{args[0]}' in apps.json (it has {', '.join(apps)})")
    if cmd == "owed":
        for app in args or apps:
            names = owed(app, apps[app])
            files = ", ".join(f"src/_shared/{n}.md" for n in names)
            print(f"{app} ({apps[app]['repo']}): " + (f"has not confirmed {files}" if names else "nothing owed"))
        return
    app, sha = args
    if not re.fullmatch(r"[0-9a-f]{7,40}", sha):
        sys.exit(f"shared: '{sha}' is not a commit sha")
    apps[app]["confirmed"] = {n: digest(n) for n in blocks(app, apps[app])}
    apps[app]["confirmed_at"] = sha
    APPS.write_text(json.dumps(apps, indent=2) + "\n")
    print(f"shared: {app} confirmed at {sha[:7]}; commit apps.json")


if __name__ == "__main__":
    main(sys.argv[1:])
