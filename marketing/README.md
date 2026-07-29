# GreenLine Contractors — TikTok Launch Video

Vertical 9:16 launch teaser built entirely from real GreenLine Contractors game visuals.

## Deliverables (in `static/uploads/greenline/`)

| File | Notes |
|------|-------|
| `greenline_tiktok_music.mp4` | Final video **with** original royalty-free music. Upload-ready for TikTok. |
| `greenline_tiktok_nomusic.mp4` | Same video, **no audio** — use if adding TikTok's in-app music. |

- **Resolution:** 1080 x 1920 (9:16 vertical)
- **Frame rate:** 30 fps
- **Duration:** ~20.8s
- **Codec:** H.264 / AAC, faststart enabled

## Structure (real screenshots only)

| Time | Screenshot | On-screen text |
|------|-----------|----------------|
| 0.0–3.6s | Hero key art (`01_hero.jpeg`) | "Could you build a landscaping empire?" |
| 3.6–7.5s | Lawn mowing gameplay (`03_mowing.jpeg`) | "Start with one mower." |
| 7.5–12s | Business / upgrades (`05_business.jpeg`) | "Take jobs. Upgrade. Hire a crew." |
| 12–16.5s | Commercial snow plowing (`04_snow.jpeg`) | "Grow into a full company." |
| 16.5–20.8s | Title / menu screen (`02_menu.jpeg`) | "Play GreenLine Contractors" · "FREE · Link in bio" |

All text is kept inside TikTok-safe margins. Motion is gentle Ken Burns (small,
controlled zoom + pan) with clean crossfades — no over-cropping, no blur, no
generic AI-style effects. No fake website address is shown (CTA is "Link in bio").

## Rebuilding

Requires `ffmpeg`, and Python with `pillow` + `numpy`.

```bash
python3 marketing/build_stills.py     # render the 5 vertical frames
python3 marketing/build_music.py      # synthesize the royalty-free track
bash    marketing/assemble.sh         # Ken Burns motion + crossfades -> nomusic mp4
# then mux music (see assemble step / commands) -> music mp4
```

Music is synthesized from scratch (an original I–V–vi–IV loop at 122 BPM), so it
is fully royalty-free and safe to distribute.
