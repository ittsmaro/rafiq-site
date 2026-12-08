#!/usr/bin/env python3
"""Read versionCode and versionName out of an APK's binary AndroidManifest.xml.

No Android SDK needed: parses the AXML string pool and the <manifest> element
directly. Prints the two values as JSON. Exits non-zero with a clear message
instead of guessing when anything is missing or unexpected.
"""
import json
import struct
import sys
import zipfile

RES_XML_TYPE = 0x0003
RES_STRING_POOL_TYPE = 0x0001
RES_XML_START_ELEMENT_TYPE = 0x0102
UTF8_FLAG = 0x100
TYPE_STRING = 0x03
TYPE_INT_DEC = 0x10
TYPE_INT_HEX = 0x11
TYPE_REFERENCE = 0x01


def die(msg):
    sys.stderr.write("apk_version: %s\n" % msg)
    raise SystemExit(1)


def read_string_pool(data, off):
    string_count, _style_count, flags, strings_start, _styles_start = struct.unpack_from("<IIIII", data, off + 8)
    offsets = struct.unpack_from("<%dI" % string_count, data, off + 28)
    utf8 = bool(flags & UTF8_FLAG)
    base = off + strings_start
    out = []
    for rel in offsets:
        p = base + rel
        try:
            if utf8:
                first = data[p]
                p += 1
                if first & 0x80:
                    p += 1
                n = data[p]
                p += 1
                if n & 0x80:
                    n = ((n & 0x7F) << 8) | data[p]
                    p += 1
                out.append(data[p:p + n].decode("utf-8", "replace"))
            else:
                n = struct.unpack_from("<H", data, p)[0]
                p += 2
                if n & 0x8000:
                    n = ((n & 0x7FFF) << 16) | struct.unpack_from("<H", data, p)[0]
                    p += 2
                out.append(data[p:p + 2 * n].decode("utf-16-le", "replace"))
        except (IndexError, struct.error):
            die("string pool entry %d is truncated" % len(out))
    return out


def read_manifest_attrs(path):
    try:
        with zipfile.ZipFile(path) as z:
            data = z.read("AndroidManifest.xml")
    except KeyError:
        die("%s has no AndroidManifest.xml (is it an APK?)" % path)
    except zipfile.BadZipFile:
        die("%s is not a valid zip/APK" % path)

    if len(data) < 8 or struct.unpack_from("<H", data, 0)[0] != RES_XML_TYPE:
        die("AndroidManifest.xml is not binary XML (unexpected APK format)")

    off = struct.unpack_from("<H", data, 2)[0]
    strings = []
    total = len(data)
    while off + 8 <= total:
        ctype, _hsize, csize = struct.unpack_from("<HHI", data, off)
        if csize <= 0:
            break
        if ctype == RES_STRING_POOL_TYPE and not strings:
            strings = read_string_pool(data, off)
        elif ctype == RES_XML_START_ELEMENT_TYPE:
            name_idx = struct.unpack_from("<I", data, off + 20)[0]
            tag = strings[name_idx] if name_idx < len(strings) else ""
            if tag == "manifest":
                attr_start, attr_size, attr_count = struct.unpack_from("<HHH", data, off + 24)
                attrs = {}
                base = off + 16 + attr_start
                for i in range(attr_count):
                    a = base + i * attr_size
                    a_name = struct.unpack_from("<I", data, a + 4)[0]
                    a_type, a_data = struct.unpack_from("<B", data, a + 15)[0], struct.unpack_from("<I", data, a + 16)[0]
                    key = strings[a_name] if a_name < len(strings) else ""
                    attrs[key] = (a_type, a_data)
                return strings, attrs
        off += csize
    die("no <manifest> element found in AndroidManifest.xml")


def main():
    if len(sys.argv) != 2:
        die("usage: apk_version.py path/to/app.apk")
    strings, attrs = read_manifest_attrs(sys.argv[1])

    if "versionCode" not in attrs:
        die("AndroidManifest.xml has no android:versionCode")
    vtype, vdata = attrs["versionCode"]
    if vtype in (TYPE_INT_DEC, TYPE_INT_HEX):
        version_code = vdata
    else:
        die("android:versionCode is not a literal integer (type 0x%02x)" % vtype)
    if version_code <= 0:
        die("android:versionCode is %d, which is not a usable value" % version_code)

    if "versionName" not in attrs:
        die("AndroidManifest.xml has no android:versionName")
    ntype, ndata = attrs["versionName"]
    if ntype == TYPE_STRING:
        if ndata >= len(strings):
            die("android:versionName points past the string pool")
        version_name = strings[ndata]
    elif ntype == TYPE_REFERENCE:
        die("android:versionName is a resource reference (0x%08x), not a literal string; "
            "set versionName to a literal in the build (e.g. versionName \"1.18\")" % ndata)
    else:
        die("android:versionName is not a string (type 0x%02x)" % ntype)

    version_name = version_name.strip()
    if not version_name:
        die("android:versionName is empty")

    print(json.dumps({"versionCode": version_code, "versionName": version_name}))


if __name__ == "__main__":
    main()
