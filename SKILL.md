---
name: drama-song-ad
description: Make a complete song ad, from nothing to the finished video, in two formats - a drama song ad (a 7-10 minute VSL sung in the first person; the hero falls, then rises) or a pitch song ad (a 1.5-2 minute upbeat sung sales pitch modelled on a reference ad - hook, pains, cause, solution, proof, offer, call to action). Covers intake, reference ad analysis (tempo, key, word density), the script, the song (Suno or ElevenLabs Music) with take checks, timing map, shot plan, character and shot sheets, clips (Seedance 2.0) and the frame-accurate edit with caption files. 9:16, 3D animated look by default, English or Japanese. Every generation is shown first and runs only after approval. Use for "drama song ad", "song ad", "song VSL", "歌広告", "ソング広告", or any ad sung as a song. Works with MaxFusion, Higgsfield and ElevenLabs MCPs, other tools, or by hand.
---

# Drama Song Ad

A song ad is a sales letter sung as a song. This skill makes two formats:

| Format | Length | Shape | Music |
|---|---|---|---|
| **Drama song ad** | 7–10 min | One narrator sings the story of their own fall and rise in the first person. The product shows up only when a close, trusted mentor brings it, about halfway through. The pitch is only the last sixty to ninety seconds. | Slow, clear ballad or R&B |
| **Pitch song ad** | 1.5–2 min | The song itself is the pitch: a question hook, the pains, the real cause, the solution, proof, before → after, authority, the offer, scarcity, a call to action. Usually modelled on a reference ad the user brings. See "Pitch song ad" below. | Upbeat mid-tempo pop, words packed in like talking |

In both, every shot shows the exact line being sung. This skill takes the user from nothing to the finished video. The stages below are written for the drama format; the "Pitch song ad" section lists what changes for the pitch format, and "Japanese song ads" lists what changes when the song is in Japanese.

**Scripts** (in `scripts/`, run with `python3 -I`; install once with `pip install faster-whisper librosa pykakasi demucs`, CPU torch is enough):

| Script | What it does |
|---|---|
| `music_analyze.py <audio>` | Tempo (beat tracker and long-lag autocorrelation), key overall and per 10 s, percussive share, loudness and onset rate per 5 s |
| `find_bar_start.py <drums.wav> <bpm>` | Beat phase and which beat is bar 1 |
| `stem_analyze.py <stems_dir> <bpm> <bar1_s>` | Energy of vocals/drums/bass/other per 4 bars (arrangement arc), vocal range, drum pattern on a 16th grid, chord per bar |
| `mora.py <lyrics> [-v]` | Japanese morae per section, to match a reference song's word density |
| `check_vocal.sh <take> <lyrics-sung.txt> <out.json>` | Separates the vocal with demucs and runs `check_take.py` on it: lines and phrases that were not sung, with times |
| `captions.py <check.json> <lyrics-sung.txt> <lyrics-display.txt> <out_dir> --offset S` | Timing map, SRT captions and a timecoded script from the chosen take |
| `edit.py <run_dir> <version> --name N [--bad JSON] [--shift JSON] [--dry-run]` | The frame-accurate edit and `edit/edl.md` |
| `clip_sheet.sh <clip> <out.jpg>` | Review sheet of a clip (first second at 6 fps, then 1 fps) |
| `preview.sh <master> <out> [MB]` | A 720p copy small enough to send in chat |

---

## Rules

1. **Say it, then wait for a yes.** Before every generation (song, character sheet, shot sheet, clip), show what will be made and the full prompt, then wait for the user to approve. An instruction like "and then generate it" does not replace this. On a re-run, show only what changed.
2. **Never re-generate on your own.** If a result has a problem, report it, suggest a fix, and wait.
3. **Choices are made with cards.** Use `AskUserQuestion`: two to four options, each with a one-line description, the recommended option first and marked "(Recommended)". The user can always pick "Other".
4. **Fixed format.** Always 9:16. The final edit is always 1080×1920. No format questions. Clips may be generated at 720p when the user's plan only allows that (the edit scales them up); say so when it happens.
5. **Default look: 3D animated feature film.** Use it unless the user asks for another look. Describe the look in words; never name a studio.
6. **Generate only with the tools chosen in Stage 00.** On MaxFusion: music `maxfusion_create_music` (Suno V5.5), images `maxfusion_generate_image` (`gpt-image-2`), video `maxfusion_generate_video` (`seedance-2.0`, never 2.5), uploads `maxfusion_upload_asset`. On other tools: the closest match the user has for each job. In manual mode: hand the user each prompt and guide them through running it. Local tools where needed: faster-whisper for word times, ffmpeg for cutting.
7. **On MaxFusion, one new project per ad**, named `Drama Song Ad – <Product>`. Every generation goes into it. On other tools, keep every result for this ad together the way that tool allows.
8. **Never change clip speed.** No speed-up, no slow-down, no stretching. Clips are only cut.
9. **No captions, end cards, badges or buttons unless the user picks them** in the shot plan (Stage 6). Not every ad has an offer or needs graphics.
10. **Soft claims only.** "Supports healthy…", never "cures", "kills" or "fixes". No disease claims. If the user decides the ad's market rules differ (for example an overseas ad that does not follow Japan's 薬機法/景表法), follow their decision and write it in `brief.md`.
11. **No cost guesses.** Quote a cost only when the tool itself returns one (an estimate call), before the user approves.
12. **Plain words, in the user's language.** Write every script line, prompt and message in simple, everyday language. Talk to the user in the language they write in (prompts to the generation tools stay in English).
13. **No line opens with "Okay".** If you have a humanizer skill, run it over the script before the script gate.
14. **Files, not chat.** Scripts and plans are saved in the run folder. Give the user the link and a short note of what changed. Do not paste a full script in chat unless asked.

**Run folder:** `drama-song-ad-<product>/` (a pitch song ad: `song-ad-<product>/`) in the working directory holds `brief.md`, `reference-notes.md` (if there is a reference), `arc.md`, `outline.md`, `script-v<n>.md`, `song/` (takes, `lyrics-sung.txt`, `lyrics-display.txt`, `checks/`, the chosen `song.mp3`), `lyric-timing-map.md`, `shot-plan.md`, `asset-ids.md`, `refs/`, `storyboard/`, `clips/` (with `notes.md`), `edit/`. If the working directory is a git repository, commit and push after each stage.

---

## Stage 00 — Check the tools

Do this before anything else.

1. **Look for the MaxFusion AI MCP** (tools named `maxfusion_*`). If it's there, use it for every generation and go to "Where to start".
2. **If it isn't there, say:**
   "I see that you don't have a MaxFusion account. Do you want me to connect any other MCP so I can help you generate the images, the videos, the song, and so on?"
3. **If they want to connect an MCP:** help them connect it, then use it.
4. **If they say no, say:**
   "If you don't connect, you'll need to take my output and put it into tools like Suno and others yourself to create the materials. Is that something you want to do, or do you want to connect?"
5. **Then follow what the user chooses:**
   - **They have API keys and want specific tools:** use those tools, the way the user asks.
   - **They have other tools available:** use whatever tools they have.
   - **They have no tools:** manual mode. Give them each output ready to paste (the song prompt, every image and video prompt, the files to attach and in what order), tell them which tool to paste it into, and guide them step by step. Ask them to send back each result (song, images, clips) so the next stage can use it.

Every rule and gate in this skill stays the same in every mode. In manual mode, "approve before generating" means the user approves the prompt before they run it.

### Tool notes (what worked with the Higgsfield and ElevenLabs MCPs)

- **Song (ElevenLabs Music v2.5):** make a flow (`creative_create_flow`), add a `music` node with `model_id` `eleven_music_v2_5`, the style prompt as `prompt`, and `model_parameters` `{duration_seconds, lyrics_type: "custom", instrumental: false, lyrics}`. Run it with `estimate_only: true` first and show the user the returned credits, then run with `generations_count: 4` (four takes). Poll `creative_get_flow_run_status`; download each take right away (the URLs expire).
  - Ask for **5–10 seconds more** than the target length. A take asked for exactly the target length can run out of time and drop the last lines.
  - A **key change** written in the style prompt ("modulates up three semitones at 1:19") was ignored in all eight takes. Do not promise one.
- **Images (Higgsfield):** `generate_image_batch` with `gpt_image_2`, `aspect_ratio` 9:16 (16:9 for character sheets), `quality: high`. Characters and the product are saved once as reference elements (`manage_reference_elements`, `create`, from the approved image job) and called in prompts as `<<<element_id>>>`.
- **Clips (Higgsfield):** `generate_video_batch` with Seedance 2.0 (`seedance_2_0`; on lower plans only `seedance_2_0_mini` at 720p works). Pass the shot sheet as a reference element too (`<<<element_id>>>` in the prompt; passing images as `medias` timed out). Set `declined_preset_id` when the tool keeps recommending a preset instead of submitting. Plans cap how many jobs run at once (3 or 6); extra jobs come back as 429 and cost nothing, so send the next batch when the first finishes. Poll with `jobs_wait`.
- **Large files from Google Drive:** the Drive connector downloads only up to 10 MB. For a bigger reference video, ask the user to set the file to "anyone with the link" for a moment and fetch `https://drive.usercontent.google.com/download?id=<id>&export=download&confirm=t`; tell them they can switch it back right after.

---

## Where to start

First card: **"Which format?"** — "Pitch song ad (1.5–2 min, modelled on a reference ad)" or "Drama song ad (7–10 min story)". Recommend the one that matches what the user described; if they brought a reference ad, recommend its format. If they mention or bring a reference ad, do Stage R first.

Second card: **"What do you already have?"**

| Option | One-liner | Start at |
|---|---|---|
| Nothing yet (Recommended) | We build the story, the script and the song together. | Stage 0 |
| A finished script | We check it against these rules, then make the song. | Stage 3 check, then Stage 4 |
| A finished song | Upload it; we time it and go to the visuals. | Stage 5 |
| A song and a shot plan | We time the song and review your plan. | Stage 5, then Stage 6 |

A script or plan the user brings is still checked against this skill. Point out problems once, then follow the user's decision. A character image the user brings replaces that character's sheet. Characters, product refs and elements from an earlier ad for the same product are reused as they are (ask once).

---

## Stage R — Reference ad (when the user brings one)

Learn the reference before writing anything; for a pitch song ad this sets the tempo, the structure and how many words fit in each part. Work in a scratch folder, keep only `reference-notes.md` in the run folder (the reference is someone else's ad: never commit it, never feed its audio into a generation tool).

1. **Get the file** (see "Large files from Google Drive"). `ffprobe` for length and size.
2. **Look:** contact sheet every 2.5 s and the scene cuts (`ffmpeg … select='gt(scene,0.3)'`): cut count, average shot length, the look, characters, whether the sung words are burned in as captions (read them: they are the exact lyrics).
3. **Listen, as numbers:**
   - Words: faster-whisper (`medium`, the song's language). Fix the text from the burned-in captions.
   - Stems: `python3 -m demucs -n htdemucs <audio>` → vocals, drums, bass, other.
   - `music_analyze.py` on the mix: tempo (trust the 8- and 16-beat lags over the beat tracker), key overall and per 10 s (a key change shows up here).
   - `find_bar_start.py` on the drums, then `stem_analyze.py`: what plays in each 4 bars (where the beat comes in, where the bass drops out, where it is fullest), the vocal range (a woman or a man, high or mid), the drum pattern, the chord per bar (I–V–vi–IV and so on).
   - Word density: `mora.py` per section (Japanese) or words per second.
4. **Map the structure** in 4-bar blocks: time, what plays, what is sung, what it does (hook, pains, cause, solution, proof, before → after, authority, offer, scarcity, call to action).
5. Write `reference-notes.md`: format, a table of the music numbers and what each means, the block map, and "what to take for this product". Tell the user the findings in plain words (tempo, key, chords, vocal, density, the arrangement arc, the structure) before writing the script.

---

## Stage 0 — Intake

Ask in one plain message:

- **Product:** name, format (softgels, capsules, powder), how many a day.
- **What it does:** the one-line promise, the ingredients, and how it works in plain words.
- **Sub-avatar:** gender, age, race or cultural world, relationship status, the main physical problem, and the private fear behind it.
- **Offer (if there is one):** discount, guarantee, scarcity line, call to action.
- **Off-limits:** claims legal won't allow, topics to avoid.
- **Brand assets:** product photos, logos, packaging.

If the user has no sub-avatar, suggest three with a card (one line each: who, age, problem, fear).

Then one card for **music genre** (options from the genre list in Stage 4; recommend a genre where the words are easy to hear).

The narrator's voice matches the sub-avatar (a woman's story is sung by a woman). The look is the 3D animated default unless the user asks for another.

Save everything to `brief.md`.

---

## Stage 1 — Three story arcs

The sub-avatar decides everything; no arc is pitched before it is set.

Pitch three different arcs. Each arc is a short block:

| Field | What to write |
|---|---|
| Type | Revenge, reconciliation, or another shape that fits |
| Opening line | The first sung sentence: a humiliation, specific and shocking |
| The partner | Who they are and what they say or do |
| The betrayer | The closest person possible (best friend, sibling, godparent). A reconciliation arc may have none; the enemy is shame |
| The deeper wound | What makes it worse right after the opening |
| Failed fixes | What the hero tried, including friends' advice and a dismissive doctor |
| The mentor | Close (family or near-family), with a visible, credible title (therapist, doctor, clinic owner) and their own proof |
| The truth | The "It's not X, it's Y" line that breaks what the hero believed |
| Dream picture | What the hero wanted from the start, and how the win gives it to them in the same place, in front of the same people |
| Key word | One word tied to how the product works, repeated until it carries a second meaning |

Ask with a card which arc to develop (plus "Mix elements"). Refine it until the user approves. Save to `arc.md`.

⛔ **Gate:** the user approves the arc.

---

## Stage 2 — Twelve-stage outline

Map the arc onto the twelve stages, one or two lines each, with its share of the runtime.

| # | Stage | Runtime | What must happen |
|---|---|---|---|
| 1 | Ordinary world | first few seconds | A glimpse of what is about to be lost |
| 2 | Humiliation (the opening) | 0–5% | The first line shows stakes that are already bad |
| 3 | The wound gets worse | 5–15% | Bad turns worse right away; overheard words or "they all knew" |
| 4 | Frozen | 15–20% | The hero doesn't fight back; they act normal |
| 5 | Seeing it too | 20–25% | The hero looks at their body and agrees with the insult |
| 6 | Failed fixes | 25–35% | Gym, diets, pills, friends' advice, the dismissive doctor. Rock bottom |
| 7 | The mentor | 35–42% | Close, credible, the complete version of the hero |
| 8 | The gift | 42–50% | The truth first, then the product as a physical object |
| 9 | Doubt | about 50% | The hero doesn't believe it, slowly trusts the mentor, often keeps it secret |
| 10 | The climb | 50–70% | Week one to week six, small concrete changes that others notice, each one answering the insult |
| 11 | The win | 70–85% | Same place, same witnesses; the hero gets the dream picture |
| 12 | Coming home | last 10–15% | Direct address ("If you're…"), how it works in one or two lines, the offer if there is one, and a last line that calls back to the opening |

Save to `outline.md`.

⛔ **Gate:** the user approves the outline.

---

## Stage 3 — The script

**Length:** seven to ten minutes sung is about 1,100 to 1,500 words. Aim for about 1,200. Words are sung at about 2.2 per second at mid-tempo (about 1.8 for slow genres, 2.5 for fast pop).

**Format:** section headers in brackets, for example `[Intro, spoken over soft keys]`, `[Verse 1]`, `[Chorus 1]`, `[Bridge]`, `[Outro, spoken over the music]`. Sections follow the story, not pop song form.

**Voice**
- First person, past tense, one narrator who matches the sub-avatar.
- Other characters speak only as quoted lines inside the narration.
- Everyday speech that fits the sub-avatar's world ("ain't", "didn't say nothing") where it's natural.

**Lines**
- Short. One idea per line, most lines under eight words. Each line reads like a caption.
- **No rhymes.** Lines don't rhyme on purpose; rhymes sound catchy and silly.
- Literal and plain. No metaphors, figures of speech or wordplay, with two exceptions only: the key word that carries a second meaning, and plumbing words for how the product works (blocked, backed up, drain, flush, pools).
- Specific numbers and details: ages, years married, times, days, pounds, week numbers.
- Physical objects carry the feeling (a ring, a photo, a phone on the nightstand, a dress that won't zip) and come back later.
- Every painful point is said by someone else as a quote.
- Clear turning lines between sections ("Here's what nobody tells you").
- Counting numbers are spelled out as words. Brand names and web addresses are written the way they should be sung ("brand dot com").

**Chorus**
- Optional. A reconciliation arc works well with a short repeated chorus that states the wound, sung two or three times, then turned around at the win. A revenge arc can go without a chorus and let the key word do that job.

**How it works (the mechanism)**
- Plumbing words: blocked, backed up, drain, flush, pools.
- One enemy behind many symptoms.
- Explain why the failed fixes failed ("you can't burn waste").
- Keep it short; the pain is emotional first.

**The pitch (last sixty to ninety seconds)**
- Direct address with repetition ("If you're… if your… if your doctor says…").
- The product name, what it supports, how many a day.
- If there is an offer: the discount, the guarantee turned around ("Thirty-day money-back guarantee. But six weeks in, you won't be sending it back."), scarcity, "Link below."
- The last line calls back to the opening line.

**Self-check before showing the script:**

- [ ] The opening line is a humiliation, in the first sentence
- [ ] The wound gets worse before anything gets better
- [ ] The hero freezes; no angry outburst
- [ ] The failed fixes include friends' advice and a dismissive authority
- [ ] The mentor is close, has a visible credible title, and their own proof
- [ ] The truth comes before the product
- [ ] The product isn't named before the mentor, or before about halfway
- [ ] The hero doubts it
- [ ] The climb goes week by week, others notice, and it answers the insult
- [ ] The win happens in the same place, with the same witnesses, and gives the dream picture
- [ ] The pitch is sixty to ninety seconds and ends on a callback to the opening
- [ ] No rhymes; no metaphors beyond the two exceptions
- [ ] Claims are soft
- [ ] No line opens with "Okay"; the humanizer pass is done (if available)

Save to `script-v<n>.md`.

⛔ **Gate:** the user approves the script.

---

## Stage 4 — The song

On MaxFusion: `maxfusion_create_music`, Suno V5.5, **Auto duration**, `project_group_id` = the run project. One call gives two takes. On other tools or by hand: Suno (or the music tool the user has), same prompt, auto length.

**Make it in two halves.** A seven-to-ten-minute song doesn't come out of one call. Split the script at a section break near the middle, make each half with the same style prompt, then join them in the edit with a short crossfade on an instrumental gap. The second half's prompt says it continues the same song (same voice, key, tempo).

**Genres** (the Stage 0 card uses these):

| Group | Genres (tempo) | Notes |
|---|---|---|
| Words easy to hear — best | Soul / R&B ballad (70–100) · Upbeat R&B (100–120) · Country / country-pop (90–120) · Gospel-soul (70–100) · Acoustic / singer-songwriter (80–110) · Musical theatre (varies) | Clear words, room for a long story |
| Words get buried — avoid | Dance-pop · House · EDM · K-pop · Reggaeton | Busy music stretches and hides words |

**Prompt template** (the vocal-start line goes first):

```
The song opens with the vocal. The very first sound at 0:00 is her voice singing the first word. Zero seconds of instrumental before the vocal. Style: <genre, feel, key instruments, mood>, <BPM> BPM. <Voice: gender, age feel, tone, delivery>, crisp enunciation, every single word understood, no vocal runs that stretch or blur words. Sung in English. Sing every line exactly once, in order, top to bottom. Do not add ad-libs, backing chants or extra words. Short instrumental ending after the last line.

Use these exact lyrics:

[Verse 1 - vocal starts at 0:00, no intro]
<lines>
[Chorus 1]
<lines>
...
```

- If the script has a chorus, keep the `[Chorus]` sections exactly as written; the "exactly once" line then means each written line, in order, including the written chorus repeats.
- Spoken intro or outro sections are marked in their headers ("spoken over soft keys").
- **Known problems:** an instrumental intro (fix: vocal-start line first); rushed or blurred words (fix: slower tempo, shorter lines); repeated or invented lines (fix: the "exactly once" rule); drifting into another language (fix: "Sung in English").

**Check every take before the user picks** (listening alone misses dropped lines):
1. `scripts/check_vocal.sh song/takeN.mp3 song/lyrics-sung.txt song/checks/takeN.json` — it separates the vocal and lists every line and phrase that was not sung. Whisper on the full mix misses words, so always check the vocal stem.
2. `scripts/music_analyze.py` for tempo and key (and, against a reference, how close each take is).
3. Show the user one table: take, length, where the vocal starts and ends, tempo, key, beat strength, and what is missing or garbled (with the time). Recommend a take, and send the takes as files.
4. Takes drop lines where a section is too crowded (too many morae or words for its bars). If every take drops the same part, the fix is to split that section in two or shorten it, then remake; say so instead of remaking with the same lyrics.
5. If the user picks a take that drops a phrase, say exactly what is missing and offer: keep it (show the meaning in the picture and the caption), remake, or another take. Record the choice.
6. Cut leading silence from the chosen take into `song/song.mp3` (`ffmpeg -ss <first sound>`, a short fade at the end) and write the offset in `asset-ids.md`: every timing after this uses the trimmed song.

⛔ **Gate:** the user listens and picks one take for each half. Record the audio ids in `asset-ids.md`.

---

## Stage 5 — Timing map

Every shot is placed on the exact seconds its line is sung.

1. Download the chosen takes to `song/` and join the halves with ffmpeg (short crossfade on an instrumental gap) into `song/song.mp3`.
2. Get word times with local faster-whisper:
   ```python
   from faster_whisper import WhisperModel
   m = WhisperModel("medium.en", device="cpu", compute_type="int8")
   segs, _ = m.transcribe("song.mp3", word_timestamps=True, language="en")
   ```
3. **Times from Whisper, words from the approved script** (Whisper mishears names).
4. Write `lyric-timing-map.md`: one row per line with start, end, lyric and outline stage. Mark instrumental gaps.
5. Check: the vocal starts at 0:00, every line is sung once in order, nothing is added. If not, go back to Stage 4.

For short, dense songs (the pitch format) time each caption-sized phrase, not just each line: write `song/lyrics-display.txt` (the approved script as it should read on screen, one line per sung line; spaces split captions, `|` splits a caption into the sung phrases) and run `scripts/captions.py song/checks/takeN.json song/lyrics-sung.txt song/lyrics-display.txt . --offset <seconds cut> --name <product>-song-ad`. It writes `lyric-timing-map.md`, the SRT captions and `script-timecode.md`, and keeps a phrase that was not sung as a caption in its gap.

---

## Stage 6 — Shot plan

One shot sheet per time slot. Each sheet is one image with four panels and becomes one video clip. Seedance 2.0 clips run 4 to 15 seconds, so **every slot is 15 seconds or less**. A seven-minute song needs about 35 to 40 sheets.

Table in `shot-plan.md`: sheet, slot (start–end), lyrics, what each of the four panels shows (each panel with its own time and line), characters.

**Rules**
- **Lyric lock:** every panel is tied to the line sung during its seconds and shows what that line says. A panel that doesn't match its line is fixed before anything is made.
- **Story locks:** write down the continuity rules the story needs, and repeat them in every prompt they affect. Examples: who is on which side of the bed and where the camera is; an object that must stay the same (the same cake, the same ring on the same finger); something that must not happen before a certain point (he never photographs her until the graduation).
- **No lip sync.** Characters act the story; they don't sing to the camera.
- **Show the literal line.** Grounded, specific actions, objects, places and faces.
- **Screens face the character, never the viewer.** Show screen content only in an over-the-shoulder shot or a close-up of the hand and phone filling the frame, and cut between the character's face and that close-up.
- **Normal objects used the normal way.** A bill is an email or bank notice, a deadline is a calendar or clock. No magic objects or floating symbols, except simple glowing flow lines inside the body when the mentor explains how the product works.
- **Variety:** no location twice in a row (callbacks excepted), no camera angle twice in a row, a physical action in every panel.
- **Brands appear inside the world** (packaging, the bottle on a counter, an app screen).
- **Callback sections** (an outro that repeats earlier moments) can be cut from approved clips instead of new sheets.
- **Product use lock:** write exactly how the product is held or worn, where it touches the body and what moves, and that it is never used another way. Repeat it in every sheet and clip prompt that shows it, and add it again to each panel where it is in use. (A neck massager that is placed behind the neck like a pillow was drawn hung around the neck until the lock said: "it lies behind the back of her neck like a small pillow; the two large upper nodes stand on both sides of her neck just below the ears and clearly turn; never worn around the neck or over the shoulders".) If the user sends photos of real use, follow them.
- **No readable text anywhere** unless the user asks: calendars without numbers, boxes and uniforms without printing, name badges blank, buttons without labels, phone screens with icons only. Say it in every prompt; AI text comes out garbled.
- **Before and after looks:** say in the plan exactly which panel the hero changes in, and keep flashbacks in the "before" look.

**Captions and end cards:** at this gate, ask one card: **"Add captions, end cards or offer graphics?"** Options: "None (Recommended)", "Captions", "Offer graphics (badge, button)", "Both". Only if the user picks them are they planned (and the panels leave space for them). Otherwise the ad has none.

⛔ **Gate:** the user approves the shot plan.

---

## Stage 7 — Character sheets and brand refs

**Who needs a sheet:** the hero **before** and **after** the change (two sheets, same person), a younger hero if there are flashbacks, the mentor, the partner, the betrayer, and anyone who appears more than once. A user's own character image replaces that sheet.

**Look description** (reused word for word in every image and clip prompt):
"3D animated feature film, stylized CGI in the look of a modern big-studio animated movie: soft subsurface skin, big expressive eyes, appealing rounded shapes, cinematic lighting, highly polished render."
(If the user asked for another look, write its description here once and reuse it.)

**Character sheet prompt** (`gpt-image-2`, 16:9):

```
<Look description> character sheet. One character shown four times on a clean light-gray background: close-up face portrait, full body front view, full body three-quarter view facing left, full body three-quarter view facing right. Neutral expression.
Character: <age, look, skin, hair, eyes, body, distinguishing details, outfit>. Same exact character in all four views, consistent face, hair, outfit and proportions. No text, no logos.
```

For the "after" sheet, attach the approved "before" sheet and say: "the same person as the attached sheet, same face; only <what changed: less swelling, slimmer face, the ring fits> is different."

**Brand refs:** upload product photos, logos and packaging (on MaxFusion with `maxfusion_upload_asset`; otherwise the way the user's tool takes reference images). Look at each file first. Put white or transparent logos on a dark solid background before upload.

⛔ **Gate:** the user approves each sheet. Approved ids go in `asset-ids.md` and are reused in every later prompt.

---

## Stage 8 — Shot sheets

Make **one sheet first as a test**, get approval, then the rest.

**Prompt** (`gpt-image-2`, 9:16):

```
Storyboard sheet, 9:16 image split into a 2x2 grid of four equal panels with thin white gutters, read left-to-right, top-to-bottom. Every panel is a frame from the same scene: <look description>. <Character> is exactly the character from the attached character sheet (<key traits>). [Other characters, same words every time.] Realistic proportions: normal-sized hands, phones and cups. Correct anatomy in every panel: exactly two arms and two legs per person, no extra or missing limbs. Any logo or product is copied exactly from its attached reference image.
Setting: <one place, one light>.
[Story locks that apply to this sheet.]
Panel 1 (top-left), <camera position and angle>: <one clear action> ("<lyric line>").
Panel 2 (top-right), ...
Panel 3 (bottom-left), ...
Panel 4 (bottom-right), ...
```

- Every panel says where the camera is (behind, over-the-shoulder, close-up of hand and phone, front at eye level, top-down, low) and one action.
- Screen content only in over-the-shoulder or hand-and-phone panels; otherwise "the screen is never visible".
- Avoid poses that break limbs (legs over armrests, crossed arms over bodies); prefer simple standing or seated poses.
- References: the character sheets for whoever is in the sheet, plus only the brand refs that sheet needs.

⛔ **Gate:** the user reviews each sheet (or a batch).

---

## Stage 9 — Clips

On MaxFusion: `maxfusion_generate_video`, `seedance-2.0`, `resolution: 1080p`, `aspect_ratio: 9_16`, `ref_image_mode: ingredients`, `project_group_id` = the run project. References: `[shot sheet, character sheet(s), brand refs]`. On other tools or by hand: a video model that takes a storyboard image plus character images as references (Seedance 2.0 if available), 9:16, 1080p.

- **Duration** = the slot rounded **up** to a whole second. The edit cuts it to the exact slot.
- Make one or two test clips first, then the rest in batches.
- **Silent.** The song goes on in the edit.

**Prompt:**

```
9:16 <look description> scene. @image1 is a storyboard to follow, not footage. It never appears in the video. Play its four panels in order as full-frame shots, cutting between them like a film edit where the camera angle changes. Never show the grid, gutters, or multiple panels; every frame is a single full-screen image. @image2 is the character sheet: <character> must match it exactly. [Story locks.] Correct anatomy, normal proportions; screens are only shown where the panel shows them. Audio: silent, no music, no voices.
0.0-X.Xs: panel 1, <action>.
X.X-Y.Ys: panel 2, <action>.
...
The final video never shows @image1 or any reference image, storyboard, grid, white gutter or panel layout. Every frame from the first to the last is newly rendered, full-screen footage.
```

- The sheet-never-on-screen line is always said twice: at the start and at the end.
- Panel times inside the clip follow the lyric times (seconds from the start of the slot).
- Describe screens and effects literally ("the phone screen shows the same photo"), never with technical jargon.
- Brand refs are named in the text: "(the bottle exactly as @image3)".
- With reference elements (Higgsfield), write `<<<storyboard_element_id>>> is a storyboard to follow, not footage…` in place of `@image1`, and each character and the product as `exactly <<<element_id>>> (key traits)`. Add "No text or readable writing anywhere."
- **Review each clip as it arrives** with `scripts/clip_sheet.sh`: a storyboard grid in the first second, the right before/after look, the product used the locked way, no text, panels in order. Write what you see in `clips/notes.md` (length, frames not to use, notes for the edit). Panel timing inside a clip often drifts by a second; that is fine, the clip still fills its slot.

⛔ **Gate:** the user reviews the clips; only the clips they name are redone.

---

## Stage 10 — Edit

Frame-accurate cut to the song with local ffmpeg.

- Download every clip to `clips/clipNN.mp4`.
- Cut points = `round(time × fps)` on the lyric times. Per clip: `trim=start_frame=S:end_frame=S+N,setpts=PTS-STARTPTS,fps=<fps>,scale=1080:1920,setsar=1`, then `concat`.
- The song is the only audio. Output length = song length. libx264 crf 18, aac 192k, `+faststart`.
- Add captions or graphics only if the user picked them in Stage 6.
- Save `edit/<product>-drama-song-ad-v<n>.mp4`, a new version number for every change, and send it to the user.
- `scripts/edit.py <run_dir> <n> --name <product>-song-ad` does all of this from `shot-plan.md` (slot headings `### S01｜0:00.00–0:10.06｜…`), `clips/C01.mp4…` and `song/song.mp3`, and writes `edit/edl.md`. Frames a clip must not use go in `--bad '{"1": [[0, 15, "storyboard grid"]]}'`; a clip that comes up short borrows from its neighbour with `--shift '{"1": -5}'`. Run with `--dry-run` first to see the table.
- **Sending:** chat uploads are capped (about 30 MB): send `scripts/preview.sh` output (720p, about 25 MB) and keep the 1080p master in the run folder (a master over 100 MB needs Git LFS or Drive if the run folder is a git repository).
- **Always hand over the words with times**, even when no captions are burned in: the SRT and `script-timecode.md` from `captions.py` (the approved script with kanji or normal spelling, not the sung spelling). Users add captions in their own editor.

**Check every clip before sending:**
1. **Storyboard showing** — clips can open on the 2x2 sheet for up to about 1.5 s. Step through the first 40 frames and start after the last grid frame.
2. **Frozen start** — the first half second barely moves. Check frame differences and skip those frames.
3. **Fill cut time from neighbouring clips** — the clip before plays a little longer or the next one starts a little earlier. The song and total length never change. Never slow a clip down or add frames.
4. If a gap can't be filled at normal speed, tell the user and ask.

⛔ **Gate:** the user reviews the final video.

---

## Pitch song ad — what changes

Everything above applies, with these changes. Stage R comes first when there is a reference ad.

**Stages 1–2 → one structure card.** No arcs. Map the pitch onto the reference's 4-bar blocks (about 10 s each at 97 BPM). A shape that worked (1:50, 44 bars):

| Time | Bars | Block | Music |
|---|---|---|---|
| 0:00–0:10 | 1–4 | Question hook: "What is going on inside the … of people who …?" | Vocal from 0:00, light beat |
| 0:10–0:20 | 5–8 | Pains: what they tried ("bought the roller, used the cream, went to the salon — and still") | Full beat comes in |
| 0:20–0:40 | 9–16 | The real cause ("It's not X, it's Y") and how it works, in plain words | |
| 0:40–1:00 | 17–24 | Solution, benefits, how to use it, proof (the hero's own result) | Fullest bass |
| 1:00–1:10 | 25–28 | Before → after ("from days of … to days of …") | Bass drops out, lighter |
| 1:10–1:19 | 29–32 | Authority (a credible person who uses it) | Stop-and-go, building |
| 1:19–1:30 | 33–36 | Product name and offer | Fullest arrangement |
| 1:30–1:40 | 37–40 | Guarantee, free shipping, scarcity | |
| 1:40–1:50 | 41–44 | Call to action | Settles and ends |

A recurring character from an earlier ad can be the singer and the proof ("I'm forty-nine and in six weeks…"); a mentor from that ad can be the authority. Do not invent reviews or numbers the brief does not give.

**Stage 3 — the script:**
- Lines can be long and packed (talk-singing); each line is two to four caption phrases separated by spaces.
- **Match the density of the reference block by block** (`mora.py` for Japanese, words per second for English), within about 10%. Save the per-block counts with the script.
- **But keep any one block singable:** the music model drops lines in crowded blocks. A block of five long lines in 8 bars (about 6.5 morae per second) lost lines in seven of eight takes. Over about 5.5 morae per second, split the block into two sections (for example `[Chorus]` and `[Post-Chorus]`) or cut words.
- The pains, cause and offer rules from Stage 3 still apply: literal lines, no rhymes, the guarantee turned around, the last line a call to action.

**Stage 4 — the song:** the style prompt is built from `reference-notes.md`: the vocal-start line, tempo, key, chord progression, instruments, where the beat comes in, the vocal (gender, age, range, "almost like talking, many syllables per beat"), where the bass drops out, the ending time. Describe the style in words; never upload the reference audio. Four takes; check them all (Stage 4 checks) before the user picks.

**Stage 6 — the shot plan:** one sheet per 4 bars (about 10 s), so 11–12 sheets and 45–50 panels for two minutes; one panel per caption phrase or two (about 2.4 s). The cause section is shown as glowing lines inside a semi-transparent body (the only allowed "effect"); the product appears first on a pedestal in warm light at the solution block.

---

## Japanese song ads

- **Two lyric files.** `script-v<n>.md` (and `song/lyrics-display.txt`) is the approved script in normal Japanese with kanji: this is what the user reads and what captions use. `song/lyrics-sung.txt` is what the music model sings: **all hiragana** (katakana loanwords such as ローラー or リラクシー may stay), numbers written as they are read (いちまん さんぜん はっぴゃくえん, よんじゅうにど, いちにち じゅっぷん), phrases separated by spaces, the same lines in the same order. Kanji in sung lyrics get misread (年相応, 七回忌, 横顔 were sung wrong).
- Count density in morae (`mora.py`), not characters.
- Whisper: `medium`, `language="ja"`. It writes numbers as digits; `check_take.py` and `captions.py` turn them back into readings before matching.
- The timecoded script for the user is the kanji version; give the SRT too. Ask once whether captions should use kanji numbers (as in the script) or digits (49歳, 13,800円).

---

## Common problems and the rule that prevents them

| Problem | Prevention |
|---|---|
| Script sounds like a poem or jingle | No rhymes; literal lines; the two metaphor exceptions only |
| Product shows up too early | Not before the mentor, not before about halfway |
| Pitch takes over the story | Pitch is only the last sixty to ninety seconds |
| Song starts with an instrumental | Vocal-start line first in the prompt |
| Words rushed or blurred | Clear-words genre, slower tempo, shorter lines |
| Song too long for one call | Two halves, joined in the edit |
| Shots don't match the words | Timing map and lyric lock on every panel |
| Story details change between shots | Story locks repeated in every prompt they affect |
| Hero looks different before and after | Separate before and after sheets of the same person |
| Lip sync looks wrong | No lip sync |
| Monitors facing the viewer, backwards phones | Over-the-shoulder or hand-and-phone shots only |
| Giant hands, extra limbs | Proportion and anatomy lines; simple poses |
| Storyboard or frozen frames in clips | Stage 10 checks, filled from neighbouring clips |
| Captions or cards nobody asked for | Only if picked in Stage 6 |
| A take silently drops a line | `check_vocal.sh` on every take; crowded blocks split or shortened |
| Kanji or numbers sung wrong (Japanese) | Sung lyrics in hiragana, numbers as readings |
| The song stops before the last line | Ask for 5–10 s more than the target length |
| A key change that never comes | Not promised; the music model ignores it |
| Product used the wrong way (worn instead of placed) | Product use lock in every prompt and usage panel; follow the user's photos |
| Garbled text on calendars, boxes, badges | "No readable text anywhere" in every prompt |
| Reference video too big for the Drive connector | Temporary link sharing and a direct download |
| Final video too big to send in chat | `preview.sh` copy; master kept in the run folder |
