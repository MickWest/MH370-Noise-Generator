# The drone video with its Add Grain noise taken out

**In short.** The grain of the 2014 "drone" video is the output of Add Grain's generator, number for number
([README](../README.md), [`SHARED.md`](SHARED.md)). So the grain of every frame can be computed, and subtracted again.
This page does that for the first 62 seconds (frames 0-1488, to 1:02), over the whole picture, and for the two slow
replays later in the video ("The slow replays", below). The video is false color, so the grain shows differently in
each color channel, depending on where a pixel is on the color ramp. The program measures each channel's response to
the grain at each place on the ramp, and subtracts that. The videos below show the result for frames 0-1488.

This is also a test of the grain result. If the computed grain is the grain in the video, subtracting it takes the
grain away. If it were the wrong grain, subtracting it would add a second noise (see "FatPhil's compression test").

- **On frames that the fit did not use** (every 7th frame from frame 3, 213 frames), the fine detail of the flat parts
  of the picture shrinks. Its variance (here the mean square of the fine detail) has a median of 10.1 before and 3.1
  after, 69 % less, so its RMS, the typical size of the detail (the square root of the mean square), falls by 44 %.
  What remains no longer correlates with the grain: the median
  correlation with the computed grain is -0.84 before and 0.01 after (0 = no relation). The "before" value is
  negative because it is measured on each pixel's position on the color ramp, which goes down where the grain is high
  (see "How the grain shows in a false-color video"). The frames where the responses were fitted give the same
  numbers.
- **FatPhil's compression test** passes in the Cb plane (the blue-difference color plane), where most of the grain is.
  With JPEG, and in the low DCT frequencies (a measure of the information in the coarse patterns of the picture,
  explained below), the right grain makes each of six frames smaller, and the grain of another frame makes it larger.
  None of the six frames was used by the fit.
- The same video was then stabilized with the camera shake's own `wiggle()`. That part is in the shake repository
  ([MH370x-Camera-Shake, `docs/STABILIZE.md`](https://github.com/MickWest/MH370x-Camera-Shake/blob/main/docs/STABILIZE.md)).

## The videos

**Original (left) and grain removed (right).** Below: the middle of the picture as gray (its position on the color
ramp, 20 positions from black to white), before and after, enlarged.

https://github.com/user-attachments/assets/07cc7e51-c6cc-4146-a5f4-0cde41987649

`out/clean/comparison_noise.mp4` of [`tools/clean_drone.py`](../tools/clean_drone.py) (1920 × 1080, 62 s)

**The grain alone:** what was subtracted from the Cb plane of each frame (mid-gray = 0; 20 gray levels for each 8-bit
level of Cb; brighter = more was subtracted).

https://github.com/user-attachments/assets/e323e1e5-ea5e-44e7-a5ba-8471e3765992

`out/clean/grain.mp4` (640 × 360, 62 s)

**Grain removed, full size.**

https://github.com/user-attachments/assets/c47fa8e0-5f16-4333-81c1-b8e0cb9e1f79

`out/clean/cleaned.mp4` (1280 × 720, 62 s)

## The grain

**What this section shows:** the exact recipe of the grain. The same recipe always gives the same grain, so the program
can compute the grain of every frame before it subtracts it.

The grain is After Effects' Add Grain ([README](../README.md)):

- Random Seed 0; frame index = video frame + 36;
- on a 1920 × 1080 layer shown at 66.6667 % in the 1280 × 720 video;
- the three channels of the grain summed to gray, and blurred by a Gaussian of about 8 video pixels
  ([`SHARED.md`](SHARED.md));
- in frames 1195 and 1196 the grain layer is moved by +160 and -160 video pixels.

Tony Adams' "Grain recreation" card ([X, 30 November 2026](https://x.com/adams_at_mh370/status/2127204877189169620))
gives the same recipe in After Effects terms: Add Grain at its defaults, Random Seed 0, 66.6667 % scale, layer start -36
frames, Channel Mixer to monochrome, and a Fast Box Blur that comes close to a Gaussian of 8 px.

**How the program builds each frame's grain** ([`tools/addgrain_noise.py`](../tools/addgrain_noise.py)). The
generator does not draw one long run of random numbers for a frame. It restarts its random numbers every 32 pixels of
the layer, so the grain is made of vertical strips (columns) 32 pixels wide. Two numbers set the random numbers of a
column:

- its **frame phase**, F mod 32 (the last 5 bits of the frame index F). It picks one of only 32 noise images;
- its **key**, made from the column c and the frame index: (8 + c) XOR (F >> 5). Here F >> 5 is F divided by 32 and
  rounded down, and XOR flips the bits of one number where the other has a 1 ([`ALGORITHM.md`](ALGORITHM.md)).

Together: column c of frame index F is the column of frame phase F mod 32 with the key (8 + c) XOR (F >> 5). When
the frame index grows by 32, the same noise image comes back, but the keys change, so its columns come back in another
order. So all 1,489 frames are built from at most 4,096 distinct 32-px columns.

*A worked example.* Drone frame 0 has frame index 36. Its frame phase is 36 mod 32 = 4, and 36 >> 5 = 1 (36 / 32 =
1.125, rounded down). So column 3 gets the key (8 + 3) XOR 1 = 10. Drone frame 32 has frame index 68: its frame phase
is 68 mod 32 = 4 again, and 68 >> 5 = 2. There column 0 gets the key (8 + 0) XOR 2 = 10. So column 0 of frame 32 is
the same column of grain as column 3 of frame 0: the same noise image, with its columns in another order.

**One unit of the grain**, used below, measures the generator's value at one pixel of the color planes. The color
planes are 640 × 360, so each of their pixels covers 3 × 3 pixels of the 1920 × 1080 grain layer. One unit is made in
three steps: sum the grain's three raw channels; average that sum over the 3 × 3 grain pixels; blur it. After the
blur, a typical value is about ±0.04 unit.

## How the grain shows in a false-color video

**In short.** The drone video is false color. Underneath it is a gray picture (the "heat" picture), which was colored
with a fixed ramp of colors. The grain was added to the gray picture **before** the coloring. So the same grain changes
a sky pixel mostly in blue, and a bright wing pixel mostly in red.

Think of the ramp as a painted path: black and purple at the cold end, through blue and green, to yellow at the hot
end. A pixel's **position on the ramp** (t) is how far along that path its color lies. The grain moved each pixel's
color a short way along the path, or close to it (the ramp is only the typical path: see "The first version", below).

- **The scale.** The position runs from 0 at the cold end to 417 at the hot end of the measured ramp. The sky lies at
  about 40-110, most of it at 40-90; the bright wing and airliner at about 150-400.
- **The direction.** Where the generator's value is high, the position goes down, toward the cold end: for the
  position itself, the response to the grain is negative.

**Details.** The video file stores three planes: **luma** (Y, the brightness, at 1280 × 720) and two **color
differences**, Cb (U, blue minus brightness) and Cr (V, red minus brightness), at half size (640 × 360). Every color is
a mix of the three. The grain changes the colors in opposite directions in dark and bright parts of the picture
([`SHARED.md`](SHARED.md)); that is how it shows that it was added before the coloring. So how a given amount of
grain changes luma, Cb and Cr depends on where the pixel is on the ramp.

The cleaning therefore reads each pixel's position on the ramp first. The ramp was measured from the video itself: the
median color at each brightness, on flat parts of every 3rd frame of frames 0-1488 and of two later stretches (frames
2370-2544 and 2612-2900), with the screen overlay masked
([`data/drone_palette_curve.csv`](../data/drone_palette_curve.csv)). The program's step `palette` measures it again
from every 3rd frame of 0-1488 alone, without the mask, and the two agree to 1 level. The position is the distance
along the ramp, in 8-bit YUV units (the levels in which the video stores its three planes).

The grain's effect at a pixel is the generator's value there, times a measured response at the pixel's position, times
a factor for the frame.

![The measured color ramp, with a sky pixel and a wing pixel moved back along it](figures/clean_palette.png)

*The first version: read the position, take the grain's effect off the position, color the pixel again. In this example
the grain had moved the sky pixel 3 positions up. The color swatches look the same because the grain is subtle in
color; it is strong only in its pattern.*

**The first version did exactly that:** it moved each pixel back along the ramp, then colored it again. FatPhil's
compression test (below) showed a problem in luma: there the right grain and a wrong grain gave about the same sizes. A
check of each channel then showed the cause. After the first cleaning, Cr's correlation with the grain had changed
sign (from +0.75 to -0.4), and so had luma's (from -0.5 to +0.16): too much had been subtracted. The ramp is the
**typical** color at each brightness, not the exact path along which the grain moves a pixel's color.

**The final version** keeps the position, because it tells how strongly the grain shows in each channel there. But it
measures each channel's response separately, and subtracts from luma, Cb and Cr each its own amount.

![The measured response of luma, Cb and Cr to the grain by palette position, against the ramp's prediction](figures/clean_response_by_channel.png)

*Solid: the measured change of each channel for one unit of the grain, by position. Dashed: what moving the pixel
along the ramp predicts. In the middle of the sky (positions 45-85) the ramp gets Cb about right, but is about 47 % too
steep for luma and 39 % for Cr. A typical grain value of ±0.04 unit is about 3 levels in Cb, 0.7 in Cr and 0.4 in luma.
In the sky, where the generator's value is high, luma and Cb go down and Cr goes up; on the bright wing and airliner
(positions above 120, not drawn) Cb and Cr reverse. The "before" correlations below are measured on the position,
which goes down with the grain everywhere, so they are all negative.*

## How much grain to subtract

The responses are fitted, not assumed:

- on 213 frames (every 7th from frame 0), on the high-passed picture (the picture minus its smooth background, so that
  only the fine detail is left; computed inside the picture only, not across the black side bars);
- on flat pixels only: places whose neighborhood varies no more than grain does (sky, and the flat inside of the wing
  and the airliner), so that the edges of the wing, the airliner and the clouds do not weaken the fit;
- as a function of the position (piecewise linear, 9 bins: the response is measured at 9 positions along the ramp,
  with straight lines between them). In most of the sky (positions 45-85), one unit of grain changes Cb by about -64
  to -84 levels, Cr by about +17 to +24, and luma by about -7 to -10. So a typical grain value of ±0.04 unit is about 3
  levels in Cb, 0.7 in Cr and 0.4 in luma (figure above). Toward the bright end of the sky (position about 98) the
  response is weaker: Cb -39, Cr +6, luma -1;
- with one more factor for each frame, fitted against the responses and smoothed over 35 frames. It is about 0.79 in
  frames 0-329 (the wide shot, 0-239, and the start of the zoom), and about 1.01-1.03 after. So in the first 330 frames
  the grain shows about a fifth less in the fine detail. That is a fitted factor; why it differs is not known.

The grain is then subtracted from every pixel of the picture area (video columns 160-1119, every row), the overlay
lines included. The black side bars are left alone.

## FatPhil's compression test

FatPhil, on Metabunk, proposed this test: if the subtracted noise is really in the picture, the picture minus the
noise compresses smaller than the picture. If it is the wrong noise, subtracting it adds a second noise, and the result
compresses larger. The step `compression` does this for six frames from different shots (100, 460, 620, 1006, 1110,
1390; none of them is a fit frame), for each plane of the picture area. It compares the frame, the frame minus its
grain, and the frame minus the grain of another frame index (the next frame, and 7 frames later), with the same
responses.

**The result in one line:** in the Cb plane, with JPEG and in the low DCT bands, the right grain makes all six frames
smaller and a wrong grain makes all six larger; with every measure, the right grain gives a smaller result than both
wrong grains.

Compressors: lossless PNG and WebP, JPEG at quality 95 and 90, and a measure of the information in the image's
frequencies. In plain words, that measure counts the bits that each size of pattern in the picture needs; the coarse
patterns (the "low bands") are where the blurred grain is. For that, the image is cut into blocks of 8 × 8 pixels,
each block is split into its 64 spatial frequencies (the discrete cosine transform, DCT, which JPEG also uses), and the
entropy (the number of bits a perfect coder needs) of each frequency's rounded values is summed. The grain is blurred
by 8 px, so its information is in the lowest frequencies (the "low bands": the block mean, DC, and the frequencies
with u + v ≤ 2). All the numbers: `out/clean/compression_test.txt`.

**The Cb plane**, where most of the grain is:

| Frame | Cb, JPEG q95 (bytes): frame | minus its grain | minus the grain of frame + 1 | minus the grain of frame + 7 | Cb, low DCT bands (kbit): frame | minus its grain | grain of + 1 | grain of + 7 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 23,344 | 23,095 (-1 %) | 24,586 (+5 %) | 24,671 (+6 %) | 88.9 | 87.2 (-2 %) | 91.9 (+3 %) | 92.2 (+4 %) |
| 460 | 17,714 | 16,512 (-7 %) | 20,456 (+15 %) | 20,642 (+17 %) | 70.2 | 63.9 (-9 %) | 79.7 (+14 %) | 80.4 (+14 %) |
| 620 | 21,089 | 20,023 (-5 %) | 23,210 (+10 %) | 23,414 (+11 %) | 76.4 | 69.9 (-9 %) | 82.9 (+9 %) | 83.6 (+9 %) |
| 1006 | 19,114 | 17,728 (-7 %) | 21,241 (+11 %) | 21,651 (+13 %) | 69.3 | 61.3 (-12 %) | 77.2 (+11 %) | 78.6 (+13 %) |
| 1110 | 23,297 | 22,174 (-5 %) | 25,078 (+8 %) | 25,297 (+9 %) | 83.3 | 77.4 (-7 %) | 89.0 (+7 %) | 89.7 (+8 %) |
| 1390 | 18,536 | 17,621 (-5 %) | 21,206 (+14 %) | 21,248 (+15 %) | 74.5 | 70.1 (-6 %) | 83.2 (+12 %) | 83.3 (+12 %) |

- **Cb:** the right grain makes the plane smaller with JPEG (q95 and q90) and in the low bands, in 6 of 6 frames; a
  wrong grain makes it larger. With every measure, the right grain gives a smaller result than both wrong grains, in
  6 of 6 frames.
- **Cr:** the result grows with every measure, but the right grain grows it less than both wrong grains in 6 of 6
  frames with every measure except the high DCT band (1 of 6). The grain is weaker in Cr (about a quarter of Cb).
- **Luma:** the result grows with every measure. The grain in luma is under one 8-bit level, so subtracting it and
  rounding back to whole levels adds rounding noise of about the same size. Still, the right grain gives a smaller
  result than both wrong grains with JPEG q90 and in the low bands (6 of 6), with JPEG q95 in 5 of 6, and with
  lossless compression in 3 of 6. FatPhil suggested luma; in this video it is the plane where the test can show least,
  because the grain there is about as small as the rounding.
- **Why everything grows with lossless compression.** The video was already compressed by H.264, which removed most of
  its fine detail. The subtraction is a smooth, fractional amount. Rounding the result to whole 8-bit levels adds fine
  white noise, which a lossless compressor must store (the high DCT band about doubles). JPEG drops that fine detail,
  and the low bands lie below it, so those show the grain itself.

## Result

**Read the held-out rows of the table first.** The fit did not use those frames, so they are the test. A good result is
a large drop in the fine-detail variance and a correlation near 0 after. Over all 213 held-out frames the median
variance goes from 10.1 to 3.1, 69 % less, and the median correlation goes from -0.84 to +0.01.

![Frame 1006: the original, the grain and the cleaned picture as gray, with a detail](figures/clean_frame_1006.png)

*Frame 1006: the whole picture as gray (its position on the ramp) before and after, the grain as it was subtracted
from Cb, and the top-left corner enlarged. The numbers in the figure's header are for the yellow box only.*

![Frame 620: the same panels, with a detail of plain sky](figures/clean_frame_620.png)

*Frame 620, with the airliner and two orbs: the same panels, with a detail of plain sky at the lower left. With the
grain gone, a dark arc in the sky is much easier to see.*

![The fine detail's correlation with the grain and its size, before and after](figures/clean_check.png)

*Flat pixels of every 7th frame from 0 (fit frames) and every 7th frame from 3 (held out): the fine detail's
correlation with the generator's grain (top) and its RMS (bottom), before (gray) and after (blue), measured on the
position along the ramp.*

| Frame (flat pixels of the whole picture) | Fit or held out | Fine-detail variance, before → after | Removed | Correlation with the grain, before → after |
|---|---|---:|---:|---:|
| 101 (wide shot, clouds) | held out | 13.3 → 10.0 | 25 % | -0.52 → +0.09 |
| 465 (airliner, zoom about 5) | held out | 9.4 → 1.6 | 83 % | -0.92 → -0.10 |
| 626 (airliner and orbs) | held out | 10.8 → 4.5 | 58 % | -0.78 → -0.02 |
| 1004 (empty sky) | held out | 9.0 → 1.3 | 86 % | -0.93 → -0.02 |
| 1109 (airliner close up) | held out | 9.7 → 2.8 | 72 % | -0.86 → +0.01 |
| 1396 (the wing tip) | held out | 10.2 → 3.3 | 68 % | -0.83 → +0.03 |
| All 213 held-out frames, median | held out | 10.1 → 3.1 | 69 % | -0.84 → +0.01 |
| All 213 fit frames, median | fit | 10.0 → 3.1 | 69 % | -0.84 → 0.00 |

The variance is measured on the high-passed picture of the positions along the ramp, so its unit is a ramp position
squared (`out/clean/grain_check.json`). On the held-out frames, the correlation after lies between -0.25 and +0.11,
and within ±0.1 in 209 of 213. On the fit frames the numbers are about the same, but there they are not a test: the
responses and the factor of each frame were fitted on those frames, so a correlation near 0 after follows largely by
construction, from the fit itself. What remains in flat sky is mostly the codec's square block pattern (the blocks
that the video's compression leaves). In the wide shot, cloud texture carries most of the fine detail, so less of it
is grain.

## The slow replays

**What this section shows:** the same cleaning on the two slow replays later in the video, where each picture is a
frame of 1242-1288 held for 5 or 20 frames, with that frame's grain
([`METHOD.md`](METHOD.md#how-much-of-each-video-is-tested)).

Frames 2369-2583 show frames 1242-1284, each for 5 frames, and frames 2612-3131 show frames 1263-1288, each for 20
frames. The step `replays` subtracts from each of these frames the grain of the frame that it shows (its source
frame), with the responses and the frame factor that the step `fit` found for that source frame. Nothing is fitted
on the replays. It checks the first frame of each held picture, 69 pictures, with the measures of the table above.

- **The right grain takes most of the fine detail away.** The median variance goes from 12.23 to 3.09, 75 % less.
  The 59 pictures whose source frame no fit used give the same (12.22 to 3.04).
- **A wrong grain adds to it.** With the grain of the next source frame and the same responses, the median variance
  is 19.93, larger than before in 69 of 69 pictures. With the grain of the replay frame's own number, which a
  cleaning by frame number would subtract, it is 19.86, larger in 69 of 69. The replay frames do not correlate with
  that grain (median 0.00; -0.04 to 0.06).
- **A part of the grain is left.** The correlation with the source frame's grain goes from -0.88 to -0.27 (median;
  after: -0.46 to 0.34), not to about 0 as in frames 0-1488. The grain shows more strongly in the replays than in
  their source frames, measured as the step `fit` measures the factor of a frame: 1.179 times in frames 2369-2583
  (median; 1.102 to 1.250) and 1.194 times in frames 2612-3131 (1.120 to 1.302). Why is not known. A possible
  cause, not tested: the video's compression kept more of the fine grain in a picture that is held still.
- **With that factor the rest goes too.** A variant multiplies the subtraction by the median ratio of the other
  replay, so that the factor comes from one replay and is tested on the other. In frames 2369-2583 (factor 1.194)
  the median variance goes from 12.04 to 2.54 (79 % less) and the correlation after is 0.05 (-0.08 to 0.47). In
  frames 2612-3131 (factor 1.179) it goes from 12.51 to 3.17 (75 % less), and the correlation after is -0.01 (-0.14
  to 0.44). The videos of this step do not use the variant.

All the numbers: `out/clean/replays_check.json`. The step writes `out/clean/cleaned_replays.mp4` and
`out/clean/comparison_replays.mp4` (frames 2369-3131, 32 s; the black frames between the two replays stay as they
are). They are not on this page.

## Corrected the same day

The method and the check above are the final version, after these five corrections.

- **A mask that left parts uncleaned.** The first version left 23 % of the picture uncleaned in every frame (Mick West
  saw it in frame 1006). Its mask was meant to cover the faint screen brackets. It was made from the average detail of
  the picture over the clip, so it also took the places where things often sit: the wing at the left, the cloud band
  at the top, the right edge, and a row of airliner places in the middle. Removed: the whole picture is cleaned now,
  the overlay lines included.
- **Fitting on every pixel** then weakened the fit, because of the edges of the wing, the airliner and the clouds.
  Hence the rule of flat pixels.
- **The check showed over-subtraction in the wide shot**: too much grain was subtracted there. Hence the factor for
  each frame (about 0.79 in frames 0-329).
- **FatPhil's compression test**, then a check of each channel, showed that moving pixels along the ramp
  over-corrected luma and Cr, hence the responses for each channel.
- **A review** found that the check used only the fit frames. It now also uses held-out frames.

## Limits

What this section lists: where the cleaning is still imperfect, and how much of the video it covers.

- What remains in flat sky is mostly the codec's block pattern, which no subtraction can remove.
- Rounding to whole 8-bit levels adds a little fine noise in luma and Cr, where the grain is under a level or two.
- The responses at the bright end rest on few flat pixels: of the fit's pixels, 0.8 % lie nearest the bin at
  position 112 and 0.15 % nearest the bin at 270 (two of the 9 positions where the response is measured).
- Frames 0-1488 and the two slow replays were done. The other frames after 1488 are black, or replays enlarged 1.36
  and 6 times, with the grain enlarged with the picture ([`METHOD.md`](METHOD.md#how-much-of-each-video-is-tested));
  those were not cleaned.
- In the slow replays a part of the grain is left ("The slow replays", above).
- No After Effects script is needed for the cleaning. The Python generator gives Add Grain's own numbers (normalized
  cross-correlation, NCC, 0.949-0.977 against After Effects renders, where 1 means the same up to brightness and
  contrast; [`EXPECTED.md`](EXPECTED.md), step 1). And the subtraction must be made per channel, with an amount that
  depends on each pixel's place on the ramp. A blend mode (After Effects' rule for how a layer combines with the layers
  below it) cannot do that. Tony Adams' card makes the grain plate in After Effects, if you want to see it there.

## Run it

You need what the [README](../README.md) needs (FFmpeg, and the packages of
[`requirements.txt`](../requirements.txt)), and matplotlib for the figures only (`python3 -m pip install matplotlib`).
From this folder:

```
python3 tools/clean_drone.py all        # about 4 minutes on a recent laptop: palette, fit, check, compression -> out/clean/
python3 tools/clean_drone.py clean      # about 3 minutes: the four videos
python3 tools/clean_drone.py replays    # about 4 minutes: the slow replays and their two videos
python3 tools/clean_drone.py figures    # the figures of this page
```

The steps one by one: `palette` (measures the ramp again from the video and compares it with
[`data/drone_palette_curve.csv`](../data/drone_palette_curve.csv)), `fit` (the responses and the factor of each frame,
`grain_fit.json`), `check` (the table above, `grain_check.json`), `compression` (FatPhil's test), `clean`
(`cleaned.mp4`, `cleaned_gray.mp4`, `grain.mp4`, `comparison_noise.mp4`), `replays` (the slow replays,
`replays_check.json`, `cleaned_replays.mp4`, `comparison_replays.mp4`), `figures`. Our numbers are in
[`EXPECTED.md`](EXPECTED.md). The tool gave the same numbers in a fresh Python environment made only from
`requirements.txt` (no SciPy is needed).

The videos on this page are these outputs. They are not stored in this repository, which would grow by 125 MB;
GitHub hosts the copies that play on this page, and the tool makes them again from `videos/drone.mp4`. Two are as the
tool writes them (H.264, quality setting CRF 16). The comparison video is 108 MB as written, above GitHub's limit of
100 MB for an uploaded video, so the copy on this page was encoded again:
`ffmpeg -i out/clean/comparison_noise.mp4 -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -movflags +faststart clean_comparison.mp4`
(73 MB). In four test frames that copy keeps 96-100 % of the fine detail of each panel (correlation with the tool's
output 0.85-0.99 in the top panels, 0.96-0.98 in the enlarged gray panels).

## Who did this

This page and [`tools/clean_drone.py`](../tools/clean_drone.py) were made on 30 November 2026 by Claude (Anthropic's AI
model, in the Claude Code tool), directed by Mick West, who asked for the grain to be subtracted from the video and
saw the uncleaned parts of the first version. Claude wrote the code, fitted the responses, ran the tests, made the
videos and figures, and wrote this page. FatPhil proposed the compression test, and Tony Adams published the After
Effects recipe of the grain. Two more Claude agents, in the role of readers new to the work, reviewed the page; their
points were corrected. No person outside the work has checked it. On 6 December 2026 a Claude agent added the slow
replays (the step `replays`).
