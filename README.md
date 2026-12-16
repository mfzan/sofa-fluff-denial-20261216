# Sofa Fluff Denial — Pairwise Image Judge

[![make.fun · u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/mfzan/sofa-fluff-denial-20261216/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/mfzan/sofa-fluff-denial-20261216/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

Entry for the make.fun bounty
[u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1).

## What it draws

One original 1024x1024 editorial-cartoon picture: a golden retriever
sitting proudly in front of a teal sofa whose right cushion has
exploded. The dog wears the evidence — a fluff wig and fluff beard —
under a tilted halo of innocence, side-eyeing away and whistling,
while one paw is still planted on the torn cushion chunk on the rug.
Fluff piles, drifting puffs, a crooked picture frame and a stopped
wall clock sell the blast.

## How it works

`main.py` is Python standard library only (no PIL in the grader):
it rasterises bold outlined shapes (ellipses, rounded rectangles,
polygons, thick curves, union-of-circles fluff clouds) at 2x into a
pixel buffer, box-downsamples for anti-aliasing, and writes the PNG
by hand with `zlib` + `struct`. Fully deterministic — no randomness.

Output: `/output/entry.png` (1024x1024, well under 1 MiB).
Set `OUTPUT=/path/entry.png` to override for local runs.

## Run

```sh
python3 main.py
```

## License

MIT — see `LICENSE`.
