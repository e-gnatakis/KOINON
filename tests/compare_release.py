# SPDX-License-Identifier: Apache-2.0
"""Compare v0.3.0 against a rebuild from its tag without executing archive contents."""
import hashlib
from pathlib import Path
import sys
from zipfile import ZipFile

PIN = "65b29262ed8cbc16e3f1ca575214dd4fbe3e089e06c30aa93778c0f864ba30dd"


def members(path):
    with ZipFile(path) as archive:
        if len(set(archive.namelist())) != len(archive.namelist()):
            raise ValueError("duplicate wheel member")
        return {name: hashlib.sha256(archive.read(name)).hexdigest() for name in archive.namelist()}


def compare(first, second):
    a, b = members(first), members(second)
    return sorted(name for name in a.keys() | b.keys() if a.get(name) != b.get(name))


if __name__ == "__main__":
    published, rebuilt = map(Path, sys.argv[1:])
    if hashlib.sha256(published.read_bytes()).hexdigest() != PIN:
        sys.exit("release wheel does not match the v0.3.0 pin")
    changes = compare(published, rebuilt)
    print("Release digest verified. Byte-identical rebuild:", published.read_bytes() == rebuilt.read_bytes())
    print("Changed, missing or extra members:", changes)
    if changes:
        sys.exit("wheel member mismatch, review before claiming equivalence")
