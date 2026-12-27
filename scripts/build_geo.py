"""Builds data/geo.js: the outline of Sri Lanka's 25 districts.

Source: github.com/nuuuwan/lk_admin_regions (MIT), from official district boundaries.
Usage: python3 scripts/build_geo.py [cache_dir]
"""
import json, math, pathlib, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / ".cache")
CACHE.mkdir(exist_ok=True)
URL = "https://raw.githubusercontent.com/nuuuwan/lk_admin_regions/main/data/geo/geojson/e2_tiny/districts.geojson"
f = CACHE / "districts.geojson"
if not f.exists():
    f.write_bytes(urllib.request.urlopen(URL, timeout=90).read())

# Map units: 1000 = one degree of latitude. Every point snaps to the same grid, so
# neighbouring districts keep sharing a border.
STEP = 12
KX = math.cos(math.radians(7.9))
X0, Y1 = 79.5, 9.9


def snap(p):
    x, y = (p[0] - X0) * KX * 1000, (Y1 - p[1]) * 1000
    return round(x / STEP) * STEP, round(y / STEP) * STEP


def area(r):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))) / 2


out = {}
for ft in json.loads(f.read_text())["features"]:
    g = ft["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    rings = []
    for poly in polys:
        r = []
        for p in map(snap, poly[0]):
            if not r or r[-1] != p:
                r.append(p)
        if len(r) > 3 and area(r) > 1500:
            rings.append([c for p in r for c in p])
    out[ft["properties"]["id"][3:]] = rings
js = "/* Built by scripts/build_geo.py from github.com/nuuuwan/lk_admin_regions (MIT). x,y pairs, 1000 = 1 degree. */\n"
js += "window.GEO=" + json.dumps(out, separators=(",", ":")) + ";\n"
(ROOT / "data/geo.js").write_text(js)
xs = [c for r in out.values() for q in r for c in q[::2]]
ys = [c for r in out.values() for q in r for c in q[1::2]]
print(len(out), "districts", len(js) // 1024, "KB", min(xs), max(xs), min(ys), max(ys))
