# How Add Grain makes its noise

This is a description of the plug-in's behavior, as read from its machine code and tested on renders. It contains no
code from the plug-in. [`tools/addgrain_noise.py`](../tools/addgrain_noise.py) and [`tools/reference_c/addgrain_tiles.c`](../tools/reference_c/addgrain_tiles.c) implement it.

## In plain words

Add Grain does not make new random noise for each frame. It cuts the picture into strips 32 pixels wide, one row at a
time, and starts a fixed random-number recipe for each strip from a number (the "seed") that it makes from three things:
the row, the strip, and the frame number. Like a deck of cards shuffled by a fixed recipe, the same seed always gives
the same grain. Only part of the frame number goes into the part of the seed that sets the grain itself, so there are
only 32 different grain pictures; the rest of the frame number goes into the strip part, so each time a grain picture
comes back, its strips are in a new order. That order is set by XOR: a bit-by-bit operation on two numbers ("exclusive
or"; for example, 5 XOR 1 = 4 and 4 XOR 1 = 5, so XOR 1 swaps neighbor strips in pairs). The details follow.

## The rule

Add Grain has three controls that set the random numbers: **Random Seed**, **Animation Speed** and **Animate
Smoothly**. All other controls (Intensity, Size, Softness, color, blend) act on the noise after it is made.

1. **Frame index.** F = floor(Animation Speed x layer time in frames). At the default speed of 1, F is the frame
   number of the layer.
2. **Node seed.** S = Random Seed XOR F. With Animate Smoothly on, a second picture is made with Random Seed XOR
   (F + 1) and faded in by the fraction of F. At whole frames, or with smoothing off, only the first picture counts.
3. **Tiles.** The layer is cut into tiles of one row and 32 pixels. At the start of each tile, the random generator
   starts again with the tile seed

       seed = S XOR ( ((y + 256) << 16)  |  ((x + 256) & 0xFFE0)  |  1 )

   where x and y are the pixel coordinates of the layer at render resolution, and the generator restarts at every x
   where (x + 256) & 31 = 0. All arithmetic is 32-bit integer arithmetic.
4. **Generator.** The uniform generator is L'Ecuyer's combined generator with a Bays-Durham shuffle of 32 entries,
   the routine `ran2` of *Numerical Recipes in C* (2nd edition, section 7.1): multipliers 40014 and 40692, moduli
   2147483563 and 2147483399, quotient and remainder constants 53668, 12211, 52774 and 3791, eight warm-up steps
   before the table is filled. Both state words start from the tile seed.
5. **Gaussian values.** The polar method (as `gasdev` in *Numerical Recipes*): v1 = 2u - 1, v2 = 2u - 1, accept when
   0 < v1^2 + v2^2 < 1, return the first value and keep the second for the next call. The plug-in multiplies by 0.5 and
   later by 2, so the values have unit variance.
6. **Channels.** For each pixel, three values in a row, one for each channel.

## Why this gives the loop seen in the videos

- **32 noise pictures.** The low 5 bits of F change bits 0-4 of every tile seed, so they give 32 different pictures.
- **Strips in a new order.** Bits 5-15 of F change the same bits as the column part (x + 256) & 0xFFE0. A change of
  F by 32 m therefore gives the same tiles in other columns: strip c shows the tiles of strip c XOR d, where
  d = (F1 >> 5) XOR (F2 >> 5). This is the XOR rule that was measured in both videos before the code was read.
- **The strip width is 32 pixels of the layer**, at any comp size, Size value or render resolution. A layer shown at
  50 % gives 16-pixel strips in the picture; the drone video's 21.33-pixel strips in its 1280-pixel upload need a
  total scale of 2/3.
- **Random Seed r at frame k equals Random Seed 0 at frame k XOR r**, because both are XORed into the same seed.
  A seed and a frame offset can trade against each other on a few frames; frames on both sides of a carry separate
  them.
- **Animation Speed 0.25** holds each noise picture for 4 frames, so the loop is 32 pictures = 128 frames. This is
  the cadence of the satellite video.

## Where it is in the plug-in

Static reading only; nothing was run. The macOS builds keep symbol names, for example
`ImageLib_Drawing::NoiseNode::render`, `RandomNumberGenerator` and `AE_ADDGRAIN::FillAddGrainParameters`. The three
controls are parameters 0x0d (Random Seed), 0x27 (Animation Speed) and 0x26 (Animate Smoothly).

| Build | Frame XOR | Tile restart | Generator |
|---|---|---|---|
| After Effects 2026 (26.5.0), arm64 | 0xad1c | 0x1f52c | |
| After Effects 2026 (26.5.0), x86_64 | 0xb6e3 | 0x2769e | |
| After Effects 2025 (25.6.6), arm64 | 0xa22c | 0x1f1e8 | |
| Grain Surgery 2.0 demo for After Effects, Windows, built 28 March 2002 | 0x10002976 | 0x10071845 | uniform 0x1007b2a0, Gaussian 0x1007b400 |

Two readings were made separately and agree on every point above. Details that they add:

- In the 2002 build the multiplication by 40014 is written as shifts and adds, and the division by 53668 as a
  multiplication by a magic number, so a search for the constant 40014 does not find it.
- The constructor writes 123456789 to the second state word (as in *Numerical Recipes*), but the tile setup
  overwrites it with the tile seed.
- A tile seed of 0 takes a different branch. The seeds in this work are never 0 (the "| 1").
- For a region that starts inside a strip, the code restarts at the strip's start and skips the earlier draws, so
  the values do not depend on the region that is rendered.

## What was not read

The later stages (blur, Size, Softness, color, Intensity and the blend) were not read. [`data/addgrain_default_filter.json`](../data/addgrain_default_filter.json)
stands in for them at default settings: a linear filter from the three raw channels to R, G and B, fitted on frame 0
of our render. The tests on the videos fit their own small filters ([`docs/METHOD.md`](METHOD.md)). Only the random numbers come
from the code reading.
