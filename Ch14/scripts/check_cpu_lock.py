# SPDX-License-Identifier: BSD-3-Clause
"""Check exact CPU lock versions in this venv and their active direct requirements.

This does not replace pip check of inherited system packages or the actual ABI smoke.
No package is installed or modified.
"""
import argparse
import importlib.metadata as metadata
import json
from pathlib import Path
import sys
import sysconfig

from packaging.markers import default_environment
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lock", type=Path, required=True)
    args = parser.parse_args()
    if sys.prefix == sys.base_prefix:
        raise SystemExit("Use the isolated Ch14 venv, not system Python.")
    want = {}
    for line in args.lock.read_text().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        spec = line.split(" --hash=", 1)[0]
        name, version = spec.split("==", 1)
        want[canonicalize_name(name)] = version
    local = {
        canonicalize_name(d.metadata["Name"]): d
        for d in metadata.distributions(path=[sysconfig.get_path("purelib")])
    }
    wrong = [
        [name, expected, local[name].version if name in local else None]
        for name, expected in want.items()
        if name not in local or local[name].version != expected
    ]
    errors = []
    for name in want:
        if name not in local:
            continue
        for raw in local[name].requires or []:
            requirement = Requirement(raw)
            if requirement.marker and not requirement.marker.evaluate(
                {**default_environment(), "extra": ""}
            ):
                continue
            try:
                actual = metadata.version(requirement.name)
            except metadata.PackageNotFoundError:
                actual = None
            if actual is None or (
                requirement.specifier and not requirement.specifier.contains(
                    actual, prereleases=True
                )
            ):
                errors.append([name, str(requirement), actual])
    result = {
        "status": "PASS" if not wrong and not errors else "FAIL",
        "locked": len(want),
        "exact_local_versions": len(want) - len(wrong),
        "wrong": wrong,
        "locked_direct_dependency_failures": errors,
    }
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
