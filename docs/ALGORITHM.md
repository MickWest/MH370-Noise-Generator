# How Add Grain makes its noise

This is a description of the plug-in's behavior, as read from its machine code and tested on renders. It contains no
code from the plug-in. [`tools/addgrain_noise.py`](../tools/addgrain_noise.py) and [`tools/reference_c/addgrain_tiles.c`](../tools/reference_c/addgrain_tiles.c) implement it.

## In plain words

Add Grain does not make new random noise for each frame. It cuts the picture into strips 32 pixels wide, one row at a
time, and starts a fixed random-number recipe for each strip. The recipe starts from a number, the "seed", and the seed
decides every random number that follows. Like a deck of cards shuffled by a fixed recipe, the same seed always gives
the same grain. Add Grain makes the seed from three things: the row, the strip, and the frame number.

The frame number goes into the seed in two parts:

- **The remainder after dividing the frame number by 32** goes into the part of the seed that sets the grain itself.
  So there are only 32 different grain pictures: frames 3, 35, 67, and so on, all get grain picture 3.
- **The rest of the frame number** (the count of whole blocks of 32 frames) goes into the strip part of the seed. So
  each time a grain picture comes back, its strips are in a new order.

That order is set by XOR ("exclusive or"), a bit-by-bit operation on two numbers. For example, 5 XOR 1 = 4 and
4 XOR 1 = 5. XOR 1 changes only the last binary digit of a number, so it pairs each even number with the next odd one:
0 and 1, 2 and 3, 4 and 5, and so on. When each strip shows the grain of strip number XOR 1, strips 0 and 1 trade
places, strips 2 and 3 trade places, and so on: XOR 1 swaps neighbor strips in pairs. The details follow.

![How the grain repeats](figures/strips.png)

*How the grain repeats. Each box is one 32-pixel strip; its number says which strip of the first block it holds. After
32 frames the same grain picture comes back with neighbor strips swapped (XOR 1); after 64 and 96 frames the order is
XOR 2 and XOR 3. Camera noise never does this.*

The figure counts from the first block of 32 frames. From a later block to the block after it, the order is not
always XOR 1: for two frames 32 apart it is XOR 1 in every second block only, and XOR 3, 7, 15 and so on in the
others. The full rule is under "Why this gives the loop seen in the videos" below. (Added on 4 December 2026, after
an audit tested XOR 1 for every pair of frames 32 apart, which the figure and its caption alone seem to say; see
[`RESPONSES.md`](RESPONSES.md), entry 3.)

![The strip order of two frames 32 apart](figures/swap_order.png)

*The strip order of two frames 32 apart (added on 5 December 2026). Part 1: two frames 32 apart have one block
boundary between them, and that boundary sets the order. It is XOR 1, neighbors swap, at every second boundary only.
At the others a larger group of strips is reversed: XOR 3, 7, 15 or 31, in the order of the marks on a ruler. Part 2:
what each order does to the strips. The numbers are Add Grain's own strip numbers, and the layer's first strip has
the number 8. That matters from XOR 15 on: its groups of 16 begin at the strip numbers 0, 16, 32 and so on, so the
layer's first 8 strips get grain that the earlier frame did not show.
[`../tools/make_figures.py`](../tools/make_figures.py) draws the figure from the generator's numbers, and it stops if
an order is not the order of the rule. In the drone video the frame index is the video frame + 36, so its block
boundaries are at the video frames 28, 60, 92 and so on, with the orders XOR 3, 1, 7, 1, 3, 1, 15 and so on.*

## The rule

What this section shows: the exact recipe, step by step, for readers who want to check it or write their own copy.
The plain-words section above is enough to follow the rest of the repository. Steps 4 and 5 name published routines
from the textbook *Numerical Recipes in C*, with all their constants, so that anyone can compare them with the book;
step 5 turns the evenly spread random numbers into bell-curve (Gaussian) ones. A key to the notation and a worked
example with real numbers follow the list.

Add Grain has three controls that set the random numbers: **Random Seed**, **Animation Speed** and **Animate
Smoothly**. All other controls (Intensity, Size, Softness, color, blend) act on the noise after it is made.

1. **Frame index.** F = floor(Animation Speed x layer time in frames). At the default speed of 1, F is the frame
   number of the layer. (The code cuts toward zero, which is the floor for layer times of 0 or more.)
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

**Notation.** Numbers that start with 0x are in hexadecimal (base 16); 0xFFE0 is 65,504. `a << 16` moves the binary
digits of a 16 places to the left, which multiplies a by 65,536. `&` keeps the binary digits that are 1 in both numbers:
`& 0xFFE0` keeps digits 5-15, which for numbers below 65,536 rounds down to a multiple of 32, and `& 31` keeps digits
0-4, the remainder after dividing by 32. `|` gives a 1 where either number has a 1. `>>` (used below) moves the digits
the other way: `F >> 5` is F divided by 32, with the remainder dropped.

**Worked example.** Random Seed 0 and frame index 0, so S = 0. In row y = 0, a tile starts at x = 0, because
(0 + 256) & 31 = 0. The three parts of the seed use different binary digits, so here `|` acts as a sum: the tile seed is
256 x 65,536 + 256 + 1 = 16,777,473. The next tile starts at x = 32, with the seed 256 x 65,536 + 288 + 1 = 16,777,505.
At frame index 32, S = 32, and XOR 32 changes exactly the digit that tells these two seeds apart: now the tile at x = 0
gets 16,777,505 and the tile at x = 32 gets 16,777,473. The two strips have traded their grain.

## Why this gives the loop seen in the videos

This section links the rule to the pattern that was measured in the videos: 32 noise pictures, strips in a new order,
the strip width, and the 4-frame hold of the satellite video.

- **32 noise pictures.** The low 5 bits of F change bits 0-4 of every tile seed, so they give 32 different pictures.
  (The low 5 bits of F are the remainder after dividing F by 32.)
- **Strips in a new order.** Bits 5-15 of F change the same bits as the column part (x + 256) & 0xFFE0. A change of
  F by 32 m therefore gives the same tiles in other columns: strip c shows the tiles of strip c XOR d, where
  d = (F1 >> 5) XOR (F2 >> 5). This is the XOR rule that was measured in both videos before the code was read.
  Example: frame indices 3 and 35. Both leave the remainder 3 after dividing by 32, so both show noise picture 3.
  F >> 5 is 0 for frame 3 and 1 for frame 35, so d = 0 XOR 1 = 1: in frame 35, strip 0 shows the tiles that strip 1
  has in frame 3, strip 1 those of strip 0, strip 2 those of strip 3, and so on. Frame index 99 also shows noise
  picture 3, and F >> 5 is 3, so against frame 3 d = 0 XOR 3 = 3: strips 0, 1, 2 and 3 show the tiles of strips 3, 2,
  1 and 0 (the bottom row of the figure above).
  **Counted exactly (added on 4 December 2026):** the XOR acts on the strip's number in the seed, (x + 256) >> 5,
  and that number is 8 for the strip at the layer's left edge, not 0. So strip c shows the tiles of strip
  ((c + 8) XOR d) - 8. For d = 1, 3 and 7 that is the same strip as c XOR d, because 8 is a multiple of 8. From
  d = 15 on it is another strip: for d = 15, strips 8 to 23 show the tiles of strips 23 to 8, and strips 0 to 7 show
  tiles that no strip of the layer showed before. For two frames 32 apart, d is 1 in every second block of 32
  frames; in the other blocks it is 3, 7, 15, 31, 63 or 127, in the order of the marks on a ruler (1, 3, 1, 7, 1, 3,
  1, 15, ...). For two frames 64 apart, d is 2, 6, 14, 30, 62 or 126, each for two blocks in a row (2, 2, 6, 6, 2,
  2, 14, 14, ...). [`../tools/strip_swap.py`](../tools/strip_swap.py) tests these orders in the drone video with no
  generator ([`RESPONSES.md`](RESPONSES.md), entry 3).
- **The strip width is 32 pixels of the layer**, at any comp size, Size value or render resolution. A layer shown at
  50 % gives 16-pixel strips in the picture; the drone video's 21.33-pixel strips in its 1280-pixel upload need a
  total scale of 2/3. That is, 32 layer pixels end up 21.33 pixels wide in the upload (32 x 2/3 = 21.33); "total"
  means all the scaling steps between the grain layer and the upload together.
- **Random Seed r at frame k equals Random Seed 0 at frame k XOR r**, because both are XORed into the same seed.
  For example, Random Seed 7 at frame 1 gives the grain of Random Seed 0 at frame 6 (1 XOR 7 = 6). So a change of the
  seed can look like a change of the frame offset, and a search must test both.
  A seed and a frame offset can trade against each other on a few frames; frames on both sides of a carry separate
  them. (XOR and adding agree only until a sum carries into the next binary digit. XOR 1 moves even frames one step
  forward, 4 XOR 1 = 5, and odd frames one step back, 5 XOR 1 = 4; no single frame offset does both.)
- **Animation Speed 0.25** holds each noise picture for 4 frames, so the loop is 32 pictures = 128 frames. This is
  the cadence of the satellite video.

## Where it is in the plug-in

What this section shows: where the recipe above sits in five builds of the plug-in, from a demo of 2002 to After
Effects 2026. The same recipe was found in all five. The 2014 build, After Effects CC 12.2.1 for Mac (January 2014,
from Adobe's update installer `AfterEffects_CC_12_2_1_ftr.dmg`; [`SOURCES.md`](SOURCES.md)), differs from the 2025 and
2026 builds in one detail: the precision of one logarithm, which changes some values in their last bits. The next
section, "How the 2014 build was compared with the 2026 build", gives the method, the difference and its size, and
what was not checked. The builds between 2014 and 2025 were not read and are assumed to be the same. The table gives
the place (address) of key steps in each program's machine code, so that another reader can find the same places.
(Separately from these readings, After Effects 2026 was run to make renders, and the recipe was tested against them:
[`METHOD.md`](METHOD.md), step 1.)

Static reading only; nothing was run. The macOS builds keep symbol names, for example
`ImageLib_Drawing::NoiseNode::render`, `RandomNumberGenerator` and `AE_ADDGRAIN::FillAddGrainParameters`. The three
controls are parameters 0x0d (Random Seed), 0x27 (Animation Speed) and 0x26 (Animate Smoothly).

| Build | Frame XOR | Tile restart | Generator |
|---|---|---|---|
| After Effects 2026 (26.5.0), arm64 | 0xad1c | 0x1f52c | |
| After Effects 2026 (26.5.0), x86_64 | 0xb6e3 | 0x2769e | |
| After Effects 2025 (25.6.6), arm64 | 0xa22c | 0x1f1e8 | |
| After Effects CC 12.2.1 (January 2014), Mac, x86_64 | 0x5453 | 0x1b0c6 | uniform 0xb800, Gaussian 0xb700 |
| Grain Surgery 2.0 demo for After Effects, Windows, built 28 March 2002 | 0x10002976 | 0x10071845 | uniform 0x1007b2a0, Gaussian 0x1007b400 |

For the 2002, 2025 and 2026 builds, two readings were made separately and agree on every point above. The 2014 build
was also read twice (next section). The 2026 x86_64 tile restart in the table, 0x2769e, is in the single-thread copy
of the render routine. After Effects uses the copy that splits the rows over threads, which computes the same seeds
(0x278cc; next section). Which copy the arm64 addresses are in was not checked. Details that the readings add:

- In the 2002 build the multiplication by 40014 is written as shifts and adds, and the division by 53668 as a
  multiplication by a magic number, so a search for the constant 40014 does not find it.
- The constructor writes 123456789 to the second state word (as in *Numerical Recipes*), but the tile setup
  overwrites it with the tile seed.
- A tile seed of 0 takes a different branch: the seed is replaced by a clock value, so such a tile does not repeat. A
  tile seed is 0 only when S equals the tile's own part of the seed, which is at least 16,777,216 (2^24) in every
  row; S in this work, the searches included, is below 65,536. (Corrected on 8 December 2026: this line said that the
  "| 1" keeps the seeds from 0, which is not enough when S is odd.)
- For a region that starts inside a strip, the code restarts at the strip's start and skips the earlier draws, so
  the values do not depend on the region that is rendered.

## How the 2014 build was compared with the 2026 build

What this section shows: how the claim "the 2014 plug-in has the same generator as the 2026 plug-in" was checked,
what is the same, the one difference that was found and its size, and what was not checked.

**The method.** The 2014 plug-in is a program for Intel Macs only (x86_64). The 2026 plug-in has an x86_64 part
beside its part for Apple silicon (arm64), so the two can be compared in the same machine language. Both keep the
names of their routines (`RandomNumberGenerator::setSeed`, `RandomNumberGenerator::getNextGaussian`,
`ImageLib_Drawing::NoiseNode::render`, `FillAddGrainParameters`), so each step is found by its name, not by a search
for a pattern. Two readings were made, both by AI agents, with Apple's disassembler (`otool -tV`, which shows the
machine code as text). Nothing was run.

1. On 29 November 2026, a first reading of the 2014 routines against the rule above.
2. On 8 December 2026, a second, separate reading. It put each 2014 routine beside the same routine of the 2026
   x86_64 part and followed each value through both. It also made [`../tools/plugin_facts.py`](../tools/plugin_facts.py), which finds the
   constants and the key operations of the table below by machine, and prints them for each build with their
   addresses. In the x86_64 part of the 2025 build, the tool finds the same constants, the same `logf`, and the same
   seed, frame and parameter operations.

| Step | 2014, x86_64 | 2026, x86_64 | Same |
|---|---|---|---|
| `ran2`: its 12 integer constants (40014, 40692, 53668, 12211, 52774, 3791, the two moduli, the first modulus minus 1, and the three multipliers that the compiler uses for its divisions) | all 12, in the uniform routine at 0xb800 | all 12, in the Gaussian routine at 0x18980 (the compiler put the uniform routine inside it) | yes |
| `ran2`: the start (a seed below 1 is made positive; 40 steps, of which the last 32 fill the table) | 0xb80f | 0x189f0 | yes, except one seed (difference 3) |
| Uniform value: the integer, made a 32-bit number, times the stored constant AM (bits 0x30000001, about 1/2147483563), not above 0.99999988 | 0xb93c, 0xb944 | 0x189b0, 0x189b8 | yes |
| Gaussian: v = 2u - 1 (64-bit, then rounded to 32-bit), r = v1^2 + v2^2 (32-bit), accept if 0 < r < 1, return fac x v1 and keep fac x v2 for the next call | 0xb700 | 0x18980 | yes |
| Gaussian: fac = 0.5 x sqrt(-2 ln r / r) | `log`, 64-bit | `logf`, 32-bit | **no** (difference 1) |
| `setSeed`: a positive seed is negated; the second state word gets 123456789 | 0xb6c4, 0xb6ab | 0x187d5, 0x187c2 | yes |
| `setSeed`: a seed of 0 | reads the system tick count (`TickCount`) | reads the processor clock (`clock`) | no (difference 2) |
| Tile seed and restart (step 3 of the rule), with the XOR of the node seed | 0x1b0c6 | 0x278cc, in the copy that splits the rows over threads (the copy that After Effects uses); the same in the single-thread copy, 0x2769e | yes |
| A region that starts inside a strip: a restart at the strip's start, and the earlier draws skipped | 0x1afd8 | 0x27816 (single-thread copy: 0x27513) | yes |
| Frame index: the layer time in whole frames, times Animation Speed (parameter 0x27), cut to an integer F; the two picture seeds XOR F and F + 1; Animate Smoothly (parameter 0x26) sets the fade | 0x5402 to 0x5492 | 0xb5b9 to 0xb78f | yes |
| Random Seed is parameter 0x0d | 0x53b3 | 0xb470 | yes |

**Differences.**

1. **The logarithm.** In 2014 the factor calls `log` on r as a 64-bit number. In 2025 and 2026 it calls `logf` on r
   as a 32-bit number, and makes the result 64-bit. The other operations of the factor are the same, in the same
   order. The random draws and the accept test do not change, so the same values come in the same order. Only the
   last bits of a value can change, and a change does not carry on to the next value. [`../tools/log_precision.py`](../tools/log_precision.py)
   repeats both forms of the arithmetic on 12,407,642 values (a 1280 x 720 layer, frame indices 0-31, every 7th
   tile), with `logf` modelled as the 64-bit log rounded to 32 bits. 1,432,033 values (11.5 %) differ, by at most 2
   units in the last place of a 32-bit number (2.38 x 10^-7). The correlation of the two sets of values is 1 - 1.2 x
   10^-14. For strong grain in 8 bits (the raw value times 0.5, around 50 % grey), 4 of the 12,407,642 values change
   by one level. The generator of this repository computes the factor in 64-bit: it differs from the 2014 arithmetic
   by at most 2.08 x 10^-7, and from the 2026 arithmetic by at most 2.64 x 10^-7. (The C copy in
   [`../tools/reference_c/`](../tools/reference_c/) calls `logf`, as 2026 does.) So "the same generator" means: the same seeds, the same
   random numbers, the same method and the same order, with values that agree to about 2 x 10^-7. A change of this
   size moves a correlation score by less than 10^-6 (a calculation from the correlation above, not a run of the
   tests), and this repository gives its scores to 3 decimal places.
2. **A tile seed of 0.** In 2014 the seed is then replaced by the system tick count; in 2025 and 2026 by the
   processor clock. Both change with the time, so such a tile does not repeat in either build. The seeds of this work
   are never 0 (the list above).
3. **The seed -2,147,483,648 (-2^31).** In 2014 `ran2` then starts from 1; in 2025 and 2026 from -2^31. A tile seed
   has this value only in rows 32,512 and higher (y + 256 at least 32,768) or with S at least 2^31; not in this work.

The 2026 build also differs in form only: it puts the uniform routine inside the Gaussian routine, it uses newer
instructions (AVX) for the same 32-bit and 64-bit operations, and it splits the rows of a picture over threads
(`noise_render_callback`; a setting of the noise node selects this copy, and After Effects sets it). Each row
restarts the generator at each strip, so the split does not change a value.

**What was not checked.**

- **No 2014 output.** After Effects CC 12.2.1 was not run, and its machine code was not run in an emulator, so no
  number made by the 2014 plug-in was compared with the rule. The 2026 plug-in was run, and its renders were compared
  ([`METHOD.md`](METHOD.md), step 1).
- **The builds in between.** After Effects CC 2014 (13.0) to 2024 were not read. They are assumed to be the same,
  because the 2014 and the 2025 builds agree.
- **Windows.** Of the Windows builds, only the 2002 demo was read. The videos could have been made on Windows.
- **arm64.** The arm64 parts of 2025 and 2026 were read by hand (the table of the section above); the tool reads
  x86_64 only.
- **The later stages** (blur and color) were not compared between builds ("What was not read", below).
- **The readers.** Both readings were made by AI agents. A reading by a person who reads x86-64 machine code is still
  to be done ([`VERIFY.md`](VERIFY.md), task 1). A render from an old version of After Effects with the settings of
  [`../aftereffects/make_renders.jsx`](../aftereffects/make_renders.jsx), tested with [`../tools/check_render.py`](../tools/check_render.py), would test the whole chain, the
  stages that were not read included.

**Repeat it.** On a Mac with the Xcode command-line tools (`xcode-select --install`), for an installed version:

```bash
python3 tools/plugin_facts.py "/Applications/Adobe After Effects 2026/Plug-ins/Effects/AddGrain.plugin"
```

The 2014 plug-in can be taken out of the installer of [`SOURCES.md`](SOURCES.md) without installing or running anything (this
needs `7z`, for example from Homebrew), and the two builds can then be given together:

```bash
7z x -oae2014 AfterEffects_CC_12_2_1_ftr.dmg AfterEffects_CC_12_2_1_ftr/payloads/AdobeAfterEffects12AllTrial-290114014417/AdobeAfterEffects12AllTrial-290114014417.zip
unzip -d ae2014 ae2014/AfterEffects_CC_12_2_1_ftr/payloads/AdobeAfterEffects12AllTrial-290114014417/AdobeAfterEffects12AllTrial-290114014417.zip "Assets1/universal/Professional/Plug-ins/Effects/AddGrain.plugin/*"
python3 tools/plugin_facts.py ae2014/Assets1/universal/Professional/Plug-ins/Effects/AddGrain.plugin "/Applications/Adobe After Effects 2026/Plug-ins/Effects/AddGrain.plugin"
```

On the files of [`SOURCES.md`](SOURCES.md) (checked by their SHA-256), the tool ends with the lines "All ran2 and Gaussian
constants were found in every build given." and "The builds call different logarithms: _log, _logf". Each fact comes
with its address in each build, so that it can be checked by eye with `otool -arch x86_64 -tV`. The tool reads the
plug-in and writes nothing from it, except the facts when `--json` is given.

## What was not read

The later stages (blur, Size, Softness, color, Intensity and the blend) were not read. [`data/addgrain_default_filter.json`](../data/addgrain_default_filter.json)
stands in for them at default settings: a linear filter from the three raw channels to R, G and B, fitted on frame 0
of our render. (Each output color, red, green or blue, is a weighted sum of the three raw noise values at the pixel and
its neighbors; the weights were chosen by a least-squares best fit.) The tests on the videos fit their own small
filters ([`docs/METHOD.md`](METHOD.md)). Only the random numbers come from the code reading.

What this does and does not weaken: a filter only mixes the raw random numbers that it is given (that is its blur and
its color); it cannot supply other random numbers. It cannot make random numbers match, but it sets how high a match
can score. The controls use the same filters, or get the same freedom to fit them ([`docs/METHOD.md`](METHOD.md),
"Weak points", item 1, and step 3, "Search").
