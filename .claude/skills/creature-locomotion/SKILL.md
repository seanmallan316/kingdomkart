---
name: "creature-locomotion"
description: "Use in ANY game with animals or creatures that walk, run, gallop, get ridden, or move around (horses, mounts, dogs, wolves, cats, deer, dragons on foot, dinosaurs, monsters, spiders): gaits, gait blending, riding controls, footfalls, procedural legs and foot IK, stamina, jumping. Recipes from open horse games (Silver Mane, 3d-horse, Horsing Around)."
---

# Creature locomotion and riding

Built from studying three open projects (checked 2026-12-01). Their CODE has no reuse licence (Silver Mane, 3d-horse: none; Horsing Around: LGPL Minecraft mod), so learn the design and numbers, then write our own code. Never copy files from them.
- github.com/Barraka/horseGame ("Silver Mane", Godot 4.7): a full riding game with gait blending, jumps, dressage, cross-country, stamina and tablet controls.
- github.com/ArifHoss/3d-horse (Three.js/TypeScript): a 100% procedural horse; one gait table drives everything; planted hooves with two-bone IK.
- github.com/GabePurc/horsing-around (Minecraft): real horse momentum, tiring and cliff refusal; stride rates from Heglund & Taylor (1988).

## Pick an approach
1. **Clip-based (most games):** clips from creature-rig-animate (or Meshy/mocap) in a blend tree driven by speed. Add foot IK and head look-at on top.
2. **Procedural legs (many creatures, odd terrain, spiders, robots, monsters):** body moves on its own; each foot plants in world space during stance and swings to a predicted spot during swing (two-bone IK; raycast the ground). Cheap, never slides, adapts to any number of legs.
3. **Hybrid (best feel):** clips for body and head, procedural feet/IK correction, springs for tail, ears and mane.

## Four-legged gait table (horse as reference; scale cycle time by leg length for other animals)
Phase = when each foot lands, as a fraction of one stride: [front-left, front-right, hind-left, hind-right].
| Gait | Beats | Phases (FL, FR, HL, HR) | Stride s | Foot down (duty) | Horse speed m/s |
|---|---|---|---|---|---|
| Walk | 4 | 0, 0.5, 0.25, 0.75 | ~1.1 | ~0.62 | ~1.8 |
| Trot | 2 (diagonal pairs) | 0, 0.5, 0.5, 0 | ~0.72 | ~0.44 | ~3.6 |
| Canter | 3 | 0.34, 0.68, 0, 0.34 | ~0.60 | ~0.36 | ~7 |
| Gallop | 4 (with a flight moment) | 0.46, 0.58, 0, 0.12 | ~0.44 | ~0.27 | ~11 |
These are physical facts of how animals move (not anyone's code). Stride rate rises only a little from trot to gallop (about 1.2-1.6 strides per second); speed comes mostly from longer strides. Hind legs reach further than front legs. The body bobs twice per stride at walk/trot; the head nods with the front legs. A dog/wolf: shorter cycles (~0.5 s trot); a cat: walk is a 4-beat with very quiet head; dragons and dinosaurs on foot: slower, heavier, bigger body sway.

## Gait blending that looks right
- Drive the clip playback rate from ground speed so feet never slide: rate = speed / (distance the clip moves per loop). Measure that distance once per clip.
- Blend between gaits over ~0.3-0.4 s (faster, ~0.15 s, into and out of jumps). Match phase: start the new gait at the same point in its stride as the old one.
- Missing a clip? Canter can be a slowed gallop; halt can be a paused walk.
- Turning: lean into turns, lower turn rate at higher gaits (e.g. walk 1.8, gallop 0.8 rad/s).

## Riding controls (mounts)
- Discrete gaits: halt, walk, trot, canter, gallop. Buttons or keys go one gait up or down; the stick steers. Phones: joystick on the left; Faster, Slower and Jump on the right.
- Momentum: accelerate and brake over time (horse ~2-4 m/s²), no instant stops.
- Stamina: gallop drains it (~45 s for a fresh horse); when empty, drop to canter until it recovers. Jumps only from trot or faster, power rising with gait.
- Safety and feel: refuse cliffs and walls; camera follows behind with a slight lag; the rider's seat follows a "saddle track" bone so the rider moves with the back.
- The rider: Mixamo/Mesh2Motion human sitting clip, or video-to-mixamo-motion for custom riding moves; parent the rider's hips to the saddle bone.

## Make it alive
Ear and tail springs; head look-at toward points of interest; breathing scale on the ribcage at idle; idle variations (eat, shake, paw); hoof dust and footstep sounds per foot plant (ears-for-audio, game-audio-pro); mane and tail cloth or springs.

## Pairs with
creature-rig-animate (rigs and clips), animal-motion-from-video (custom moves), fluid-character-motion (IK, springs), dragon-game-kit (flight), gamedev-skill-library, the engine skills (godot-expert-skills, threejs-builder, roblox-game-dev).

## Done when
At every gait the feet don't slide (check a slowed-down recording), gait changes have no pop, the creature turns and stops with weight, and on a phone the controls work with thumbs only.
