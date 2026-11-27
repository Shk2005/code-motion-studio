# Audio sync and broadcast delivery

## Voiceover-first timing

When a video includes narration, lock the spoken audio before writing animation timestamps:

1. Record or generate the voiceover WAV/MP3 cleanly first.
2. Extract word or sentence timestamps (for example with local `whisper-cpp` or manual markers) and copy exact start/end times into `brief.json`.
3. Mix narration, optional music bed (ducked roughly `-9 dB` to `-12 dB` under speech), and subtle UI foley into a single `mix.wav` file (`48 kHz` stereo).
4. Pass `--audio mix.wav` to `scripts/render_video.mjs` so FFmpeg muxes AAC (`192 kbps`, `48 kHz`) cleanly in the final concat step with `-movflags +faststart`.

## Default video encoding profile

`scripts/render_video.mjs` writes broadcast-safe H.264 out of the box:

- Pixel format: `yuv420p` (prevents iOS QuickTime, Safari, and Instagram black-screen playback bugs caused by `yuv444p`).
- Color metadata: `tv` limited range and `bt709` color space, primaries, and transfer curve (prevents washed-out gamma shifts across social platforms).
- Container layout: `-movflags +faststart` moves the MP4 `moov` atom to the beginning of the file so mobile playback starts on frame one.

## Final preflight QA and `-14.0 LUFS` mastering

After rendering `output.mp4`, run a final 8-gate check and two-pass EBU R128 loudness master using [Shk2005/motion-preflight-qa](https://github.com/Shk2005/motion-preflight-qa):

```bash
python3 path/to/motion-preflight-qa/scripts/audit_video.py output.mp4 --platform reels
python3 path/to/motion-preflight-qa/scripts/fix_delivery.py output.mp4 --out output_master.mp4 --crf 20
```

This verifies codec profile, pixel format, frame rate, safe-zone HUD margins, and `-14.0 LUFS` / `-1.0 dBTP` loudness before publishing.
