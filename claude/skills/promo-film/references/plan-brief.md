# Plan brief — template for the Fable 5.2 story lead

Fill the `<…>` parts; keep the rest. A filled example that produced the cups film:
`plan-brief.cups-example.md`.

---

You are the story lead for a short <demo / launch / promo> film of <subject>. Your job is the PLAN only: angle,
storyboard, beat map, exact on-screen text, sound plan. Another agent (Opus) will design and build it from your
plan in <Blender / HTML frames> + ffmpeg, so write it so a builder can execute it without guessing. Do not build,
render or install anything. Vlad's rule: Fable writes the story, Opus does the look — describe *what happens and
why* precisely, and leave colour grading, materials and typography styling to the builder except where the story
depends on them.

**Method:** follow the plan stage of `/brag-slim` — read `~/.claude/skills/promo-film/vendor/brag-slim/SKILL.md`
(§1 "Then, for every input" questions, §2 Plan, Creative laws, Tones, Sound). Its laws apply: 15–25 s, hook first,
show the real thing, every cut on the beat, ~0.3 s per word for text meant to be read, every frame postable.

**The subject** (project `<repo path>`, your working directory): <what it is, who it's for, the occasion, what is
real and provable about it>. Read for context: <docs, data files, the "proof" source>.

**Audience and channel:** <who watches, where, on what device, in which language>. <Privacy: e.g. must not go
public before <date>.> It should make them feel <the one feeling>.

**Format:** you choose and justify (phones in Telegram/Instagram suggest vertical 1080×1920). ~20 s, 30 fps.

**The material the builder has:** <asset paths and their geometry/format; existing mockups to look at (≤ ~10
images with the Read tool); what is NOT available, e.g. no voice clips>. Machine: Blender 5.2 on a GTX 1060 6 GB
(EEVEE ≤ ~2 s/frame at 1080p; Cycles too slow), Chrome headless for 2D/type layers, ffmpeg. Sound = real library
music + real SFX/foley (Vlad finds synthesis "too low-level"): plan the sound design and name candidate tracks.

**Decide in the plan:** which items appear (heroes vs. the rest), camera/action per scene, all on-screen text word
for word, tempo and beat grid with every cut on a beat, the sound, the poster frame, the share caption (1–2
sentences, the audience's language), and a must-not list (no invented claims, no fake numbers). One version only
(the final look) unless the brief says otherwise.

**Write:** `<repo>/brag-output/brag-plan.md` and `<repo>/brag-output/share-copy.txt`. Touch nothing else in the repo.

**Final answer (≤ 200 words):** the angle in one sentence, the format, the storyboard (scene · seconds · items),
and any open question for Vlad.
