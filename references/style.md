# Visual and production guide

Use the waterfront sheet and the Tugu sheet in reading order. The original reference carries Indonesian labels. Default to English for new overlays. Keep local signs authentic.

## Timing

Use 576 frames at 24 fps, numbered from 1. Cut directly at frames 97, 229, 321, 420 and 504. Frame f starts at (f−1)/24 seconds. The end of each range in cut.json is exclusive.

| Frames | Seconds | Place or landmark | Transit variation |
|---|---|---|---|
| 1–96 | 0–4 | Glide over an oblique map. Introduce one or two locations. | Set the terminal and destination within the street grid. |
| 97–228 | 4–9.5 | Follow rooftops, a riverbank, a ridgeline, or a street. Let foreground objects pass at a different speed. | Track a vehicle from three quarters toward a side view, matching its speed. |
| 229–320 | 9.5–13.333 | Descend to street level or frame an identifying detail. | Move backward ahead of the approaching vehicle, keeping the front sharp. |
| 321–419 | 13.333–17.458 | Reveal the landmark through a controlled forward move or orbit. | Frame the entrance or destination and its actual signage. |
| 420–503 | 17.458–20.958 | Trace a path or show how a site relates to its surroundings. | Show a verified or clearly illustrative connection to the next destination. |
| 504–576 | 20.958–24 | Pull out and orbit the complete miniature by about 13°. Fade in the title, subtitle and credits. | Keep the same closing rhythm. |

For a duration or rate change, scale cumulative cut times and round once per boundary. Recalculate graphics, motion, music and export length. Update the scripts' fixed frame ranges if you use them.

## Visual direction

- Match the local roof shapes, natural textures, building density, vegetation and terrain. Use a consistent sun direction, warm morning light, contact shadows and subtle distance haze. Keep the subject sharp, with depth-based blur behind and in front of it. Use real geometry for parallax.
- Render at twice the display dimensions before downsampling when practical. For moving shots, blend samples at f−0.30, f and f+0.30 using 24.5%, 51% and 24.5%. Never sample across cuts. Composite text after blur.
- Start with a short title in Inter Bold at 78 px near (41,161), plus a 19 px DM Mono location line near (45,105). Use 63 px lower headings, 21 px uppercase context, and a 47 × 7 accent near (46,1056). Animate the lower captions over eight frames starting at 105, 229, 325 and 420. Use a 77 px centered closing title. Scale for other resolutions. Shorten long titles before reducing size. Check glyphs for all scripts.
- Use white #FCFDFE over a soft navy gradient. Use #0F2435 for labels, #F66B35 and #1979CF for pins, and #FFB632 for accents. Raise pins at frames 10 and 17 over nine frames. Where a route belongs, ease its progress along the path from frame 423 to 481. Use #FFAD1F with cream and navy outlines. Show the final label from 478. Keep text inside safe margins.
- Preserve “Map © OpenStreetMap contributors” and openstreetmap.org/copyright for the Yogyakarta map and any applicable exports. Retain OFL notices with the fonts. Use correct attribution for each new dataset.

## Working copies

Run the following from the skill root on Linux with Python 3.10+, NumPy, Pillow, g++ with OpenMP, FFmpeg and FFprobe. Replace every example directory with an absolute path.

### New real destination

```bash
python3 scripts/produce.py prepare /path/city --place
```

Build and save the actual local geometry as meshes.npz in the project. Replace all sample text, pins, coordinates and camera views in story.json. Supply music.flac for audio, or choose --silent. A place name alone cannot generate a geographically accurate model. Use Blender or WebGL when better suited to the assets.

### Independent fictional example

```bash
python3 scripts/produce.py prepare /path/demo --place
python3 scripts/waterfront.py /path/demo
python3 scripts/produce.py preview /path/demo
python3 scripts/produce.py video /path/demo --silent
```

### Original Yogyakarta preset

```bash
python3 scripts/produce.py prepare /path/jogja
python3 scripts/produce.py preview /path/jogja
python3 scripts/produce.py video /path/jogja
```

Keep the KRL twin upper lamps, red cab surround, asymmetric dark windscreen, silver body, red stripe and destination board. Keep wheels on rails and overhead contact equipment aligned. Match the east facade and its clock, then map the separate walk from the south exit via Jalan Pasar Kembang. Preserve the focus and angle changes defined in shot.py. The standalone preset approximates the original Baku camera evaluation with camera formulas and a CPU renderer.

## Edit and export

- Set region, title, closing, subtitle, pins, four caption pairs and two credit lines in story.json. Each pin consists of a short code, a label and an XYZ coordinate. Set route to an empty array and pins to an empty array when inappropriate. For place mode, set five views with start camera, end camera, start target, end target, start lens factor and end lens factor. The sixth view frames the complete disc automatically. Keep the camera and target horizontally separated.
- Use local meter coordinates, Z up. Center the scene near (53, −19) within a radius of 638 m, or adjust clipping, shadows and final orbit in view.cpp and shot.py. Save each static mesh as contiguous float32 triangle rows with 12 columns. Columns 1–9 are XYZ coordinates of three vertices. Column 10 is a packed 24-bit RGB integer, column 11 is the material code, and column 12 is reserved. Use 0 for plain, 1 for tile, 2 for foliage, 3 for paving, 4 for ballast, 5 for buildings, 7 for reflective surfaces, 8 for stone and 9 for lights. Keep at least one static mesh. Use KRL-prefixed moving meshes only in the rail preset. For animated boats, people or vehicles, author suitable motion in the renderer or use a dedicated 3D scene.
- Preview any frames with `python3 scripts/produce.py preview /path/city --frame 96 97 228 229`. Preview files appear in previews/. The default video output is film.mp4. The default encoder is FFmpeg. Add `--export baku` for Baku Edit 0.7.5 assembly. This uses the same C++ renderer. For full Baku production, use Baku scene rendering and Baku Edit separately.
- Run `python3 scripts/check.py /path/city/film.mp4`. Review the largest changes and any suspected jumps, black frames, or near duplicates. Listen for audio drift when relevant. Adjust the profile for nonstandard durations. A clean report does not guarantee smooth motion.
