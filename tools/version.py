#!/usr/bin/env python3
"""Is this commit a release? Every pull request title is a conventional commit, and its type says whether the version goes up:
feat raises the minor number, fix and perf the patch, a ! after the type the major (the minor while it is 0.x). Other types (docs, ci,
test, chore, build, refactor, style, revert) are no release and leave the version alone. Version goes up by 1 with each release.

    python tools/version.py <commit before> [title]      prints release=true or false, and tag=v1.2.3; for .github/workflows/build.yml
                                                         the title of the pull request; left out: that of the last commit"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "ihu"))
import manifest  # noqa: E402

TYPES = ("feat", "fix", "perf", "docs", "ci", "test", "chore", "build", "refactor", "style", "revert")


def conf_at(commit):
    old = subprocess.run(["git", "show", commit + ":app.conf"], cwd=HERE, capture_output=True, text=True)
    if old.returncode: sys.exit("app.conf of %s cannot be read: %s" % (commit, old.stderr.strip()))
    with tempfile.NamedTemporaryFile("w", suffix=".conf") as f: f.write(old.stdout); f.flush(); return manifest.read_conf(f.name)


def next_name(before, title):
    """the VersionName after before for a change with this title, or None when it is no release"""
    m = re.match(r"(\w+)(\([^)]*\))?(!)?: \S", title)
    if not m or m[1] not in TYPES: sys.exit("the title is not like \"feat: what it does\" with one of %s: %s" % (", ".join(TYPES), title))
    if not re.fullmatch(r"\d+\.\d+\.\d+", before): sys.exit("VersionName is not like 1.2.3: " + before)
    major, minor, patch = (int(x) for x in before.split("."))
    if m[3] and major: return "%d.0.0" % (major + 1)
    if m[3] or m[1] == "feat": return "%d.%d.0" % (major, minor + 1)
    if m[1] in ("fix", "perf"): return "%d.%d.%d" % (major, minor, patch + 1)
    return None


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3): sys.exit(__doc__)
    title = (sys.argv[2] if len(sys.argv) == 3 else "") or subprocess.check_output(["git", "log", "-1", "--format=%s"], cwd=HERE, text=True)
    title = re.sub(r" \(#\d+\)$", "", title.strip())                    # a squash merge adds the number of the pull request
    now, before = manifest.read_conf(os.path.join(HERE, "app.conf")), conf_at(sys.argv[1])
    name, number, want = now["VersionName"], int(now["Version"]), next_name(before["VersionName"], title)
    if want is None and (name, number) != (before["VersionName"], int(before["Version"])):
        sys.exit("\"%s\" is no release: leave Version and VersionName in app.conf as they are on main" % title)
    if want is not None and (name, number) != (want, int(before["Version"]) + 1):
        sys.exit("\"%s\" is a release: VersionName %s and Version %d, which python tools/bump.py \"%s\" writes" % (title, want, int(before["Version"]) + 1, title))
    print("release=%s\ntag=v%s" % (str(want is not None).lower(), name))
