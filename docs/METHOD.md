# Method, controls and weak points

This page gives each test in full: what was measured, what was predicted, and which wrong settings served as controls.
For the idea of the rule (32 noise pictures, strips in a new order), read [`ALGORITHM.md`](ALGORITHM.md#in-plain-words),
"In plain words", first.

Terms. **Frame**: one image of a video file, counted from 0 in decode order. **Picture**: one new image of the
scene; the satellite video shows a new picture on every 4th frame (picture g = frames 4g to 4g+3). **NCC**:
normalized cross-correlation, 1 for a perfect linear match, 0 for none. **Noise phase**: the frame index mod 32 (the
remainder after dividing by 32), which selects one of the 32 noise pictures. **Key**: the column number of a 32-pixel
strip after the XOR rule; it sets the random numbers of that strip.

## Step 1: the generator against After Effects

This step checks the rebuilt generator against Add Grain itself, on clean After Effects renders, not on the YouTube
videos. A pass looks like this: in test A each of the 16 tested Random Seed 7 frames finds its predicted Random Seed 0
frame as its best match; in test B the prediction matches the render on frames that the fit did not use (NCC 0.90 or
more) and the control does not (0.10 or less). Test C is optional and reports its own result; it is not part of the
PASS. Our numbers are in [`EXPECTED.md`](EXPECTED.md), step 1.

- Test A needs no generator: a render with Random Seed 7 is compared with a render with Random Seed 0, frame by
  frame. The rule predicts that seed-7 frame k is seed-0 frame k XOR 7.
- Test B: raw noise from [`tools/addgrain_noise.py`](../tools/addgrain_noise.py) (3 channels), and one linear filter for each output channel (a
  7 x 7 window over the 3 raw channels: 147 values), fitted by least squares on frame 0. (Each output pixel is a
  weighted sum of the 3 raw values at the 7 x 7 = 49 pixels around it, so 49 x 3 = 147 weights. Least squares chooses
  the weights that fit best, as a line of best fit chooses its 2 values.) The filter stands in for the stages that
  were not read (blur, color). It is then held fixed and scored on other frames. Control: the same filter with the
  frame index of the next frame.
- Test C: the same filter on a render with Animation Speed 0.25: the rule predicts frame index floor(k / 4).

Step 2 of the README is the videos themselves: where the files come from ([`PROVENANCE.md`](PROVENANCE.md)) and the
stereo copy ([`STEREO.md`](STEREO.md)). This page goes on with step 3.

## Step 3: the drone video

The step in short: separate the grain from the scene, compute the grain that the generator would make for each possible
starting point (frame offset), and see which one fits. All 2,048 offsets were tried on one frame, and one stood out:
video frame + 36. That setting was then held fixed and tested on other frames, each time against wrong settings with
the same freedom.

**Measured noise.** The blue-difference (Cb) plane of the video (640 x 360), the picture area x 81-558 and y 5-354.
(Cb is the color channel of the video where the grain is clearest.) A band-pass (Gaussian 0.6 px minus Gaussian
2.5 px): a filter that keeps the fine grain and removes larger shapes of the scene. The mean over frames 0-1488 is
subtracted: the scene moves and the noise changes, but the screen overlay stays, so this removes the overlay and the
fixed part. Pixels where that mean is large (the overlay) are set to 0.

**Prediction.** Raw noise for frame index = frame + offset, Random Seed 0, on a layer of 1920 x 1080 grain pixels
whose origin is the frame origin, at 2/3 size: one Cb pixel is 3 x 3 grain pixels. (At 2/3 size the layer covers the
1280 x 720 video. The Cb plane has 640 x 360 pixels, so each Cb pixel covers 1920 / 640 = 3 grain pixels across and
1080 / 360 = 3 down.) Each raw channel is blurred, area averaged to the Cb grid and band-passed like the video.

**Search** (one frame, all offsets). For each offset, three channel weights are fitted by least squares (and the best
of 9 shifts of one pixel). Every wrong offset gets the same freedom, so the other 2,047 offsets are the controls.
The measure is how far the best offset stands above the rest, not a probability. For example, on frame 994 offset 36
scores 0.123 and the best of the other 2,047 offsets scores 0.031 ([`README.md`](../README.md#how-strong-is-this)).

**Scan** (many frames, one offset). One filter (5 x 5 window x 3 channels = 75 values) is fitted on frames 994 and
1026 and then held fixed. Frames with the same noise phase as these two are left out. Each held-out frame is scored
at the offset and at five wrong offsets: -1, +1 (neighbor pictures), -32, +32 and +64 (the same picture with the
strips in another order, so these test the strip placement). Then: Random Seed values other than 0, the layer moved
by up to 64 grain pixels, and frames 1193-1198, where the layer jumps.

## Step 4: the satellite video

The step in short: the same idea as step 3, for the satellite video. One thing is different: here the grain moves with
the airliner, not with the frame. The step separates the grain from the scene in the stretches where the background
photo stands still. It predicts the grain of one strip for each of the 2,048 possible keys and finds the key that
fits. Then it predicts the keys of four later blocks from the XOR rule, with nothing fitted, and tests each against
200 random keys. Last, a control fixes the grain to the frame instead.

- **The key that fits:** key 29 scores 0.480; the best of the other 2,047 keys scores 0.074.
- **The predicted keys:** each beats all 200 random keys, in 24 of 24 tests
  ([`README.md`](../README.md#how-strong-is-this)).
- **Grain fixed to the frame:** the best key scores only 0.094, at the level of chance, against 0.480 for the moving
  layer.

Think of the grain as printed on a clear sheet. If the sheet were fixed to the screen, the grain would stay in place
while the airliner moves. In the tested pictures of this video, the sheet slides along with the airliner, while the
background photo stands still.

**Details:**

**Measured noise.** The 2D copy ([`videos/satellite_2d.mp4`](../videos/satellite_2d.mp4), 1280 x 720), the closest copy of the upload that is
available, at the first frame of each picture. The stereo copy's left eye is the same picture squeezed 2:1 across
([`docs/STEREO.md`](STEREO.md)); `--view eye` repeats every test on it as a check. All geometry values below are in left-eye pixels
(640 across); on the 2D copy x coordinates are doubled, and so is the band-pass width across. The background
photo stands still in 9 stretches ("holds"). In each hold the temporal median is subtracted: for each pixel, the median
of its values over the pictures of the hold. The background does not change during a hold, so this removes the
background and leaves the noise and the moving airliner. A band-pass (Gaussian 1 px minus Gaussian 6 px) keeps the
fine grain.

**Inputs from the earlier pattern analysis** (measured before the generator was known, and used here as given):

- the hold ranges (six of their starts corrected on 2026-11-29, GitHub issue 1: the first picture still had the end of
  a camera pan);
- the noise layer moves with the airliner ([`data/satellite_airliner_track.csv`](../data/satellite_airliner_track.csv));
- the strips are 39.8 left-eye pixels wide with edges at airliner x + 21 + 39.8 c (c is the number of the strip,
  counted from the airliner);
- blocks of 32 pictures start at picture 31.

A patch is the inner 24 pixels of one strip, rows 30-689, with the rows near the airliner left out.

**Prediction.** The raw noise of one 32-pixel column with key K at noise phase (g + 1) mod 32, Random Seed 0;
Add Grain's default filter ([`data/addgrain_default_filter.json`](../data/addgrain_default_filter.json)); luma (0.299 R + 0.587 G + 0.114 B); resampled to
eye pixels (39.8 / 32 across, sv pixels down for each grain row); band-passed like the video. (Luma is the brightness;
sv is the vertical scale.)

**Search** (one strip, 9 pictures of one block, all 2,048 keys). The pictures are shifted against each other by the
airliner track. Free values: the key, the vertical scale sv (2.05 or 2.49) and one vertical offset common to all 9
pictures. Every wrong key is a control.

**Hold-out.** The XOR rule gives the key of strip c in block b as (A + c) XOR (H0 + b). Here b counts the blocks of
32 pictures from the fitted block 0, and A and H0 are two fixed numbers. H0 is chosen on five other strips of block 0
(the fitted block); A follows from the found key. Then the keys of blocks 1-4 are predicted with nothing fitted, at
the fixed geometry (each score the best of 5 vertical positions within 2 pixels), and each is scored against 200
random keys at the same geometry with the same freedom. Example: the search found key 29 for strip c = -3 (the third
strip to the left of the airliner). With H0 = 0, A = 32, because (32 - 3) XOR 0 = 29. For that strip the rule then
predicts key 29 XOR 1 = 28 in block 1, 29 XOR 2 = 31 in block 2, 29 XOR 3 = 30 in block 3 and 29 XOR 4 = 25 in block 4.

**Frame-fixed control** (`--layer frame`). This control tests the plain alternative: grain that stays fixed to the
frame. If the grain were laid over the finished picture, this layer would fit as well as the moving one. Result: the
best key over all ten positions scores 0.094 (at each position the best is 0.070-0.094 and the median 0.047), against
0.480 for the moving layer.

- How it works: the same search, but the grain layer stays fixed to the frame at the airliner's place in the first
  picture, with its sideways position scanned in ten steps across one strip width (all 2,048 keys, both scales, every
  vertical offset at each step).
- Keys 29-31 rise a little (0.077-0.094) because the fixed layer matches the moving one in the first picture and
  drifts away from it as the airliner moves.
- The search and the hold-out already test that the grain moves with the airliner. Over pictures 13-29 the airliner
  moves 73 px across (about two strips) and 125 px down. So a grain fixed to the frame would give each picture another
  key and other rows, and no single key could fit all nine. The hold-out then works in holds where the airliner moves
  244-337 px. This control shows the same thing directly.

## What was fitted, and where each value came from

Every test has values that were chosen or fitted on the same video. The controls get the same values, so they cannot
make a wrong setting look right, but a reader should know them. The reason: the wrong settings get the same values
and the same freedom. If these values alone could make a setting score high, the wrong settings would score high as
well. What decides is the gap between the right setting and the wrong ones.

Two terms in the table: the satellite vertical offset (2074) is in left-eye pixels, like all satellite geometry values
(step 4). H0 is the fixed number that the XOR rule of step 4 adds to the block number.

| Value | Where it came from |
|---|---|
| The generator (seeding, `ran2`, the Gaussian) | Read in the plug-in code; tested on After Effects renders. Nothing fitted on the videos |
| Random Seed 0 | Add Grain's default. Tested: seeds 1, 2, 3, 7, 16, 32, 64 and 99 score at chance on the drone video (the second check tried all of 1-99) |
| Drone frame offset + 36 | Searched over all 2,048 values on frame 994; then held fixed for every other frame |
| Drone layer 1920 x 1080 at 2/3, origin at the frame origin | The 2/3 scale from the strip width measured on the video (21.33 px = 32 x 2/3); size and origin assumed, then scanned (shifts of up to 64 grain px) |
| Drone filter (5 x 5 x 3 = 75 values) and blur (0.8 or 1.2 grain px) | Fitted on frames 994 and 1026 (scan), or anew for each offset (search, 3 values); held fixed for the test frames |
| Satellite strip width 39.8 px, edge at airliner x + 21, block start at picture 31, the holds | The earlier pattern analysis, measured on the video before the generator was known |
| Satellite airliner track | Measured on the video (earlier analysis); a second, separate measurement agreed to 1.2 px (median) |
| Satellite key 29, vertical scale 2.05, vertical offset 2074 | Searched on 9 pictures of block 0 (2,048 keys x 2 scales x every offset) |
| Satellite H0 = 0 (so frame number = picture + 1) | Chosen on five other strips of block 0; then blocks 1-4 are predicted with nothing fitted |
| Add Grain's blur and color stage | One linear filter fitted on frame 0 of our own render ([`data/addgrain_default_filter.json`](../data/addgrain_default_filter.json)), not on the videos |

## How much of each video is tested

| Video | Tested | Not tested |
|---|---|---|
| Drone | Frames 0-1488 (1,489 of 3,282 frames): the first section, at normal speed | Frames 1489-3281: replays of parts of frames 0-1488, and black frames (below) |
| Satellite | Pictures 13-158 here, and to picture 203 in a second check (of pictures 0-410; the video's content ends at frame 1641) | Pictures after 203: the strips change width and angle; the right eye (the same picture again) |

**What the drone video holds after frame 1488.** Replays of parts of frames 0-1488, and black frames. We found no new
footage there. [`tools/replays.py`](../tools/replays.py) checks samples of each part (about a minute):

- frames 1489-1505, 2584-2611 and 3132-3281 (195 frames): black, with luma 0 in the whole picture;
- frames 1506-1628: the first part again, enlarged 1.36 times, at 0.4 times its speed (frame 1510 shows frame 400,
  and frame 1610 shows frame 440);
- frames 1646-2368: close-ups, parts of frames 0-1488 enlarged 6 times (the six that the tool checks show frames
  430-919). Frames 1629-1645, between the two, are not checked;
- frames 2369-2583: frames 1242-1284 again at their own size, each held for 5 frames;
- frames 2612-3131: frames 1263-1288 again at their own size, each held for 20 frames.

The replays carry the grain of the frames that they copy, enlarged with the picture or held with it. Each checked
frame matches its source frame best, and its neighbor frames (which share the scene but not the grain) much less: the
held pictures at NCC 0.882-0.981 (the source frames one before and one after: -0.169 to 0.588), the 1.36 x replay at
0.959-0.967 (the source frames around it: 0.519-0.829), and the close-ups at 0.942-0.991 (0.061-0.851). So Add
Grain's noise for the frame numbers 1489-3281 is not in those frames, and the tests do not use them. The slow
replays were cleaned with the grain of their source frames ([`CLEAN.md`](CLEAN.md#the-slow-replays)). With nothing
fitted on the replays, that grain takes 75 % of the variance of the fine detail away. The grain of the replay frame's
own number, or of the next source frame, makes it larger in 69 of 69 held pictures.

Events that are measured but not explained: at drone frames 1195 and 1196 the grain layer sits 160 pixels to one side
of its place (to the right, then to the left), for one frame each; frames 1193, 1194, 1197 and 1198 score lower
(0.047-0.080) than the median frame (0.167).

## Weak points

What this section shows: the limits of the tests above, so that a reader can judge them. Items 1, 2 and 7 say what
the tests cannot tell (the later stages, the exact layer, the program). Items 3, 4 and 8 say which inputs and which
parts of the videos the tests rest on. Items 5 and 6 say how to read the counts and the scores. Item 9 lists numbers
that the tools of this repository do not repeat.

1. **The later stages are fitted, not read.** Only the random numbers come from the code. The filters have 3 to 243
   values for each output channel; they cannot make random numbers match, but they set how high a match can score.
   The controls use the same filters, or get the same freedom to fit them.
2. **The geometry is an effective geometry.** "1920 x 1080 at 2/3, origin at the frame origin" and "frame + 36" give
   the measured noise, but they are not unique: adding 2,048 to both the x coordinate and the frame index gives the
   same tile seeds. (The x coordinate and the frame index enter the seed partly through the same binary digits, so a
   change of one can be undone by a matching change of the other; see [`ALGORITHM.md`](ALGORITHM.md), "Why this gives
   the loop seen in the videos".) The size of the layer outside the picture cannot be seen.
3. **The satellite inputs come from earlier work.** The holds, the strip width and edge, the block start and the
   airliner track were measured by the earlier pattern analysis. A second reading measured the track again (median
   difference 1.2 pixels) and fitted the scales again (1.250 and 2.070 against 39.8/32 = 1.244 and 2.05).
4. **The satellite model holds only for a part of the video.** With the geometry held fixed it predicts sampled
   pictures through 203 and fails later (4 of 41 strips on pictures 229-325). The earlier pattern analysis saw the
   strips grow and turn there; no model of that change is fitted, so the cause is not shown. That part, and the right
   eye, are not tested.
5. **Counts are not independent trials.** Strips of one picture share a noise phase, and pictures 32 apart reuse
   the same random numbers in another order. Read "beats all controls in n of m" as a count, not as a probability.
   For example, the 206 drone frames of the scan show only 31 different noise pictures
   ([`README.md`](../README.md#how-strong-is-this) gives the odds both ways).
6. **The search margins are the evidence.** A best value among 2,048 candidates always exists; what counts is its
   distance from the second best and from the spread of the rest.
7. **The source route is open.** A pre-rendered grain plate made with this generator, or another program that
   contains it, gives the same numbers. (A grain plate is a video of grain alone, made in advance and laid over the
   picture later.)
8. **Our copies.** The tests use the YouTube streams as archived in 2014 and 2019 ([`docs/PROVENANCE.md`](PROVENANCE.md)). The drone
   copy is a 2016 re-encode by YouTube, not the first stream. The Vimeo compilation of August 2014 (a separate encode)
   has not been tested with these tools.
9. **Not reproducible from this repository.** Some numbers in [`docs/PASTE.md`](PASTE.md) and [`docs/STEREO.md`](STEREO.md) come from the
   earlier analysis (the RMS of the copied airliner, the H.264 block test, the unrelated converted video), and the
   second implementation's pixel tests (pictures 162-203, its joint seed search) are not included. They are labeled
   where they appear.
