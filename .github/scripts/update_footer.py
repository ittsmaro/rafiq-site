#!/usr/bin/env python3
"""Rewrite the version line in the site footer, in both languages.

usage: update_footer.py <versionName> <release-timestamp> <file> [<file> ...]

<release-timestamp> is the release's published_at, ISO 8601 (2026-12-07T18:01:54Z).
The month and year in the footer come from that timestamp, read in the site
owner's timezone (Africa/Cairo) so a release published just after midnight
local time does not land on the previous month; UTC is the fallback when the
timezone database is unavailable.

Every file must hold exactly one Arabic and one English footer line. If a line
is missing or appears more than once, nothing is written to any file and the
script exits non-zero, so a stale footer never ships silently.
"""

import datetime as dt
import re
import sys

AR_DIGITS = "٠١٢٣٤٥٦٧٨٩"
AR_MONTHS = [
    "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
    "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر",
]
EN_MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

# Matched on shape, never on the literal version, so every future release and
# every page that carries the footer keeps working.
AR_RE = re.compile(
    r"الإصدار[ \t]+[٠-٩0-9]+(?:\.[٠-٩0-9]+)+[ \t]*·[ \t]*أندرويد[ \t]*·[ \t]*تحديث"
    r"[ \t]+[^<\s]+[ \t]+[٠-٩0-9]{4}"
)
EN_RE = re.compile(
    r"Version[ \t]+[0-9]+(?:\.[0-9]+)+[ \t]*·[ \t]*Android[ \t]*·[ \t]*updated"
    r"[ \t]+[A-Za-z]+[ \t]+[0-9]{4}"
)


def die(message):
    print("::error::" + message)
    sys.exit(1)


def to_arabic_digits(text):
    return "".join(AR_DIGITS[int(ch)] if ch.isdigit() and ch.isascii() else ch for ch in text)


def parse_timestamp(value):
    raw = value.strip()
    if not raw:
        die("the release timestamp is empty")
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        moment = dt.datetime.fromisoformat(raw)
    except ValueError as exc:
        die("could not read the release timestamp %r: %s" % (value, exc))
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=dt.timezone.utc)
    return moment


def in_owner_timezone(moment):
    try:
        from zoneinfo import ZoneInfo

        return moment.astimezone(ZoneInfo("Africa/Cairo"))
    except Exception as exc:  # missing tzdata on the runner
        print("::warning::could not use Africa/Cairo (%s); using UTC" % exc)
        return moment.astimezone(dt.timezone.utc)


def main():
    if len(sys.argv) < 4:
        die("usage: update_footer.py <versionName> <release-timestamp> <file> [<file> ...]")

    version = sys.argv[1].strip()
    if not version:
        die("versionName is empty")

    when = in_owner_timezone(parse_timestamp(sys.argv[2]))
    files = sys.argv[3:]

    ar_line = "الإصدار %s · أندرويد · تحديث %s %s" % (
        to_arabic_digits(version),
        AR_MONTHS[when.month - 1],
        to_arabic_digits(str(when.year)),
    )
    en_line = "Version %s · Android · updated %s %d" % (
        version,
        EN_MONTHS[when.month - 1],
        when.year,
    )

    planned = []
    for path in files:
        try:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        except OSError as exc:
            die("could not read %s: %s" % (path, exc))
        ar_hits = AR_RE.findall(text)
        en_hits = EN_RE.findall(text)
        if len(ar_hits) != 1:
            die("%s has %d Arabic footer lines, expected exactly 1" % (path, len(ar_hits)))
        if len(en_hits) != 1:
            die("%s has %d English footer lines, expected exactly 1" % (path, len(en_hits)))
        updated = AR_RE.sub(lambda _m: ar_line, text, count=1)
        updated = EN_RE.sub(lambda _m: en_line, updated, count=1)
        planned.append((path, text, updated))

    changed = 0
    for path, before, after in planned:
        if before == after:
            print("%s already reads: %s" % (path, ar_line))
            continue
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(after)
        changed += 1
        print("%s -> %s / %s" % (path, ar_line, en_line))

    print("%d of %d files updated; footer for %s is: %s" % (changed, len(planned), version, ar_line))


main()
