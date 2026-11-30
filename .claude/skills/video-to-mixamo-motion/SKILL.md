---
name: "video-to-mixamo-motion"
description: "Use when Sean wants a person's moves from a phone video or photo copied onto a 3D character (Mixamo rig): victory dances, taunts, character-select poses, cutscene acting, NPC idles, sprite sheets for Kingdom Kart, Godot/Unity/Blender clips. Wraps MaxLiu22/Motion2MixamoRig (video -> skinned animated GLB)."
---

# Video to Mixamo motion (Motion2MixamoRig)

Source: github.com/MaxLiu22/Motion2MixamoRig (code Apache-2.0, v0.1.8 tested 2026-11-30). One person in a video (or one photo) -> that motion on a Mixamo-rigged character -> `mixamo_character.glb` plus preview videos and a self-intersection report. Uses GVHMR (body) and optional HaMeR (fingers). The repo's own `AGENTS.md` is the full reference; read it after setup.

## How to talk to Sean
Explain like he's 5, click-by-click, from an Android phone. Do the heavy lifting; give him only the steps he must do himself (accounts, filming, picking a character).

## Step 1: what Sean must supply (once)
Ask for whatever is missing, with these exact steps:
1. **SMPL-X body file** (free, needs his own account; we may not download it for him or from mirrors): smpl-x.is.tue.mpg.de -> Register -> confirm email -> Download -> "SMPL-X v1.1 (NPZ+PKL)" -> unzip -> the file `SMPLX_NEUTRAL.npz`.
2. **A Mixamo character**: mixamo.com in Chrome (tap the 3 dots -> "Desktop site" on the phone) -> sign in with a free Adobe account -> Characters -> pick one (e.g. Y Bot) -> Download -> Format "FBX Binary (.fbx)", Pose "T-pose". Any FBX with `mixamorig:` bone names works, including his own character after Mixamo's auto-rigger.
3. **The video**: phone in landscape, held still (lean it on something), ONE person, whole body head to toe in frame the entire time, plain background, good light, 3-15 seconds. Two people in view = the run stops.

Where to keep 1 and 2 so he never re-sends them: his Google Drive (a folder like `Mocap Inputs`). Fetch them each session with the Google Drive connector. **Never commit SMPL-X, MANO or raw Mixamo FBX files to GitHub** (kingdomkart is a public repo; their licences forbid redistribution). Put them in `.gitignore`d paths only.

## Step 2: setup in the cloud workspace (~3 min)
```bash
bash .claude/skills/video-to-mixamo-motion/scripts/setup_m2mr.sh /tmp/m2mr
source /tmp/m2mr/Motion2MixamoRig/.venv/bin/activate && cd /tmp/m2mr/Motion2MixamoRig
```
Copy inputs in: `assets/body_models/smplx/SMPLX_NEUTRAL.npz`, `assets/mixamo/<Name>.fbx` (rename `Y Bot.fbx` -> `Y_Bot.fbx`), `assets/video/<clip>.mp4` or `assets/image/<pose>.jpg`. Then `m2mr doctor` must show no `[missing]`.

Known blockers here (checked 2026-11-30):
- The first run downloads ~5 GB of GVHMR weights from **huggingface.co** (repo `ryanrudes/gvhmr`). The default network blocks it. Use `get_environment`, then propose adding the Hugging Face hosts (huggingface.co plus the file-CDN host the blocked request names) with `update_environment`/`create_environment`. Never route around the proxy.
- `--detect-hands` also needs `www.cs.utexas.edu` (HaMeR, ~2.7 GB) and his own MANO file (mano.is.tue.mpg.de, `MANO_RIGHT.pkl`). Skip fingers unless he asks; it doubles the time.
- download.pytorch.org is blocked; the script uses plain PyPI (the install is ~6.6 GB, check disk first).
- CPU only, 4 cores: a 30 s clip takes ~10-15 min to extract on the first run. Keep clips short.

## Step 3: run
```bash
m2mr run --video assets/video/clip.mp4 --rig assets/mixamo/Y_Bot.fbx        # slow: extracts motion
m2mr run --skeleton outputs/<run>/skeleton_motion.npz --rig assets/mixamo/Other.fbx  # same moves, new character: seconds
m2mr run --image assets/image/pose.jpg                                    # one still pose
m2mr diagnose outputs/<run> --visualize                                   # diagnostics.html report
```
Planted feet are pinned by default (`--no-foot-lock` turns it off). Results: `outputs/<time>_<clip>/` with `mixamo_character.glb`, `skeleton_motion.npz` (keep it; reuse saves the slow step), `mixamo_rotations.npz`, `diagnostics.json`, `videos/compare.mp4` (original / skeletons / character, 2x2).

## Step 4: check before saying done
Watch `videos/compare.mp4` frames (pull stills with ffmpeg) and read `diagnostics.json`. Report its one-line summary (e.g. "14 self-intersections, deepest 7.9 cm") and what it means in plain words. Fix requests go through the repo's review-notes flow (`<clip>_review.json`, schema `m2mr-review-v1`, see AGENTS.md): new run folder, never overwrite the old one. Look for: sliding feet, popped knees, hands through the body, jitter. Use verification-before-completion.

## Fitting Sean's games
- **Kingdom Kart (Wii U, 2D N64-style sprites):** use the GLB as a sprite source, not a 3D model. Import into Blender (blender-cloud skill), put his character on the rig or use the Mixamo character, render the animation with an orthographic camera on a flat bright-green background from the same views the game already uses (front, front-left, side, back-left, back: the `_f/_fl/_l/_bl/_b` set in `tools/prep_racer.py`), then key and pack the frames with that script's `key_background` and the existing `tools/prep_*.py` pipeline. Good fits: victory celebrations, podium poses, character-select idles, intro cutscenes. Sean can act the moves himself on video. Keep it Bible-faithful (e.g. David's sling throw). See kingdom-kart-wiiu.
- **Godot 4 games (Colors of the King, Last Launch):** import the GLB directly; clips land in an AnimationPlayer. Set the scene FPS from `run.json` (`fps`). For blending and state machines, use fluid-character-motion.
- **Dragons Beyond and creatures:** this tool tracks humans only. For dragons, use dragon-game-kit / 3d-animator. A human rider on a dragon works.
- **Unreal:** mocap-studio (github.com/1bilstar/mocap-studio, `retarget/mixamo_to_ual.py`) converts the result to the UE-mannequin skeleton (Quaternius UAL, CC0).
- Pairs with: 3d-animator (cleanup, QA, lip sync), image-to-3d + dream-loop-unirig (make and rig his own character first), movement-fight-animation, ffmpeg-game-media (trim the clip first).

## Licences (tell Sean in one line before he ships)
Code Apache-2.0. SMPL-X and GVHMR weights are **non-commercial** (research/education/art). A free homebrew game is fine. If a game will be **sold**, replace the motion with commercially licensed mocap or hand-keyed animation, or get an SMPL-X commercial licence. Mixamo characters are fine in shipped games but not as a raw-FBX asset pack.

## Deliver
In the chat: the `compare.mp4` preview, the GLB, the diagnostics summary in plain words, and (Kingdom Kart) a contact sheet of the sprite frames. Sean approves before anything is wired into the game.
