#!/usr/bin/env python3
"""Rewrite version.json from the version read out of the APK.

usage: write_version_json.py <parsed.json> <version.json> <apk-url> <force>

The parsed file must hold {"versionCode": int, "versionName": str}. Anything
missing or unusable stops the script with a non-zero exit, so a release we
cannot read never lands in version.json. A release whose versionCode is older
than the one already in version.json is ignored unless force is true.
"""

import json
import os
import sys


def die(message):
    print("::error::" + message)
    sys.exit(1)


def emit_output(name, value):
    """Hand a value back to the workflow when running inside Actions."""
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write("%s=%s\n" % (name, value))


def main():
    if len(sys.argv) != 5:
        die("usage: write_version_json.py <parsed.json> <version.json> <apk-url> <force>")
    parsed_path, target, apk_url, force_arg = sys.argv[1:5]
    force = force_arg.strip().lower() in ("true", "1", "yes")

    try:
        with open(parsed_path, encoding="utf-8") as fh:
            parsed = json.load(fh)
    except Exception as exc:
        die("could not read the parsed version from %s: %s" % (parsed_path, exc))

    try:
        code = int(parsed["versionCode"])
    except Exception:
        die("parsed version has no usable versionCode: %s" % json.dumps(parsed))
    try:
        name = str(parsed["versionName"]).strip()
    except Exception:
        die("parsed version has no usable versionName: %s" % json.dumps(parsed))
    if code <= 0:
        die("refusing to write versionCode %d" % code)
    if not name:
        die("refusing to write an empty versionName")

    current = {}
    if os.path.exists(target):
        try:
            with open(target, encoding="utf-8") as fh:
                current = json.load(fh)
        except Exception as exc:
            die("%s exists but is not valid JSON (%s); fix it by hand" % (target, exc))
    try:
        current_code = int(current.get("versionCode") or 0)
    except Exception:
        current_code = 0

    if code < current_code and not force:
        print(
            "release versionCode %d is older than version.json's %d; leaving the file "
            "alone (re-run with force=true to override)" % (code, current_code)
        )
        emit_output("applied", "false")
        return

    data = {"versionCode": code, "versionName": name, "apk": apk_url}
    text = json.dumps(data, ensure_ascii=False)

    existing = ""
    if os.path.exists(target):
        with open(target, encoding="utf-8") as fh:
            existing = fh.read()
    if existing.strip() == text:
        print(
            "version.json already says versionCode=%d versionName=%s; leaving the file untouched"
            % (code, name)
        )
        emit_output("applied", "true")
        return

    with open(target, "w", encoding="utf-8") as fh:
        fh.write(text + ("\n" if existing.endswith("\n") else ""))
    print("version.json -> " + text)
    emit_output("applied", "true")


main()
