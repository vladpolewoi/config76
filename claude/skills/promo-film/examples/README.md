# Examples — the two films of 2026-11-10

Reference implementations to adapt, not libraries: paths inside are hardcoded to the original project
(`/home/user76/code/<project>/brag-output/work`). Copy the folder into the new `brag-output/work/`, fix the
paths, then change the timeline and scenes to the new plan.

## `cups-3d-blender/` — pastors76 cups (3D product film, vertical, 21.7 s)

Plan by Fable 5.2 (`plan.md`, caption `share-copy.txt`), built by Opus. The film Vlad kept.
- `tl.py` — the timeline: shots, frame ranges, beat grid (72 BPM, 25 frames a beat), every keyed value.
- `film.py` — Blender (EEVEE) scene per shot: cup frustum from the print geometry, wrap texture by angle
  (seam at the back), stand of 18 cups, camera moves; renders 16-bit PNG frames. `render.sh` drives it per shot.
- `prep_tex.py` — flattens each eye-space print wrap on white and crops it to the cup wall.
- `standfit.py` — fits the rows of the stand into the frame with every picture whole.
- `layers.py`, `comp.py` — type layers (Alegreya) composited over the frames; poster as frame 0.
- `score.py`, `master.py` — the synthesised score (pad, felt piano, bass; effects 10–14 dB under) and the master.
- `deliver.sh` — composite, encode, BT.709 tags, mux, measure. `checks.sh`, `sheet.py`, `px.py`, `probe4.py`,
  `bl/probe.py` — the plan's checks (QR decodes, pictures whole, colour match), contact sheets, a probe render.

## `app-2d-html/` — Reference76 (2D app film, landscape, 22 s)

Plan and build by Opus 5.5 in one run with `/brag-slim` (`plan.md`). Screens rebuilt in HTML/CSS from the
SwiftUI design tokens; `brag.html` renders any frame as a pure function of `t`.
- `scripts/capture.mjs` — headless Chrome over raw CDP (Node's built-in WebSocket), frames piped to ffmpeg.
- `scripts/music.py`, `scripts/master.py`, `scripts/audiocheck.py`, `scripts/soundfile_shim.py` — score, master,
  checks. `scripts/grid.py` — beat grid. `scripts/check.sh` — measurements.
