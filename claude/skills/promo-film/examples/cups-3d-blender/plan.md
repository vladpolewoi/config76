# brag-plan — «Он это сказал»: the pastors' cups, demo film for the team

Story plan only (Fable). Look, materials, grading, type styling and timbres are the builder's (Opus),
except where a line below says the story depends on it. Written 2026-11-10 against 18 cups.

## 0. Answers before planning (brag §1)

- **What is it?** Paper cups for the surprise Year-of-the-Pastor service: each carries one saying of one of
  the church's three pastors, a linocut-style picture of it, his name, and a QR that opens the recording at
  the moment he said it, with the service date printed under the QR.
- **Who is it for, what does it do for them?** The organisers (Даник Возиян, the sisters' and brothers'
  departments), on phones, in a Telegram chat. It lets them see the set before print and feel two things:
  *these are beautiful* and *these are really his words*.
- **What sets it apart?** The proof. Every phrase has a date and a recording behind it.
- **Strongest claim (true, checkable):** the date in the film = the date printed on the cup = the service
  the QR opens.
- **Visual hook:** a cup turns: picture → his words → QR. The cup cannot show picture and saying at once
  (the spread covers ~190° of the wall), so *turning it* is the product in use.
- **Real thing shown:** the real print wraps on the real cup geometry, the real QR codes, the real dates.
- **Tone:** `polished` — calm, warm, restrained — opening on a smile (the pastor's own joke).
- **Share caption:** see `share-copy.txt`.

## 1. Angle

**Each cup is a Sunday you were at: the day he said it, a picture of it, and a QR that lets you hear it
again.** The film's own text is only ever the *lead-in* («15 марта 2026 Александр Гырбу сказал:»); the
*punch line* is always delivered by the cup itself as it turns — the same lead-in/punch structure the cups
are typeset in.

Arc: **smile → faith → "we"**. Гырбу's joke the sisters' department will recognise in one second →
Севастьян's step of faith (the richest picture) → Возиян's «Мы нужны друг другу» → cut to all 18 standing
together.

## 2. Format

- **Vertical 1080×1920, 30 fps, 650 frames = 21.67 s.** H.264 yuv420p + AAC, `+faststart`.
- Why vertical: watched on phones; opens full-screen on tap; one cup is nearly square, so the lead-in sits
  above it instead of shrinking it; the 18 stack up the frame. Landscape would show a cup at a third of the
  size on a phone.
- Why 21.67 s and not 20.0: the three sayings are 4, 8 and 12 words; at 0.3 s/word plus a turn each, plus
  the QR beat and a readable end title, 26 beats is the shortest honest fit. Inside brag's 15–25 s.
- **Text-safe area** (Telegram's player chrome, rounded bubble): x 72–1008, y 180–1690. All film text
  inside it. Film text ≥ 56 px for main lines, ≥ 40 px for second lines.
- **It must work with the sound off** — Telegram autoplays muted. Nothing in the story depends on audio.

## 3. Material and the wrap argument

Builder takes one argument, `--wraps one-ink | colour`:

| set | file per cup |
|---|---|
| one-ink (approved) | `results/cups/print/ru/<id>/flat.png` |
| colour (in progress today, may change) | `results/cups/print/ru/colour/<id>.png` |

- Ids = `[d["id"] for d in cup_designs.DESIGNS]` (`bin/cup_designs.py`); today 18, six per pastor, both sets
  complete. **Re-count at build time**; the number in the end title and the caption is that count.
- **Never mix sets in one film.** If the chosen set lacks any id, stop and report — do not fall back per cup.
- Read-only on `results/`, `design/`, `bin/`. Copy what you need into `brag-output/work/`. Another session
  is editing the cup designs; touch nothing outside `brag-output/`.
- Flatten each RGBA wrap onto white board (#FFFFFF) before using it as a texture.

### Cup and wrap geometry (from `bin/cup_render.py`, `bin/cup_viewer.py`)

- Wall: Ø 53.34 mm bottom, Ø 74.55 mm top, 85.4 mm high; rolled rim to Ø 79.8, total height 88; empty cup,
  white paper inside.
- Wrap file 5760×2208 = 24 px/mm, u −120…+120 mm, z −3…89 mm. Wall texture = crop **x 469…5291,
  y 86…2136** (u ±100.44 mm, z 85.4→0). It wraps **by angle**: u → φ = u / 31.9725 mm, i.e.
  **1.792° per mm**; z maps linearly up the wall; seam at the back.
- **Yaw** = which u faces the lens (same numbers the project's mockups use):

| name | u (mm) | yaw | what faces the lens |
|---|---|---|---|
| ART | −31.5 | −56.5° | the arched picture, «ГОД ПАСТЫРЯ · 2026» under it |
| TEXT | +21.5 | +38.5° | the saying, the name, «ПАСТОР ЦЕРКВИ «ВИФАНИЯ»» |
| QR | +76.0 | +136.2° | the QR dead centre, «ПОСЛУШАТЬ», the service date |

- **Turn direction, always the same:** yaw increases; the print travels right → left across the front, so
  the picture leaves on the left and the words read in from the right. The cup turns, the camera does not
  orbit. Check first: at ART the picture is centred and upright; at TEXT the type reads left to right, not
  mirrored.
- Reference renders of all four views: `design/previews/<id>-{art,front,text,qr}.*.png` (one-ink) and
  `col-<id>-…` (colour); whole set: `results/cups/print/colour-ru.png`, `sheet-ru.png`.

## 4. Cast

Three heroes, one per pastor, equal grammar (picture → turn → words). The other 15 appear only in the
final scene.

| # | cup id | pastor | on the cup (as printed) | words | service date | QR target |
|---|---|---|---|---|---|---|
| H1 | `girbu-sestry` | Александр Гырбу | Не стареют **только сёстры.** | 4 | 15 марта 2026 (Sunday) | `https://youtu.be/Uxjk7XfT48M?t=56` |
| H2 | `sevastian-shag` | Дмитрий Севастьян | Бог сделал всё. Человек должен сделать **шаг веры.** | 8 | 7 июля 2024 (Sunday) | — (not shown) |
| H3 | `vozian-pastyri` | Николай Возиян | Церковь нуждается в пастырях, а пастыри — в церкви. **Мы нужны друг другу.** | 12 | 29 марта 2026 (Sunday) | — (not shown) |

Dates and the QR target come from `cup_designs.DESIGNS[...]["src"]` / `listen_url()` / `service_date()`.
**Assert the strings below against that data at build time; if they differ, the data wins and you report it.**

Why these: H1 is the shortest line, his own catchphrase («как я люблю говорить»), and it is about half the
audience — recognition in under two seconds. H2 has the picture Vlad worked on most (Peter stepping onto the
water). H3 is the sentence the whole service stands on, and its picture is a shepherd with his flock.

If a hero is ever swapped, the hold limits are: H1 ≤ 5 words, H2 ≤ 8, H3 ≤ 13.

## 5. Tempo and beat grid

**72 BPM. 1 beat = 25 frames = 0.8333 s. 26 beats = 650 frames.** Beat n starts at frame (n−1)×25.
Frame 0 is the first frame of beat 1. Every cut, every landing of a turn and every sound sits on this grid.

| beat | frame | time | event |
|---|---|---|---|
| 1 | 0 | 0.00 | **Film starts already running** — H1 picture, lead-in on screen. No fade from black. |
| 2 | 25 | 0.83 | H1 turn ART→TEXT begins |
| 3 | 50 | 1.67 | **H1 words land** |
| 5 | 100 | 3.33 | H1 turn TEXT→QR begins, camera pushes in |
| 6 | 125 | 4.17 | **QR lands**, cup and camera freeze |
| 7 | 150 | 5.00 | viewfinder corners close on the QR |
| 9 | 200 | 6.67 | **CUT** → H2 picture |
| 10 | 225 | 7.50 | H2 turn begins |
| 11 | 250 | 8.33 | **H2 words land** |
| 14 | 325 | 10.83 | **CUT** → H3 picture |
| 15 | 350 | 11.67 | H3 turn begins |
| 16 | 375 | 12.50 | **H3 words land** («Мы нужны друг другу.») |
| 21 | 500 | 16.67 | **CUT** → the stand, three heroes on the front step |
| — | 519, 525, 531, 538, 544 | | rows 2–6 arrive (16th notes) |
| 23 | 550 | 18.33 | **Final chord. End title fully on.** |
| end | 650 | 21.67 | |

Three cuts: frames **200, 325, 500**. Scene lengths 8 + 5 + 7 + 6 beats: the picture–turn–words motif
repeats three times with holds of 2, 3 and 5 beats — each saying is longer and is held longer.

## 6. Storyboard

Framing names used below:
- **A-frame** (hero): one cup, centred, rim ≈ 900 px wide, rim top at y ≈ 620, base ≈ 1620. Lens long,
  camera a little above the rim (as in the project's mockups) so the mouth reads as an ellipse. Lead-in
  text in the zone y 190–540, above the rim, never touching it.
- **B-frame** (QR): closer, so the QR is **≥ 240 px wide**; QR, «ПОСЛУШАТЬ» and the printed date all
  inside the frame and centred; film text still in the top zone, clear of the rim.
- **Wide** (final): described in scene 4.

### Scene 1 — hook · H1 `girbu-sestry` · beats 1–8 · frames 0–199 · 6.67 s

| frames | cup | camera | film text |
|---|---|---|---|
| 0–24 | at ART, creeping the last 4° into place (−60.5° → −56.5°): the bouquet in its arch | A-frame, very slow push | **D1** fully on from frame 0 |
| 25–49 | turns ART → TEXT (95°), ease in-out, lands exactly on 50, no bounce | A | D1 |
| 50–99 | TEXT, yaw fixed: «Не стареют только сёстры.» + «Александр Гырбу» | A, push ≤ 3 % | D1; fades out 100–106 |
| 100–124 | turns TEXT → QR (98°), lands on 125 | pushes A → B, arrives on 125 | **Q1** fades in 107–113 |
| 125–199 | QR, **completely still** (cup and camera) | B, locked | Q1. At 150: four thin viewfinder corners close in around the QR (6 frames, from 1.25× to 1.0×, never covering modules or quiet zone, never covering the printed date) and stay. |

- **D1** (two lines): «15 марта 2026» / «Александр Гырбу сказал:»
- **Q1** (two lines): «Не верите?» / «QR откроет запись на этих самых словах.»
- What it must do: by 1.7 s a stranger has seen a beautiful picture become a sentence with a name under it;
  by 6 s they know the QR is the proof. The date in D1 and the date printed under the QR are the same
  date — keep the printed one legible in B-frame, that match is the point of the beat.
- The QR on screen is the real one from the wrap. Do not redraw, simplify, blur or animate it.

### Scene 2 — H2 `sevastian-shag` · beats 9–13 · frames 200–324 · 4.17 s

| frames | cup | camera | film text |
|---|---|---|---|
| 200–224 | at ART, same 4° creep: Peter stepping onto the water | A-frame, slow push | **D2** on from the cut |
| 225–249 | turns ART → TEXT, lands on 250 | A | D2 |
| 250–324 | TEXT, yaw fixed: «Бог сделал всё. Человек должен сделать шаг веры.» + «Дмитрий Севастьян» | A, push ≤ 3 % | D2 |

- **D2**: «7 июля 2024» / «Дмитрий Севастьян сказал:»
- Cut in hard on the beat from the QR close-up; no transition effect.

### Scene 3 — H3 `vozian-pastyri` · beats 14–20 · frames 325–499 · 5.83 s

| frames | cup | camera | film text |
|---|---|---|---|
| 325–349 | at ART, 4° creep: the shepherd and his flock, sun over the hills | A-frame — **same framing as the last frame of scene 2**, so the cut reads as the same cup with a new print | **D3** on from the cut |
| 350–374 | turns ART → TEXT, lands on 375 | A | D3 |
| 375–499 | TEXT, yaw fixed: «Церковь нуждается в пастырях, а пастыри — в церкви. Мы нужны друг другу.» + «Николай Возиян» | A, the slowest, longest push of the film (≤ 5 %) | D3 |

- **D3**: «29 марта 2026» / «Николай Возиян сказал:»
- This is the film's long hold (4.17 s). Nothing else moves. Let it be quiet.

### Scene 4 — all of them · beats 21–26 · frames 500–649 · 5.0 s

**The picture:** a plain stepped stand, six steps, like choir risers. Three columns, one per pastor —
left Севастьян, centre Возиян, right Гырбу — six cups deep. Every cup at ART (pictures to the lens).
The front step holds the three heroes we have just met.

| step (front → back) | left · Севастьян | centre · Возиян | right · Гырбу |
|---|---|---|---|
| 1 | `sevastian-shag` | `vozian-pastyri` | `girbu-sestry` |
| 2 | `sevastian-pokayanie` | `vozian-sluzhenie` | `girbu-transformare` |
| 3 | `sevastian-molchanie` | `vozian-cerkov` | `girbu-blagodarnost` |
| 4 | `sevastian-ispytaniya` | `vozian-poklonenie` | `girbu-lico` |
| 5 | `sevastian-dary` | `vozian-shtil` | `girbu-ropot` |
| 6 | `sevastian-sud` | `vozian-semya` | `girbu-sovet` |

(Steps 2–6 may be re-ordered within a column for the look. Step 1 and the columns are fixed.)

| frames | action | film text |
|---|---|---|
| 500 | **CUT** to Wide. The three heroes already stand on the front step, pictures facing; five empty steps behind them. Camera drifts back/up very slowly for the whole scene (≤ 3 %). | — |
| 501–544 | Rows 2–6 take their places like a choir filing onto risers: each row is a file of three cups sliding along its own step, from alternating sides (row 2 from the left, 3 from the right, 4 left, 5 right, 6 left), ease-out, ≈ 18 frames each, **landing on frames 519, 525, 531, 538, 544**. No rotation, no bounce, no pop-in. | title fades in 538–549 |
| 550–649 | Everything in place and still; only the camera drift. | **T** fully on from 550 |

- **T** (two lines): «18 фраз наших пасторов» / «К 20 декабря. Пока — сюрприз.»
  («18» = the counted number of cups.) Keep line 2 on its own layer so a later public cut can drop it.
- Requirements for Wide: all 18 arched pictures fully visible in the final frame (nothing hidden behind the
  cup in front — that is what the steps are for; ≈ 72 mm rise per ≈ 105 mm of depth does it at a low
  camera); front cups ≥ 220 px wide, back row ≥ 130 px; the set sits in y ≈ 600–1690; the title has the
  zone y 190–540 to itself; the stand stays visually quiet.
- Why a cut and not a pull-back from scene 3: the hero close-ups stay clean (no steps or rims behind the
  type), and the cut lands on the dominant chord so the five arrivals run up into the final chord.

## 7. All film text, word for word (RU only)

| id | text | frames fully on | words | needs | has |
|---|---|---|---|---|---|
| D1 | 15 марта 2026 / Александр Гырбу сказал: | 0–99 | 6 | 1.8 s | 3.3 s |
| Q1 | Не верите? / QR откроет запись на этих самых словах. | 113–199 | 9 | 2.7 s | 2.9 s |
| D2 | 7 июля 2024 / Дмитрий Севастьян сказал: | 200–324 | 6 | 1.8 s | 4.2 s |
| D3 | 29 марта 2026 / Николай Возиян сказал: | 325–499 | 6 | 1.8 s | 5.8 s |
| T | 18 фраз наших пасторов / К 20 декабря. Пока — сюрприз. | 550–649 | 9 | 2.7 s | 3.3 s |

Text read off the cup (settled, facing, yaw fixed):

| cup | frames | words | needs | has |
|---|---|---|---|---|
| H1 saying + name | 50–99 | 4 | 1.2 s | 1.67 s |
| H2 saying + name | 250–324 | 8 | 2.4 s | 2.5 s |
| H3 saying + name | 375–499 | 12 | 3.6 s | 4.17 s |

That is the whole script. No other words appear in the film. Spelling of names as on the cups
(Севастьян with ь). Typographic quotes « », long dash —, no hyphen-minus in visible text.

Story-level styling only: the film's text must read as the film speaking, not as print on the cup — a
neutral dark, not a pastor's ink or accent; never laid over a cup. Using the cups' own families (Alegreya,
Alegreya Sans SC) keeps one voice; sizes, weights, placement inside the zone are the builder's. One text
block at a time: old out, then new in; never two crossfading.

## 8. Sound

Calm, warm, chorale-like; a small piece with a beginning and an ending, not a loop. Synthesised (numpy /
sox), nothing downloaded. One beat grid from frame 0 for everything.

- **Key D major, 72 BPM, 26 beats.** Music sounds from frame 0 (no silent lead-in), ends by decaying to
  silence inside the last second.
- **Voices (three, no more):** a soft organ/harmonium-like pad for the chords; a felt-piano or harp-like
  struck tone for a sparse melody; a round bass with audible harmonics (phone speakers have no sub — keep
  its sense above ~120 Hz). **No drums, no risers, no impacts, no whooshes on cuts.**
- **Chords by beat:**

| beats | chord | picture |
|---|---|---|
| 1–2 | D | H1 picture, turn |
| 3–4 | Bm7 | words land on 3 |
| 5–6 | G | turn, QR lands on 6 |
| 7 / 8 | Asus4 / A | scan tick on 7 |
| 9 | Bm | cut, H2 picture |
| 10 | G | turn |
| 11–12 | D/F♯ | words land on 11 |
| 13 | Asus4 → A | |
| 14 | D | cut, H3 picture |
| 15 | D/F♯ | turn |
| 16–17 | G | «Мы нужны друг другу» lands on 16 |
| 18–19 | Em7 | |
| 20 | Asus4 | |
| 21–22 | A7 | cut, the stand; five-note run |
| 23–26 | D (add9) | final chord, title; ring out |

- **Melody:** one clear note on each landing (beats 3, 6, 11, 16, 23), a chord tone in octave 4–5, with at
  most one or two passing notes between; the phrase after beat 16 is the simplest and longest-held.
- **Effects, in the key and in the same room, 10–12 dB under the music:**
  - each turn (beats 2, 5, 10, 15): a soft paper/air swell, filtered noise rising for the beat and ending
    exactly on the landing;
  - each landing (3, 6, 11, 16): the melody note doubled by a small bell;
  - beat 7 (frame 150): one quiet tick as the viewfinder corners close;
  - frames 519, 525, 531, 538, 544: five ascending plucked notes of D-major pentatonic, each with a barely
    audible "set down" under it; they resolve into the final chord at 550;
  - cuts get the chord change and a bass note, nothing else.
- **Mix:** one shared reverb, nothing harsh; ≈ −16 LUFS integrated, true peak ≤ −1.5 dB, mono-safe.

## 9. Poster

**Frame 620** — the settled final frame: all 18 on the stand, title fully on. Save as `brag.jpg` and bake
it in as frame 0 of `brag.mp4` (replace frame 0, do not add a frame). It says what this is at chat-bubble
size. If it reads as too busy that small, the fallback is frame 450 (H3 at TEXT, «Мы нужны друг другу.»).

## 10. Must not

- No words, numbers or claims beyond section 7 and what is printed on the wraps. In particular: no hours
  of sermons, no counts other than the counted cups, no "напечатаны" (these are renders of print files),
  no testimonials, no church logo (there is no official one), no Bible verse.
- No pastors' faces, photos, likenesses or voices; no sermon audio; no AI-generated people. No hands,
  phones, tea, steam, church interior, props.
- Do not alter a wrap: no recolour, re-typeset, crop, mirror, sharpen-to-fake. The on-screen ink colours
  must match the wrap files (watch the view transform); white board reads as white paper.
- Do not replace or tidy the QR. Keep frames 125–199 still.
- No fade from black, no logo sting, no end credits, no stock music.
- Do not move a cut or a landing off its frame; hold times in section 7 are minimums.
- Do not publish, upload or send the film anywhere (no artifact, no Telegram, no YouTube). It stays a file
  until Vlad sends it himself; the pastors must not see it before 2026-12-20.
- Do not write outside `brag-output/`.

## 11. Checks before delivery

1. Stills at frames 12, 37, 75, 112, 160, 212, 237, 300, 337, 362, 450, 505, 531, 620: no overflow, no
   text over a cup, nothing outside the safe area, no muddy mid-transition.
2. Frame 160: decode the QR from the rendered frame (zxing, as the cup pipeline does) — must equal
   `listen_url(BY_ID["girbu-sestry"])`. Report pass/fail; a fail is a framing fix, not a QR edit.
3. Frame 75 / 300 / 450: every printed line of the saying and the name is inside the visible wall and
   legible at phone size (view the still at 390 px wide).
4. Frame 620: count 18 pictures, each whole.
5. Watch once with the sound off: the story still lands.
6. Deliver `brag-output/brag.mp4`, `brag.jpg`; `share-copy.txt` is already written (update only the number
   if the count changed); intermediates in `brag-output/work/`. With both sets: `brag-one-ink.mp4` and
   `brag-colour.mp4`, same timeline.

## 12. Open for Vlad

1. Which wrap set the team sees — colour, one-ink, or both files.
2. Order: Гырбу opens with the joke, Возиян closes with «Мы нужны друг другу» and stands in the centre
   column. Fine for a three-pastor tribute, or should the order follow the usual Возиян · Севастьян · Гырбу?
3. «Пока — сюрприз.» in the end title — keep it in the picture, or caption only?
4. 21.7 s rather than 20.0 (reason in section 2).
