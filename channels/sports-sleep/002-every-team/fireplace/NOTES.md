# Fireplace-only version of 002 (Dec 21 2026)
- Nick's idea: same audio over a realistic fire, for people watching on TV; an A/B test against the drawn version.
- Nick wants the fire to fill most of the screen ("as if the TV is the fireplace"); team name on the mantel.
- Still: nano-banana-2.1 close-up of the stone fireplace with a plain mantel beam across the top
  (https://v3b.fal.media/files/b/0ab75d71/xb3Eky3DCRN8_YLoFWkd0_hoXFGWx4.png).
- Loop: minimax/h3-max/image-to-video, 10 s, 1080P, start and end frame = the still -> seamless loop (cloop0,
  https://v3b.fal.media/files/b/0ab75d76/jd29qibvyB4TTfpd8Ru-S_fKQ86Po4.mp4). Camera measured still (<1 px).
- Render (render_close.py): 1280x720, only the firebox moves (rest = the clip's average frame, which keeps the file
  small); team name in Cinzel gold on the mantel, 2 s dissolve in the breath before each team; hqdn3d + x264 veryfast CRF 35.
  Audio: final_audio.m4a re-encoded AAC 64k mono. Final 390 MB (the chat/Desktop limit is 400 MB per file).
- Size tests (1 min): 1080p CRF 28 7.6 MB, 720p CRF 26 5.0 MB, 720p CRF 35 1.6 MB. A 1080p version of the close-up
  would be about 1.2 GB and can't be handed over in one file.
