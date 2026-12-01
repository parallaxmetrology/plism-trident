"""TissueQC arms of PLAN.md. Usage: 02_segment_tqc.py ARM [slide names...]
ARM in gate_otsu, tqc, tqc_art, icc_tqc, icc_tqc_art. Run with PYTHONPATH=<this folder>/TRIDENT so the fresh checkout is imported.
"""
import sys, json, hashlib, os, time, platform
from pathlib import Path
import torch, openslide
ROOT = Path(__file__).resolve().parents[1]
SLIDES = ROOT / 'data' / 'slides'
arm = sys.argv[1]
assert arm in ('gate_otsu', 'tqc', 'tqc_art', 'icc_tqc', 'icc_tqc_art'), arm
names = sys.argv[2:] or sorted(p.name for p in SLIDES.glob('*.svs'))
assert len(names) and all(n.endswith('.svs') for n in names)
CONVERT = arm.startswith('icc_')
seg = 'otsu' if arm == 'gate_otsu' else 'tissueqc'
REMOVE = arm.endswith('_art')

import trident
assert Path(trident.__file__).resolve().is_relative_to(ROOT / 'TRIDENT'), trident.__file__

# v1.1.0 wrapper, unchanged: convert every read_region from the embedded profile to sRGB when CONVERT.
import openslide as _os
from PIL import ImageCms
_SRGB = ImageCms.createProfile('sRGB')
_orig_read = _os.OpenSlide.read_region
def _read(self, location, level, size):
    im = _orig_read(self, location, level, size)
    _calls[0] += 1
    if not CONVERT:
        return im
    xf = getattr(self, '_icc_xf', None)
    if xf is None:
        prof = self.color_profile
        assert prof is not None, 'no embedded profile'
        xf = self._icc_xf = ImageCms.buildTransform(prof, _SRGB, 'RGB', 'RGB', renderingIntent=ImageCms.Intent.PERCEPTUAL)
        _profiles.append(ImageCms.getProfileDescription(prof).strip())
    rgb = ImageCms.applyTransform(im.convert('RGB'), xf)
    rgb.putalpha(im.getchannel('A'))
    return rgb
_calls = [0]; _profiles = []
_os.OpenSlide.read_region = _read

device = 'cpu' if seg == 'otsu' else ('mps' if torch.backends.mps.is_available() else 'cpu')
job = ROOT / 'out' / arm
job.mkdir(parents=True, exist_ok=True)
from trident import Processor, load_wsi
from trident.segmentation_models.load import segmentation_model_factory
model = segmentation_model_factory(seg, confidence_thresh=0.5)
if seg == 'tissueqc':
    assert getattr(model, 'detects_artifacts', False)
    model.remove_artifacts = REMOVE
batch = getattr(model, 'batch_size', None) or 64  # CLI: model batch size when --seg_batch_size unset; 64 is our earlier value for Otsu

levels = {}
for n in names:
    w = load_wsi(str(SLIDES / n), lazy_init=False)
    ds = (10 / model.target_mag) / w.mpp
    lv, cds = w.get_best_level_and_custom_downsample(ds, tolerance=0.1)
    levels[n] = dict(mpp=w.mpp, dims=list(w.dimensions), level_downsamples=[float(x) for x in w.level_downsamples],
                     seg_mag=model.target_mag, wanted_downsample=ds, level=int(lv), custom_downsample=float(cds),
                     real_path=os.path.basename(os.path.realpath(SLIDES / n)))
    if 'PLISM_01/sources' in os.path.realpath(SLIDES / n):
        assert lv > 0, f'{n}: level 0 would be read from a range-acquired copy'

proc = Processor(job_dir=str(job), wsi_source=str(SLIDES), wsi_ext=['.svs'], skip_errors=False, max_workers=0,
                 selected_wsi_paths=[str(SLIDES / n) for n in names])
t0 = time.time()
proc.run_segmentation_job(model, seg_mag=model.target_mag, holes_are_tissue=True,
                          artifact_remover_model=None, batch_size=batch, device=device)
wpath = None
if seg == 'tissueqc':
    import glob
    cands = [p for p in glob.glob(os.path.expanduser('~/.cache/**/model.safetensors'), recursive=True) if 'TissueQC' in p or 'tissueqc' in p.lower()]
    cands += [p for p in glob.glob(str(ROOT / 'TRIDENT' / '**' / 'model.safetensors'), recursive=True)]
    wpath = sorted(set(cands))
meta = dict(arm=arm, segmenter=seg, remove_artifacts=REMOVE, device=device, batch_size=batch, convert=CONVERT,
            read_region_calls=_calls[0], profiles=sorted(set(_profiles)), seconds=time.time() - t0,
            weights={p: hashlib.sha256(open(p, 'rb').read()).hexdigest() for p in (wpath or [])},
            hf_revision=getattr(model, 'HF_REVISION', None), torch=torch.__version__, openslide=openslide.__library_version__,
            python=platform.python_version(), trident_commit=os.popen(f'git -C {ROOT/"TRIDENT"} rev-parse HEAD').read().strip(), levels=levels)
(job / f'run_meta_{int(t0)}.json').write_text(json.dumps(meta, indent=1))
print(json.dumps({k: v for k, v in meta.items() if k != 'levels'}))
