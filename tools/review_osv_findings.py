"""Recognize the reviewed OSV range discrepancy in this lockfile scan."""

import json
import sys
from pathlib import Path


def reviewed_finding(report):
    [result] = report["results"]
    [package] = result["packages"]
    [advisory] = package["vulnerabilities"]
    [group] = package["groups"]
    advisory_id = "GHSA-mp7h-j8pr-w35w"
    return (
        result["source"]["type"] == "lockfile"
        and Path(result["source"]["path"]).name == "pnpm-lock.yaml"
        and package["package"]["name"] == "vue-i18n"
        and package["package"]["ecosystem"] == "npm"
        and package["package"]["version"] == "11.4.22"
        and package["package"]["purl"] == "pkg:npm/vue-i18n@11.4.22"
        and advisory["id"] == advisory_id
        and advisory["modified"] == "2026-12-05T18:48:15.220652985Z"
        and group["ids"] == [advisory_id]
    )


if __name__ == "__main__":
    report = json.loads(Path(sys.argv[1]).read_bytes())
    # Log each finding even when CI recognizes the reviewed false positive.
    for result in report["results"]:
        for package in result["packages"]:
            for advisory in package["vulnerabilities"]:
                print(package["package"]["purl"], advisory["id"], advisory["modified"])
    try:
        recognized = reviewed_finding(report)
    except (KeyError, TypeError, ValueError):
        recognized = False
    if not recognized:
        sys.exit("OSV findings require review.")
    print("Reviewed range mismatch: GitHub lists vue-i18n 11.x as fixed in 11.4.14.")
