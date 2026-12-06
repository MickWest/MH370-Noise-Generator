# Checking the result in After Effects alone

**In short.** The README says that the grain of the drone video is the output of After Effects' Add Grain: Random
Seed 0, a frame counter 36 frames ahead of the video, on a 1920 × 1080 layer shown at 66.6667 %. The other pages test
that with our own Python copy of the generator. This page tests it with After Effects itself. Two scripts make Add
Grain's noise inside After Effects and compare it with the video there. No part of our Python is used, and the video
is the only input.

The strip pattern (32 noise pictures, strips in a new order each time) is how the grain was first found. The match
with the generator, and the subtraction below, are how it is checked.

- **Look at it.** Subtract that grain from a frame, and the blotches of grain are gone. Subtract the grain of the
  next frame instead, and the frame gets noisier. The figure below shows both, as After Effects draws them.
- **Measure it.** [`aftereffects/drone_grain_test.jsx`](../aftereffects/drone_grain_test.jsx) measures the match in
  211 frames, then changes one setting at a time. The stated setting gives a median correlation of +0.740. One frame
  or one seed away, and at every unrelated setting, the median is between -0.043 and +0.010. All 41 rules set before
  the first run in After Effects passed.
- **Clean it.** [`aftereffects/drone_grain_clean.jsx`](../aftereffects/drone_grain_clean.jsx) subtracts the grain
  from the color video, with a gain for each color channel and each brightness class. The gains are fitted on 48
  frames and checked on 48 others. On the check frames the blue channel's fine detail falls from 8.15 to 5.14 levels
  of 255 (60 % of its variance), and what is left has a correlation of +0.013 with the grain.

## Look at the subtraction

![The fine detail of drone frame 620, Add Grain's noise, their difference, and a control](figures/ae_test_frame620.jpg)

*Drone frame 620 in the test's comp "LOOK 1", saved by After Effects. 1: the fine detail of the video's blue channel:
each pixel minus the mean of the same pixel in the 8 frames before and the 8 frames after, with the contrast raised
(±12 levels of 255 fill black to white). 2: Add Grain's noise, made in After Effects at the stated settings and
blurred. 3: panel 1 minus panel 2. 4: a control: panel 1 minus the noise of one frame later.*

In panel 3 the blotches are gone. What is left is the airliner, the orbs and the contrails, which move; the fine
square pattern of the video compression; and a dark arc in the sky that the grain had hidden
([`docs/CLEAN.md`](CLEAN.md) shows it too). In panel 4 the blotches are stronger than in panel 1: a wrong grain adds
a second noise. Anyone with After Effects can make this picture: run the test script, open the comp "LOOK 1", and
step through the frames.

A video (3.5 minutes, captions, no sound) goes through the whole check: the four steps (the fine detail, Add Grain's
noise, the comparison, the subtraction), the control, each setting changed alone, and the cleaning of the color
video. Each picture panel in it is cut from After Effects renders of the two scripts' comps. The correlation that it
shows for each frame was computed from those renders, and it agrees with the test's own table within 0.002 in the 20
frames that both have:

https://github.com/user-attachments/assets/1a5d1945-898b-41af-8e5c-f7173dcf6c55

## The two scripts

| Script | What it does | Time of our runs |
|---|---|---|
| [`aftereffects/drone_grain_test.jsx`](../aftereffects/drone_grain_test.jsx) | The test: the stated setting, then each setting changed alone; the size of the fine detail before and after the subtraction | quick 1 minute, full 5.5 minutes |
| [`aftereffects/drone_grain_clean.jsx`](../aftereffects/drone_grain_clean.jsx) | A scan of the plate's settings, then the cleaning: gains fitted on some frames and checked on others, and a comp of the clean video | quick 48 s, full 103 s |

The times are for After Effects 2025 (version 25.6.6x4) on a Mac mini with an Apple M4 Pro.

**To run them.** In After Effects, open a new, empty project. Choose File > Scripts > Run Script File..., choose a
script, then choose [`videos/drone.mp4`](../videos/drone.mp4) of this repository. Each script asks for a quick or a
full run. It shows its result in a window at the end. With Settings > Scripting & Expressions > "Allow Scripts to
Write Files and Access Network" on, it also asks for a folder, and writes a log, a table and PNG frames there (the
test also saves its project there). The test needs an empty project. The cleaning can run in a new project, or after
the test in the same project. Both scripts set the project to 32 bits per channel. In a 32-bit project After Effects
writes 16-bit PNG files with white at one tenth of the range, so the PNG files look dark until their levels are
raised.

## How the test measures a match

**The video's fine detail (A).** One channel of the video (blue), as gray, minus the mean of the same channel in the
8 frames before and the 8 frames after. The mean changes slowly, so the difference keeps what changes from frame to
frame: the grain, the compression noise and anything that moves. Levels then raise the contrast: ±12 levels of 255
fill 0 to 1, and larger values are clipped. In After Effects: 16 copies of the video, each moved by 1 to 8 frames,
with opacities that make their mean; that mean, inverted at 50 % opacity, over the video; then Levels.

**Add Grain's noise (B), the "grain plate".** A gray solid, 1920 × 1080, with Add Grain at its defaults (Viewing Mode
set to Final Output, Random Seed 0). In a 1280 × 720 comp, the solid is shown at 66.6667 % and starts 36 frames
before the comp. A Channel Mixer makes each channel the mean of the three. Fast Box Blur (radius 7.5, 3 iterations,
about a Gaussian blur of 8 px) matches the blur that the video's grain went through ([`docs/SHARED.md`](SHARED.md)).
Levels put the plate's mean at 0.5, with ±5 standard deviations filling 0 to 1.

**The measure.** The Pearson correlation r of A and B over the picture without its black side bars (columns 164-1115,
rows 12-707). After Effects computes it: the Multiply blend mode makes the products A × B, A × A and B × B, and the
expression `sampleImage()` reads the mean of each picture. Then r = (mean of AB - mean of A × mean of B), divided by
the two standard deviations. r = 1 is a perfect match and r = 0 is no relation; r² is the share of the fine detail's
variance that the grain explains.

**The self test.** Before any number about the video, the script runs the measure on cases with a known answer: the
plate against itself gives r = 1.00000; the plate against the plate of one frame later gives r = -0.024; an equal mix
of the two against the plate gives 0.7093, and the arithmetic from those two numbers gives 0.7093.

## The rules, and what changed after the first runs

The rules were written before the first run in After Effects. Their limits came from a Python model of the same
measure. For each setting the test runs, the rule depends on what the setting is:

- **The stated setting:** median r at least 0.5, and every frame at least 0.2.
- **A neighbor or an unrelated setting** (other random numbers, or the same random numbers in places that do not line
  up): median r within ±0.1, and below the stated setting in every frame.
- **A relative:** a setting that uses the same 32 noise pictures with their strips in other places (layer start 36 ±
  32, Random Seed 32): median r at most 0.2, and below the stated setting in every frame.
- **A near setting** (the layer moved or scaled a little): median r below the stated setting's.
- **The same setting in another way** (a larger layer at the same place and scale): median r within 0.03.
- **Frames 1195 and 1196**, where the grain layer is moved by +160 and -160 px: r at least 0.2 with the move, within
  ±0.15 without it.
- **The size of the fine detail:** smaller after the subtraction of the stated grain, and larger after the
  subtraction of the grain of one frame later, in every frame.

That gives 41 rules: one for each of the 28 settings with a rule in the results table below, one for each of the 3
controls of the clip level, one for each of the 8 frames around the jump, one for the size, and the self test. Four
things changed after the first runs. None of them changed a rule.

1. The first control of Animation Speed was 2. After Effects allows 0 to 1, so the run stopped. The controls are now
   0.5 and 0.25.
2. A control that moved the layer 64 px down gave r = +0.581. The cause: 64 rows of the measured region were then
   empty, and empty pixels make a false product. That control is now "64 px up, with a larger layer", and every
   series now stops if its plate does not cover the measured region.
3. The control "Noise HLS" first gave an infinite r. That effect works in 8 bits, so its gray is not exactly 0.5, and
   the plate's Levels, then centered on 0.5, clipped the whole plate to one value. The Levels are now centered on
   each plate's own mean.
4. The self test's formula first assumed two plates of equal strength. It now uses their measured ratio (0.9713).

## The results of the full run

The stated setting was measured on 211 frames (every 7th frame from frame 10). Each other setting was measured on 48
frames (every 31st frame from frame 10); the stated setting gives a median of +0.733 on those 48 frames.

| Setting | Kind | Frames | Median r | Lowest | Highest |
|---|---|---:|---:|---:|---:|
| The stated setting: layer start -36 frames, Random Seed 0, 66.6667 % | stated | 211 | +0.740 | +0.335 | +0.916 |
| Layer start 35 frames | neighbor | 48 | -0.002 | -0.067 | +0.047 |
| Layer start 37 frames | neighbor | 48 | -0.019 | -0.079 | +0.049 |
| Layer start 0 frames | unrelated | 48 | -0.007 | -0.067 | +0.042 |
| Layer start 100 frames | unrelated | 48 | -0.005 | -0.085 | +0.057 |
| Layer start 4 frames (36 - 32) | relative | 48 | +0.093 | -0.017 | +0.199 |
| Layer start 68 frames (36 + 32) | relative | 48 | +0.072 | -0.028 | +0.207 |
| Random Seed 1 | neighbor | 48 | -0.020 | -0.079 | +0.049 |
| Random Seed 7 | neighbor | 48 | -0.043 | -0.117 | +0.045 |
| Random Seed 100 | unrelated | 48 | -0.004 | -0.053 | +0.046 |
| Random Seed 32 | relative | 48 | +0.136 | -0.017 | +0.207 |
| Animation Speed 0.5 | unrelated | 48 | -0.003 | -0.056 | +0.048 |
| Animation Speed 0.25 | unrelated | 48 | -0.005 | -0.069 | +0.045 |
| Scale 66.6667 %, a larger layer (2560 × 1440) | same | 48 | +0.733 | +0.354 | +0.898 |
| Scale 50 % | unrelated | 48 | +0.001 | -0.043 | +0.033 |
| Scale 65 % | near | 48 | +0.219 | +0.064 | +0.289 |
| Scale 68 % | near | 48 | +0.342 | +0.170 | +0.425 |
| Scale 100 % | unrelated | 48 | -0.002 | -0.047 | +0.080 |
| Moved 4 px to the right | near | 48 | +0.697 | +0.336 | +0.853 |
| Moved 8 px to the right | near | 48 | +0.590 | +0.283 | +0.725 |
| Moved 21.33 px to the right (one strip) | near | 48 | +0.136 | +0.018 | +0.214 |
| Moved 64 px to the right (three strips) | unrelated | 48 | -0.005 | -0.065 | +0.052 |
| Moved 64 px up, a larger layer | unrelated | 48 | -0.005 | -0.047 | +0.045 |
| Mirrored left to right | unrelated | 48 | +0.010 | -0.060 | +0.073 |
| Another effect: Noise | unrelated | 48 | -0.006 | -0.045 | +0.039 |
| Another effect: Noise HLS | unrelated | 48 | +0.003 | -0.051 | +0.056 |
| Another effect: Fractal Noise | unrelated | 48 | +0.006 | -0.038 | +0.073 |
| Another effect: Turbulent Noise | unrelated | 48 | +0.002 | -0.054 | +0.061 |
| Intensity 0.5 or 2, Size 0.5 or 2, Softness 0 or 2, Monochromatic on (each) | same random numbers | 48 | +0.733 | +0.354 | +0.898 |

Frames 1195 and 1196 (one frame each): frame 1195 gives +0.401 with the layer moved +160 px, -0.063 unmoved and
+0.003 moved -160 px; frame 1196 gives +0.511 with the layer moved -160 px, +0.019 unmoved and -0.022 moved +160 px.
The frames on either side, 1194 and 1197, give +0.403 and +0.536 unmoved.

**The size of the fine detail** (standard deviation in levels of 255, median of 48 frames): 6.90 in the video, 4.40
after the subtraction of the stated grain (smaller in 48 of 48 frames), and 8.83 after the subtraction of the grain
of one frame later (larger in 48 of 48 frames).

**What the test fixes.** The layer start (the frame offset), the Random Seed and the Animation Speed: one frame or
one seed away, the match is gone. The scale: 65 % and 68 % give +0.219 and +0.342, against +0.733. The position: 4 px
gives +0.697, 8 px +0.590, one strip (21.33 px) +0.136. A mirrored layer and four other noise effects give no match.

**What it cannot tell.** Intensity, Size, Softness and Monochromatic change how the random numbers are drawn, not
which random numbers they are; after the blur, the measure sees the same pattern. So this test says nothing about
those four settings.

**The relatives** give a weak match: medians +0.072 to +0.136, at most +0.207. They use the same 32 noise pictures,
with the strips in other places. Our Python generator gives the same weak values; we have not looked for the cause.

**The other channels.** The same measure on the red channel gives a median of -0.392 (lowest -0.710), and on the
green channel +0.187: the grain is in red too, with the opposite sign. The grain was added before the false colors,
so it shows differently in each channel ([`docs/CLEAN.md`](CLEAN.md)).

**The choices of the measure** (medians on the 48 frames). These are choices of the measure, not settings of Add
Grain. Fast Box Blur radius 0, 2, 4, 6, 9, 12 and 16 give +0.128, +0.415, +0.620, +0.715, +0.720, +0.662 and +0.562.
Clipping the fine detail at ±6, ±24 and ±96 levels gives +0.710, +0.714 and +0.546. With ±96 the moving objects are
less clipped and probably count for more; we did not test that. With each clip, the layer start of 37 frames stays
near 0 (-0.018 to -0.013).

## Why file sizes do not show it

One proposal was to compress the pictures and compare the file sizes: the right grain removed should leave less to
store. The test tried it inside After Effects, with the PNG files that it saves (lossless, 16 bits):

| Frame | The fine detail | Minus the stated grain | Minus the grain of one frame later |
|---:|---:|---:|---:|
| 133 | 1,366,027 bytes | 1,448,558 bytes | 1,445,396 bytes |
| 620 | 1,198,507 bytes | 1,377,342 bytes | 1,352,619 bytes |
| 1004 | 1,210,829 bytes | 1,347,177 bytes | 1,357,723 bytes |
| 1363 | 1,234,544 bytes | 1,374,960 bytes | 1,365,555 bytes |

Every subtraction makes the file larger, with the right grain and with the wrong one alike. So in these pictures the
size of a lossless file is set mostly by other things than the grain. A probable one is visible in panel 1 of the
figure: many pixels are clipped to pure black or white, which costs few bytes, and after any subtraction they take
many values. We did not measure how much each thing adds. The compression test of [`docs/CLEAN.md`](CLEAN.md) works
where the grain is strong (JPEG, in the Cb plane) and fails with lossless files, as here. The correlation r measures
the grain directly: it asks how much of the fine detail follows the grain, pixel by pixel.

## The cleanest subtraction

The test's subtraction uses one gain for the whole picture, in one channel. The cleaning script asks what removes the
most grain from the color video. It does two things.

**1. A scan of the plate's settings.** Each continuous setting of the plate is changed alone, near its stated value,
and scored by the mean r of the blue fine detail over 24 frames (every 61st frame from frame 10). This uses a smaller
region (columns 210-1069, rows 50-669), which every scanned plate covers. The stated settings give 0.6976. The best
value of each setting:

| Setting | Values scanned | Best value | Its r | Change from the stated settings |
|---|---|---|---:|---:|
| Position across | -3 to +3 px | 0 (stated) | 0.6976 | 0 |
| Position down | -3 to +3 px | +0.5 px | 0.6979 | +0.0003 |
| Scale | 66.3 to 67 % | 66.7 % | 0.6977 | +0.0001 |
| Blur radius (3 iterations) | 6.5 to 8.5 | 7.25 | 0.6978 | +0.0002 |
| Blur iterations (same overall blur) | 2, 3, 5 | 5 × radius 5.7 | 0.6980 | +0.0004 |
| Blur across and down apart | 6.5 to 8.5 each | 7.5 × 7.5 (stated) | 0.6976 | 0 |
| Mix of R, G, B | 8 other mixes | 36, 33, 31 % | 0.6978 | +0.0002 |

No other value improves r by more than 0.0004. One step away, r falls: 1 px across -0.0022 to -0.0028, 1 px down
-0.0044 and -0.0006, 66.5 % and 66.8 % -0.0121 and -0.0043. One channel of the grain alone gives 0.5619 to 0.5770,
and the Rec. 709 luma mix 0.6451, so the grain is the equal mix of its three channels. The script keeps the stated
settings. Its log lists all 46 scanned values.

**2. A gain for each color channel and each brightness class.** The grain was added to a gray picture before the
false colors. So the same grain changes a sky pixel mostly in blue, and a bright wing pixel in red, with the opposite
sign ([`docs/CLEAN.md`](CLEAN.md)). The script puts each pixel in one of 5 classes by its brightness: luma, 21.26 %
R + 71.52 % G + 7.22 % B, from the video itself, blurred. It fits one gain for each channel and class on 48 frames
(every 31st frame from frame 12), and checks them on 48 other frames (every 31st frame from frame 27).

The gains, in levels of 255 for one standard deviation of the grain plate:

| Class | Pixels (check frames) | Red | Green | Blue |
|---|---:|---:|---:|---:|
| 0: luma below 30 (sky) | 92.93 % | -1.07 | +0.25 | +6.34 |
| 1: luma 30-35 | 1.95 % | -1.21 | +0.79 | +4.58 |
| 2: luma 36-59 | 0.74 % | -1.20 | +3.42 | +1.13 |
| 3: luma 60-139 | 1.42 % | -0.78 | +1.89 | -0.84 |
| 4: luma 140 and above (wing, airliner) | 2.96 % | +2.80 | +0.85 | -0.55 |

In After Effects the subtraction is one grain plate layer for each class, in the Linear Light blend mode, with a
Channel Mixer for the three gains. Linear Light adds 2 × (layer - 0.5), with no clipping in a 32-bit project. The
layers of classes 1-4 have luma track mattes, so that the layers add up to each class's gains. The comp is "CLEAN:
the video minus Add Grain's noise".

The comp subtracts the grain in frames 0-1488 only, the first 62 seconds. Frames 1489-3281 are replays of parts of
frames 0-1488, and black frames ([`METHOD.md`](METHOD.md#how-much-of-each-video-is-tested)). The replays carry the
grain of the frames that they copy, enlarged with the picture (1.36 or 6 times) or held with it for 5 or 20 frames.
So Add Grain's noise for their own frame numbers does not fit there, and subtracting it adds noise. We measured this
on renders of the comp from before this limit, at every 20th frame, in the blue channel, with a band for blobs of the
grain's size (a 1.5-pixel blur minus a 12-pixel blur). After the subtraction the band was smaller in all 75 sampled
frames of 0-1488 (median 0.89 of the video's), and larger in all 80 sampled frames of 1489-3281 that are not black
(median 1.16; the other 10 are black). The band holds scene detail too, so these ratios are not the share of grain
removed. Since 6 December the comp shows frames 1489-3281 as they are.

The size of the fine detail on the check frames (standard deviation in levels of 255, median of 48 frames; the fine
detail is clipped at ±24 levels here):

| Channel | The video | Minus the grain, one gain | Minus the grain, a gain for each class | Minus the grain of one frame later | r before | r after |
|---|---:|---:|---:|---:|---:|---:|
| Red | 2.47 | 2.32 | 2.23 | 2.76 | -0.347 | +0.015 |
| Green | 2.37 | 2.34 | 2.29 | 2.39 | +0.136 | +0.008 |
| Blue | 8.15 | 5.39 | 5.14 | 10.40 | +0.695 | +0.013 |

"A gain for each class" is measured in the comp. The same numbers computed from the means alone agree within 0.02 %.
The subtraction of the grain of one frame later, with the same gains, makes blue's fine detail larger in 48 of 48
check frames. After the subtraction, the fine detail no longer follows the grain (r +0.008 to +0.015).

By class, all check frames together (before → after): in the sky, blue 9.45 → 7.06 and red 2.63 → 2.40. On the wing
and airliner, red 11.18 → 10.89. In classes 1-4 the fine detail is larger (10 to 19 levels in blue), and the grain is
a small part of it.

![The middle of drone frame 616, enlarged, before and after the cleaning](figures/ae_clean_middle_616.jpg)

*The middle of drone frame 616, enlarged 2 ×, in the cleaning's comp "LOOK 2": the video (left) and CLEAN (right).
Frame 616 is one of the check frames, not a fit frame.*

![The fine detail of frame 616 in color, before and after the cleaning](figures/ae_clean_fine_detail_616.jpg)

*The comp "LOOK 3" for frame 616: the fine detail of the color video (left; ±24 levels fill the range) and the same
after the subtraction (right).*

**What did not help.** Each of these was tested and left out:

- **A factor for each frame.** Fitted on each check frame itself, it would take blue from 5.15 to 5.06 at most (the
  computed value; its median is 1.010). A factor fitted on other frames would do less.
- **More classes.** 8 classes, or one for each level of luma, changed blue's fine detail on held-out frames by 0.01
  level or less (5.808 and 5.824 levels, against 5.816 with the script's 5 classes; Python design step).
- **A gain that changes across the picture.** A separate gain for each of 16 tiles gave 6.526 levels on held-out
  frames, against 6.524 with one gain (blue, sky only; Python design step).
- **Extra plates.** The grain blurred by 4 or 14 px, and the grain of the frames before and after, raised the share
  of blue's variance that the grain explains in the sky from 48.25 % to 48.38 % at most (held-out frames; Python
  design step).

The Python design step read the video with FFmpeg and the Rec. 709 matrix, as After Effects reads it, on the fit
frames 10 + 61 k and the held-out frames 41 + 61 k (k = 0 to 23). Its classes have sharp edges on an unblurred luma,
so its numbers differ from the script's.

**What is left** after the cleaning does not follow the grain (r near 0). It is the video's compression pattern,
moving objects, and a part that the measure itself adds: the mean of the 16 neighbor frames holds 1/16 of each
neighbor's grain, which the subtraction of this frame's grain does not remove. That part is in the measure only, not
in the clean video.

## Limits

- **One version of After Effects** (2025, version 25.6.6x4), on one computer.
- **Made and run by an AI agent.** A Claude agent wrote both scripts and ran them in the author's After Effects,
  through a local connection that lets it run scripts there. No person has run the scripts yet, and no reviewer has
  read this page.
- **The test checks the stated setting; it does not search for it.** It shows that this setting matches and that its
  neighbors do not. The search over all 2,048 starting frames was made with the Python generator
  ([`docs/METHOD.md`](METHOD.md)).
- **The measure's choices are ours:** the 16 neighbor frames, the blur, the clip and the region. The results table
  shows what other blurs and clips give.
- **The cleaning's class edges** (luma 30, 36, 60 and 140) were chosen in a Python design step on frames 10 + 61 k
  and 41 + 61 k. Two of the 48 check frames (864 and 895) were among them. The gains were fitted on the fit frames
  only.
- **The gains of the small classes are not stable.** The script also fits the even and the odd fit frames apart. In
  the sky (class 0) the two fits agree within 0.05 level (blue 6.32 and 6.36), and in class 2 within 0.11. In classes
  1, 3 and 4 they differ much more (blue of class 3: -0.15 and -1.54; green of class 4: 0.31 and 1.45). Those classes
  hold 6.3 % of the pixels, and the grain is a small part of their fine detail. On the check frames, class 2 came out
  slightly worse after the subtraction (blue 11.61 → 11.87, red 9.55 → 9.77).
- **Color decoding.** After Effects reads this video with the Rec. 709 color matrix; FFmpeg's default is Rec. 601.
  The two give different RGB values, so the luma class edges here apply to After Effects' reading only.
- **The relatives' weak match** is not explained.

## Who checked this

A Claude agent wrote both scripts and ran each in quick and full mode in After Effects 2025 on 5 December 2026. It
checked the measure on known cases (the self test), checked that the cleaning comp gives what the means give (within
0.02 %), and looked at the saved frames. No person has repeated the runs. Reports of runs in other versions of After
Effects are welcome ([`docs/VERIFY.md`](VERIFY.md), [`CONTRIBUTING.md`](../CONTRIBUTING.md)).
