# Do the drone and the satellite videos use the same noise?

**In short. Yes: both videos use the same generator with the same setting, and the same random numbers can be seen in
both.** The setting is Random Seed 0 (Add Grain's default), and the two videos' frame indices overlap. The shared
noise can also be seen by comparing the two videos with each other, with no generator in the comparison itself.

Words used here: the **frame index** is the number that the generator uses for one frame of noise. A **noise image**
is one of the generator's 32 basic grain images; the last 5 bits of the index (the remainder when the index is divided
by 32) pick it. A **picture** is one new image of the satellite video, which shows each picture for 4 video frames.

Think of the generator as a book of grain, with one page for each frame index. Both videos use the same book (Random
Seed 0). The drone video starts at page 36 and turns a page every frame; the satellite video starts at page 1 and turns
a page every picture. So satellite picture g and drone frame g - 35 have the same index: for example, satellite
picture 35 and drone frame 0 are both on page 36.

- **Which drone frame matches.** Each satellite picture was searched over all 1,489 drone frames, with the same freedom
  of place for every frame. Frame g - 35 comes first (scores best) for 226 of the 318 pictures that could be tested.
  For 48 more, a frame with the same noise image comes first (g - 35 + 32 k, where k is a whole number: frames 32
  apart share their noise image). If each of the 1,489 frames were equally likely to come first, the first would
  happen for about 0.2 pictures (1 frame in 1,489) and the second for about 10 (about 46 frames with that noise image,
  3 %). These are counting baselines, not measured rates of false matches.
- **How well they match.** Placed in drone frame g - 35 and blurred the same way on both sides, the noise of
  satellite picture g matches that frame's noise at a median correlation of **0.80** (1 = the same pattern, 0 = no
  relation) in 192 pairs (section "Compared directly", and three videos).
- **The pictures that the first search did not find.** The first search of "Compared directly" found 192 pictures.
  Most of the other 126 of the 318 carry index g + 1 too: their noise alone, matched against the generator, picks it
  in 109 (about 3 if each of the 41 indices with the same noise image were equally likely). In the late views the drone
  noise is weaker where their noise lands, and moving scene is one cause.

This does not show that both videos came from one project (last section).

## The explainer video, in five pictures

These are five frames of [`videos/shared_noise_explainer.mp4`](videos/shared_noise_explainer.mp4) (195 s; all three
videos are listed in "Three videos", below). The first four show one pair: satellite picture 133 with drone frame 98.
It was not chosen as the best pair: it is number 57 of the 105 pairs by score, from the lowest, near the middle. The
fifth picture shows all 105 pairs. The explainer uses its own 105 pairs and its own map, so its median (0.81) differs a
little from the headline 0.80 of 192 pairs ("Which score is which", below).

![Drone frame 98 and satellite picture 133, with the same part of the grain layer outlined in each](figures/shared_explainer_1_videos.png)

*At 0:20. The two videos. The blue outlines mark the same part of the grain layer: the whole satellite frame, but only
a box of the drone frame.*

![The noise of each video after the picture is taken away: large grains in the drone, small grains in the satellite](figures/shared_explainer_2_noise.png)

*At 0:46. Step 2: each frame minus its neighbors in time. The picture goes and the noise stays. The drone's grains
look larger because they are blurred ("At different sizes and places", below).*

![The two noises after the same blur, with the outlines of the satellite noise's patches drawn on both; correlation +0.82](figures/shared_explainer_3_compare.png)

*At 1:30. Steps 3 and 4: the same blur on both sides, then the comparison. The yellow and pink lines go around the
bright and the dark patches of the satellite noise, and they are drawn at the same places on the drone noise.
Correlation +0.82.*

![The control: the satellite noise against drone frames 93 to 103; only frame 98 scores high](figures/shared_explainer_4_control.png)

*At 2:07. The control: the same satellite noise against the 5 drone frames before frame 98 and the 5 after it. Those
10 frames score from -0.20 to +0.12; frame 98 scores +0.82.*

![All 105 pairs: the frame that the rule gives against the 5 frames on each side](figures/shared_explainer_5_all_pairs.png)

*At 2:20. All 105 pairs. Each gray line is one pair: the satellite picture against the drone frame that the rule gives
(0) and the 5 frames on each side. That frame scores highest of the 11 in 105 of 105 pairs.*

## The same numbers

The generator's output depends only on three things: the Random Seed, the frame index, and the position on the grain
layer ([`ALGORITHM.md`](ALGORITHM.md)). Both videos use seed 0, and their frame indices overlap:

| | Frame index | Indices in the tested part |
|---|---|---|
| Drone | video frame + 36 (a new index every frame) | 36-1524 (frames 0-1488) |
| Satellite | picture + 1 (a new index every 4 frames) | 1-411 (pictures 0-410; picture 410 has only 2 frames) |

So indices 36-411 occur in both. Satellite picture g and drone frame g - 35 have the same index: for example, satellite
picture 35 and drone frame 0 are both index 36. At the same index and the same position on the layer, the random
numbers are identical. Side by side:

| Frame index | 1 | ... | 35 | 36 | 37 | ... | 411 | ... | 1524 |
|---|---:|---|---:|---:|---:|---|---:|---|---:|
| Satellite picture | 0 | ... | 34 | 35 | 36 | ... | 410 | | |
| Drone frame | | | | 0 | 1 | ... | 375 | ... | 1488 |

There is also a looser sharing: indices 32 apart use the same noise image, with its strips in another order (for
example, indices 36 and 68 both leave the remainder 4 when divided by 32). The last 5 bits of the index pick one of
only 32 noise images; the higher bits only put the strips in another order. A strip's random numbers are set by its
noise image, its strip key (the strip's number in the generator, which already includes the higher bits of the index)
and the row. So any drone frame and any satellite picture with the same noise image contain identical
strips wherever their keys are the same. In a drone frame, the 60 strips across the frame (about 44 of them lie in the
picture area between the black side bars) carry the keys (8 to 67) XOR (index / 32, rounded down): strip c, counted
from 0 to 59, has the number 8 + c. The satellite tests use keys from the range 24-38 (15 numbers). They test about 7
strips near the airliner (next table), but the XOR rule gives each strip another key in each of the five blocks 0-4,
so together the tests use 14 of these 15 numbers (all but 36). In 977 of the 1,489 tested drone frames all 15 are among
the frame's 60 keys, and in every tested drone frame some of them are.

## At different sizes and places

**Which grain is bigger? Both answers are true, for two different sizes.** The grain layer (the grid of grain pixels
that holds the random numbers) is drawn larger in the satellite video, about 3.7 times across. But the grains that you
see on the screen are larger in the drone video (about 16 px against 7 px), because the drone's grain is blurred.

| | Drone video | Satellite video |
|---|---|---|
| Grain layer | the whole frame, fixed to it | moves with the airliner over a still background |
| Size on screen | 2/3: one grain pixel is 0.67 video pixel (a strip is 21.33 px wide) | about 2.5 video pixels across and 2.05 down for each grain pixel (2D copy) |
| Grain as seen | blurred (a Gaussian of about 8 video pixels), shown as a shift of color | sharp, shown as brightness |
| New noise | every frame (24 a second) | every picture (6 a second) |
| Strips seen | 60 across the frame, about 44 of them in the picture area | the tests use about 7 near the airliner |

So the same random numbers appear at different sizes, in different places and in different strip orders. The
satellite's grain layer is seen about 3.7 times larger across and 3.1 times larger down in the early views (2.5 ÷ 0.67
and 2.05 ÷ 0.67 in the table), and up to about 4.6 and 3.8 times in the late views. The drone's grains still look
larger on the screen (about 16 px against 7 px), because the drone's grain is blurred. To see the shared numbers in the
pixels of both videos, those differences must be undone: the satellite noise shrunk to the drone's scale, turned and
placed, and both noises blurred the same way, so that only the larger pattern that both carry is left. The generator
is not needed in that comparison (next section), but the settings of the comparison come from the generator fits.

## Compared directly

**What this section shows: the two videos' noise matches when they are compared with each other, with no generator in
the comparison.** The satellite noise is shrunk, turned and placed on the drone frame with the same index. Both are
blurred the same way, and the two patterns are compared.

- **The headline: a median correlation of 0.80 in 192 pairs**, where 1 would be the same pattern and 0 no relation.
  The 192 pairs are the pictures that a first search found (see "How the 192 pictures were chosen", below).
- **The right frame comes first.** Searched over all 1,489 drone frames, each with the same freedom of place, frame
  g - 35 comes first for 186 of the 192 pictures, and no frame with another noise image ever does.

It is like laying two transparent sheets of speckle on top of each other. Once one sheet is scaled, turned and moved to
fit, the speckle lines up with the drone frame that has the same index, and much less with the frames next to it.

**Method.** Noise of a drone frame: its Cb (blue-difference) plane minus the mean of the 8 frames on each side, with the
screen overlay and the bright pixels left out. Noise of a satellite picture (2D copy): the picture minus the median of
the 6 pictures on each side in the same still view, with the airliner left out. Satellite picture g is placed in drone
frame g - 35 by one rigid map: a size, a turn and a shift, found by searching the satellite noise at every place of the
drone frame (the program tries them and keeps the one that fits best). Both sides then get the same Gaussian blur
(11.3 px of the drone video) and the same removal of slow changes (a high-pass filter), and the correlation (NCC;
1 = the same pattern, 0 = no relation) is computed on the pixels that both have.

**Which score is which.** Each score below belongs to one measurement with its own settings, so compare a score only
with scores of the same measurement. For example, 0.60 and 0.80 do not disagree: they are two measurements with
different settings.

- **0.80** (0.805 in [`EXPECTED.md`](EXPECTED.md)), the headline: this comparison. The rigid map, 11.3 px on both
  sides, 192 pairs.
- **0.81**: the explainer video's. The map of the grain layer, 105 pairs, the same blur.
- **0.60**: the free search below. Its scale is lower, but not because of the blur (8 px on both sides gives 0.80 on
  14 pairs, below). It differs in two other ways: the size and turn of each picture come from the other pictures of
  its view, not from its own fit, and the pixels that are left out count as zeros in its score. How much each of
  these lowers the score was not measured.
- **0.88 and 0.86**: each video against the generator's prediction, with this blur.
- **0.123** (drone) **and 0.480** (satellite), in the README: other tests, of sharp noise against the generator through
  a fitted filter, on another scale.

The blur was set before this comparison; on 14 pairs, the same blur of 8 px on both sides gives 0.80 and 16 px gives
0.84.

**What comes from the generator.** No generator is used in the comparison itself. But the generator fits of the earlier
steps set its settings: the drone's blur (8 px), how each video's noise is read (the drone's Cb plane; the backgrounds),
the shape of the satellite's grain layer (stretched 1.213 times more across than down) and the pair rule (frame =
picture - 35). The 192 pictures were chosen by a search that assumed the pair rule (below). Two rows of the table use
the generator, and say so; so does the test of the frame index (below).

In the table, a **lead** is how much higher frame g - 35 scores than the best of the other frames that it is compared
with.

| | Result |
|---|---|
| Pairs | 192: satellite pictures 39-407 with drone frames 4-372 |
| Drone frame g - 35 against satellite picture g | median **+0.80** (+0.46 to +0.90) |
| The same picture against the 9-10 drone frames within 5 frames of g - 35, with the map that was fitted in frame g - 35 (so these frames get less freedom; the next row gives every frame the same) | g - 35 is best in **192 of 192**; smallest lead 0.27, median lead 0.67 |
| A search of each of the 192 pictures over **all 1,489 drone frames**, the place free in each frame | g - 35 comes first in **186 of 192**, and above every frame with another noise image in **192 of 192** |
| The same search for the 126 pictures of the still views that the first search did not find (88 that it tested, and 38 that it did not test) | g - 35 first in 40; a frame with the noise image of g - 35 first in 42 more (if each of the 1,489 frames were equally likely: about 0.1 and 4 of 126, that is 0.07 % and 3 %; counting baselines) |
| The noise of each of the 126 pictures not found, alone against the generator, the place free over 128 strips (uses the generator) | index g + 1 the best of the 41 indices of its noise image in **109 of 126** (about 3 if each index were equally likely); in 102 of them at least 0.05 above every index with another noise image |
| Drone noise and satellite noise against the generator's prediction for that index | median +0.88 and +0.86 |
| Either video against the generator's prediction for an index 40 away (384 values) | median 0.00; 95 % between -0.24 and +0.20 |

**How the 192 pictures were chosen.** A first search tested 280 pictures: those in the still views, without the two
ends of each view and without pictures 0-38 (pictures 0-34 have no drone frame with the same index, and for 35-38
the drone frames that it needs as controls do not exist). It assumed the pair rule: for each picture it searched
sizes, turns and places, and measured how much drone frame g - 35 beats the frames 2 and 4 before and after it. A
picture counts as found when that lead is above the largest lead of frames that cannot match (0.168). It found 192,
so 192 of the satellite video's 410 full pictures (0-409) are in the comparison. Of the 88 that it did not find, 74
are in the two late views, pictures 284-327 (36 of 40) and 364-409 (38 of 42); the rest are 10 in pictures 213-276
and 4 in 329-356. "Not found by this search" does not mean "no shared noise" (see "The pictures that were not found",
below). The "192 of 192" in the table is partly a result of this choice: a picture is in the comparison only if the
search found it. The same free search was also run on the 126 pictures that were not found (below).

**The free search.** For each of the 192 pictures, the satellite noise was searched at every place of every drone
frame 0-1488, with no pair rule and no generator. The score of a frame is its best correlation over all places, so
every frame has the same freedom of place.

- *Settings.* The blur here is 8 px of the drone video on both sides, as in the first search. The scores are on
  another scale than the 0.80 above (frame g - 35: median 0.60), for the reasons in "Which score is which". The size
  and the turn of each picture come from the OTHER found pictures of its view (a straight line fitted against the
  picture number, the picture itself left out).
  So the picture's own fit against frame g - 35 gives that frame no head start. A search that frees size and turn
  completely is not done. (With each picture's own fit the result was the same: 186 of 192.)
- *Result.* In 186 of 192 pictures the best frame is g - 35. In the other 6 (pictures 39, 63, 231, 288, 291 and 402)
  the best frame is g - 35 + 512, 16 noise cycles later, and g - 35 is second or third. That frame holds the same
  noise image with its strips moved by 16: the satellite noise matches it 340-344 px of the drone video (16.0 strip
  widths) to the right of the place where it matches frame g - 35. Frame g - 35 matches at the place where the
  neighboring pictures of the same view match (within 20 px); the +512 frame does not.
- *Other noise images.* No frame with another noise image comes first for any of the 192 pictures; the smallest lead
  of g - 35 over them is 0.039. So, for these 192 pictures, the two videos step through the same noise in the same
  order, one index each, with drone frame = picture - 35.
- *How clear-cut.* The noise image is clear-cut: over all 318 pictures, frames with another noise image score at most
  0.50 (median 0.38), against a median of 0.60 at g - 35. Which frame of that noise image is less clear-cut: the lead
  of g - 35 over g - 35 + 512 is below 0.05 in 13 of the 192 pictures and below 0 in 6; for those the place decides,
  as above.

**The grain layer moves with the airliner, found from the two videos alone.** The place where the satellite noise
matches its drone frame (from `search` and `pairs`, with no generator) moves from picture to picture within a view. A
grain layer that moves with the airliner predicts that motion from the airliner's own track in the satellite
picture, scaled to the drone by the size K; a layer fixed to the satellite frame predicts none. In the six views of
pictures 0-276 (the late views have too few found pictures) the place moves 0.85 to 1.04 times the predicted amount
(the slope is -1 for a layer that moves with the airliner and 0 for one fixed to the frame), with a rest of 0.5-0.7 Cb
px (2.1 in view 213-276). The generator tests took this motion as an input; here it comes out of the two videos. An
AI critic found this in review round 2, and `pairs` now prints it.

**The pictures that were not found.** The same free search was run for the 126 other pictures of the still views
(picture 35 or later, with at least 6 neighbor pictures in the view). Frame g - 35 comes first in 40 of them, and a
frame with the noise image of g - 35 (g - 35 + 32 k) in 42 more. If each of the 1,489 drone frames were equally
likely to come first, frame g - 35 would come first in about 0.07 % of pictures (0.1 of 126), and another frame with
its noise image in about 3 % (4 of 126). These are counting baselines, not measured rates of false matches. In
the two late views, 48 of 90 pictures have such a frame first, but mostly a relative (g - 35 + 512, - 128 or - 256)
at another place; all those places point back to one place in frame g - 35. Two tests then separated the two sides:

- *The satellite side alone, against the generator.* The noise of each of the 126 pictures was matched at every place
  of a wide field of the generator's noise (128 strips) for the indices g + 1 + 32 k (k from -20 to 20: the same
  noise image, strips in another order) and for 11 indices with other noise images. Index g + 1 is the best of the 41
  in 109 of 126; if each of the 41 were equally likely, it would be about 3. In 102 of them it is at least 0.05 above
  every index with another noise image (median score 0.63, median lead over the next index of the same noise image
  0.12). By view: 44 of 44 in
  the other seven views, 31 of 40 in view 284-327, 34 of 42 in view 364-409. In the 17
  others the satellite noise matches weakly or not at all (for example picture 320: 0.38, against 0.33 for other
  noise images). A first run on 15 pictures chosen by hand gave 14 of 15. So most of the pictures that were not found
  carry index g + 1, as the found ones do.
- *The drone side alone, at that place.* In the drone frames that pair with the late views, the drone noise at that
  place fits the generator at only 0.30-0.69, against 0.77-0.86 for three early pictures and 0.79-0.89 at the places
  of the relatives that won. The scene there changes: over the 17 frames of the drone's background its brightness
  varies with a standard deviation of 0.55-1.77, against 0.36-0.48 elsewhere, and the noise keeps a slow part (the
  scene) of 0.8-4.1 against 0.4-1.0. The drone noise is the frame minus the mean of 8 frames on each side, so a scene
  that moves leaves a rest in it. What moves there is not named. Moving scene is not the whole story: two pictures of
  the view before (230 and 232) also fit at only 0.55-0.58, with little change in the scene.

**Tools.** [`tools/shared_noise.py`](../tools/shared_noise.py) makes the numbers of this section from the two videos in
[`videos/`](../videos/), in five steps: `search` (the first search), `pairs` (the table), `free` (the free search),
`index` (the satellite side against the generator) and `late` (the drone side where the late pictures land); `bash
tools/run.sh shared` runs them in order (about 35 minutes on one laptop) and `docs/EXPECTED.md` lists our results.
`pairs --png <folder>` writes a still of each pair (the drone noise, the satellite noise and the generator's
prediction). With `--only`, `search` takes its threshold from the pictures it was given, so a trial gives another
threshold than the full run. The programs that drew the three videos are in the analysis behind this repository, not
here; the frame and picture numbers in the videos let anyone step through both source videos and look.

**Who did this, and review.** AI agents did this analysis and wrote this text (README, "Status: who made this, and
who checked it"). No person has checked these numbers. AI reviewers read stills of the two pair videos, stills of the
explainer (an earlier version, and the present one before it was rendered), and this text; their findings were
corrected, all 13 of them for the present explainer. A second round, by an AI in the role of a reporter and an AI
critic arguing the other side, is answered in the analysis behind this repository.

## Three videos

- [`videos/shared_noise_pairs.mp4`](videos/shared_noise_pairs.mp4) (113 s): all 192 pairs, one after the other. The
  blurred noise of the drone frame beside the blurred noise of the satellite picture with the same index, on the same
  pixels, with the frame and picture numbers and the correlation of each pair.
- [`videos/shared_noise_pairs_predicted.mp4`](videos/shared_noise_pairs_predicted.mp4) (113 s): the same, with a middle
  panel: the noise that the generator predicts for that index (Random Seed 0).
- [`videos/shared_noise_explainer.mp4`](videos/shared_noise_explainer.mp4) (195 s): step by step on one example pair
  (satellite picture 133, number 57 of 105 by score), how the noise regions are found, cut out, blurred and compared,
  why the two grain sizes differ, a control with the frames around, and all pairs. It uses the 105 pairs of pictures
  48-204 (median +0.81, the pair frame the best of 11 in 105 of 105). It places each satellite picture with the map of
  the moving grain layer, which was made with the generator; the two pair videos above place each picture with the
  rigid map, found by searching the two videos. In its step 3 both noises get the same Gaussian blur, 11.3 px of the
  drone video, as in the pair videos. Its correlation bar runs from -1 to 1. (The version of 29 November blurred the satellite noise in two steps and the drone noise in
  one; it gave a median of +0.82.)

## What it does not show

That both videos came from one project. Seed 0 is the default, so any two videos made with Add Grain's default
setting share these numbers. A shared non-default choice would link them more strongly. The settings that differ
here do not: the frame offset (+36 for the drone, +1 for the satellite) and the rate of new noise (every frame, against
every 4 frames). Nor does "the same order" link them: any two renders with the default setting whose frame indices
start near 0 step through the same noise in the same order, one index each.

Nor that the two videos show one consistent scene. A shared default setting links the tool, not the two views.
