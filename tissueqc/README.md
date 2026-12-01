# TissueQC on the paired scans (added in v1.2.0, 1 December 2026)

Run at the maintainer's request on [mahmoodlab/TRIDENT#250](https://github.com/mahmoodlab/TRIDENT/issues/250): the 26 scans through TissueQC ([#251](https://github.com/mahmoodlab/TRIDENT/pull/251)), with and without `--remove_artifacts`. TRIDENT main at `27f724762550092f4812fb788d0d671f979ac481`, TissueQC weights release v1.1.0 (SHA-256 in `weights.sha256`), Apple MPS, the model's own batch size (4), artifact threshold 0.5, holes kept as tissue. Each mode was also run with every scan's embedded ICC profile applied, using the v1.1.0 `read_region` wrapper unchanged. Same fields and scoring as the rest of this repository.

| arm | fields that switch (of 156) | admitted AT2 / GT450 | median GT450/AT2 area |
|---|---|---|---|
| TissueQC, default read | 1 (AT2-only) | 156 / 155 | 0.990 |
| TissueQC `--remove_artifacts`, default read | 1 (AT2-only) | 156 / 155 | 0.990 |
| TissueQC, profile applied | 0 | 155 / 155 | 0.998 |
| TissueQC `--remove_artifacts`, profile applied | 0 | 155 / 155 | 0.998 |

The one switch is HR field 6, on a region edge (0.548 covered on AT2, 0.424 on GT450). Pooled over the 13 sections, `--remove_artifacts` keeps 99.67% of the plain TissueQC region on AT2 and 99.93% on GT450 on the default read, and 99.92% / 99.94% with the profile applied. HR has the most artifact: 3.7% of the AT2 region and 0.6% of GT450 removed on the default read, 0.7% / 0.6% with the profile. For comparison, the GrandQC artifact step kept 86% / 88% of HEST's region (default read) and 68% / 92% (profile applied).

TissueQC's regions cover nearly the whole section on these scans, so the field count has little room to move; the area ratios and kept shares are the more informative readings.

**Gate.** Before the TissueQC arms, Otsu on the new checkout, with the wrapper on and the conversion off, reproduced all 26 v1.0.0 Otsu regions with zero symmetric difference.

## Check

`python3 reproduce.py` from the repository root now also checks this folder: the plan hash, the gate, every TissueQC field decision and section area, the switch counts and the kept shares. A separate script, `scripts/audit_tqc.py`, recomputed all 624 TissueQC field decisions with different code before release.

## Contents

- `PLAN.md`: written and frozen before any TissueQC run (SHA-256 in `PLAN.sha256`, time in `PLAN.frozen_at.txt`).
- `regions/<arm>/<scan>.geojson.gz`: TRIDENT's `contours_geojson` output, gzipped, unmodified. Arms: `gate_otsu`, `tqc`, `tqc_art`, `icc_tqc`, `icc_tqc_art`.
- `run_meta/<arm>/`: device, timing, software versions, TRIDENT commit, weights revision, profiles applied, and per scan the resolution and pyramid level. Local paths are reduced to file names.
- `results/`: `fields.csv`, `sections.csv`, `scans.csv`, `summary.json`, `admitted.json`, `kept.json` (artifact-kept shares), `gate.json`, `audit.json`.
- `scripts/`: as run. `02_segment_tqc.py` runs TRIDENT, `gate_check.py` the gate, `03_score_tqc.py` scores, `audit_tqc.py` is the separate check, `run_chain.sh` the order. They expect the slides and a TRIDENT checkout at local paths.
- `LABBOOK.html`: the run's record, including one failed start (TRIDENT checks for an internet connection before using cached weights; the check ran during a network switch) that was rerun unchanged.

## Scope

One tissue array, two scanners from one vendor, one rendering intent, the default artifact threshold. Descriptive: it says how TissueQC's decisions move between these two scans, not which mask or artifact call is right.
