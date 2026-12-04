"""Remove embedded metadata (C2PA manifests, EXIF, text chunks) from PNG and SVG files.
Usage: python3 tools/strip_metadata.py <file-or-dir> ...
PNG: keeps only image-critical chunks. SVG: drops <metadata> blocks and the c2pa namespace."""
import os, re, struct, sys, zlib

KEEP_PNG = {b"IHDR", b"PLTE", b"tRNS", b"IDAT", b"IEND", b"gAMA", b"sRGB", b"cHRM", b"pHYs"}

def clean_png(path):
    data = open(path, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return False
    out, pos, changed = [data[:8]], 8, False
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos:pos + 12 + length]
        if ctype in KEEP_PNG:
            out.append(chunk)
        else:
            changed = True
        pos += 12 + length
    if changed:
        open(path, "wb").write(b"".join(out))
    return changed

def clean_svg(path):
    s = open(path, encoding="utf-8").read()
    n = re.sub(r"<metadata>.*?</metadata>", "", s, flags=re.S)
    n = re.sub(r'\s+xmlns:c2pa="[^"]*"', "", n)
    if n != s:
        open(path, "w", encoding="utf-8").write(n)
    return n != s

def walk(target):
    paths = [target] if os.path.isfile(target) else [os.path.join(r, f) for r, _, fs in os.walk(target) for f in fs]
    for p in paths:
        if "/.git/" in p:
            continue
        if p.endswith(".png") and clean_png(p):
            print("cleaned", p)
        elif p.endswith(".svg") and clean_svg(p):
            print("cleaned", p)

for t in sys.argv[1:] or ["."]:
    walk(t)
