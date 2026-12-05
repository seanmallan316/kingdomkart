---
name: "youtube-channel-kit"
description: "Use whenever Sean works on his YouTube channel or social media videos (Shorts, TikTok, Reels, Instagram, X): picking a niche, video ideas, outlier research, titles and thumbnails, scripts and hooks, recording plan, editing (cut silences, captions, B-roll, chapters), turning long videos into Shorts, descriptions and SEO, pre-publish checks, posting plans, reading analytics and retention, comments, monetization, devlogs and trailers for his games. Routes to the 35 installed YouTube skills plus tested tools (auto-editor, faster-whisper, ffmpeg Shorts maker) and his connectors."
---

# YouTube channel kit

Checked 2026-12-05. Every repo was cloned and its licence read (all MIT, auto-editor Unlicense). Explain things to Sean simply; he works from an Android phone. **Never upload, post, schedule, reply to comments or change a live video without Sean's clear "yes" for that exact action.** He presses publish.

## The video pipeline: which skill at each step
| Step | Use | Notes |
|---|---|---|
| 1. What should the channel be about? | `youtube-lane` (3 lanes + kill test), `channel-formula` | Pick one lane and stick to it for ~30 videos |
| 2. What's working right now? | `youtube-outliers` (3x outliers), `youtube-trending-scanner`, `youtube-topic-researcher`, `youtube-competitor-analyzer` | Data skills need a YouTube Data API key (below); without one, paste examples or use `youtube-outliers` |
| 3. Title + thumbnail BEFORE filming | `youtube-packaging` (5 scored pairs + image prompts), `youtube-title-thumbnail` (100 title formats, 77 example thumbnails; `scripts/reference_catalog.py --search WORD`), `titles-and-thumbnails` | Packaging first, then the video that delivers on it |
| 4. Script and hook | `youtube-script`, `long-form-youtube` (6-25 min), `storytelling-hooks` (Shorts/TikTok, first 2 s) | Then `humanizer` so it sounds like Sean |
| 5. Voice-over (faceless) | ElevenLabs connector, `scottish-game-voices` | Sean's own voice usually grows faster |
| 6. Edit | `youtube-edit-list` (cuts, captions, chapters from a transcript), auto-editor (below), Remotion skills / `cinetic` / `code-animation-kit`, `ffmpeg-game-media` | Music & SFX with licences: `ears-for-audio`, `ace-step-music`, `forest-floor-foley` |
| 7. Thumbnail image | Higgsfield or ElevenLabs image generation, Figma, `ui-ux-pro-max` | 1280×720, big face/emotion, ≤4 words, readable on a phone |
| 8. Shorts from a long video | OpusClip connector (auto clips + captions), or the ffmpeg Shorts maker below; plan with `youtube-shorts` | 9:16, hook in first second, under 60 s |
| 9. Description, tags, chapters | `youtube-description`, `youtube-title-tag-optimizer` | |
| 10. Ready to publish? | `youtube-virality-gate` (SHIP / FIX / KILL) | Run on every video |
| 11. After publishing | `youtube-retention`, `retention-audit`, `youtube-channel-insights`, `youtube-own-channel-analyzer`, `youtube-comments-to-ideas`, `youtube-comment-miner` | Check CTR and the 30-second retention drop |
| 12. Growth & money | `youtube-channel-audit`, `youtube-content-strategist` (30-day calendar), `youtube-monetization`, `youtube-metadata-updater` (only with Sean's OK per change) | |
| Other platforms | `marketing-skills:social`, `:video`, `:content-strategy`, `carousel-narratives`, `email-hooks`; Higgsfield `virality_predictor`, TikTok publish (only with Sean's OK) | |
| Videos about his games | `video-to-game`, `code-pathtraced-cutscenes`, `cinetic` (trailers), `link-video-analysis` (study a video from a link) | Devlogs: show the game in the first 5 s |

## Tested tools (cloud, 2026-12-05)
**Cut silences and dead air** (auto-editor, Unlicense; 9 s test clip with 3 s silence → 6.4 s):
```bash
auto-editor raw.mp4 -o cut.mp4 --no-open            # add --margin 0.2s for less jumpy cuts
```
**Word-timed captions:** faster-whisper snippet in `code-animation-kit` (gives `words.json`).
**Shorts maker** (crop to 9:16 + bold burned-in captions, tested 1080×1920):
```bash
ffmpeg -y -i cut.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920,ass=caps.ass" -c:v libx264 -crf 23 -c:a aac -movflags +faststart short.mp4
```
`caps.ass`: PlayResX 1080, PlayResY 1920, style `DejaVu Sans,96,&H00FFFFFF,outline 8,Alignment 2,MarginV 520,Bold`; 1-3 words per line from `words.json`, key word coloured (`{\c&H00FFFF&}`). Move the crop with `crop=ih*9/16:ih:X:0` to keep the subject in frame.

## Connecting his channel (one-time, needs Sean)
- **Read-only stats** (views, CTR, retention): `youtube-connect` walks through a Google Cloud project + OAuth. The sign-in needs a browser on the same machine, so do it on Sean's computer, or ask him; never type his password.
- **YouTube Data API key** (free, for research skills): Google Cloud console → enable YouTube Data API v3 → Credentials → API key. Give it via the secure credential form for `www.googleapis.com`, never in chat. Scripts read `YT_API_KEY`.
- **Network:** the cloud proxy must allow `www.googleapis.com`, `youtubeanalytics.googleapis.com`, `oauth2.googleapis.com`, `i.ytimg.com`. `www.youtube.com` is blocked; watch videos with `link-video-analysis` (OpusClip) instead.
- **Uploading from Claude:** joinhackyard/youtube-channel-mcp (MIT, official YouTube APIs) can upload, schedule and edit metadata. Not installed: it needs Sean's Google OAuth and a human OK per upload. Uploading in the YouTube app or Studio is simpler.

## Channel rules (YouTube policy)
- Tick "altered or synthetic content" when AI makes realistic people, places or events.
- Faceless/AI channels need real added value (commentary, story, editing) or they're demonetized as "reused/inauthentic content". Never re-upload other people's videos.
- Music, clips and fonts must be licensed; note each source. Game footage of his own games is fine.
- Kids' content must be marked "made for kids".
- Monetization needs 1,000 subscribers + 4,000 watch hours (or 10 M Shorts views in 90 days).

## Done when
The video has a packaged title + thumbnail tested against `youtube-virality-gate`, captions, chapters, a description, licences for every asset noted, a Short cut from it, and Sean has watched it and pressed publish himself.
