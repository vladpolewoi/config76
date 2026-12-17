# Build brief — template for the Opus builder

Fill the `<…>` parts; keep the rest.

---

Build a short film from a finished plan. You own the look — design, materials, light, type styling, motion
feel, sound mix — and must follow the plan's story, timing, cast and text exactly. Vlad's rule: Fable wrote the
story, Opus does the design; make it look and feel premium and calm.

**Plan (the authority):** `<repo>/brag-output/brag-plan.md` (read all of it: material, geometry, beat grid,
storyboard, text word for word, sound, poster, must-not, checks). Caption: `brag-output/share-copy.txt` (keep).
Method background: `~/.claude/skills/promo-film/vendor/brag-slim/SKILL.md` §3–4 (check stills incl.
mid-transition before the full render; poster baked in as frame 0).
**Reference implementation** to start from instead of a blank page:
`~/.claude/skills/promo-film/examples/<cups-3d-blender | app-2d-html>/` (paths inside are hardcoded to the old
project — adapt them; see `examples/README.md`).

**Decisions on the plan's open questions:** <defaults taken for Vlad>. One version only: <which asset set>.

**<If another session edits the assets:>** at the start, copy the assets you need into `brag-output/work/<assets>/`
and render only from that snapshot; report the snapshot time. Touch nothing in the repo outside `brag-output/`.

**Machine (Arch, 16 cores, GTX 1060 6 GB, 15 GB RAM):** Blender 5.2.2 at `~/.local/bin/blender`
(`blender -b --factory-startup -P script.py -- args`; EEVEE; time one frame first), google-chrome-stable
headless, ffmpeg, sox, Python 3.14 + numpy + Pillow, node 26, uv. Snags: zsh `echo ====` and unmatched globs
abort the line; no `bc`; `file://` can't load `@font-face` (local HTTP server); parallel fresh-profile Chromes
hang (persistent profiles); broad `pkill` blocked (kill your own PIDs). Venv/node_modules only inside
`brag-output/work/`; nothing global, no sudo. Sound: real library music + real SFX/foley chosen by hand (Vlad finds
synth "too low-level"); the plan names the track or the brief does; synthesise only as a labelled stand-in.

**Delivery spec:** `brag-output/brag.mp4` — H.264, yuv420p, tagged BT.709 (`-colorspace bt709 -color_primaries
bt709 -color_trc bt709`, or `h264_metadata` on a stream copy), `+faststart`; AAC at −14 LUFS integrated, true
peak ≤ −1 dBTP measured on the encoded file; `brag.jpg` poster, baked in as frame 0 (replace, don't add). Never
overwrite a delivered file (keep the earlier one as `brag-v1.mp4`).

**Budget:** at most 3 full renders. Look at stills of every scene and mid-transition with the Read tool before
the full render; after the final encode, measure (ffprobe incl. colour tags, ebur128 + true peak) and look at a
20-frame contact sheet. Run the plan's checks.

**Report back (≤ 300 words):** deliverable paths; snapshot time; how it was made (engine, samples, s/frame);
measured numbers; wall-clock start → final; renders used; what a viewer would notice; every deviation from the
plan and why.
