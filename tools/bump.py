#!/usr/bin/env python3
"""Writes Version and VersionName in app.conf for a pull request with this title, counted from those on main. Run it again after a rebase.

    git fetch && python tools/bump.py "feat: search"      see tools/version.py for what each type does"""
import os
import re
import sys

import version

if len(sys.argv) != 2: sys.exit(__doc__)
before = version.conf_at("origin/main")
name, number = version.next_name(before["VersionName"], sys.argv[1]) or before["VersionName"], int(before["Version"])
if name != before["VersionName"]: number += 1
path = os.path.join(version.HERE, "app.conf")
text = open(path, encoding="utf-8").read()
text = re.sub(r"(?m)^(VersionName\s*=\s*)\S+", lambda m: m[1] + name, text)
text = re.sub(r"(?m)^(Version\s*=\s*)\S+", lambda m: m[1] + str(number), text)
open(path, "w", encoding="utf-8").write(text)
print("app.conf: VersionName %s, Version %d" % (name, number))
