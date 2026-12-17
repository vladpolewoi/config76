---
name: promo-film
description: Makes a short promo / demo / launch film (15–25 s) for a project, product or event — Fable 5.2 writes the story, Opus designs and builds it (Blender 3D or HTML frames, synthesised score, ffmpeg), checked and sent to Vlad's Telegram. Use when Vlad asks for "a video for X", a promo/demo/launch film, a "brag" video, a reel for an event (youth evening, church service, a product), or wants to show off something he built.
---

# Promo film

A short film made entirely on Arch by agents: no stock footage, no paid video APIs.
Proven 2026-11-10 on two jobs (see `examples/`): Reference76 (2D app film, HTML frames) and the pastors76
cups (3D product film, Blender). Method source: `/brag-slim` (`vendor/brag-slim/SKILL.md`, MIT) — its creative
laws hold: 15–25 s, hook planned first, the real thing on screen, every cut on the beat, ~0.3 s per word for
text meant to be read, every frame postable.

## Settled by Vlad (don't re-ask)

- **Fable plans, Opus builds.** Fable 5.2 writes the story (angle, storyboard, beat map, exact on-screen text,
  sound plan, caption); Opus does the look and the build. Vlad, after an A/B: *"I like the design and the feel
  of the Opus, but the Fable have the better story."*
- **Fable 5.2, never 5.1:** `Agent` with `subagent_type: "fable-52"`. The bare `model: "fable"` alias resolves to
  5.1 on this install. Fallback that works mid-session: headless `claude -p --model claude-fable-5-2` (below).
- **One version only** — the final look (cups: "we needed only one video on full colors"). Variants only if asked.
- **Delivered to Telegram Saved Messages**, with the caption ready to paste.
- **Sound: real library music + real SFX/foley, not synthesis.** Vlad: synth sound "is too low-level"; he wants
  library music and effects (youthbanner memory `motion-montage-feedback`). Mixkit = hand-picked downloads only
  (licence notes in that memory); measure a track's sections and land the payoff ON the release. Synthesise only
  as a stand-in, and say so. (The cups film used a synthesised score; Vlad didn't object, but it wasn't heard.)
- **A project's own motion rules win** over this skill's defaults — e.g. youthbanner: `docs/motion-recipe.md`,
  memories `motion-montage-feedback`, `banner-taste`, `telegram-gif`, "Delivery for Iuliana".

## Steps

**0 · Intake.** Know before planning, ask only what can't be defaulted (one question round at most):
- Subject and its real material: files, renders, print wraps, UI source, landing page, photos.
- Audience and channel → format. Phones in Telegram/Instagram → vertical 1080×1920, 30 fps; a screen → 16:9.
- Privacy: a surprise or internal demo (e.g. the cups before 2026-12-20) is never posted; no personal data,
  voice notes, real customer names on screen — fictional stand-ins.
- Language of on-screen text (church/youth: RU or RO as the audience reads).
- Which asset set is final. If another session is still editing the assets, the build snapshots them first.

**1 · Prep.** Output in `<repo>/brag-output/` (add `brag-output/` to `<repo>/.git/info/exclude` so it never gets
committed by another session). Clone of the method lives in `vendor/`, no network needed.

**2 · Plan — Fable 5.2.** Brief from `references/plan-brief.md`: plan only, no rendering; writes `brag-plan.md`
and `share-copy.txt`. Typical: 15–20 min, ~$5. It ends with open questions: take sensible defaults, tell Vlad
which, don't block on them.

**3 · Build — Opus.** `Agent` (general-purpose, Opus) with `references/build-brief.md`. Pick the engine by subject:
- a physical product (cups, merch, print, packaging) → Blender EEVEE, real 3D with the print wraps as textures —
  `examples/cups-3d-blender/` (2.3 s/frame on the GTX 1060, ~22 min per full render, ~80 min total);
- an app, website or UI → HTML/CSS frames as a pure function of time, captured by headless Chrome over CDP —
  `examples/app-2d-html/` (~30 min total).
Delivery spec in the brief: H.264 yuv420p, BT.709 tags, `+faststart`, AAC −14 LUFS / true peak ≤ −1 dBTP measured
on the encoded file, poster baked in as frame 0, never overwrite a delivered file.

**4 · Verify yourself** before sending — don't relay the builder's word:
`ffprobe` (size, fps, duration, colour tags), `ffmpeg -af ebur128=peak=true`, look at the poster and a 1 fps
contact sheet (`ffmpeg -vf "fps=1,scale=270:-1,tile=8x3"`). Nobody has heard the score: say so.

**5 · Deliver.** Copy the mp4 into `~/code/mcp-servers/telegram-mcp/downloads/` (the only dir the Telegram MCP may
send from), `prepare_send` to chat `444717157` (Vlad's Saved Messages) with `send_as: "video"` and the caption,
then `send_message`. Two sends in a row throttle (~5 s): retry the same token. Delete the copies afterwards.

**6 · Clean.** Once Vlad has the film, delete `brag-output/work/` (frames run to ~10 GB for a 3D film). Keep
`brag.mp4`, `brag.jpg`, `brag-plan.md`, `share-copy.txt`.

## Machine snags (Arch, met on the first runs)

- zsh: `echo ====` errors (`=word` expansion), unmatched globs abort the whole line — use `----`, quote globs.
- No `bc` (a run rendered 675 identical frames because every `t` came out 0): use Python for arithmetic.
- `file://` pages can't load `@font-face`: serve `work/` over a local HTTP server.
- Parallel fresh-profile Chromes hang: one persistent profile per capture worker.
- Broad `pkill` is blocked by auto mode: kill your own PIDs.
- No Alegreya/Inter guarantee: open-licence fonts may be fetched from Google Fonts' GitHub into `work/fonts`.
- GTX 1060 6 GB: EEVEE only for finals; Cycles is an overnight job.

## Next candidates (Vlad, 2026-11-10)

Youth evenings — Biserica «Betania» youth (`~/code/youthbanner`, house style `docs/house-style.md`, RO/RU);
Tend; a cleaner Reference76 film. Same two steps: Fable plan → Opus build.
