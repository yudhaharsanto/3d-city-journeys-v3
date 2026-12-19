# 3D City Journeys V3

An agent skill for creating, revising, and storyboarding **24-second vertical 3D travel films and animated maps** — the "Tugu KRL V3" look: a floating miniature world in warm morning light, six cinematic shots, world-anchored map pins, a gold route trace, and a closing orbit around the complete diorama.

Use it for city tours, single landmarks, neighborhoods on foot, natural landscapes, transport stories (train, ferry, bus, tram), and miniature dioramas. It ships with:

- the written **skill + production guide**, so any capable coding agent can run the workflow end to end;
- a **prompt collection** (8 ready prompts + delivery modifiers + a tool-agnostic prompt);
- a **renderer** (C++ CPU rasterizer with OpenMP + Python compositor) that produces the finished MP4;
- a complete, playable **Yogyakarta / Tugu Station preset** with real OpenStreetMap-derived geometry, eight moving KRL cars, typography, and music;
- a **fictional "Port Azure" waterfront generator** that builds a train-free demo scene from scratch.

> The skill name is a production reference only. Films always get a place-specific English title of two to six words (e.g. *"Tugu Station"*, *"The River Walk"*).

| Original V3 frames — Yogyakarta (`references/v3.jpg`) | Fictional waterfront example (`references/waterfront.jpg`) |
|---|---|
| ![Yogyakarta V3 frames](references/v3.jpg) | ![Port Azure waterfront frames](references/waterfront.jpg) |

---

## Table of contents

1. [The V3 formula](#the-v3-formula)
2. [Repository layout](#repository-layout)
3. [Requirements](#requirements)
4. [Quick start](#quick-start)
5. [How the pipeline works](#how-the-pipeline-works)
6. [CLI reference — `scripts/produce.py`](#cli-reference--scriptsproducepts)
7. [Project files in a working copy](#project-files-in-a-working-copy)
8. [Customizing a film (`story.json`)](#customizing-a-film-storyjson)
9. [Geometry format (`meshes.npz`)](#geometry-format-meshesnpz)
10. [Reviewing output (`scripts/check.py`)](#reviewing-output-scriptscheckpy)
11. [The included scenes](#the-included-scenes)
12. [Prompt collection](#prompt-collection)
13. [Attribution, fonts and limitations](#attribution-fonts-and-limitations)

---

## The V3 formula

Every film is **576 frames at 24 fps = 24.0 s**, vertical **9:16**, default delivery **720 × 1280 MP4 (H.264 + AAC)**. Six shots, joined by direct cuts at frames **97, 229, 321, 420 and 504**. Frame `f` starts at `(f−1)/24` s; ranges in `cut.json` are end-exclusive.

| Shot | Frames | Seconds | Place / landmark | Transit variation |
|------|--------|---------|------------------|-------------------|
| 1 | 1–96 | 0–4.0 | Glide over an oblique map. Reveal the place title and one or two pins. | Set terminal and destination in the street grid. |
| 2 | 97–228 | 4.0–9.5 | Follow rooftops, a riverbank, a ridgeline, or a street; foreground passes at a different speed. | Track the vehicle from three-quarters toward a side view, matching its speed. |
| 3 | 229–320 | 9.5–13.333 | Descend to street level or frame an identifying detail. | Move backward ahead of the approaching vehicle, keeping the front sharp. |
| 4 | 321–419 | 13.333–17.458 | Reveal the main subject with a controlled forward move or orbit. | Frame the entrance/destination and its real signage. |
| 5 | 420–503 | 17.458–20.958 | Trace a path or show how the site relates to its surroundings. | Show a verified or clearly illustrative connection onward. |
| 6 | 504–576 | 20.958–24.0 | Pull out and orbit the complete miniature by ~13°, fade in title, subtitle and credits. | Same closing rhythm. |

**Visual direction** (full spec in [`references/style.md`](references/style.md)):

- Match local roof shapes, textures, density, vegetation and terrain. One consistent sun direction, warm morning light, contact shadows, subtle distance haze, depth-based blur behind/in front of the subject.
- Render at **2×** display size and downsample (BOX). Moving shots blend samples at `f−0.30, f, f+0.30` with weights `24.5% / 51% / 24.5%`, never across a cut. Text is composited **after** blur.
- Typography: **Inter Bold** for titles (78 px opening near (41,161), 63 px lower headings, 77 px centered closing title) and **DM Mono** for the 19 px location line near (45,105), 21 px uppercase captions and credits. Lower captions animate in over 8 frames starting at 105, 229, 325 and 420.
- Palette: white `#FCFDFE` over a soft navy gradient; navy `#0F2435` label pills; pins in orange `#F66B35` and blue `#1979CF` (gold `#FFB632` for a third); accents `#FFB632`; route line `#FFAD1F` with cream and navy outlines.
- Pins rise at frames 10 and 17 over 9 frames; the route eases from frame 423 to 481; the destination label appears from frame 478.
- Closing shot: the miniature floats over a midnight-blue gradient with a faint grid; region line, closing title, subtitle and two credit lines fade in.

For other durations or frame rates, scale cumulative cut times, round once per boundary, and update the fixed ranges in `shot.py` / `compose.py` / `check.py`.

---

## Repository layout

```text
.
├── SKILL.md                        # The skill definition agents load (workflow + rules)
├── README.md
├── 3D-City-Journeys-V3-Prompts.md  # Same content as references/prompts.md (stand-alone copy)
├── agents/
│   └── openai.yaml                 # Agent interface manifest (display name, default prompt, icon)
├── references/
│   ├── style.md                    # Visual + production guide, timing, file formats
│   ├── prompts.md                  # Prompt collection
│   ├── v3.jpg                      # Contact sheet: original Tugu V3 frames
│   └── waterfront.jpg              # Contact sheet: fictional Port Azure waterfront example
├── scripts/
│   ├── produce.py                  # CLI: prepare a working copy, preview frames, render film
│   ├── waterfront.py               # Generates the fictional waterfront demo geometry into a place-mode copy
│   └── check.py                    # Validates a rendered MP4 and flags frames for review
└── assets/
    ├── icon.svg                    # Skill icon
    └── jogja/                      # Yogyakarta / Tugu Station preset (source of every working copy)
        ├── story.json              # Rail-mode story config (title, pins, captions, credits)
        ├── place.json              # Template story config for place mode (new destinations)
        ├── geometry.xz             # LZMA-compressed float32 triangle buffer (~1M rows)
        ├── parts.json              # Names + row counts of each mesh group in geometry.xz
        ├── shot.py                 # Camera formulas, train motion, route, projection
        ├── render.py               # ctypes wrapper around view.so, DOF blur, supersampling
        ├── compose.py              # Color grade, vignette, navy masks, typography, route/pins → RGBA overlay
        ├── view.cpp                # CPU triangle rasterizer + shadow map + per-material shading (OpenMP)
        ├── cut.json                # Cut list + audio config for Baku Edit assembly
        ├── music.flac              # Soundtrack used by the preset
        └── fonts/
            ├── inter/              # Inter 400 + 700 (OFL)
            └── dm-mono/            # DM Mono 400 (OFL)
```

---

## Requirements

- **Linux** (the guide's reference environment), **Python 3.10+**, **NumPy**, **Pillow**
- **g++** with **OpenMP** (`-O3 -fopenmp -fPIC -shared`)
- **FFmpeg** and **FFprobe** on `PATH`
- Optional: **Baku Edit 0.7.5** (`ba edit …`) for `--export baku` assembly

No build step is needed for the renderer: `produce.py` compiles `view.cpp` into `view.so` inside the working copy on every preview/render run.

```bash
# Debian/Ubuntu example
sudo apt-get install -y python3 python3-numpy python3-pil g++ ffmpeg
```

macOS works similarly with Homebrew's `gcc`/`ffmpeg` (OpenMP via `libomp`); the reference target is Linux.

---

## Quick start

All commands are run **from the repository root**. Working copies are always created **outside** the skill directory, in a fresh folder.

### 1. Recreate the original Yogyakarta preset ("Tugu Station")

```bash
python3 scripts/produce.py prepare /path/jogja          # decompresses geometry.xz → meshes.npz
python3 scripts/produce.py preview /path/jogja          # 6 default frames → /path/jogja/previews/
python3 scripts/produce.py video   /path/jogja          # 576 frames + ffmpeg → /path/jogja/film.mp4
python3 scripts/check.py /path/jogja/film.mp4           # profile + jump report
```

`prepare` refuses to overwrite an existing directory; `video` refuses a working copy that already has frames or an export, so previous exports are never clobbered.

### 2. Preview the fictional "Port Azure" waterfront (no train)

```bash
python3 scripts/produce.py prepare /path/demo --place   # place-mode copy: no Jogja geometry, no audio
python3 scripts/waterfront.py /path/demo                # generates meshes.npz for a fictional river town
python3 scripts/produce.py preview /path/demo
python3 scripts/produce.py video   /path/demo --silent  # or drop music.flac into /path/demo first
```

### 3. Build a new real destination

```bash
python3 scripts/produce.py prepare /path/city --place
```

Then, inside `/path/city`:

1. Build the actual local geometry and save it as `meshes.npz` (see [Geometry format](#geometry-format-meshesnpz)). Use Blender, WebGL, GIS exports, or your own generator — **a place name alone cannot generate an accurate model**.
2. Edit `story.json` (copied from `place.json`): replace the sample region, titles, pins, caption pairs, route, credit lines, and the five camera views.
3. Add `music.flac`, or pass `--silent` when rendering.
4. Preview representative frames, fix problems, then render.

```bash
python3 scripts/produce.py preview /path/city --frame 96 97 228 229
python3 scripts/produce.py video   /path/city
```

---

## How the pipeline works

```text
produce.py prepare  ──►  working copy with meshes.npz (+ story.json, shot.py, render.py, compose.py, view.cpp, fonts)
        │
produce.py preview/video
        │
        ├─ g++ -O3 -fopenmp -fPIC -shared view.cpp -o view.so
        │
        ├─ for each frame f in 1..576 (or the --frame list):
        │     shot(f) ──► (shot index 0..5, camera, target, lens factor)      [shot.py]
        │     get(f, 2) ──► ray/raster at 1440×2560 via view.so, BOX-downsample to 720×1280,
        │                   depth-based DOF blur on shots 1–3                  [render.py]
        │     if shot is 1 or 2 and f is not adjacent to a cut:
        │         blend get(f, 1.25) at f−0.30 and f+0.30  (24.5/51/24.5)      [motion blur]
        │     compose(f, img) ──► grade, vignette, navy lower gradient or closing grid,
        │                         then 2× RGBA typography / pins / route overlay [compose.py]
        │     save reel/frames/0001.png … 0576.png (or previews/NNNN.png)
        │
        ├─ audio: ffmpeg music.flac → reel/mix.wav (48 kHz stereo) unless --silent
        │
        └─ export:
              ffmpeg (default): libx264 crf 17, yuv420p, +faststart, AAC 192 kbps,
                                apad/atrim to 24 s, 100 ms fade-out → film.mp4
              baku  (--export baku): writes edit.json from cut.json, runs
                                `ba edit conform --project reel --size 720x1280 --rate 24/1 --args @edit.json`
                                then `ba edit verify --rev 0` → verify.json → copies film.mp4
```

Key details:

- **`view.cpp`** exposes two C entry points via ctypes: `setup(ptr, n)` uploads static triangles, `render(objPtr, nObj, view, W, H, lens, pixPtr, depthPtr, shotIndex)` draws moving KRL meshes (rotated/translated per frame in `render.py`), shadow maps, per-material shading and a depth buffer. Material codes: `0` plain, `1` tile, `2` foliage, `3` paving, `4` ballast, `5` buildings, `7` reflective, `8` stone, `9` lights.
- **`shot.py`** is the single source of truth for timing (`cuts`), cameras (`shot(f)`), the train (`trainpos`, `position`), the Yogyakarta walking route, and the 2D projection used to pin labels to world coordinates (`project(f, v)`).
- **`render.py`** loads `meshes.npz`; groups whose name starts with `KRL` become the eight animated rail cars only when `story["mode"] == "rail"`. It validates every group is finite `float32` with 12 columns.
- **`compose.py`** applies the grade (`(a−0.49)·1.085+0.485`, mild saturation/vignette), the navy gradient on lower thirds, the opening sky mask, the closing midnight grid, and draws all overlay graphics with Pillow at 2× and LANCZOS-downsamples. Title sizes auto-shrink when text exceeds safe margins.
- **`preview`** never requires `music.flac`; **`video`** does unless `--silent`.

---

## CLI reference — `scripts/produce.py`

```text
python3 scripts/produce.py {prepare,preview,video} [--place] [--frame N ...] [--silent] [--export {ffmpeg,baku}] FOLDER
```

| Argument | Applies to | Meaning |
|----------|-----------|---------|
| `mode` | all | `prepare` creates a working copy; `preview` renders selected frames to `previews/`; `video` renders all 576 frames and exports `film.mp4`. |
| `--place` | `prepare` | Create a place-mode copy: removes `geometry.xz`, `parts.json`, `music.flac`; renames `place.json` → `story.json`. Without it you get the rail-mode Yogyakarta preset and `geometry.xz` is decompressed into `meshes.npz`. |
| `FOLDER` | all | Destination working copy. `prepare` requires a path that does not exist yet. |
| `--frame N …` | `preview` (and `video`) | Frame numbers (1–576) to render. Default: `49 156 294 368 496 541` — one representative frame per shot. |
| `--silent` | `preview`, `video` | No audio track; skips the `music.flac` requirement and the AAC mux. |
| `--export baku` | `video` | Assemble with Baku Edit instead of raw FFmpeg (requires the `ba` CLI and a conform-capable project). Default: `ffmpeg`. |

Notes:

- `preview` checks `meshes.npz` exists first and prints progress per frame; rendering is multi-threaded via OpenMP.
- `video` aborts if `reel/frames/*.png`, `reel/project.json`, or `film.mp4` already exist in the working copy — always render into a fresh copy.
- Output settings: H.264 `libx264`, CRF 17, `yuv420p`, `+faststart`, 24 fps input from `reel/frames/%04d.png`, `-t 24`, AAC 192 kbps with 48 kHz stereo resample, padded/trimmed to 24 s with a 0.1 s fade-out.

### `scripts/waterfront.py FOLDER`

Populates a **fresh place-mode** working copy (created with `prepare FOLDER --place`) with a procedurally generated fictional waterfront (`mode: place`): island disc, quay, blocks, tiled roofs, trees, bridge, promenade and the "Old Town → River Walk" route. Deterministic (fixed RNG seed 31). Refuses to run if `story.json` is not place-mode or `meshes.npz` already exists.

### `scripts/check.py VIDEO`

See [Reviewing output](#reviewing-output-scriptscheckpy).

---

## Project files in a working copy

After `prepare /path/jogja` (rail preset) the folder looks like:

```text
/path/jogja/
├── story.json       # title, region, pins, captions, endpoints, credit
├── shot.py          # cameras + train motion + route + projection  (edit for new camera paths)
├── render.py        # renderer glue
├── compose.py       # grade + overlay typography
├── view.cpp         # renderer source (compiled to view.so on demand)
├── cut.json         # edit decision list for Baku (6 clips, audio fade_out_ms 100)
├── music.flac       # soundtrack (preset only)
├── fonts/inter/*.ttf, fonts/dm-mono/*.ttf, OFL.txt
├── view.so           # (generated)
├── previews/         # (generated by preview)  0049.png, 0156.png, …
├── reel/
│   ├── frames/0001.png … 0576.png   # full-res composited frames (generated by video)
│   └── mix.wav                      # 48 kHz stereo mix (generated unless --silent)
├── edit.json, verify.json           # (only with --export baku)
└── film.mp4                         # final deliverable
```

A place-mode copy is the same minus `parts.json`, `geometry.xz`, `music.flac`; you supply `meshes.npz`.

---

## Customizing a film (`story.json`)

Both modes share one schema; `mode` switches the camera system.

| Field | Type | Description |
|-------|------|-------------|
| `mode` | `"rail"` \| `"place"` | `rail` uses the fixed Tugu cameras in `shot.py`, animates `KRL*` meshes and the fixed Jalan Pasar Kembang route. `place` uses `views` from the JSON and the optional `route`. |
| `region` | string | Small mono line above the title, e.g. `"YOGYAKARTA    /    INDONESIA"`. |
| `title` | string | Opening title (shot 1). Keep it 2–6 words; auto-shrinks to fit margins. |
| `closing` | string | Centered closing title (shot 6), 77 px. |
| `subtitle` | string | Line under the closing title, e.g. `"Yogyakarta   •   Malioboro"`. |
| `pins` | `[[code, label, [x,y,z]], …]` | World-anchored pins with a short badge code, a label and a local-meter XYZ position. Pin colors cycle orange → blue → gold. Empty array hides them. |
| `captions` | `[[kicker, heading], …]` × 4 | Lower-third captions for shots 2–5: uppercase 21 px DM Mono kicker + 63 px Inter Bold heading. |
| `endpoints` | `[startLabel, endLabel]` | Labels on the start/end of the route in shot 5. |
| `route` | `[[x,y,z], …]` | Place mode only. Polyline eased from frame 423→481 and drawn with a gold/cream/navy stroke. `[]` draws no route. |
| `credit` | `[line1, line2]` | Two closing credit lines. For the Yogyakarta map keep `"Map © OpenStreetMap contributors"` and `"openstreetmap.org/copyright"`. |
| `views` | 5 × `[startCam, endCam, startTarget, endTarget, startLens, endLens]` | Place mode only. Shots 1–5 camera interpolation: `cam` and `target` are XYZ arrays, lens factors are multipliers of the 720-px focal scale. Motion is smoothstepped. Shot 6 always frames the whole disc automatically. Keep camera and target horizontally separated. |

**Coordinates**: local meters, **Z up**, Yogyakarta preset centered near `(53, −19)` with a scene radius of ~638 m. The closing orbit and shadow/clip ranges are tuned to that disc; changing the disc center or radius means adjusting the final camera block in `shot.py` and the clipping/shadow constants in `view.cpp`.

---

## Geometry format (`meshes.npz`)

`meshes.npz` is an uncompressed-key NumPy archive mapping **group name → 2-D `float32` array of shape `(N, 12)`**. Each row is one triangle:

| Column(s) | Meaning |
|-----------|---------|
| `0–2` | vertex A `(x, y, z)` in local meters, Z up |
| `3–5` | vertex B |
| `6–8` | vertex C |
| `9` | packed 24-bit RGB integer (`0xRRGGBB`) |
| `10` | material code: `0` plain, `1` tile, `2` foliage, `3` paving, `4` ballast, `5` buildings, `7` reflective, `8` stone, `9` lights |
| `11` | reserved (0) |

Rules enforced by `render.py`:

- Every group must be finite `float32`, `ndim == 2`, shape `(N, 12)`, non-empty.
- At least one static mesh is required. **Every non-`KRL`-prefixed group is merged into the static world.**
- Groups whose names start with `KRL` are the moving rail cars, used **only** when `story["mode"] == "rail"`. The preset has eight (`KRL 01` … `KRL 08`), spaced 19.89 m apart and posed along the track curve `cy(x)` in `shot.py`. Other animated objects (boats, people, vehicles) need custom motion code in `shot.py`/`render.py` or a dedicated 3D tool.
- In the preset, `geometry.xz` is the LZMA-compressed concatenation of all rows; `parts.json` maps each group name to its row count, and `prepare` splits and re-saves them into `meshes.npz`.

---

## Reviewing output (`scripts/check.py`)

```bash
python3 scripts/check.py /path/jogja/film.mp4
```

It decodes the video at 180×320 grayscale and prints a JSON report:

| Key | Meaning |
|-----|---------|
| `dimensions`, `fps`, `seconds`, `frame` | Container/video facts (expect `[720,1280]`, `24.0`, `24.0`, `576`). |
| `audio_hz`, `audio_duration_difference_seconds` | Audio presence and A/V length drift. |
| `black_frames` | 1-based frame numbers whose brightest pixel is below 10. |
| `near_duplicates` | Frames whose mean difference from the previous frame is < 0.07 (possible frozen motion). |
| `largest_changes` | The 5 frames with the biggest frame-to-frame change (cuts normally dominate). |
| `review_jumps` | Non-cut frames whose change exceeds `max(18, 3×local median)` — candidate pops or glitches. |
| `v3_profile` | `true` when the file matches 720×1280, 24 fps, 576 frames, ~24 s. |

A clean report does not guarantee smooth motion: always **look** at one representative frame per shot, both sides of every cut, and flagged frames, and listen for audio drift. For non-standard durations/frame rates, adapt `cuts` and the profile check.

---

## The included scenes

### Yogyakarta — "Tugu Station" (rail preset)

- 24 s, 8-car **KRL Commuter Line** in red/silver livery (twin upper lamps, red cab surround, asymmetric dark windscreen, destination board) on rails with overhead contact equipment, following a curved track.
- Shots: oblique map with pins **YK Tugu Station** and **JL Malioboro** → three-quarter tracking along the train → head-on/leading move at platform height → east facade reveal (clock above the entrance) → route animation from the **South Exit** to **Malioboro** via **Jalan Pasar Kembang** (illustrative walk) → orbit of the complete miniature with closing credits.
- Geometry groups (`parts.json`): Kota/ground & roads (`01`), OpenStreetMap buildings (`02`), trees & vehicles (`03`), illustrative landscape fill (`03B`), rail line (`04`), platforms & Pasar Kembang (`05`), passengers & electrical equipment (`06`), east facade/clock/forecourt (`07`), and `KRL 01`–`KRL 08`.
- Map data © OpenStreetMap contributors (ODbL attribution retained in the closing credits); some landscape details are illustrative.
- The preset's cameras are closed-form approximations of the original Baku camera evaluation, rendered by the CPU renderer.
- Audio: `music.flac`.

### Port Azure — "The Waterfront" (fictional generator)

- Generated by `scripts/waterfront.py` into any place-mode working copy; no real-world data and no train.
- Demonstrates the `place` mode: oblique map, rooftop/quay move, bridge detail, building reveal, walking route along the river, and floating diorama finale. Credits read `"Illustrative 3D scene"`.

Reference sheets: [`references/v3.jpg`](references/v3.jpg) (original Tugu frames) and [`references/waterfront.jpg`](references/waterfront.jpg) (waterfront frames).

---

## Prompt collection

[`references/prompts.md`](references/prompts.md) (mirrored in [`3D-City-Journeys-V3-Prompts.md`](3D-City-Journeys-V3-Prompts.md)) contains prompts for:

1. **Any destination** — the general 24 s six-shot brief.
2. **A single landmark** — no route, no vehicles; focus on the site in its surroundings.
3. **A neighborhood on foot** — verified walking route with local spellings.
4. **A natural landscape** — terrain-led camera, floating terrain model finale.
5. **A transport story** — consistent vehicle, route animation, diorama closing.
6. **Recreate the original Yogyakarta example** — uses the built-in preset.
7. **Preview the fictional Port Azure waterfront** — six preview frames on a 3×2 contact sheet, stop before full render.
8. **Continue from a preview** — revise and export a new version.
9. **Standalone prompt for other tools** — the same timing/visual spec without requiring the skill.

Optional delivery lines: **Preview only**, **Silent**, **HTML only** (interactive local-asset scene with play/pause/seek/replay outside the vertical frame), **Full Baku** (Cycles render via Baku + Baku Edit assembly, disclose any other tool used).

---

## Attribution, fonts and limitations

- **OpenStreetMap**: keep `"Map © OpenStreetMap contributors"` and `openstreetmap.org/copyright` in the credits for the Yogyakarta map and any derived export. Use correct attribution for every other dataset you bring in.
- **Fonts**: Inter and DM Mono are bundled under the SIL Open Font License; their `OFL.txt` files live next to the `.ttf` files in `assets/jogja/fonts/`. Keep the notices when redistributing. Check glyph coverage for non-Latin scripts before rendering.
- **No top-level license file** is included in this repository yet; add one before distributing if you intend others to reuse the code and assets.
- **Accuracy**: the renderer does not invent geography. For real places, verify maps, terrain, street patterns, architecture, vehicles and signage from dated references, and label illustrative routes or details clearly.
- **Approximations**: the CPU rasterizer is a compact, self-contained look-alike of the original V3 pipeline — expect simplified lighting, shadows, haze and depth of field compared with a full offline/ray-traced render. The Baku export path is optional and requires the external `ba` tool.
- **Verified environment**: the workflow targets Linux with Python 3.10+, NumPy, Pillow, g++/OpenMP and FFmpeg. The presets hard-code 720 × 1280, 24 fps, 576 frames and frame numbers for cuts, pin rises, caption reveals and route easing; changing format means editing those constants.
