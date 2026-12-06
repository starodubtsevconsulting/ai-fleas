---
name: narrated-video
description: Produce an optional, local YouTube-ready narrated video from a finished Writing article or story, with a looping visual background and narration-driven waveform.
---

# Narrated video

Use this skill only when the author explicitly requests local narrated-video production for an exact finished article or story. It is an optional Writing artifact-production route: it does not select a publication destination, change a managed Router stage, grant publication authority, or replace the workflow's narration/listen-through review. Keep any output in the article's authorized permanent archive; do not put narration or render artifacts in a repository mirror unless that mirror is separately authorized for them.

## Inputs and boundaries

1. Resolve the exact approved source text, its authorized archive folder, title, and requested output names. Preserve the spoken text, quotations, and sign-off; remove only Markdown markup and production notes from the narration script.
2. Reuse supplied narration when available. Otherwise synthesize it through the profile-authorized TTS provider with the author-selected or configured voice. Keep provider and voice configurable; do not hard-code either one. Save the narration as a separate audio file and use that exact file as both the final soundtrack and waveform source.
3. This skill prepares local artifacts only. It must not upload, schedule, submit, or publish. A separate, explicit author request is required for any publication or upload operation.

## Visual and loop production

1. Create or reuse a 16:9 cover and save its still PNG as the thumbnail. Keep the camera, title, and waveform ring fixed. Leave the inside of the ring clear for the waveform.
2. Animate only the surrounding background. Prefer independently drifting layers and interpolated subpixel motion; do not move a merged cover in whole-pixel steps or let lettering drift.
3. Render a short, silent, constant-rate loop at its native speed. Six seconds at 24 fps is the default: render frames 0–143, with frame 144 equal to the next cycle's frame 0. Match position and velocity across the seam.
4. Preview three consecutive loop repeats at final output size and playback speed. Inspect both ordinary motion and each wrap; repair visible jumps, holds, or title/ring movement before final assembly.

## Assembly and verification

1. Generate the waveform from a mono analysis copy of the exact final narration. Match its samples per video frame so it responds during speech and settles in pauses. Overlay it inside, not over, the ring edge.
2. Loop the silent background at its original speed, play the narration once, and end the video with the narration. Do not loop, trim, or otherwise omit the sign-off.
3. Verify that the final YouTube MP4 has one H.264 video stream and one AAC audio stream, its duration is within one output frame of the narration, and its audio contains the complete narration. Inspect a spoken passage, a pause, and a finished-render loop boundary for waveform response and seamless motion.
4. Archive the final MP4, still thumbnail, silent loop, narration audio, and practical production inputs beside the exact article/story. Return their paths and the verification results to the requester.

## FFmpeg assembly

For a 1920 × 1080, 24 fps loop, use a 44,160 Hz mono analysis stream: 1,840 samples per frame. The example below renders a 184 × 98 waveform with ten samples per column and centers it at x=960, y=592. Adapt placement to the cover while keeping it inside the fixed ring. If frame rate or waveform width changes, choose a compatible analysis sample rate and samples-per-column value, or normalize the loop to 24 fps first.

```sh
ffmpeg -n -stream_loop -1 -i 'Background Loop.mp4' -i 'Narration.mp3' \
  -filter_complex "[1:a]aformat=channel_layouts=mono,aresample=44160,showwaves=s=184x98:n=10:mode=cline:scale=sqrt:colors=0x6bd9ff,format=rgba[wave];[0:v][wave]overlay=x=868:y=543:shortest=1,format=yuv420p[v]" \
  -map '[v]' -map 1:a:0 -c:v libx264 -preset fast -crf 18 \
  -c:a aac -b:a 192k -shortest -movflags +faststart 'YouTube.mp4'
```
