---
name: "code-animation-kit"
description: "Use in ANY game, app, website or video where Claude makes animation or motion graphics from code: copy an animation Sean likes (site, video, gif, Lottie), launch films and trailers, explainers, hand-drawn or painted-style animation, menu/HUD/UI motion, beat-synced edits, word-timed captions, particles and post effects, math/diagram animation. Picks the right tool from Florence's 18-repo list (reanimate, cinetic, huashu-art-motion, anidoodle, motionmaxxing, mg-styles-15, Remotion skills, EffectCraft, librosa, WhisperX, Manim, three.quarks, react-postprocessing, Tweakpane, Openverse, FFmpeg, Blender, LottieFiles)."
---

# Code animation kit (the "18 repos" list)

From a TikTok by Florence (@flxrnc), "every animation is copyable now", checked 2026-12-03. Every repo below was cloned and its licence read. Explain results to Sean simply. Show him a preview (frames or MP4) before anything goes into a game or video.

## Pick the tool
| Need | Use | Where it lives |
|---|---|---|
| "Make it move like THIS" (site, screen recording, mp4, gif, Lottie) | **reanimate** (NiazMorshed2007, MIT) | skill `reanimate` |
| Timing, easing, choreography for any UI/menu/HUD motion | **LottieFiles motion-design** (MIT) | skill `motion-design` (already his) |
| Launch film, trailer, teaser, logo sting, update video (Remotion) | **cinetic** (Leonxlnx, MIT) | plugin `cinetic@cinetic` |
| A painting or still image that moves; 36 art styles; 9 explainer formats | **huashu-art-motion** (alchaincyf, MIT; docs in Chinese, `README.en.md` in English) | skill `huashu-art-motion` |
| Hand-drawn art and doodle animation, drawing timelapses, scored films, 32 styles | **anidoodle** (alexgreensh, Apache-2.0) | plugin `anidoodle@alexgreensh-anidoodle` |
| Brand/launch motion film from a website, with pass/fail quality gates | **motionmaxxing** (Tejashmakwana, Apache-2.0) | skill `motionmaxxing` |
| Detailed interactive isometric figures and exploded machines for explainers, docs, store pages, game manuals (SVG + WebGL, true 3D beta, A4 PDF posters) | **anatomy** (wheresryan22, MIT) | skill `anatomy`; render to video by recording the page with Playwright + ffmpeg. Never run its `scripts/publish.mjs` (posts to a public gallery) unless Sean asks |
| Style ideas plus full prompts and source for 15 motion-graphics looks | **mg-styles-15** (Vincentwei1021, MIT) | reference only: `git clone --depth 1 https://github.com/Vincentwei1021/mg-styles-15` and read `prompts/` and `demos/` |
| Any Remotion video: create, captions, render, studio, maps | **Remotion skills** (remotion-dev) | skills `remotion-*` |
| After Effects-style comps, keyframes, effects, renders, headless | **EffectCraft** (storytold, MIT/Apache-2.0) | `effectcraft-cli` + MCP server `effectcraft` |
| Cuts and motion on the beat of the music | **librosa** (ISC) | `uv run --with librosa` (below) |
| Captions timed word by word | **WhisperX** (m-bain, BSD-2) | `uv` venv (below) |
| Math, diagrams, explainer graphs | **Manim** (ManimCommunity, MIT) | `uv run --with manim` (needs cairo/pango; check first) |
| Particles in three.js games (fire, magic, smoke, sparks) | **three.quarks** (MIT) | `npm i three.quarks` (see threejs-builder, effekseer-vfx for Godot) |
| Bloom, glow, chromatic aberration, vignette in React Three Fiber | **@react-three/postprocessing** (pmndrs, MIT) | `npm i @react-three/postprocessing` (react-three-fiber skill) |
| Live sliders to tune motion while you watch it | **Tweakpane** (cocopon, MIT) | `npm i tweakpane`; strip from release builds |
| Free music and sound effects with licences | **Openverse** | ears-for-audio skill |
| Encode, trim, GIF, sprite sheets, contact sheets | **FFmpeg** | ffmpeg-game-media skill |
| 3D renders and animation | **Blender** | blender-cloud skill |

Games: in-engine motion (Godot, Unity, Roblox) is still built in the engine. Use these tools for trailers, cutscenes, menus on the web, store-page videos, and to work out timing/easing that you then copy into engine tweens.

## Already installed in every cloud session
The environment setup script copies the skills `reanimate`, `anatomy`, `huashu-art-motion`, `motionmaxxing`, `remotion-*`, installs the plugins `cinetic` and `anidoodle`, and puts `effectcraft-cli` (checksum-checked release) on PATH with its MCP server registered as `effectcraft`. If something is missing, clone the repo from the table and copy its skill folder into `~/.claude/skills/`.

## First-run notes (checked 2026-12-03 in the cloud workspace)
- **reanimate:** needs Bun (present). Its `scripts/setup.sh` runs `bun install` and fetches its own ffmpeg and Playwright Chromium (~250 MB) on first use. If its Chromium download is blocked, point Playwright at `/opt/pw-browsers/chromium`. YouTube, Loom and logged-in pages can't be recorded: use a screen recording or a TikTok fetched with link-video-analysis. Copy the motion, never another site's logos, art or text.
- **huashu-art-motion:** needs uv, ffmpeg, Playwright Chromium. Test render: `uv run --with playwright python scripts/engine/render.py --solo 09_postimp --stills 0.3 --out preview`. Voice features are macOS/Volcengine; use ElevenLabs or scottish-game-voices instead.
- **cinetic / Remotion:** Node 22+ and ffmpeg (present). Remotion downloads its own headless Chrome on first render. Remotion licence: free for individuals and companies of up to 3 people; bigger companies buy one (`remotion-license` skill).
- **anidoodle:** scaffold with `node <anidoodle>/engine/tools/scaffold.mjs`, then `npm install && npx playwright-core install chromium`. Its sound library download is 373 MB and asks first.
- **motionmaxxing:** wants Google Chrome: set `CHROME_PATH=/opt/pw-browsers/chromium`. Voice/music only with an ElevenLabs key.
- **EffectCraft:** `effectcraft-cli info`, `render-frame --out f.png`, `render --out film.mp4`, `script FILE.jsx` (After Effects-style JavaScript). Headless renders on the CPU.

## Beat sync (librosa) - tested on a real TikTok: 112 BPM, 74 beats in 39 s
```bash
ffmpeg -loglevel error -y -i song.mp4 -vn -ac 1 -ar 22050 song.wav
uv run -q --with librosa python -I -c "
import librosa,json,sys; y,sr=librosa.load(sys.argv[1],sr=None)
t,b=librosa.beat.beat_track(y=y,sr=sr); o=librosa.onset.onset_detect(y=y,sr=sr,units='time')
json.dump({'bpm':float(t[0]) if hasattr(t,'__len__') else float(t),'beats':librosa.frames_to_time(b,sr=sr).round(3).tolist(),'onsets':o.round(3).tolist()},open('beats.json','w'))" song.wav
```
Put cuts and big hits on `beats`, small accents on `onsets`. Game music: the same beat list drives rhythm UI or pulsing menus.

## Word-timed captions
**Default in the cloud workspace: faster-whisper** (tested 2026-12-03: 154 words with start/end times from a 39 s TikTok, CPU, under a minute):
```bash
ffmpeg -loglevel error -y -i voice.mp4 -vn -ac 1 -ar 16000 -f f32le voice.raw
HF_HUB_DISABLE_XET=1 uv run -q --with faster-whisper python -I -c "
import numpy as np,json,sys; from faster_whisper import WhisperModel
a=np.fromfile(sys.argv[1],dtype=np.float32)
s,_=WhisperModel('base.en',device='cpu',compute_type='int8').transcribe(a,word_timestamps=True)
json.dump([{'w':x.word.strip(),'s':round(x.start,3),'e':round(x.end,3)} for g in s for x in g.words],open('words.json','w'))" voice.raw
```
Feed `words.json` to Remotion captions, EffectCraft text layers or an ASS subtitle file.

**WhisperX** (m-bain, BSD-2) is sharper (forced alignment) and best on a GPU box or Sean's PC. In this cloud workspace it installs (`uv pip install whisperx`) but two downloads are blocked: its default English aligner comes from download.pytorch.org (use `--align_model facebook/wav2vec2-base-960h`, from Hugging Face), and it needs NLTK `punkt_tab`, which NLTK refuses to fetch through the proxy. Don't force either; use faster-whisper here.

## Done when
The preview plays at full length with no stutter or blank frames, motion timing was checked frame by frame (contact sheet via ffmpeg), audio hits land on the beats, captions match the words, and the licence of every asset used (music, fonts, images) is noted for Sean.
