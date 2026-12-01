"""Separate check: recompute every field decision and section area for the TissueQC arms with shapely 2 vectorised ops."""
import json, csv
from pathlib import Path
import numpy as np, shapely, geopandas as gpd
ROOT = Path(__file__).resolve().parents[1]
MAPS = Path('/Volumes/Temp_flex/parallax_pathology/HISTOQC_PAIRED_SELECTION_20261111/PLISM_01/maps')
ref = {(r['arm'], r['section'], r['field']): r for r in csv.DictReader(open(ROOT / 'results/fields.csv'))}
problems, n = [], 0
for arm in ['tqc', 'tqc_art', 'icc_tqc', 'icc_tqc_art']:
    for mf in sorted(MAPS.glob('*.json')):
        sec = mf.stem; rows = json.loads(mf.read_text())
        regs = [shapely.union_all(gpd.read_file(ROOT / 'out' / arm / 'contours_geojson' / f'{sec}_{s}.geojson').geometry.values) for s in ('AT2', 'GT450')]
        for row in rows:
            polys = shapely.polygons([np.array(c, float) + 0.5 for c in row['native_pixel_center_frame']])
            fr = [shapely.area(shapely.intersection(p, r)) / shapely.area(p) for p, r in zip(polys, regs)]
            r = ref[(arm, sec, str(row['j']))]; n += 1
            if (int(fr[0] >= .5), int(fr[1] >= .5)) != (int(r['AT2_in']), int(r['GT450_in'])) or abs(fr[0] - float(r['AT2_fraction'])) > 1e-6 or abs(fr[1] - float(r['GT450_fraction'])) > 1e-6:
                problems.append((arm, sec, row['j']))
out = dict(fields_checked=n, problems=problems, passed=not problems)
(ROOT / 'results/audit.json').write_text(json.dumps(out, indent=1)); print(out)
