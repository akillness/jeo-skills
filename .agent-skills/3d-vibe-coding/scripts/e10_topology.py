# -*- coding: utf-8 -*-
"""E10: count quads/tris/n-gons in a binary FBX file.

Removed hardcoded personal path and dynamic `exec(compile(...))` loader.
Supply a local FBX parser module via explicit import (e.g. `PYTHONPATH=...`)
before running this inspection helper.
"""
import collections
import os
import struct
import sys


def load_parser():
    try:
        from _probe_fbx import parse  # type: ignore
        return parse
    except ImportError as exc:
        raise RuntimeError(
            "Missing local '_probe_fbx' module on PYTHONPATH. "
            "Place your audited FBX parser on PYTHONPATH instead of executing external paths."
        ) from exc


def find_array(node, child_name):
    for c in node.children:
        if c.name == child_name:
            for p in c.props:
                if isinstance(p, tuple) and p[0] == "ARRAY":
                    return p
    return None


def report(path, parse):
    with open(path, "rb") as fh:
        b = fh.read()
    assert b[:21] == b"Kaydara FBX Binary  \x00", "Not a binary FBX file"
    ver = struct.unpack_from("<I", b, 23)[0]
    root, _ = parse(b, 27, ver)
    objs = {n.name: n for n in root}.get("Objects")
    hist = collections.Counter()
    verts = 0
    for g in [c for c in objs.children if c.name == "Geometry"]:
        va = find_array(g, "Vertices")
        pa = find_array(g, "PolygonVertexIndex")
        if va:
            verts += va[2] // 3
        if not pa or pa[3] is None:
            continue
        idx = struct.unpack("<%d%s" % (pa[2], pa[4]), pa[3][: pa[2] * 4])
        n = 0
        for x in idx:
            n += 1
            if x < 0:
                hist[n] += 1
                n = 0
    polys = sum(hist.values())
    tris_after = sum((k - 2) * v for k, v in hist.items())
    print("=== %s" % os.path.basename(path))
    print("    bytes=%s | FBX=%s | verts=%s | polys=%s | tris_after=%s" % (len(b), ver, verts, polys, tris_after))
    for k in sorted(hist):
        print("      %d-gon: %s (%.2f%%)" % (k, hist[k], 100.0 * hist[k] / polys))
    return dict(path=path, verts=verts, polys=polys, tris_after=tris_after, hist=dict(hist))


if __name__ == "__main__":
    parser_fn = load_parser()
    for p in sys.argv[1:]:
        report(p, parser_fn)
        print()
