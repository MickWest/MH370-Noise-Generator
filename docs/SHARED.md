# Do the drone and the satellite videos use the same noise?

**In short.** Yes. Both use the same generator with the same setting, Random Seed 0 (Add Grain's default), and their
frame indices overlap: satellite picture g and drone frame g - 35 have the same index. The same noise can also be seen
by comparing the two videos with each other, with no generator in the comparison itself: shrunk and turned to the
drone's scale, and blurred as the drone's grain is, the noise of satellite picture g matches the noise of drone frame
g - 35 (median correlation 0.80 in 192 pairs). In a search over all 1,489 drone frames, that frame comes first for
186 of those 192 pictures; for the other 6, the same noise image 512 frames later comes first, moved sideways by 16
strips (section "Compared directly", and three videos). This does not show that both videos came from one project
(last section).

Words used here: the **frame index** is the number that the generator uses for one frame of noise. A **noise image**
is one of the generator's 32 basic grain images; the last 5 bits of the index pick it. A **picture** is one new image
of the satellite video, which shows each picture for 4 video frames.

## The same numbers

The generator's output depends only on three things: the Random Seed, the frame index, and the position on the grain
layer ([`ALGORITHM.md`](ALGORITHM.md)). Both videos use seed 0, and their frame indices overlap:

| | Frame index | Indices in the tested part |
|---|---|---|
| Drone | video frame + 36 (a new index every frame) | 36-1524 (frames 0-1488) |
| Satellite | picture + 1 (a new index every 4 frames) | 1-411 (pictures 0-410; picture 410 has only 2 frames) |

So indices 36-411 occur in both. Satellite picture g and drone frame g - 35 have the same index: for example, satellite
picture 35 and drone frame 0 are both index 36. At the same index and the same position on the layer, the random
numbers are identical.

There is also a looser sharing. The last 5 bits of the index pick one of only 32 noise images; the higher bits only
put the strips in another order. A strip's random numbers are set by its noise image, its strip key (which already
includes the higher bits of the index) and the row. So any drone frame and any satellite picture with the same noise
image contain identical strips wherever their keys are the same. In a drone frame, the 60 strips across the frame
(about 44 of them lie in the picture area between the black side bars) carry the keys (8 to 67) XOR (index / 32,
rounded down). The satellite tests use the keys 24-38: all of them are among the 60 in 977 of the 1,489 tested drone
frames, and some of them in every one.

## At different sizes and places

| | Drone video | Satellite video |
|---|---|---|
| Grain layer | the whole frame, fixed to it | moves with the airliner over a still background |
| Size on screen | 2/3: one grain pixel is 0.67 video pixel (a strip is 21.33 px wide) | about 2.5 video pixels across and 2.05 down for each grain pixel (2D copy) |
| Grain as seen | blurred (a Gaussian of about 8 video pixels), shown as a shift of color | sharp, shown as brightness |
| New noise | every frame (24 a second) | every picture (6 a second) |
| Strips seen | 60 across the frame, about 44 of them in the picture area | the tests use about 7 near the airliner |

So the same random numbers appear at different sizes, in different places and in different strip orders. The
satellite's grain layer is seen about 3.7 times larger across and 3.1 times larger down in the early views, and up to
about 4.6 and 3.8 times in the late views. The drone's grains still look larger on the screen (about 16 px against
7 px), because the drone's grain is blurred. To see the shared numbers in the pixels of both videos, those
differences must be undone: the satellite noise shrunk to the drone's scale, turned, placed, and blurred as the drone's
grain is. The generator is not needed in that comparison (next section), but the settings of the comparison come from
the generator fits.

## Compared directly

**Method.** Noise of a drone frame: its Cb (blue-difference) plane minus the mean of the 8 frames on each side, with the
screen overlay and the bright pixels left out. Noise of a satellite picture (2D copy): the picture minus the median of
the 6 pictures on each side in the same still view, with the airliner left out. Satellite picture g is placed in drone
frame g - 35 by one rigid map: a size, a turn and a shift, found by searching the satellite noise at every place of the
drone frame. Both sides then get the same Gaussian blur (11.3 px of the drone video) and the same removal of slow
changes (a high-pass filter), and the correlation (NCC; 1 = the same pattern, 0 = no relation) is computed on the
pixels that both have.

**What comes from the generator.** No generator is used in the comparison itself. But the generator fits of the earlier
steps set its settings: the drone's blur (8 px), how each video's noise is read (the drone's Cb plane; the backgrounds),
the shape of the satellite's grain layer (stretched 1.213 times more across than down) and the pair rule (frame =
picture - 35). The 192 pictures were
chosen by a search that assumed the pair rule (below).

| | Result |
|---|---|
| Pairs | 192: satellite pictures 39-407 with drone frames 4-372 |
| Drone frame g - 35 against satellite picture g | median **+0.80** (+0.46 to +0.90) |
| The same picture against the 9-10 drone frames within 5 frames of g - 35 | g - 35 is best in **192 of 192**; smallest lead 0.27, median lead 0.67 |
| A search of each of the 192 pictures over **all 1,489 drone frames**, the place free in each frame | g - 35 comes first in **186 of 192**, and above every frame with another noise image in **192 of 192** |
| Drone noise and satellite noise against the generator's prediction for that index | median +0.88 and +0.86 |
| Either video against the generator's prediction for an index 40 away (384 values) | median 0.00; 95 % between -0.24 and +0.20 |

**How the 192 pictures were chosen.** A first search tested 280 pictures: those in the still views, without the two
ends of each view and without pictures 0-38 (pictures 0-34 have no drone frame with the same index, and for 35-38
the drone frames that it needs as controls do not exist). It assumed the pair rule: for each picture it searched
sizes, turns and places, and measured how much drone frame g - 35 beats the frames 2 and 4 before and after it. A
picture counts as found when that lead is above the largest lead of frames that cannot match (0.168). It found 192,
so 192 of the satellite video's 410 full pictures (0-409) are in the comparison. Of the 88 that it did not find, 74
are in the two late views, pictures 284-327 (36 of 40) and 364-409 (38 of 42); the rest are 10 in pictures 213-276
and 4 in 329-356. Why the late views give no match is open. "Not found by this search" does not mean "no shared
noise". The "192 of 192" in the table is partly a result of this choice: a picture is in the comparison only if the
search found it.

**The free search.** For each of the 192 pictures, the satellite noise was searched at every place of every drone
frame 0-1488, with no pair rule and no generator. The blur here is 8 px of the drone video on both sides, as in the
first search, so the scores are on another scale than the 0.80 above (frame g - 35: median 0.61). The score of a frame
is its best correlation over all places, so every frame has the same freedom of place. The size and the turn of each
picture stay as found before, by a fine search against frame g - 35 (within 0.008 in size and 2 degrees of the values
of its view), which gives frame g - 35 a small head start; a search that also frees those two is not done. In 186 of
192 pictures the best frame is g - 35. In the other 6 (pictures 39, 63, 231, 288, 291 and 402) the best frame is
g - 35 + 512, 16 noise cycles later, and g - 35 is second or third. That frame holds the same noise image with its
strips moved by 16: the satellite noise matches it 340-344 px of the drone video (16.0 strip widths) to the right of the
place where it matches frame g - 35. Frame g - 35 matches at the place where the neighboring pictures of the same view
match (within 18 px); the +512 frame does not. No frame with another noise image comes first for any of the 192
pictures; the smallest lead of g - 35 over them is 0.053. So, for these 192 pictures, the two videos step through the
same noise in the same order, one index each, with drone frame = picture - 35. The pictures that are not among the 192
were not searched.

**Not in this repository yet:** the tools that made these numbers and videos. They are in the analysis behind this
repository, and the numbers are labeled here as its results. The frame and picture numbers in the videos let anyone
step through both source videos and look.

**Review.** No person has checked these numbers. AI reviewers read stills of the two pair videos and of an earlier
version of the explainer, and this text; most of their findings were corrected. Not changed: the explainer's step 3
blurs the satellite noise in two steps and the drone noise in one (see below), and its correlation bar shows no values
below 0.

## Three videos

- [`videos/shared_noise_pairs.mp4`](videos/shared_noise_pairs.mp4) (113 s): all 192 pairs, one after the other. The
  blurred noise of the drone frame beside the blurred noise of the satellite picture with the same index, on the same
  pixels, with the frame and picture numbers and the correlation of each pair.
- [`videos/shared_noise_pairs_predicted.mp4`](videos/shared_noise_pairs_predicted.mp4) (113 s): the same, with a middle
  panel: the noise that the generator predicts for that index (Random Seed 0).
- [`videos/shared_noise_explainer.mp4`](videos/shared_noise_explainer.mp4) (210 s): step by step on example pairs, how
  the noise regions are found, cut out, blurred and compared, and why the two grain sizes differ. It uses the 105
  pairs of pictures 48-204 (median +0.82). It places each satellite picture with the map of the moving grain layer,
  which was made with the generator; the two pair videos above place each picture with the rigid map, found by
  searching the two videos. In its step 3 the satellite noise first gets the blur that the drone's grain already has
  (8 px), and then both get the same blur of 8 px. The total blur is then about 11.3 px on both sides, in two steps
  for the satellite and one for the drone. The two pair videos use one step: the same blur of 11.3 px on both sides
  (the drone's total is then about 13.9 px). On 14 pairs the two ways give the same score (0.833 and 0.831).

## What it does not show

That both videos came from one project. Seed 0 is the default, so any two videos made with Add Grain's default
setting share these numbers. A shared non-default choice would link them more strongly. The settings that differ
here do not: the frame offset (+36 for the drone, +1 for the satellite) and the rate of new noise (every frame, against
every 4 frames).
