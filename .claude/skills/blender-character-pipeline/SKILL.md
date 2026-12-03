---
name: "blender-character-pipeline"
description: "Use in ANY game, video or 3D project where a character, creature or armoured figure must become game-ready in Blender after it is generated or modelled (Tripo, Meshy, Rodin, Hunyuan, image-to-3d, hand-built): clean quad remesh (QuadriFlow), copying skin weights from a rigged body onto armour, clothes, capes, cords, hair or accessories so they move with it (Robust Weight Transfer), and baking PBR textures (colour, roughness, normal) into one game-ready GLB. Headless, tested, one script."
---

# Blender character pipeline: remesh, weight transfer, bake

From a TikTok on "13 projects to stop building 3D characters by hand" (a Claude-built samurai with 168 bones whose armour plates and cords move on their own). Checked 2026-12-03. The five named tools and what we use here:
| Named in the video | What it is | Here |
|---|---|---|
| Tripo Studio MCP (VAST-AI-Research/tripo-mcp, MIT) | Generates a model from text via Tripo's API and drops it into a live Blender window through Tripo's Blender add-on | Needs a desktop Blender + Tripo account. In the cloud, make the model with image-to-3d / Meshy / Higgsfield `generate_3d`, then come here. Ask for **separate parts** (body, helmet, each armour plate) when the generator allows it. |
| Blender MCP (ahujasid/blender-mcp, GPL) | Claude drives a live Blender window | Covered in blender-cloud. Sean has no desktop for it, so we run `bpy` headless instead. |
| QuadriFlow (hjwdzh/QuadriFlow) | Dense triangle mesh to clean quads | Built into Blender: `char_tools.py remesh` |
| Robust Weight Transfer (sentfromspacevr add-on, GPL-3; method from rin-23/RobustSkinWeightsTransferCode, MIT) | Copies skin weights body to clothing/armour, fills armpits and between the legs smoothly | Own headless rewrite of the MIT method: `char_tools.py transfer` |
| Principled Baker (danielenger) | Bakes material inputs to textures | Last updated 2020, Blender 2.83, no licence file: not used. `char_tools.py bake` does the same with Cycles. |
The video's other 8 projects weren't named anywhere public. Related skills already cover the rest: game-ready-mesh, dream-loop-unirig (auto skeleton), creature-rig-animate, 3d-animator, blender-human-bases.

## Setup (about 1 minute per fresh session)
```bash
python3 -c "import bpy" 2>/dev/null || pip install --break-system-packages -q bpy   # bpy 5.x needs Python 3.13
pip install --break-system-packages -q scipy robust-laplacian
T=~/.claude/skills/blender-character-pipeline/scripts/char_tools.py   # or .claude/skills/... in the repo
```
Headless notes: no GPU/OpenGL, so Workbench and EEVEE renders fail. Render checks with Cycles on the CPU (8 samples is enough). Ignore "Draco/MeshOptimizer not available" messages.

## The four commands
```bash
python3 -I $T info     char.glb                                     # objects, verts, quads, bones, weight groups
python3 -I $T remesh   in.glb out.glb --obj Armor --faces 4000      # QuadriFlow; keeps weights if it had any
python3 -I $T transfer in.glb out.glb --source Body --targets Helmet,Armor,Cords [--dist 0.05 --angle 30]
python3 -I $T bake     in.blend outdir --obj Armor --size 1024      # color/roughness/normal PNGs + Armor_baked.glb
```
- **remesh:** merges doubles, then QuadriFlow. If the mesh isn't watertight it does a voxel pass first. `--symmetry` for symmetric characters. Tested: 10,752 triangles to 1,120 quads in 6 s. GLB stores triangles, so save `.blend` if the quads must stay quads.
- **transfer:** matches each target vertex to the closest point on the body (distance + normal check, flipped normals allowed), then **inpaints** the rest by solving a smooth Laplacian system. Ends with at most 4 bones per vertex, normalised, plus an Armature modifier and parent. Tested: armour skirt on a 66-bone human, 2,794 verts matched, 1,655 inpainted, 1.5 s; the skirt followed a 60° leg lift and a spine twist without tearing. `--dist` defaults to 5% of body size: raise it for bulky armour that sits far from the skin.
- **bake:** Cycles bake to colour (diffuse colour only, no lighting), roughness and tangent normal. It makes fresh UVs (after merging split vertices) unless `--keep-uv`, then writes one material using the maps into `<obj>_baked.glb`. **Bake from a .blend:** glTF can't hold procedural node materials, so a GLB input bakes plain white. Tested: wave-texture lacquer to clean 512 px maps in 2 s.

## Armour that "moves on its own" (plates, cords, tassels)
1. Rigid plates: weight each plate 100% to the nearest bone (transfer, then in Blender keep only the top bone per plate), or give each plate row its own small bone parented to the hips/thigh.
2. Hanging cords, tassels, skirt plates: add a short bone chain per cord (3-4 bones), weight the cord to it, then make it swing in the engine with spring/jiggle bones (fluid-character-motion skill: Godot `SpringBoneSimulator3D`, Unity/Unreal dynamic bones) or bake a cloth/soft-body sim to the bones in Blender. That is how a samurai reaches ~168 bones: ~65 body + fingers, the rest are armour plates and cord chains.
3. Check with a posed render: lift each leg 60°, twist the spine 20°, raise the arms. Look for armour cutting into the body or stretching, and fix with `--dist`/`--angle` or a few hand weights.

## Order of work for a new character
Generate parts → `info` → `remesh` each dense part (body ~8-15k faces for PC, ~3-5k for phones/Wii U) → rig the body (Mixamo auto-rigger, dream-loop-unirig, or a Mesh2Motion skeleton) → `transfer` body → every accessory → posed Cycles check renders → `bake` each part to one material → game-ready-mesh (LODs, compression) → engine.

## Done when
Every part deforms with the rig in the posed check renders (no tearing, no floating armour), all parts are quads before rigging or weighted triangles from the generator, textures are baked into a GLB that loads in the target engine, and Sean has seen a turntable or posed render.
