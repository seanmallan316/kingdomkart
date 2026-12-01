---
name: "animal-motion-from-video"
description: "Use in ANY game or video with animals or creatures when Sean wants custom animal moves that no clip pack has: copy a real animal from a video (his horse, dog, cat, farm or zoo footage), or make an animal move from text or a picture (\"a horse rears up\", \"a wolf howls\"). Wraps Kirin (MIT, 23 species, video/text/image -> 3D animal motion); needs a rented GPU."
---

# Animal motion from video, text or a picture (Kirin)

Source: github.com/briannlongzhao/kirin (code MIT; model weights on Hugging Face `briannlongzhao/kirin`, MIT). Paper: "Kirin: Animal Motion Generation from In-the-Wild Video" (kirin-ani.github.io). Trained on the AiM3D dataset (23 species, real-world video). Checked 2026-12-01. Not tested end to end yet: the first real use must be checked step by step.

## What it does
- **Video -> motion:** reconstructs a four-legged animal's 3D motion from a normal video (`run_reconstruction.py`, output `joints_global.npy`).
- **Text and/or picture -> motion:** `motion_generation/generate.py` with `--text_prompt "a horse rears up on its hind legs"` and/or `--image_path horse.png`; saves joint sequences `sample_NN.npy`, shape (frames, joints, 3), Y up.
- **Mesh animation:** `animate_mesh.py` fits the SMAL animal body to a mesh (made by the Rodin API, or reuse one with `--tpose-mesh base.obj`) and writes an OBJ sequence.
Outputs are joint positions, not a game rig. To use them in a game, retarget onto a rigged creature (below).

## Hardware and accounts
- Needs an NVIDIA GPU with CUDA 12.4 (PyTorch3D builds from source). This cloud workspace has no GPU: use Higgsfield GPU rental (`gpu_list_gpus`, `gpu_rent`, `gpu_rental_exec`; quote the price to Sean and get a yes first), or another GPU host Sean has.
- Gated Hugging Face models: DONE. Sean's HF account (Sean4812) was approved for `facebook/sam3` and `facebook/dinov3-vitb16-pretrain-lvd1689m` (confirmed 2026-12-01 by reading files through the Hugging Face connector). On the GPU box, log in with his HF token: he creates a "Read" token at huggingface.co → Settings → Access Tokens and enters it into a secure form or the GPU host's secret store, never into chat.
- AniMer checkpoint: Google Drive folder linked in the README, placed in `AniMer/data/`.
- Rodin API key (paid, Hyper3D) only for making a mesh; skip it by passing our own mesh with `--tpose-mesh`.

## Steps
1. Read the repo README in full on the GPU box (install block: conda env, chumpy, PyTorch3D, AniMer, CLIP, then `hf download briannlongzhao/kirin --include "kirin_*/*" --local-dir save`).
2. Video input: trim to one animal, whole body in frame, steady camera, 3-10 s (ffmpeg-game-media). Text input: one action per prompt, name the species.
3. Run reconstruction or generation; render the joints with `render_motion.py` / `view_motion.py` and check by eye before going further.
4. **Retarget to a game rig:** get the matching rig from creature-rig-animate (horse, fox for dogs/cats/wolves, kaiju for lizards). In headless Blender (blender-cloud): map Kirin joints (read the joint order from the repo's SMAL/AniMer code) to the rig's bones, drive the rig with IK targets / damped-track constraints following the joint positions, bake to keyframes, clean foot contacts (feet locked while planted), export GLB. Keep bone names so the clip blends with the stock Mesh2Motion clips.
5. Show Sean a side-by-side (source video | game creature) before using it.

## Licences
Kirin code and weights: MIT. It also relies on SMAL-based AniMer, SAM3, DINOv3 and the AiM3D data, which have their own terms: check each before a creature ships in a sold game. Free homebrew is fine. Using his own animal videos is the safest input.

## Cheaper options first
If a stock clip is close enough, use creature-rig-animate. For a looping gait, creature-locomotion's procedural legs cost nothing. Use Kirin when the move is special (a rear, a buck, a roll, a howl) or must match a real animal.

## Done when
The baked clip plays on the game rig with feet planted, no flips or popping, it matches the source by eye in the side-by-side, and the GPU rental is stopped (`gpu_rental_stop`).
