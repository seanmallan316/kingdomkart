---
name: "blender-to-web-kit"
description: "Use when Sean wants a highly detailed 3D object (engine, machine, vehicle, weapon, prop, castle, kart, creature armour) built in Blender by a team of agents and then shown in a game, a film/trailer, or a live Three.js web page (game website, store page, devlog, Kingdom Kart site). Chase AI's 6-step workflow: reference gallery, flat views, parts.json, parallel section builders, blind judges, rented-GPU render, web port. Routes to the blender-by-parts and blender-to-web skills (cth9191/blender-to-web, MIT) and says how to run them in the cloud."
---

# Blender to web kit (Chase AI workflow)

From Chase AI's video "The Secret Workflow That Makes Claude a 3D Genius" (YouTube H5YzNSF2j0U, 4 Dec 2026), watched 2026-12-05. Repo: github.com/cth9191/blender-to-web (MIT, Chase AI), installed in every session as skills **`blender-by-parts`** and **`blender-to-web`**. Read those SKILL.md files; this card is the map.

## The 6 steps (and the tool for each here)
| Step | What | Tools for Sean |
|---|---|---|
| 1. Inspiration + gallery | Pick a reference, then generate ~8 photoreal concepts; ask "which is easiest to build from measurable parts and why" | Higgsfield `generate_image` (credits), ElevenLabs image |
| 2. Flat views + `parts.json` | Front/side/top/rear views of the pick, then one entry per section: position, radii/size in metres, material, count, what it attaches to, an envelope. A fresh sub-agent checks the numbers only (fits envelope, no overlaps) | `blender-by-parts` prompts/ + `envelope_check.py` |
| 3. Build | Lead (strongest model) writes briefs and never models; one builder sub-agent per section, each owning one Python file, all in parallel | `blender-by-parts` template (`build.py`, `kit.py`, `tools/bl.py` render queue) |
| 4. Verify | Two kinds of fresh, blind judges: by numbers (`assembly_check.py`: floating, overlapping, open attachments) and by eye ("which of A/B is the professional's, how sure, what 3 things give it away" vs the reference, `blind_sheet.py`). Repeat rounds; the video used 28 judge runs and 8 rounds | sub-agents |
| 5. Render | Lights, flames, haze; final frames | Cycles on CPU here for drafts; Higgsfield GPU rental (`gpu_rent`, blender_studio, RTX PRO 6000 ~98 credits/hour/box) for films |
| 6. Web | Cut by section, keep only what can be seen, bake materials to textures, per-part colour, named nodes, meshopt GLB; page patterns: film hero that dissolves into live 3D, view modes, teardown | `blender-to-web` scripts (`measure_sections.py`, `build_web_glb.py`, `finish.py`, `proof.py`), `threejs-builder`, `react-three-fiber` |

Key lessons from the video: never try to one-shot a complex model; the parts file wins every disagreement; nobody marks their own work; judges must have fresh context and a clear reference.

## Running it in the cloud workspace
- There is no Blender app here, only the pip `bpy` module (Blender 5.3, Python 3.13; see blender-character-pipeline setup). The skill's tools call a `blender` command, so point them at the stand-in in this skill:
  `export BLENDER=~/.claude/skills/blender-to-web-kit/scripts/blender` (handles `-b`, `.blend`, `--factory-startup`, `--python-exit-code`, `-P script`, `--python-expr`, `-- args`; tested `--version`).
- No GPU: EEVEE/Workbench fail; use Cycles CPU at low samples for previews. Big films: rent GPUs.
- **Not yet tested here:** the repo's build/check scripts. Running them was held for approval by the cloud safety check on 2026-12-05. First run: copy `skills/blender-by-parts/example` (the toy beacon) into a project and run `python tools/bl.py --log logs/all.log -- --views q_front --out previews/all/r1`, after Sean approves running it.
- The web side needs Node 22 (present) and its `scripts/package.json` installed (`npm i` in a copy).

## Money and safety
- The video's full jet project cost ~$776 at API prices, ~20% of a Max 20x week, and ~2,900 Higgsfield credits (8 GPU boxes for an hour = ~700). **Tell Sean the credit estimate (`farm/estimate.py`, `gpu_job_quote`) and get his yes before renting any GPU.** Start with a 2-box draft round (~20 credits).
- References are for study: build an original design, don't copy another artist's model or film.
- Kingdom Kart / Wii U / phones: use the web/light route and the game-ready-mesh skill for triangle budgets; a 3-million-triangle film model is for trailers, not gameplay.

## Done when
`parts.json` passed the number check, every section passed assembly and blind judging against the reference, Sean saw the renders, and (for web) the page loads the cut GLB with the look kept and a fallback image for weak phones.
