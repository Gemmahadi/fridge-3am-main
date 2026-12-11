# One Image: The Fridge at 3 A.M.

[![make.fun · u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/Gemmahadi/fridge-3am-main/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/Gemmahadi/fridge-3am-main/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

A procedural PNG drawn by a pure-Python program, built for the make.fun
bounty [`u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d`](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d).

## The image

Point of view from **inside** the fridge, looking out. The door has just
cracked open at 3 a.m.: a giant human face silhouette peers in through
the wedge of warm light, eyes wide. In the foreground, caught mid-secret-
night-life, a sauce bottle and a leftover container stand frozen on the
shelf, facing out — staring right back at the intruder.

One frame, one joke, no text, no collage. The face, the light crack and
the two silhouettes stay readable at 160 px thumbnail size.

## How it works

`main.py` (Python 3.13, standard library only) draws the scene with
scanline spans — ellipses, polygons, gradients and alpha-blended light
spill — at 2x resolution, box-downsamples to 1024x1024 for smooth
edges, and encodes the PNG by hand (`zlib` + `struct`). No image
libraries, no network, deterministic: the same bytes on every run,
about 9 seconds on one CPU.

Output: `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`),
1024x1024, well under the 1 MiB gate.

## Files

- `main.py` — the whole program: canvas, scene, PNG encoder.
