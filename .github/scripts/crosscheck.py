#!/usr/bin/env python3
"""Cross-check the bundled APK parser against aapt2 on the runner.

usage: crosscheck.py <parsed.json> <aapt2-versionCode> <aapt2-versionName>

Exits non-zero when the two disagree, so a parser bug fails the job instead of
writing a wrong version.json.
"""

import json
import sys


def main():
    if len(sys.argv) != 4:
        print("::error::usage: crosscheck.py <parsed.json> <aapt2-versionCode> <aapt2-versionName>")
        return 1
    parsed_path, aapt_code, aapt_name = sys.argv[1:4]
    try:
        with open(parsed_path, encoding="utf-8") as fh:
            mine = json.load(fh)
    except Exception as exc:
        print("::error::could not read the parsed version from %s: %s" % (parsed_path, exc))
        return 1
    try:
        code = int(aapt_code)
    except Exception:
        print("::error::aapt2 reported a versionCode that is not a number: %r" % aapt_code)
        return 1
    if int(mine.get("versionCode", -1)) != code or str(mine.get("versionName")) != aapt_name:
        print(
            "::error::parser and aapt2 disagree: parser=%s aapt2=versionCode %d versionName %r"
            % (json.dumps(mine, ensure_ascii=False), code, aapt_name)
        )
        return 1
    print("parser and aapt2 agree: versionCode %d versionName %s" % (code, aapt_name))
    return 0


sys.exit(main())
