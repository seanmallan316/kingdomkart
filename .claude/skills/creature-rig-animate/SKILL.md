---
name: "creature-rig-animate"
description: "Use in ANY game or video with animals or creatures (horses, dogs, cats, foxes, wolves, dragons, birds, sharks, snakes, spiders, dinosaurs, kaiju, monsters) that need a skeleton and ready-made animations: walk, run, trot, idle, attack, bite, fly, swim, roar, eat, sleep, death. Wraps Mesh2Motion (free open-source Mixamo for creatures, CC0 rigs and animations)."
---

# Creature rig + animations (Mesh2Motion)

Source: github.com/Mesh2Motion/mesh2motion-app (code MIT; all its own models, rigs and animations CC0 = free for paid games, no credit needed). Web app: app.mesh2motion.org. Checked 2026-12-01.

## What it ships (static/assets/<type>/: model.glb ready-rigged, skeleton.glb, animations/*.glb, some variations/)
| Rig | Animations | Extra bodies on the same rig |
|---|---|---|
| horse | walk, trot, run, idle, eating, rear, kick, headbut, turn-left/right, sleep, lay-to-idle, death | |
| fox (any 4-legged mammal) | walk, trot, run, sneak, swim, jump, fall, flip, idle, idle-alert, sit, sleep, bark, bite, howl, fetch, play-bow, scratch-ear, shake-off, death | dog, cat, panda, horse |
| dragon | walk, idle, attack, fire-breath, roar, hurt, take-off, fly-flap, fly-glide, land, death | |
| bird | walk, hop, idle, take-off, flap, glide, land, death | eagle, seagull |
| shark (fish) | swim-horizontal, swim-vertical, bite, hit, idle, dead-floating | |
| snake | sidewinding, coiled, bite, dance, hit, idle, death | |
| spider (bugs) | walk, jump, attack, bite, eating, threat-display, hit, idle, death | |
| kaiju (lizard, T-Rex, monster) | walk, walk-rm, swim, attack, tail-attack, roar, hit, idle, death | |
| human | 100+ moves | many |
Licence exceptions: the "cat" body (Carrot by David Revoy) is CC-BY (credit him); some human bodies are CC-BY or CC-BY-SA. Read `src/lib/RigConfig.ts` for any body you ship.

## Get the files (seconds, no account)
```bash
bash .claude/skills/creature-rig-animate/scripts/get_m2m_creature.sh horse /tmp/m2m-horse
```
(also in ~/.claude/skills/... in every cloud session). Every animation GLB uses the same bone names as its skeleton (e.g. horse: root, hips, spine_1..6, head, mouth, ear_1_l, front_leg_upper_l, back_leg_foot_r, tail_1..4), so clips move to any mesh rigged with that skeleton.

## Three ways to use it
1. **Placeholder or low-poly creature now:** use `model.glb` (or a variation) with its clips as-is. Fastest path to a moving creature in a prototype.
2. **His own creature model** (from Meshy, image-to-3d, Blender, Sean's drawings): headless Blender (blender-cloud skill). Import his mesh and `skeleton.glb`, scale and move the bones to fit inside the mesh (legs down the legs, spine along the back, head in the head), parent with automatic weights, then import each animation GLB and copy its action onto the armature (bone names match). Export one GLB with all clips. Check with a turntable render plus frames from walk/run before showing Sean. Or drive the web app locally (`npm install && npm run dev`, Node 24) with Playwright: import GLB, pick rig, fit skeleton, pick animations, export.
3. **A creature the rigs don't fit** (6 legs, tentacles, odd shapes): use dream-loop-unirig (auto skeleton) and 3d-animator, or the closest rig plus edits.

## Make it feel alive
Clips are a starting kit, not a finished creature. Blend them in-engine and add procedural layers (head look-at, tail and ear springs, foot IK on slopes): see creature-locomotion. For custom moves from a real animal video, see animal-motion-from-video. People riding the creature: video-to-mixamo-motion or Mesh2Motion human clips.

## Engines
Godot 4: drop in the GLB; clips land in an AnimationPlayer; build an AnimationTree blend space (idle, walk, trot, run by speed). Unity/Unreal: import the GLB (Unreal via FBX through Blender if needed). Three.js: GLTFLoader + AnimationMixer. Phones and Wii U: decimate the mesh, cut bones such as ear and tail leaves, bake fewer frames. 2D games: render frames from fixed angles on flat green and key them (see each game's own sprite tools).

## Done when
The creature plays every chosen clip in the target engine with no stretched mesh, feet touch the ground, loops have no pop, and the licence line (CC0, or the CC-BY credit) is in the game's credits file. Show Sean a short video before wiring it into gameplay.
