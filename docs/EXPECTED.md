# Expected results

Our numbers for each step, from runs of the tools in this repository on 28 November 2026 (Python 3.11, NumPy 2,
OpenCV 5, FFmpeg 7, macOS arm64). If you want to work blind, read this only after your own run. Small differences in
the last digit can come from other library versions; a different ranking or a different key is a real difference.

## Step 1: the generator

| Check | Result |
|---|---|
| `addgrain_noise.py --selftest` | passed; raw noise mean 0.0010, standard deviation 0.9998 |
| [`crosscheck_c.py`](../tools/crosscheck_c.py) | 12,000 tiles; largest difference between the Python and the C implementation 1.6e-5; 0 tiles differ by more than 0.001 |
| [`check_render.py`](../tools/check_render.py), Test A | 16 of 16 seed-7 frames k match seed-0 frame k XOR 7, NCC 1.000 |
| Test B, fit on frame 0 | NCC R 0.963, G 0.977, B 0.953 |
| Test B, held-out frames 1, 7, 31, 32, 33, 47 | R 0.962-0.964, G 0.976-0.977, B 0.949-0.952; control (frame index + 1): \|NCC\| at most 0.033 |
| Test C (our render with Animation Speed 0.25, not included) | frame k = frame index floor(k / 4): NCC 0.976-0.977 at frames 1-159; frame index k: \|NCC\| at most 0.021 |

## Step 2: the videos

| Check | Result |
|---|---|
| [`check_provenance.py`](../tools/check_provenance.py) | all three files: the archive's index digest equals the file's SHA-1, and a full download has the same SHA-256 ([`docs/PROVENANCE.md`](PROVENANCE.md)) |
| [`stereo_check.py`](../tools/stereo_check.py) (frames 80, 320, 1000, 1400) | 2D frame f = stereo frame f (NCC 0.978-0.992; other pictures 0.449-0.964); left eye = 2D squeezed 2:1, shift 0.00 px; right eye = 2D shifted sideways: one shift fits each of 64 bands of 40 rows, median NCC 0.968 (0.421 with no shift), shift +6.40 to +6.55 px at the top, +2.65 to +3.40 px at the bottom; both eyes lit only in columns 25-614 |

## Step 3: the drone video

**Search** (frame 994, offsets 0-2047): offset **36**, NCC 0.123. Second best: offset 1841, 0.031. All 2,048 offsets:
median 0.016, standard deviation 0.005.

**Scan** (`--step 7`): 206 held-out frames in 31 noise phases (the fit phase left out). Offset 36 above all five controls
in **206 of 206** frames; median NCC 0.167 (0.027-0.394).

| Control offset | Median NCC | Largest NCC |
|---|---:|---:|
| 35 | 0.017 | 0.054 |
| 37 | 0.008 | 0.046 |
| 4 | -0.011 | 0.018 |
| 68 | -0.012 | 0.017 |
| 100 | 0.000 | 0.028 |

- Random Seed (mean over frames 578, 960, 1300): 0 gives 0.370; 1, 2, 3, 7, 16, 32, 64 and 99 give -0.033 to 0.004.
- Layer shift in x and in y: 0.370 at 0, 0.338-0.361 at 3 grain pixels, 0.270-0.312 at 6, at most 0.037 at 16 or 64.
- Frames 1193-1198 at the nominal place: 1193, 1194, 1197, 1198 give 0.047-0.080; 1195 and 1196 give about 0. Frame
  1195 gives 0.066 with the layer moved +160 video pixels, frame 1196 gives 0.057 with it moved -160.
- With `--step 16` (the first run, two noise phases): 94 of 94, median 0.167 (0.029-0.460).

**Other settings** (options added on 6 December 2026; [`RESPONSES.md`](RESPONSES.md), entry 4, has the tables):

- `search --frame 100,200,...,1400` (every 100th frame, rows 100-200): offset 36 first in 12 of 14 frames; rank 3 in
  frame 500 and rank 1,859 in frame 1100, where the airliner is in those rows. With `--rows auto`: first in **14 of
  14**, offset 36 at 0.058-0.163, the best other offset 0.029-0.035.
- `scan --fit 300,332` and `scan --fit 1300,1332`: 206 of 206, median 0.166 (in-sample fit 0.218 and 0.358).
- `--plane Y scan`: 200 of 206, median 0.050; `--plane Cr scan`: 199 of 206, median 0.089. `--band 0:2.5 scan`: 206
  of 206, median 0.135; `--band 0:6 scan`: 206 of 206, median 0.245.
- `scan --offset 37`, `100`, `1000` (the filter fitted at a wrong offset): in-sample fit 0.024, 0.018, 0.021;
  held-out median 0.007, -0.001, -0.000; above all five controls in 0, 28 and 31 of 206 (at 37, the control offset 36
  has median 0.127).
- `--plane Cr search --rows auto` on 8 frames: offset 36 first in 8 of 8 (0.039-0.070); `--plane Y`: 7 of 8 (frame
  900: rank 138). `--grain-px 2` and `--grain-px 4` (frames 994 and 700): offset 36 first in 0 of 2, the best offset
  0.030-0.039.

**Frames 1083 and 1132** ([`paste_check.py`](../tools/paste_check.py), [`docs/PASTE.md`](PASTE.md); NCC by distance from the airliner outline in frame
1083):

| Distance (px) | Own grain (1119) | Frame 1132's grain, pasted (1168) | Controls 1167, 1169, 1232 | Frame 1084, own | Frame 1132, own |
|---|---:|---:|---:|---:|---:|
| 0-40 | 0.007 | 0.024 | -0.050 to -0.001 | 0.017 | 0.012 |
| 40-80 | 0.018 | 0.151 | 0.014 to 0.025 | 0.149 | 0.122 |
| 80-110 | 0.037 | 0.222 | -0.007 to 0.016 | 0.230 | 0.206 |
| 110-150 | 0.227 | 0.100 | -0.044 to -0.023 | 0.336 | 0.366 |
| 150-250 | 0.321 | 0.035 | -0.011 to 0.000 | 0.368 | 0.366 |
| beyond 250 | 0.322 | -0.023 | -0.028 to -0.005 | 0.245 | 0.319 |

**The strip test, with no generator** ([`strip_swap.py`](../tools/strip_swap.py); [`RESPONSES.md`](RESPONSES.md),
entry 3, and [`STRIP_TEST.md`](STRIP_TEST.md); added on 4 December 2026, from runs of that day with FFmpeg 7.1,
NumPy 2 and OpenCV 5.1):

- The known Add Grain render (`--render`; 16 frame pairs 32 apart, six strips, three channels): XOR 1 gives **+0.974**
  (+0.962 to +0.983), the same strip +0.002. XOR 1 at 31, 33 and 16 frames apart: -0.003, -0.002 and -0.004.
  With the picture taken out in time as for a video (4 frames on each side, which leaves 8 frame pairs): +0.974 at 32
  frames; -0.139 and -0.140 at 31 and 33 frames, where the arithmetic of the residual gives -0.135; -0.145 and -0.146
  at 30 and 34 (-0.149); -0.174 and -0.176 at 28 and 36 (-0.176); -0.003 at 16 (0.000).
- The drone video (no argument; frames 0-1488, the Cb plane, strips of 21.33 video pixels; 1,441 frame pairs 32
  apart). The mean correlation over the strips, then over the frame pairs:

  | Strip of the later frame | 32 frames apart | 31 apart | 33 apart | 16 apart | 48 apart |
  |---|---:|---:|---:|---:|---:|
  | The same strip | +0.050 | -0.009 | -0.006 | +0.016 | -0.001 |
  | XOR 1 | +0.183 | -0.006 | -0.002 | +0.012 | -0.002 |
  | The mask of the rule (frame index = frame + 36) | **+0.335** | -0.006 | -0.003 | +0.007 | -0.001 |

  The rule's mask is the best of the six masks 1 to 63 in 91.9 % of the frame pairs (13.6 % and 14.8 % at 31 and
  33 frames, 15.0 % and 14.7 % at 16 and 48). In 43 of 46 blocks of 32 frames, the mask that is most often the best is the rule's. Of all 2,048
  offsets the best is **36** (+0.335); then 1060 (+0.328), 37 (+0.327) and 35 (+0.326); the median is +0.122.
  Offset 1060 gives another mask than 36 in one block only (frames 956-987). There it has no value, and the mask
  of 36 gives +0.646. Offsets 37 and 35 give another mask than 36 in 45 frame pairs each; in those pairs the mask
  of 36 is the higher one in 41 and 43.
- The drone video, frames 64 apart (`--lag 64`; 1,409 frame pairs). The rule's masks are then 2, 6, 14, 30 and 62.
  The mean at the rule's mask is **+0.379**; at 63 and 65 frames it is +0.001 and -0.003, and at 48 and 80 frames
  -0.001 and +0.009. The rule's mask is the
  best of the five in 94.1 % of the frame pairs (18.2 % and 18.0 % at 63 and 65 frames), and in 44 of 45 blocks. Of
  all 2,048 offsets the best is 36 (+0.379); then 37 (+0.374) and 35 (+0.373).
- Other forms of the test on the drone video, 21 other videos and the two control videos of an audit:
  [`../data/strip_test.tsv`](../data/strip_test.tsv). The other videos are not in this repository. The drone video
  at other frame distances: [`../data/strip_test_distances.tsv`](../data/strip_test_distances.tsv).

## Step 4: the satellite video

**Search** (strip -3, pictures 13-29, all 2,048 keys):

| Copy | Best key | NCC | Second best | Median, all keys |
|---|---|---:|---:|---:|
| 2D copy (default) | **29** (sv 2.05, offset 2074) | 0.480 | 0.074 (key 1542) | 0.046 |
| Left eye (`--view eye`) | **29** (sv 2.05, offset 2074) | 0.456 | 0.067 (key 1542) | 0.046 |

**Hold-out**: H0 = 0, A = 32, so frame index = picture + 1 in block 0. Blocks 1-4, nothing fitted, 200 distinct random
keys for each test:

| Copy | Tests | Predicted key above all 200 random keys | NCC of the predicted keys | Best random key in each test |
|---|---:|---:|---:|---:|
| 2D copy | 24 | **24** | 0.088-0.460 | 0.029-0.057 |
| Left eye | 24 | **24** | 0.093-0.410 | 0.031-0.055 |

**Frame-fixed control** (`--layer frame --x-shift X search`, X = 0, 4, ..., 36): the best key at each position scores
0.070-0.094 (median of all keys 0.047 at every position); the best over all positions is key 30 at X = 32, 0.094.

With the hold starts corrected in issue 1 (2026-11-29). Before that correction, block 3 used a picture with the end of a
camera pan, and the values were 0.085-0.460 (2D copy) and 0.073-0.410 (left eye); for example block 3, strip -2 scored
0.085 and now scores 0.330.

In block 0 several H0 values give the same keys, so they tie exactly; the first (0) is taken. The hold-out blocks then
test that choice.

## The drone test on other videos

[`tools/test_other_video.py`](../tools/test_other_video.py) (about 5 minutes for each frame). Since 6 December 2026
`bash tools/run.sh other [VIDEO ...]` runs it on the drone video and on each video given (by default every file in
`videos/other/`), and [`tools/compare_expected.py`](../tools/compare_expected.py) grades each output: the drone must
give offset 36 at 0.116 (within 0.010) with the next best at most 0.045; any other video must give no match, offset
36 not first and the best offset below 0.06. Before that date the tool was not in `tools/run.sh`
([`RESPONSES.md`](RESPONSES.md), entry 4).

- `--drone` (the drone video as it is, frame 994): offset **36**, NCC 0.123, next best 0.031, the same as the search
  of step 3.
- `videos/drone.mp4` as VIDEO (scaled to 1280x720 and encoded again, as every other video is): offset **36**, NCC 0.116,
  next best 0.034.
- Our results on 21 other videos are in [`../data/other_videos.tsv`](../data/other_videos.tsv): best 0.022-0.040, at a
  different offset in each video, with the next best within 0.008. The other videos are not in this repository, so
  those rows can be repeated only with copies of the videos from their sources (the table gives each copy's SHA-256).
- `--plant` (the drone's own generated grain added at the drone's level after the encoding; 30 November 2026):
  offset 36 first in 21 of 21 other videos, NCC 0.039 to 0.974; at half the level (`--plant 0.5`) first in 19 of 21
  (lost in the Bradshaw and 50nFit videos, ranks 591 and 197). The drone itself: nothing planted 0.116, a second copy
  of its grain 0.228. [`../data/other_videos_power.tsv`](../data/other_videos_power.tsv).

## The two videos against each other ([`docs/SHARED.md`](SHARED.md))

[`tools/shared_noise.py`](../tools/shared_noise.py) `all` (`bash tools/run.sh shared`; 30 November 2026, OpenCV 5.1.0,
6 worker processes, about 35 minutes; each step gave the analysis's own numbers exactly):

| Step | Our result |
|---|---|
| `search` | 280 pictures tested; threshold (the largest excess of a frame that cannot match) 0.168; **192 found**: 11, 36, 24, 36, 7, 50, 4, 20 and 4 in the nine still views |
| `pairs` | 192 pairs, pictures 39-407; drone frame g - 35 against satellite picture g: median **+0.805** (+0.461 to +0.902); the best of the drone frames within 5 frames in **192 of 192**, lead smallest 0.266, median 0.673; against the generator's prediction: drone +0.877, satellite +0.857; against index + 40 (384 values): median +0.002, 95 % between -0.237 and +0.200; the place against the airliner's motion, by view (slope -1: the layer moves with the airliner): -0.85, -1.04, -0.99, -1.02, -1.02, -1.04 in views 0-51 to 213-276, rest 0.5-2.1 Cb px |
| `free` | the 192 found: g - 35 first in **186**, a frame with its noise image (g - 35 + 512) first in the other 6 (pictures 39, 63, 231, 288, 291, 402), g - 35 in the first 10 in 192; the 126 not found: g - 35 first in 40, its noise image first in 42 more, in the first 10 in 62; all other frames: median 0.259, largest 0.623 |
| `index` | index g + 1 the best in **14 of 15** pictures (0.544-0.814; the next index of the same noise image 0.387-0.672; other noise images 0.293-0.374); picture 320: best -320 at 0.384, against 0.333 for other noise images |
| `index --pictures notfound` (optional, about an hour) | the 126 pictures that `search` did not find: index g + 1 the best of the 41 indices of its noise image in **109** (about 3 if each index were equally likely), and in 102 of them at least 0.05 above every index with another noise image; by view: 44 of 44 in the other seven views, 31 of 40 in 284-327, 34 of 42 in 364-409 |
| `late` | the drone noise where the satellite noise lands, fit to the generator: late views 0.301-0.691, three early pictures 0.768-0.856, pictures 230 and 232 0.545-0.577, the relatives' places 0.792-0.887; brightness change over 17 frames (SD): late views 0.55-1.77, elsewhere 0.36-0.48 |

## The grain taken out of the drone video ([`docs/CLEAN.md`](CLEAN.md))

`python3 tools/clean_drone.py all` (not part of `tools/run.sh` or the comparison):

| Step | Result |
|---|---|
| `palette` | the curve rebuilt from the video against `data/drone_palette_curve.csv`: 149 luma levels, largest difference 1.0 level of U or V, 0 above 1 (PASS) |
| `fit` | 213 frames; correlation of the fine detail with the grain, per frame: median -0.84 (-0.94 to -0.40); response at positions 46 / 62 / 83 (8-bit levels per grain unit): luma -9.7 / -8.2 / -6.7, Cb -83.8 / -67.5 / -64.4, Cr +24.4 / +18.0 / +17.0; scale of the grain: frames 0-329 0.79, 330-449 1.01, 450-1488 1.03 |
| `check` | held-out frames (every 7th from 3, 213): correlation with the grain, median -0.84 before, 0.01 after (after: -0.25 to 0.11); variance of the fine detail, median 10.13 before, 3.14 after (69 % of the variance, 44 % of the RMS removed). Fit frames (every 7th from 0, 213): -0.84 before, 0.00 after (-0.25 to 0.10); 10.00 before, 3.11 after |
| `compression` | smaller than the frame / smaller than both wrong grains, of 6 frames: Cb JPEG95 6/6, JPEG90 6/6, low DCT bands 6/6; Cb PNG, WebP, mid and high bands 0/6; Cr: 0/6 smaller with every measure, smaller than both wrong grains 6/6 except the high band (1/6); luma 0/6 smaller, smaller than both wrong grains JPEG90 6/6, low bands 6/6, JPEG95 5/6, PNG and WebP 3/6 |
| `figures` | palette slope against the measured response, positions 45-85: luma 1.47, Cb 0.94, Cr 1.39 |
| `replays` (`python3 tools/clean_drone.py replays`, after `fit`) | 69 held pictures of the slow replays: variance of the fine detail, median 12.23 before, 3.09 after (75 % removed); correlation with the source frame's grain, median -0.88 before, -0.27 after (-0.46 to 0.34); controls, variance median: the next source frame's grain 19.93, the grain of the replay frame's own number 19.86, each larger than before in 69 of 69; the grain against the source frame: 1.179 times as strong in frames 2369-2583, 1.194 in 2612-3131; variant with the other replay's ratio: correlation after, median 0.05 and -0.01 |

## A second, separate implementation

A second agent wrote its own generator (the C file in [`tools/reference_c/`](../tools/reference_c/)) and its own pixel tests from a separate
reading of the plug-in, with knowledge of the claimed result. Only its C generator is in this repository; its pixel
tests are not, so the numbers below cannot be repeated with these tools. With other crops, filters and controls:

- Render: one 7 x 7 filter fitted on frame 0, seven other frames: median NCC R 0.957, G 0.971, B 0.945; wrong frames
  below 0.036.
- Drone: offset +36 first among 2,048 on frame 961 (0.191, next 0.058). A joint search over 100 Random Seeds and 2,048
  offsets on frames 987-988 chose seed 0 and +36. A frozen filter beat all five controls on 48 of 49 frames in 30 noise
  phases (median 0.378); the miss was jump frame 1196, which fits with the layer moved -160 pixels.
- Satellite (left eye, its own track and geometry): key 29 and phase 22 first among 2,560 on picture 21 (0.628, next
  0.253). With the geometry held fixed, the prediction beat all wrong keys on 73 of 76 strips through picture 158 and
  on 35 of 36 strips from pictures 162-203, and on only 4 of 41 strips from pictures 229-325, where the layer changes.
