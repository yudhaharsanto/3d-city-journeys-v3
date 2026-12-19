---
name: 3d-city-journeys-v3
description: Create, revise, or storyboard vertical 3D travel films and animated maps for destinations worldwide. Use for city tours, landmarks, markets, waterfronts, architecture, natural attractions, walking routes, public transport, miniature dioramas, and requests for the Tugu KRL V3 look. Also use for related production prompts and previews.
---

# 3D City Journeys V3

Use English for titles, captions, production notes, and prompts unless the user requests another language. Address the user in their preferred conversational language. Keep official place names, accents, local signage, and names in their original scripts where appropriate.

Read the [visual and production guide](references/style.md) and compare the [waterfront example](references/waterfront.jpg) with the [original V3 frames](references/v3.jpg). Borrow framing, motion, depth of field, and graphic hierarchy. Choose the subject from the brief. Use the [prompt collection](references/prompts.md) for prompt requests. Deliver only the requested format. If the user asks for a finished video, produce the playable file.

## Choose the story and title

1. Identify the destination, main subject, viewpoint, and reason to follow the journey. Accept a single landmark, a neighborhood, a route, an island, a park, a coastline, or a transport service. Make a single location work with an approach, a detail, and a reveal. Add transport only when relevant.
2. Choose a specific English title of two to six words based on the actual place or experience. Put city and country or region in a small line above it. For example, pair “Porto / Portugal” with “Along the Douro”, or “Yogyakarta / Indonesia” with “A Walk Through Kotagede”. Use the skill name only as a production reference. Never use it as the film title by default. Honor supplied titles.
3. For real places, check current maps, terrain, street patterns, architectural details, vehicle types when relevant, and reliable dated photos. Use the user's photos for visible specifics. Distinguish verified routes from illustrative ones. Choose labels visitors can recognize. For fiction, label the setting as fictional and maintain consistent geography.
4. Ask a short question only when an essential choice cannot be inferred. If asked to recreate the original Tugu V3, use the included Yogyakarta scene with eight red and silver KRL cars, the east facade, and an illustrative walk from the south exit to Malioboro. For a new place, build the local scene from its own references.

## Design the six shots

Use a 24-second, 720 × 1280, 24 fps film by default. Adapt to the requested format and duration. Preserve the rhythm in the guide.

1. Establish the area from above and reveal the place title.
2. Move along the defining feature, street, shoreline, trail, or vehicle.
3. Come closer to a meaningful detail at human scale.
4. Reveal the main subject in context.
5. Trace a relevant route or pull back to show spatial relationships. For a single site, highlight its features without inventing a route.
6. Orbit the entire miniature on a dark background and show the closing title and credits.

Build real 3D geometry with consistent sizes, lighting and occlusion. Keep pins anchored to world coordinates, titles sharp and camera paths clear. Use objects and sounds that belong in the scene. For an explicit HTML request, build the interactive scene with local assets, a play or pause control, a seek bar, and replay outside the composition. Respect requests for silence, no narration, or no sound effects.

## Produce and review

Work in a fresh project directory outside the skill. For new locations, use the place workflow in the guide or another appropriate 3D tool. Use the included waterfront generator only for the fictional example. The rail project is a separate preset for the original V3 scene. For an all-Baku request, build the graphics in the scene, render through Baku, and use Baku Edit for assembly. Describe the tools actually used.

Review one representative frame per shot and both sides of each cut. Check motion, map alignment, focus, legibility, changing shadows, object intersections and location-specific details. Correct problems before the full render. Stop after previews only if the user requested that stopping point. After export, use scripts/check.py for the standard profile, inspect flagged frames, and review the audio when present. Deliver the film and requested source files. Disclose illustrative details, missing assets, or unverified steps plainly.
