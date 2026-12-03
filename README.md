# Drama Song Ad

A free Claude skill that makes a complete song ad, in two formats:

- **Drama song ad** — a seven-to-ten-minute ad sung in the first person, told as a drama. The hero falls, a close friend brings the product, and the hero rises.
- **Pitch song ad** — a one-and-a-half-to-two-minute upbeat song that is the pitch itself (question hook → pains → real cause → solution and proof → before/after → authority → offer → call to action), modelled on a reference ad you bring: the skill measures the reference's tempo, key, chords, arrangement and word density and writes to match.

Every shot shows the line being sung. English or Japanese.

One skill takes you from nothing to the finished video, all from chat:

1. Intake: your product, your buyer, your offer
2. Three story arcs to pick from
3. A twelve-stage outline
4. The full sung script (for a reference-based pitch ad: matched block by block to the reference's word density)
5. The song (Suno V5.5 or ElevenLabs Music), with every take checked for dropped lines
6. A word-by-word timing map, SRT captions and a timecoded script
7. The shot plan
8. Character sheets
9. Shot sheets (four-panel storyboards)
10. Video clips (Seedance 2.0)
11. The final edit, cut to the song

Always 9:16, always 1080p. The default look is a 3D animated feature film. Nothing is generated until you approve it.

## Works with any generation tools

Originally designed for the MaxFusion AI MCP, the skill is tool-agnostic. It works with any tools that generate images, audio and video: another MCP, your own API keys, or by hand. With no tools connected, it gives you every prompt ready to paste into tools like Suno and guides you step by step.

## The story shape

<img src="examples/heros-journey.png" width="720" alt="The hero's journey inside a drama song ad">

The product never appears before the mentor, and the pitch is only the last sixty to ninety seconds.

## Example

A drama song ad for a lymphatic supplement.

**Character sheet** (the hero before the change)

<img src="examples/character-sheet.jpg" width="600" alt="Character sheet">

**Shot sheets** (each one becomes one video clip)

<img src="examples/shot-sheet-s01.jpg" width="270" alt="Shot sheet 1"> <img src="examples/shot-sheet-s26.jpg" width="270" alt="Shot sheet 26">

**Final video** (click to play)

<a href="https://cdn.maxfusion.ai/b187ee20-43c0-42e3-882a-91028682f9be.mp4"><img src="examples/final-video-thumb.jpg" width="270" alt="Play the final video"></a>

## Requirements

- Claude Code (or any Claude client that loads skills)
- Tools that generate images, audio and video: the [MaxFusion AI MCP](https://maxfusion.ai) (recommended), another MCP, your own API keys, or none (manual mode)
- Python packages for timing, take checks and reference analysis: `pip install faster-whisper librosa pykakasi demucs` (CPU torch is enough)
- [ffmpeg](https://ffmpeg.org) for the edit

The helper scripts are in `scripts/` (see the table at the top of `SKILL.md`).

## Install

**claude.ai (every chat, and Claude Code sessions on claude.ai):** zip this folder (the zip must contain the `drama-song-ad/` folder with `SKILL.md` inside) and upload it in Settings → Capabilities → Skills.

**Claude Code on your computer:** copy this folder into your skills folder:

```bash
git clone https://github.com/67drop/drama-song-ad.git ~/.claude/skills/drama-song-ad
```

Then ask Claude: "Make a drama song ad for my product." or 「この参考動画みたいな歌広告を作って」.

## License

MIT. See [LICENSE](LICENSE).
