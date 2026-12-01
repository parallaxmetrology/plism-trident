# Plan: TissueQC on the paired PLISM scans (TRIDENT#250 follow-up)

1 December 2026. Written and frozen before any TissueQC run. Asked for on TRIDENT#250 (comment 7311686618): run the paired scans through TissueQC (#251), with and without `--remove_artifacts`, on main at 27f7247 or later.

## Known before this plan

On the same 156 fields of the 26 paired AT2/GT450 scans (13 sections), fields that switch between scanners:

| segmenter | default read (v1.0.0) | profile applied (v1.1.0) |
|---|---|---|
| HEST | 6 | 0 |
| GrandQC | 1 | 0 |
| Otsu | 28 | 4 |
| HEST + GrandQC artifact removal | 26 | 53 (6 AT2-only / 47 GT450-only) |

With the profile applied, the GrandQC artifact step kept 68% of HEST's AT2 region (86% default) and 92% of GT450 (88%). The maintainer's comment says TissueQC replaces the GrandQC artifact model for `--remove_artifacts`. No TissueQC output exists for these scans; none has been computed.

## Setup (held fixed)

- TRIDENT cloned fresh into `trident-tissueqc/TRIDENT` at 27f7247 (main, 1 December). Imported ahead of the older checkout via `PYTHONPATH`; the source is not edited. Earlier checkouts are untouched.
- Python environment `trident-plism/.venv`. Device MPS. The slides are the same 26 local scans (`trident-icc/data/slides`, symlinked).
- Settings as the maintainer's two CLI lines produce: `segmentation_model_factory('tissueqc', confidence_thresh=0.5)`, `remove_artifacts` set on the model, no GrandQC remover, `holes_are_tissue=True`, batch size from the model (as the CLI does when `--seg_batch_size` is unset), `seg_mag=model.target_mag`. The weights come from the pinned Hub release (`v1.1.0`); their SHA-256 is recorded.
- The profile conversion is the v1.1.0 run-time wrapper on `OpenSlide.read_region` (ImageCms, perceptual intent, alpha kept), unchanged.

## Arms

1. `gate_otsu`: Otsu on the new checkout, wrapper on and conversion off. It must reproduce all 26 v1.0.0 Otsu regions exactly (zero symmetric difference). Stop if not.
2. `tqc`: TissueQC, default read.
3. `tqc_art`: TissueQC with `remove_artifacts`, default read.
4. `icc_tqc`, `icc_tqc_art`: the same two with each scan's embedded profile applied.

## Readings

- Fields that switch, of 156 (AT2-only / GT450-only), per arm, scored exactly as v1.0.0 (a field is in if at least 0.50 of its square lies in the region).
- Fields admitted per scanner.
- Region area per scan, and for the artifact arms the share of the plain TissueQC region kept, pooled and per section, by scanner.
- HR shown separately, as in v1.1.0.
- Run time and device per arm.

## Scope

One rendering intent, the default artifact threshold, 13 serial sections of one TMA block, two scanners from one vendor. The result is descriptive. It says how TissueQC's decisions move between these two scans, not which mask is right. TRIDENT code is not redistributed. Regions and scoring scripts may be added to the public repo as a later version, on Russell's go-ahead.
