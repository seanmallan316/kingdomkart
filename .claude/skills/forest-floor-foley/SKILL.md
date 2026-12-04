---
name: "forest-floor-foley"
description: "Use in ANY game, video or trailer with forests, woods, trails, gardens, camps or nature scenes that needs real sound effects: footsteps on leaves, bark, gravel, a leaf path or a wooden bridge; snapping and twisting sticks and kindling; crushing and rustling leaves; grass; pulling roots; a pinecone; crickets; an 89 s seamless autumn-woods loop. Sean's free 200-WAV pack (Forest Floor Foley Vol. 1 by Benjamin Kirk), fetched on demand."
---

# Forest Floor Foley Vol. 1 (200 real field-recorded WAVs)

Source: benjaminkirk.itch.io/forest-floor-foley-vol-1 (free, "name your own price", downloaded for Sean 2026-12-04). 48 kHz / 24-bit WAV, recorded at 96 kHz in deciduous woods, November 2026.

## Licence (read before shipping)
- Free in commercial and non-commercial games, videos and other projects.
- Credit appreciated, not required: add "Sounds by Benjamin Kirk" to the game's credits anyway.
- **Never commit the WAVs or zip to GitHub** (Sean's repos are public) and never share the files themselves, alone or in another sound pack. Shipping them inside a built game or a rendered video is fine.
- **Never use them to train, fine-tune or test AI/ML models**, including audio analysis models. Listening checks with ffmpeg (loudness, waveform pictures) are fine.

## Get the files (8 seconds, any session)
```bash
bash ~/.claude/skills/forest-floor-foley/scripts/get_forest_floor_foley.sh /tmp/forest-floor-foley
```
Allowed hosts it needs (already on Sean's Default environment): itch.io, benjaminkirk.itch.io, itchio-mirror.cb031a832f44726753d6267436f3b414.r2.cloudflarestorage.com. Copy only the files a game uses into its project, and add that audio folder to `.gitignore` if the repo is public. Copies stored privately (Sean's PC, a private repo, a built APK) are fine.

## What's inside (folder / file name stem / count)
| Folder | Sounds | Loudness | Channels |
|---|---|---|---|
| OneShots (180) | Footsteps_On_Bark_And_Leaves 38, Footsteps_On_Gravel 31, Twisting_Bundle_Of_Sticks_Crunching 29, Footsteps_On_Leaf_Path 23, Crushing_Leaves 14, Twisting_Bundle_Of_Kindling 14, Footsteps_On_Wooden_Bridge 9, Rustling_Live_Leaves 6, The_Grass 6, Pulling_Roots_Out_Of_The_Ground 5, Stepping_On_The_Pinecone 3, Crickets_In_Garden_Grass 2 | -16 LUFS | mono, trimmed tight |
| Clips (14) | full takes 10-45 s of the same actions (good for cutscenes and editing) | -20 LUFS | stereo |
| Loops (1) | `Loop_Autumn_Woods_Crickets_Distant_Traffic.wav`, 89 s, seamless (faint distant traffic) | -22 LUFS | stereo |
| Sweeteners (5) | single moments lifted from the woods ambience (birds, cracks) | -20 LUFS | mono |
Files are `OneShot_<Name>_<NN>.wav`; `README.txt` lists every clip with its length and loudness.

## Using them in games
- **Footsteps by surface:** raycast down from the foot or read the ground material; map leaves/forest floor to Bark_And_Leaves, dirt path to Leaf_Path, gravel to Gravel, wooden bridge/deck to Wooden_Bridge. Play one random variation per foot plant (never the same one twice in a row), pitch +/-1 semitone, volume -3 to 0 dB. Trigger from animation foot-contact events (creature-locomotion, fluid-character-motion). Running = louder and a little higher-pitched; sneaking = quieter.
- **Godot 4:** `AudioStreamRandomizer` holding all variations of one surface (random pitch 1.06, random volume 3 dB) on an `AudioStreamPlayer3D` at each foot. Unity: random clip array + `AudioSource.pitch` jitter. Roblox: upload the chosen one-shots as audio assets (Sean's own account) and pick randomly in a script. Web/Three.js: `PositionalAudio` + random buffer.
- **Ambience:** play the loop under forest levels. For long stays, play it twice offset by ~40 s, or layer Sweeteners every 4-15 s at random positions in 3D (mono). The loop's distant traffic suits modern settings; in a fantasy or medieval forest, lower it and lean on sweeteners and crickets.
- **Interactions:** picking up or breaking sticks = Twisting_Bundle_Of_Sticks_Crunching; foraging, harvesting and digging = Pulling_Roots; walking through bushes = Rustling_Live_Leaves; campfire building = Twisting_Bundle_Of_Kindling.
- **Phones / Wii U / web:** convert copies to OGG Vorbis (one-shots ~q4, loops ~q5) or 22-32 kHz mono to save memory (ffmpeg-game-media). Keep the originals for PC builds.
- **Videos/trailers:** sync footsteps to picture with ears-for-audio; use Clips for longer performances.

## Done when
Each surface plays varied, unrepeating steps in sync with the feet, the ambience never audibly loops, levels sit under music and dialogue (game-audio-pro), "Sounds by Benjamin Kirk" is in the credits, and no WAV is in a public repo.
