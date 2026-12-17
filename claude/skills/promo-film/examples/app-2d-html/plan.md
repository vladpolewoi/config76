# /brag-slim plan — Reference76

## What it is
An iPhone app plus a small MCP server: you save any reel, video or link from the share sheet with a
spoken or typed note, and Claude Code on your desk fetches it, transcribes it, runs its claims through a
quality gate and files only what survives into your notes — the verdict comes back to the phone.

- **For:** people who save reels "to learn from later" and use Claude Code.
- **Sets it apart:** it doesn't just bookmark — it *judges*. Every save gets a verdict (Keep / Mine /
  Skip), a claim count ("4 of 11 claims kept") and the vault note it landed in. Every save gets a
  film-edge frame number, **№249**, which is also how you ask Claude about it.
- **Funniest true thing:** the gate calls hype what it is — a card that reads `Skip · hype, 0 of 8`.
- **Visual hook:** a saved reel getting stamped *Skip · hype* by Claude.
- **Real UI to show:** share sheet (S2: "Saved to…", tick, 3 s countdown), Claude Code working the queue
  through the `reference76` MCP (list_items → ig-extract → gate → save_result, the skill's real report
  line format), item detail with Claude's result panel (S6b: verdict, A·C·N·F, kept, landed in).
- **Share caption:** "My saved reels finally get watched: Claude Code reads each one, checks its
  claims and keeps the 4 out of 11 that hold up."

## Angle
Your saved reels finally get watched — by Claude Code, which fact-checks them and keeps only what survives.

## Hook
0–4 s: a saved TikTok card, "The one camera setting pros don't want you to know", gets stamped
**Skip · hype — 0 of 8 claims kept** and dims. Line: "Claude watched the reel you saved."

## Highlights
1. **Save** — share sheet opens already saved: tick, "Saved to Video editing", №249, countdown, note.
2. **Read** — Claude Code: `› process my references`, MCP calls, the 11-claim gate filling 4 kept.
3. **Keep** — the verdict lands back on the phone: Keep, 4 of 11 claims kept, grades, kept rules,
   landed in the playbook.

## Punchline / outro
№ mark + "Reference76" + "Save now. Think later." (paraphrase of DESIGN.md's one line: *Save on the
phone in under 3 seconds; think about it later with Claude Code*).

## Tone
Inferred: `default` pacing with soft transitions, refined by the brand's own character — *quick,
exact, a little nerdy*; "a photographer's light table next to a terminal at night". No hype, no confetti
(the design forbids it).

## Visual identity (from `Packages/Reference76Kit/.../Theme.swift`)
- Ground `#0D0D0C` (warm-black film base); surfaces `#171715 / #22221F / #2C2C28`; hairline `#2E2E2A`.
- Text `#F3F0E8 / #A8A498 / #6F6C64`; accent Ice `#9CC7FF` (ink `#071321`); ok `#7FD8A6`.
- Collection dots: Antwarp Blue `#1A7F9E` (Video editing), Vinaceous Tawny `#C56127` (Photo).
- Type: Inter / Inter Display (SF Pro stand-in, as on the boards) + JetBrains Mono for №, meta, grades.
- Radii: card 14, panel 16, chip 18, button 26. No shadows; surface steps + hairlines.
- Motion from the R3 motion board: mark settles 1 → 0.92; tick = fill 200 ms + stroke 250 ms; verdict
  settles 1 → 1.03 → 1; cards stagger 40 ms; week numbers count up.

## Content & privacy
All content is the sample content of the approved design boards (`design/exports/R3-*.png`, `S2`): №249
"3 transitions every editor should know (no plugins)", @cutsbyana, the Lisbon whip-pan note, Keep · 4 of
11, grades 7·6·8·9, "Playbook — Gestures & Drag". The hype reel title and its №231 are a **fictional
stand-in**. Photos are crops of the boards' stock images. Nothing from the server DB, the vault, tokens or
the LAN address is on screen.

## Music
120 BPM (beat 0.5 s, bar 2 s), A minor, 22 s = 11 bars, synthesised in numpy. Night-terminal lo-fi house:
soft pad + plucked arpeggio, sub bass, four-on-the-floor from the reveal. Chords change on the cuts:
Am9 (0–4) · Fmaj7 (4–7) · Cmaj7 / G6 (7–11) · Am9 / Fmaj7 (11–15) · Cmaj7 / G6 (15–19) · Am9 ring-out (19–22).
SFX in key, on the same grid: low stamp thump on the verdict (1.0), riser into the reveal, bell on the
mark (4.0), two-note tick chime on "Saved" (7.75), soft 16th-grid key clicks while typing, the gate's
four kept claims as four plucked notes A–C–E–A, a chime on the verdict settle (15.5), filtered whooshes
landing on every cut.

## Storyboard (1920×1080, 30 fps, 22.0 s)

| # | Scene | Time | Beats | On screen | Read |
|---|---|---|---|---|---|
| 1 | Hook | 0.0–4.0 | 8 | Card with TikTok thumb rises in; "Claude watched the reel you saved." (left). Beat 2: stamp **Skip · hype**, mono "0 of 8 claims kept"; card dims like a Skip in the Done list. | 6 + 7 words, settled ≥ 2.6 s each |
| 2 | Reveal | 4.0–7.0 | 6 | Dip through ground. № mark scales 1.15 → 1 → settles, "Reference76" wordmark, "Your saved reels, read by Claude Code." + mono "iPhone · share sheet · Claude Code via MCP". | 7 words, 2.3 s |
| 3 | Save | 7.0–11.0 | 8 | Left: `01 · save` + "Share any reel. Say why you saved it." Right: phone (bleeds off bottom), reel behind, sheet slides up, tick fills + draws, "Saved to Video editing", №249, countdown runs, note types "Try the whip-pan on the Lisbon b-roll", Done pressed. | 8 words, 3.2 s |
| 4 | Read | 11.0–15.0 | 8 | Left: `02 · read` + "Claude Code fetches it and checks every claim." Right: terminal: `› process my references`, MCP calls appear one by one, gate row of 11 squares fills (4 kept in Ice), report line `№249 · Keep · 4 of 11 kept → Playbook — Gestures & Drag`. | 8 words, 3.2 s |
| 5 | Keep | 15.0–19.0 | 8 | Left: `03 · keep` + "Only what survives lands in your notes." Right: phone, item detail Done: result panel slides up, **Keep** settles 1 → 1.03 → 1, grades count, kept rules stagger, "Landed in" rows. | 7 words, 3.0 s |
| 6 | Outro | 19.0–22.0 | 6 | № mark + Reference76 + "Save now. Think later." + mono "iPhone app + MCP server for Claude Code". Music rings out. | 4 words, 2.5 s |

Sum: 4 + 3 + 4 + 4 + 4 + 3 = 22 s. Every cut (4, 7, 11, 15, 19) is on a beat; chord changes land on them.

Transitions: old content out (fade + 24 px drift, 0.25 s) then new content in — never a crossfade of two
busy layouts. Hook → reveal dips through the ground.

**Poster / frame 0:** the settled Keep frame (≈ 18.3 s) — phone verdict panel + headline.
