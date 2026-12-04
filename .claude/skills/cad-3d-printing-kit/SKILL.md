---
name: "cad-3d-printing-kit"
description: "Use whenever Sean wants something designed in CAD or 3D printed: a part, bracket, holder, mount, box, enclosure, case, lid, hinge, clip, snap fit, gear, Gridfinity bin, replacement part, cosplay or prop piece, figurine base, game merch, controller or phone stand, a mechanism, an engineering drawing, a stress check, a laser/CNC cut profile, a circuit board, a robot description. Also for slicing to G-code, print time and filament, fixing a failed print, and choosing fits and tolerances. Routes to text-to-cad (cad CLI, build123d), the workshop plugin's FDM know-how, OpenSCAD and PrusaSlicer, all installed in every cloud session."
---

# CAD and 3D printing kit

Checked 2026-12-04. Every tool below was cloned, its licence read, and the cloud parts tested here. Explain results to Sean simply and always show him a picture of the part before calling it done. **Starting a real print is always Sean's decision**: never send a job to a printer without his clear "yes, print it" in the same conversation.

## Pick the tool
| Need | Use | Where it lives |
|---|---|---|
| Design a part or assembly from words, measurements or a photo (parametric Python) | **text-to-cad `cad` skill** (earthtojake, MIT), build123d kernel | plugin `text-to-cad@earthtojake` + `cad` CLI |
| "Will it print?": walls, overhangs, supports, holes, pins | `cad step dfm part.step` (or `cad stl dfm`) | `cad` CLI |
| Picture of the part | `cad step snapshot part.step out.png` (tested, 9 s); photoreal hero shots with the `render` skill (Blender) | `cad` CLI / skill `render` |
| Slice to G-code, print time, filament length | **PrusaSlicer CLI** (AGPL, from Ubuntu) here; the `print3d` skill uses OrcaSlicer on Sean's own computer | `prusa-slicer` |
| Quick shapes in OpenSCAD code, or remixing a .scad from Printables/Thingiverse | **OpenSCAD** (GPL, from Ubuntu) | `openscad` |
| Printability rules: 45° overhangs, teardrop holes, orientation, elephant's foot | workshop `design-for-fdm` (alexnodeland, MIT) | plugin `workshop@workshop` |
| Fits: press, friction, slip, print-in-place, test coupons | workshop `fits-and-tolerances` | plugin `workshop@workshop` |
| Hinges, clasps, snap fits, latches, detents, living hinges | workshop `mechanisms` | plugin `workshop@workshop` |
| Boxes, cases, enclosures with lids | workshop `boxes-and-enclosures` | plugin `workshop@workshop` |
| Gridfinity bins and baseplates | workshop `gridfinity` | plugin `workshop@workshop` |
| Sizes without calipers (from photos or a known length) | workshop `measure-from-photos` | plugin `workshop@workshop` |
| Remix someone's STL/3MF (check its licence first) | workshop `remix-a-model` | plugin `workshop@workshop` |
| Failed or ugly print (stringing, warping, not sticking, spaghetti) | workshop `fix-a-print` | plugin `workshop@workshop` |
| Bambu Lab: AMS colours, plates, temperatures, Bambu Studio CLI slicing | workshop `ams-and-colour`, `materials-and-plates`, `bambu-cli-slicing`, `print-a-plate`, `watch-a-print` | Mac with Bambu Studio only |
| Engineering drawing PDF with dimensions | text-to-cad `engineering-drawing` | plugin |
| Is it strong enough? (FEA stress check) | text-to-cad `fea` | plugin |
| Laser/CNC sheet-metal order check | text-to-cad `sendcutsend` | plugin |
| Circuit boards (KiCad) | text-to-cad `pcb` | plugin |
| Robots (URDF, MuJoCo) | text-to-cad `robot-simulation` | plugin |
| Older numpy-only STL/3MF writer and acceptance checks | `numpy-fabrication-files`, `build123d-cad` | Sean's claude.ai skills |

Games and videos: use this kit for real-world merch (figurine stands, keychains, controller holders), for hard-surface game props (export GLB with `cad step export`, then game-ready-mesh), and for exploded machine shots (with anatomy or exploded-reference-3d).

## Cloud workflow (tested 2026-12-04: L-bracket, 2 holes, 5,958 mm³)
```bash
export DO_NOT_TRACK=1 CAD_TELEMETRY=0          # cad sends usage stats otherwise
cad server start                                # once per session; needed by dfm/snapshot
cad run part.py                                 # build123d script -> exports STEP/STL itself
cad step snapshot part.step part.png            # look at it, show Sean
cad step dfm part.step                          # printing check: OK / problems with hints
prusa-slicer --export-gcode --layer-height 0.2 --fill-density 20% --nozzle-diameter 0.4 \
  --filament-diameter 1.75 --filament-density 1.24 --center 100,100 -o part.gcode part.stl
grep -E "estimated printing time|filament used \[(mm|g)\]" part.gcode   # tested: 34m45s, 2.05 m, 6.12 g
```
`part.py` is plain build123d (`from build123d import *`, `export_stl(...)`, `export_step(...)`). The `cad` skill's own docs (`~/.claude/plugins/cache/earthtojake/text-to-cad/*/skills/cad/`) describe its richer `.xbf` documents and live viewer; in the cloud there is no browser for the viewer, so use `snapshot`. PrusaSlicer grams read 0 unless you add `--filament-density 1.24` (PLA; PETG 1.27). For a Bambu, Prusa or Creality printer profile, slice on Sean's computer (OrcaSlicer or Bambu Studio) or give PrusaSlicer the printer's bed size and nozzle.

## Design defaults for FDM (from design-for-fdm, fits-and-tolerances, numpy-fabrication-files)
Walls ≥1.6 mm (4 lines of 0.4 mm), overhangs ≤45° or chamfered, horizontal holes as teardrops, bridges ≤10 mm, 0.4-0.5 mm chamfer on the bed edge against elephant's foot. Clearances: press 0.1-0.15 mm, slip 0.2-0.3 mm, free/print-in-place 0.3-0.4 mm. Holes print ~0.1-0.2 mm small. Print a small test coupon of any fit before the big part. Orient so layers don't split under the main load.

## What needs Sean's own machine (not the cloud)
- **Printing.** The cloud can't reach a printer on his home network. On his computer: `print3d` (OrcaSlicer, hands Bambu jobs to Bambu Connect), workshop's `print-a-plate` (Mac + Bambu Studio; it asks before every send and refuses while a print runs).
- **Workshop's MCP servers** (bambu-studio, freecad, cadcraft, blender) need those desktop apps; in the cloud they don't start, which is expected. Its skills still work as know-how, with `cad`/build123d instead of FreeCAD (FreeCAD isn't packaged here).
- **Desktop CAD MCPs** (Fusion 360, FreeCAD GUI, Onshape) need those apps open.

## Looked at and not installed
- flowful-ai/cad-skill: PolyForm Noncommercial licence (can't use for games he sells).
- brs077/3dp-mcp-server: CC BY-NC-ND licence.
- iancanderson/openscad-agent: no licence.
- sergiudanstan/openscad-mcp (MIT): good, but `cad dfm` covers the same checks; installing it was held for approval. Add later with `uv tool install git+https://github.com/sergiudanstan/openscad-mcp` then `claude mcp add -s user openscad -- openscad-mcp` (the PyPI package `openscad-mcp` is a different project).
- DMontgomery40/mcp-3D-printer-server (GPL-2.0): OctoPrint, Klipper, Prusa, Creality, Bambu control. Only useful on Sean's computer with his printer; set it up there if he gets one, keeping start-print a human OK.
- OrcaSlicer AppImage in the cloud: the download was held for approval; PrusaSlicer does the job here.

## Done when
The part was built from a script (dimensions as named parameters), Sean saw a snapshot, `dfm` says OK or every warning is explained, the slicer gave time and filament, fits were checked with a coupon plan, and STEP + STL (and 3MF if asked) are saved. Never commit customer, licensed or paid models to a public repo.
