"""Gate: new checkout, wrapper on, conversion off reproduces all 26 v1.0.0 Otsu regions (zero symmetric difference)."""
import json, sys
from pathlib import Path
import geopandas as gpd, shapely
ROOT = Path(__file__).resolve().parents[1]; ORIG = ROOT.parent / 'trident-plism' / 'out' / 'otsu' / 'contours_geojson'
U = lambda p: shapely.union_all(gpd.read_file(p).geometry.values)
files = sorted((ROOT / 'out' / 'gate_otsu' / 'contours_geojson').glob('*.geojson'))
d = {p.stem: U(p).symmetric_difference(U(ORIG / p.name)).area for p in files}
ok = len(d) == 26 and not any(d.values())
(ROOT / 'results').mkdir(exist_ok=True)
(ROOT / 'results' / 'gate.json').write_text(json.dumps(dict(passed=ok, scans=len(d), nonzero={k: v for k, v in d.items() if v}), indent=1))
print('GATE', 'PASS' if ok else 'FAIL', len(d)); sys.exit(0 if ok else 1)
