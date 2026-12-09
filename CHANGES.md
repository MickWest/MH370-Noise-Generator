# Changes after challenges and reviews

Each entry: the date, what prompted the change, and what changed. Withdrawn or corrected claims stay listed here. See
[`CONTRIBUTING.md`](CONTRIBUTING.md) for how to raise a challenge.

## 2026-12-08: how the 2014 plug-in was compared with the 2026 plug-in

- **Why.** A question from the owner of this repository: how was it checked that the Add Grain generator of 2014 is
  the same as that of 2026? The pages said so in a few sentences. The 2014 build had been read once, and its
  addresses were not given.
- **Found.** A second, separate reading put the 2014 plug-in (x86_64) beside the x86_64 part of the 2026 plug-in. The
  `ran2` constants, the uniform and Gaussian steps, the seed setup, the tile seed, the frame XOR and the parameter
  numbers are the same. One difference was not known before: the 2014 Gaussian calls `log` (64-bit), and the 2025
  and 2026 builds call `logf` (32-bit). With the arithmetic of each build repeated in numpy, 11.5 % of the values
  differ, by at most 2 units in the last place of a 32-bit number (2.38 x 10^-7); the draws and their order do not
  change. Two more differences are in branches that this work never reaches (a tile seed of 0, and the seed -2^31).
  A line of `docs/ALGORITHM.md` was wrong: the "| 1" in the tile seed does not keep the seed from 0 when S is odd.
  The seeds of this work are still never 0, because S is far too small. A separate check by another AI agent, with
  `otool` and the two new tools, found no wrong claim in the new section and four imprecise details, now fixed: the
  2026 render runs the copy that splits the rows over threads (the table had given the single-thread copy first),
  the wording of the uniform constant, the end of the 2026 frame range, and the 2025 parameter line of the tool. It
  also noted that the code cuts the frame index toward zero; step 1 of the rule now says so.
- **Answered.** A post on X of 9 December 2026 asked whether Add Grain makes a random pattern or a repeating one, and
  about older versions. [`docs/RESPONSES.md`](docs/RESPONSES.md), entry 5, answers it: both (a fixed recipe that
  repeats), the Noise effect, the 2014 comparison with its one difference and its limits, and the render that would
  settle it.
- **Changed.** [`docs/ALGORITHM.md`](docs/ALGORITHM.md) has a new section, "How the 2014 build was compared with the
  2026 build": the method, a table of what is the same with its addresses in both builds, the differences and their
  size, what was not checked, and the commands to repeat it. Its table of addresses has a 2014 row, and the line on
  tile seeds of 0 is corrected. New tools: [`tools/plugin_facts.py`](tools/plugin_facts.py) lists the facts of the
  recipe in a reader's own copy of the plug-in (macOS), for one build or side by side, and
  [`tools/log_precision.py`](tools/log_precision.py) measures the size of the difference. [`README.md`](README.md),
  [`docs/VERIFY.md`](docs/VERIFY.md) (G6 and task 1) and [`docs/SOURCES.md`](docs/SOURCES.md) point to the new
  section.

## 2026-12-06: the settings of the drone test, after a post on X

- **Why.** A post on X listed the settings of the drone test: `tools/run.sh` did not run the test on other videos and
  nothing graded it; the search used one frame (994), and the scan fitted its 75 values on two fixed frames; the test
  used one color plane (Cb), one band-pass, the scale 2/3 and frames 0-1488.
  [`docs/RESPONSES.md`](docs/RESPONSES.md), entry 4, answers each point.
- **Found.** The post was right that the tools could not change most of these settings, and that nothing graded the
  other videos. The search read crop rows 100-200, fixed in the code. On 14 frames (every 100th) with those rows,
  offset 36 is first in 12, by a small lead in 4 (0.002 to 0.005), and it loses in 2 (frames 500 and 1100); in each
  of the weak frames the airliner is in those rows. In the emptiest 100 rows of the same frames, offset 36 is first
  in 14 of 14 (0.058 to 0.163; the best other offset 0.029 to 0.035). The scan gives 206 of 206 with other fit frames
  (median 0.166) and with other band-passes (0.135 and 0.245), and 200 and 199 of 206 in brightness and Cr (0.050 and
  0.089). Fitted at a wrong offset (37, 100, 1000), the 75 values fit their two frames near the level of chance
  (0.018 to 0.024) and score about 0 on the other frames (medians -0.001 to 0.007). At a wrong layer scale no offset
  stands out. On our copies of the 21 other videos the graded step gives no match in 21 of 21, each the same as its
  row of `data/other_videos.tsv`, and the drone video through the same scaling keeps offset 36 (0.116).
- **Changed.** [`tools/drone_test.py`](tools/drone_test.py) has an option for each setting: `search --frame` (a
  list), `--workers` and `--rows` (`a:b` or `auto`), `scan --fit`, and `--plane`, `--band` and `--grain-px` for both
  modes. With no option it computes what it computed before: the search on frame 994 gives the same 2,048 values, and
  the scan the published numbers. A search on several frames prints the rows that it read and their residual SD.
  `bash tools/run.sh other [VIDEO ...]` runs [`tools/test_other_video.py`](tools/test_other_video.py) on the drone
  video and on each video given; it is part of `long` and of the GitHub workflow, and
  [`tools/compare_expected.py`](tools/compare_expected.py) grades its outputs. For a copy that
  `data/other_videos.tsv` lists, `test_other_video.py` now tests the table's frame, and it prints a last line that
  the comparison reads. [`README.md`](README.md) (step 3) and [`docs/EXPECTED.md`](docs/EXPECTED.md) describe the new
  options and the new step. The head of [`docs/RESPONSES.md`](docs/RESPONSES.md) now says that an entry quotes a post
  or sums it up; entry 4 does not link the post.
- **Not changed.** The default rows of the search stay 100-200, so that step 3 gives the published numbers. Entry 4
  says where those rows fail.
- **Who checked.** A Claude agent made the changes and ran the tests. No person has run them, and no second agent has
  reviewed this entry.

## 2026-12-06: the slow replays cleaned

- **Why.** [`docs/METHOD.md`](docs/METHOD.md) and [`docs/CLEAN.md`](docs/CLEAN.md) said that the slow replays (frames
  2369-2583 and 2612-3131, frames of 1242-1288 held for 5 or 20 frames) could be cleaned with the grain of their
  source frames, and that it was not done. The author asked for it.
- **Added.** [`tools/clean_drone.py`](tools/clean_drone.py) has a new step `replays`. It subtracts from each frame of
  the slow replays the grain of the frame of 1242-1288 that it shows, with the responses and frame factor fitted on
  frames 0-1488; nothing is fitted on the replays. On the 69 held pictures the median variance of the fine detail
  goes from 12.23 to 3.09 (75 % less). The grain of the next source frame, or of the replay frame's own number, makes
  it larger in 69 of 69 (19.93 and 19.86). A part of the grain is left: the correlation with the grain goes from
  -0.88 to -0.27, and the grain shows 1.179 and 1.194 times as strongly in the two replays as in their source frames
  (why is not known). With the other replay's factor, the correlation after is 0.05 and -0.01. The outputs for frames
  0-1488 are unchanged, byte for byte. [`docs/CLEAN.md`](docs/CLEAN.md) has a new section, "The slow replays",
  [`docs/EXPECTED.md`](docs/EXPECTED.md) a new row, and [`docs/METHOD.md`](docs/METHOD.md) and
  [`README.md`](README.md) say that it was done.
- **Who checked.** A Claude agent wrote the step and ran it twice (the same `replays_check.json` both times). Another
  Claude agent compared the page with the step's log. No person has run it.

## 2026-12-06: what the drone video holds after frame 1488

- **Why.** The entry below says that frames 1489-3281 are "zoomed replays of the first part, and their grain was
  enlarged with the picture", and six pages called them "zoomed replays". That holds for part of them only.
- **Found.** A new tool, [`tools/replays.py`](tools/replays.py), checks samples of each part. Frames 1489-1505,
  2584-2611 and 3132-3281 (195 frames) are black. Frames 1506-1628 show the first part again, enlarged 1.36 times,
  at 0.4 times its speed. Frames 1646-2368 are close-ups of frames 0-1488, enlarged 6 times. Frames 2369-2583 and
  2612-3131 show frames 1242-1284 and 1263-1288 again at their own size, each held for 5 or 20 frames. Every checked
  replay frame carries the grain of the frame that it copies: NCC 0.882-0.991 with that frame, and -0.169 to 0.851
  with the frames next to it, which share the scene but not the grain. So the reason that the entry below gives (the
  grain was enlarged) holds for the enlarged replays. In the slow replays the grain is held with the picture.
- **Changed.** "Zoomed replays" now reads "replays", with what they are or a link to it, in
  [`README.md`](README.md), [`docs/AE_TEST.md`](docs/AE_TEST.md), [`docs/METHOD.md`](docs/METHOD.md),
  [`docs/RESPONSES.md`](docs/RESPONSES.md) (entry 3, two places), [`docs/STRIP_TEST.md`](docs/STRIP_TEST.md) and
  [`docs/VERIFY.md`](docs/VERIFY.md), and in the comments and one log line of
  [`aftereffects/drone_grain_clean.jsx`](aftereffects/drone_grain_clean.jsx). A comment of
  [`tools/drone_test.py`](tools/drone_test.py) said "normal-zoom"; the camera zooms inside frames 0-1488 too.
  [`docs/METHOD.md`](docs/METHOD.md) has the list above with the numbers, and [`docs/CLEAN.md`](docs/CLEAN.md) says
  why its cleaning stops at frame 1488. [`docs/AE_TEST.md`](docs/AE_TEST.md) said that 10 sampled frames were
  "nearly uniform"; they are black frames. No number of a test changed, and the script works as before.
- **Who checked.** A Claude agent wrote the tool and ran it on the drone video (PASS, about a minute). Frames
  1629-1645 are not checked. No person has run the tool.

## 2026-12-06: the cleaning inside After Effects stops after frame 1488

- **Why.** The author asked for a side-by-side video of the whole drone video, made from renders of the comp
  "CLEAN" of [`aftereffects/drone_grain_clean.jsx`](aftereffects/drone_grain_clean.jsx). From frame 1489 on, the
  cleaned side showed more blotches than the video.
- **Found.** Frames 1489-3281 are zoomed replays of the first part, and their grain was enlarged with the picture.
  The comp subtracted Add Grain's noise at its own size there too, which adds noise. On renders of the comp, at every
  20th frame, the blue channel's band for blobs of the grain's size was smaller after the subtraction in all 75
  sampled frames of 0-1488 (median 0.89 of the video's), and larger in all 80 sampled frames of 1489-3281 that are
  not blank (median 1.16). [`docs/AE_TEST.md`](docs/AE_TEST.md) did not say that the comp ran over the replays.
- **Changed.** The script ends the grain layers of its subtraction comps after frame 1488, so "CLEAN" shows frames
  1489-3281 as they are, and it stops if a check frame is after frame 1488. [`docs/AE_TEST.md`](docs/AE_TEST.md) and
  [`docs/VERIFY.md`](docs/VERIFY.md) say so. No number changes: all fit, check and scan frames are in frames 0-1488,
  and a full run of the changed script gave the same gains and checks, line for line, as the run on the page.
- **Who checked.** A Claude agent made the video, found the fault, changed the script and ran it in the author's
  After Effects 2025. Renders of frames 1484-1493 show "CLEAN" as before the change up to frame 1488 (within 1 level
  of 255) and equal to the video from frame 1489 (within 1 level). No person has run the changed script.

## 2026-12-05: the check inside After Effects, and the grain subtracted there

- **Why.** The author asked for a check that runs inside After Effects alone, with controls for each setting of the
  effect, and for the cleanest way to subtract the grain there. The strip pattern was how the grain was found; the
  match with the generator, and its subtraction, are how it is checked. The checks so far used our Python copy of
  the generator.
- **Added.** [`docs/AE_TEST.md`](docs/AE_TEST.md) and two scripts.
  [`aftereffects/drone_grain_test.jsx`](aftereffects/drone_grain_test.jsx) makes Add Grain's noise in After Effects,
  measures its correlation with the drone video's fine detail, and changes one setting at a time. The stated setting
  gives a median r of +0.740 over 211 frames; one frame or one seed away, and at every unrelated setting, the median
  is between -0.043 and +0.010. All 41 rules, set before the first run, passed. Subtracting the stated grain makes
  the fine detail smaller in 48 of 48 frames, and the grain of one frame later makes it larger in 48 of 48.
  [`aftereffects/drone_grain_clean.jsx`](aftereffects/drone_grain_clean.jsx) scans the grain's settings (no setting
  is better than the stated one by more than 0.0004 in r), then subtracts the grain from the color video with a gain
  for each channel and each of 5 brightness classes. On 48 check frames, blue's fine detail falls from 8.15 to 5.14
  levels of 255. The README now leads with the subtraction, with a figure that After Effects made, and
  [`docs/VERIFY.md`](docs/VERIFY.md) has a task for people with After Effects.
- **Found on the way.** Compressed file sizes do not show the grain in this test: with lossless PNG files, every
  subtraction made the file larger, with the right grain and with the wrong one alike.
- **Who checked.** A Claude agent wrote both scripts and ran them, quick and full, in After Effects 2025 on the
  author's computer, through a local connection that lets it run scripts there. It checked the measure on cases with
  a known answer, checked the comp against the arithmetic, and checked the page's numbers against the scripts' output
  files. No person has run the scripts, and no reviewer has read the page.
- **A video.** A captioned video of the check (3 min 32 s, no sound), linked from the README and
  [`docs/AE_TEST.md`](docs/AE_TEST.md). Each picture panel is cut from After Effects renders of the scripts' comps; a
  program of ours (not in this repository) placed the panels, raised their contrast, drew the outlines and charts,
  and wrote the captions. The correlation that it shows for each frame, computed from the renders, agrees with the
  test's table within 0.002 in the 20 frames that both have. A second Claude agent read the video's stills against
  [`docs/AE_TEST.md`](docs/AE_TEST.md) and the run files and raised 16 points; the captions and layout were changed
  for them before the final render. The main ones: a caption that said only the right frame matches (the noise
  pictures repeat every 32 frames, and those relatives match weakly), and a caption that said the same places match
  "in every frame" (the stated setting ranges from +0.335 to +0.916 over the 211 frames).

## 2026-12-05: a figure of the strip order of two frames 32 apart

- **Why.** The first figure of [`docs/ALGORITHM.md`](docs/ALGORITHM.md) counts from the first block of 32 frames. It
  can be read as "32 frames later means XOR 1", and the audit of entry 3 tested that. Since 4 December a note under
  the figure says that the order is XOR 1 in every second block only. A note is easy to miss.
- **Changed.** A second figure, [`docs/figures/swap_order.png`](docs/figures/swap_order.png), is under the first one.
  Its first part shows the order at each of the first 16 block boundaries: XOR 1, 3, 1, 7, 1, 3, 1, 15, 1, 3, 1, 7,
  1, 3, 1, 31. Its second part shows what XOR 1, 3, 7 and 15 do to the strips, with Add Grain's own strip numbers
  (the layer's first strip is number 8). [`tools/make_figures.py`](tools/make_figures.py) draws it from the
  generator: for each strip of the later frame it finds the equal strip of the earlier frame, and it stops if that is
  not the order of the rule. No number and no finding changed.
- **Who checked.** A Claude agent made the figure. In a separate run it compared the orders with the generator for
  192 pairs of frames (3 random seeds, 4 places in the block, 16 boundaries), 24 strips each. No reviewer has read
  the figure.

## 2026-12-05: a review against the earlier analysis and the other two repositories

- **Why.** A Claude agent reviewed this repository against the records of the earlier analysis and against the
  camera-shake and drone-cloud repositories. It found statements that were out of date, a bound rounded the wrong way,
  a range given too wide, and gaps in the run instructions and the license. No number of a test and no finding changed.
- **The 2014 build of the plug-in.** The README, [`docs/ALGORITHM.md`](docs/ALGORITHM.md) and claim G6 of
  [`docs/VERIFY.md`](docs/VERIFY.md) said that the builds between 2002 and 2025 were not available and were assumed
  to be the same. On 29 November 2026 the Add Grain plug-in of After Effects CC 12.2.1 for Mac (January 2014, from
  Adobe's update installer) was read for the camera-shake work: it has the same generator, the same tile seed and
  restart, and the same frame XOR. These pages and [`docs/SOURCES.md`](docs/SOURCES.md) now list it, with the SHA-256
  of the plug-in file and of the installer. Its addresses are not in the table of `ALGORITHM.md`. The builds that
  were not read are still assumed to be the same.
- **The outside check.** The README said that no independent person had checked the work. It now describes the check
  that Alex Boge published on 29 November (https://github.com/DrestinBlack/mh370-grain-analysis: two AI assistants,
  each with its own code, tested the published predictions), with its limits. That no person has yet written their
  own code for the measurements is still said.
- **Corrected.**
  - [`docs/METHOD.md`](docs/METHOD.md) and [`docs/SITREC.md`](docs/SITREC.md) still said "at normal zoom" for drone
    frames 0-1488, which the entry of 2026-12-01 corrected elsewhere. They now say "at normal speed".
  - [`docs/RESPONSES.md`](docs/RESPONSES.md), entry 3: our copy of the audit's test gives its two means for the
    drone video to within 0.004 (0.002 and 0.003), not "within 0.003": one difference is 0.0031.
  - [`docs/STEREO.md`](docs/STEREO.md): the 2D copy holds 2.3 to 2.5 times the fine horizontal detail of the left
    eye (it said 2 to 2.5; the four frames of `tools/stereo_check.py` give 2.30 to 2.53).
  - README: for two frames 32 apart, the list of strip orders ended at XOR 63. In the drone video XOR 127 also
    occurs, once, for the pairs on both sides of frame 2012.
  - [`docs/VERIFY.md`](docs/VERIFY.md), G7: "no public description existed" now reads as the result of a search,
    as the README says it.
  - README: the stock cloud photos found in 2023 are those of the satellite video. The Timeline adds the reading of
    the 2014 build and the stock photo in the drone video's clouds (Textures.com Aerials0022, 3 December 2026,
    https://github.com/MickWest/MH370x-Drone-Clouds).
- **Run instructions and license.**
  - README: FFmpeg 5.1 or later is needed (the tools use its `-fps_mode` option).
  - README: the command for the figures now has `--scan` and `--holdout`. Without them,
    [`tools/make_figures.py`](tools/make_figures.py) does not make `strength.png`.
  - [`tools/crosscheck_c.py`](tools/crosscheck_c.py) now removes its temporary build folder. The README says that
    Python's cache folder, `tools/__pycache__`, is the only thing written outside `out/`.
  - [`LICENSE`](LICENSE), exception 2, now names the five stills of the explanation video,
    `docs/figures/shared_explainer_*.png`, which show frames of both videos.
  - `requirements.txt` is unchanged: no tool calls `cv2.phaseCorrelate`, the OpenCV 5.0.0 call that wrote into its
    inputs.
- **Who checked.** The same agent made the changes and ran `tools/crosscheck_c.py` (PASS) and the documented figure
  command on short runs of its inputs (all five figures made). No reviewer has read the changes.

## 2026-12-05: a comment in the self-test gave the short form of the strip order

- **Why.** In a post on X of 5 December (https://x.com/arwenevenstarr_/status/2129248925198811531) the author of the
  audit wrote that the audit took its math from `tools/addgrain_noise.py` and its C reference, and that what it ran
  from this repository was the self-test of that file, not the search over offsets. We read the self-test again. Its
  comment said "frame + 32: strip c shows strip c XOR 1". That is right for the pair of frames that the self-test
  checks, 5 and 37, whose mask is 1. It is not right for every pair of frames 32 apart, and the comment did not say
  so. It was there from the first version.
- **What it means for entry 3.** The entry said that a figure and its caption gave the short form that the audit
  tested, XOR 1 for every pair of frames 32 apart. The comment is a third place, and it is in the script that the
  audit ran (its pages 14 and 21). Entry 3 of [`docs/RESPONSES.md`](docs/RESPONSES.md) and the README now name it.
- **Changed.** The comment in [`tools/addgrain_noise.py`](tools/addgrain_noise.py) now names its pair of frames and
  gives the rule for the mask, (F1 >> 5) XOR (F2 >> 5). The checks of the self-test and its output are the same. No
  number and no finding changed.
- **Who checked.** A Claude agent found the comment and made the change. No reviewer has read it.

## 2026-12-05: the audit's repository added a folder of scripts

- **Why.** Entry 3 of [`docs/RESPONSES.md`](docs/RESPONSES.md) said that the audit's code is not public. On 5
  December, after that entry was written, the audit's repository added a folder with the name `MW Noise Generator
  scripts`, and its README calls the folder its analysis scripts and pipeline. Mick West saw it. A reader who sees
  the folder can take our sentence to be wrong.
- **What the folder holds.** 17 code files. Each is a copy of a file of this repository's `tools/` and
  `aftereffects/` folders, byte for byte: it has the same Git hash as our file in our commits `a4e96df` to `8c20038`
  (1 to 4 December). With them are a description of our tools and a Word file of objections to them. On its page 14
  the audit names three scripts of its own, and none of the three is in the folder. The PDF of the audit is the same
  file as before.
- **Changed.** Where the pages, the README and the help text of the tool said "its code", they now say "the code of
  its test". Entry 3 says at its start what the folder holds, and [`docs/STRIP_TEST.md`](docs/STRIP_TEST.md) points
  to it. No number and no finding changed. The objections of the Word file are not answered here.
- **Who checked.** A Claude agent compared the files by program and made the change. No reviewer has read it.

## 2026-12-04: an audit that found no strip swap, and a strip test with no generator

- **Why.** An audit of this repository by Arwen (@arwenevenstarr_ on X;
  https://github.com/arwenevenstarmh370x/MW-Repo-Audit-Noise-Grain) ran a strip test of its own on the drone video
  and found no swap. It also gave two iPhone videos as controls, with high values.
  [`docs/RESPONSES.md`](docs/RESPONSES.md), entry 3, answers it, and [`docs/STRIP_TEST.md`](docs/STRIP_TEST.md) has
  the details. In short: the audit's numbers for the drone video can be repeated closely, and a caption of ours said
  what the audit tested. Its test differs from the stated claim in five ways (the strip width, the plane, the way the
  picture is taken out of the frames, the strip order, the frames). The audit says itself that it did not test the
  width of 21.33 pixels on the drone video, or the color planes, and it limits its verdict to its own test. It
  reports no value for another distance than 32 frames. In the stated form the repeat is there. The audit was right
  that, for the strip order alone, we had published no control on ordinary video. It puts the high values of its two
  control videos down to the scene, and a control at another distance shows that: the two videos give nearly the same
  values at 31, 32 and 33 frames (within 0.013) in every way that we read them. How the audit got values as high as
  it reports is not known: the code of its test is not public.
- **Added: [`tools/strip_swap.py`](tools/strip_swap.py)**, a test of the strip order that uses no generator. For two
  frames 32 apart it correlates each strip with the strip that the rule's mask gives, and it prints the same for four
  control distances: 31 and 33 frames, and 16 and 48 frames. In the drone video (frames 0-1488) the mean at the
  rule's mask is +0.335, against -0.006, -0.003, +0.007 and -0.001; the rule's mask is the best of six in 91.9 % of
  the frame pairs (13.6 % to 15.0 % at the controls), and in 43 of 46 blocks of 32 frames. A scan of all 2,048 frame
  offsets returns 36 (with the strips numbered from 8); one block of 32 frames decides between 36 and 1060, and the
  tool prints that comparison pair by pair. For frames 64 apart (`--lag 64`), where the rule gives other masks, the
  mean is +0.379, against +0.001, -0.003, -0.001 and +0.009 at 63, 65, 48 and 80 frames. On a known Add Grain render,
  which has no picture to take out, a test of the same kind gives +0.974 (XOR 1). `tools/run.sh quick` and the GitHub
  workflow now run it, and [`tools/compare_expected.py`](tools/compare_expected.py) has three more checks (23 in
  all).
- **Options of the tool for checks.** `--lag` (frames 64, 96 and so on apart), `--strip` (the strip width), `--shift`
  (the place of the strips), `--first-strip` (the number of the first strip), `--plane`, `--residual`, `--frames`,
  `--blocks` and `--pairs` (the numbers for each block and each frame pair), `--decoder opencv`, `--as-stored` and
  `--read-as` (a video with a rotation flag, read on its side or, on purpose, in the wrong shape).
- **Added: [`data/strip_test.tsv`](data/strip_test.tsv)**, 215 rows: the audit's own numbers (5 rows); the drone
  video in 24 forms; the drone video with each number of the first strip (62 rows), with the strips in other places
  (11) and with other strip widths (11); the 21 other videos of [`data/other_videos.tsv`](data/other_videos.tsv) in
  two planes (42); and the audit's two control videos in 30 forms each (60), read upright, as stored and in the wrong
  shape. The rows in the wrong shape are marked WRONG ON PURPOSE.
- **Added: [`data/strip_test_distances.tsv`](data/strip_test_distances.tsv)**, 75 rows: the drone video in the stated
  form at 8 frame distances from 1 to 12, 27 around 32 and 25 around 64, the controls of the runs at 96 and 128
  frames (10 rows), and our copy of the audit's test at 16, 31, 32, 33 and 48 frames.
- **Made exact: the strip order in [`docs/ALGORITHM.md`](docs/ALGORITHM.md).** The page said that strip c shows the
  tiles of strip c XOR d. The XOR acts on the strip's number in the seed, which is 8 at the layer's left edge, so the
  strip is ((c + 8) XOR d) - 8. For d = 1, 3 and 7 that is the same strip as c XOR d; from d = 15 on it is another
  one. No earlier tool used the short form: the generator computes each seed in full, with the x + 256 of the seed
  formula. The number that the formula gives the first strip, 8, was in the generator's `column()` routine from the
  first version, and [`docs/SHARED.md`](docs/SHARED.md) has given the strips of a drone frame the keys "(8 to 67) XOR
  (index / 32, rounded down)" since 28 November, and [`docs/CLEAN.md`](docs/CLEAN.md) the key (8 + c) XOR (F >> 5)
  since 30 November. So those two pages did not agree with that sentence until now. The number is a setting of the
  strip test. Entry 3 says so, and gives the run with the short form. The page now also gives the order of the masks
  for frames 32 apart (1, 3, 1, 7, 1, 3, 1, 15, ...) and for frames 64 apart, and a note under its first figure; the
  README, where the same figure stands first, has the note too. The audit had tested XOR 1 for every pair of frames
  32 apart. The figure says that in its own labels, and since 1 December its caption in `docs/ALGORITHM.md` said it
  in words. It is right for the first block of 32 frames only.
- **An error of ours, found before publication.** Our first run on the audit's control videos read them in the wrong
  shape. Both are portrait videos stored on their side; the run took the size from the file and the pixels from
  FFmpeg, which turns the frames upright. It gave numbers close to the audit's, and we took them for a repeat of the
  audit's result. The finished tool takes the size from a decoded frame; its values were many times smaller, and that
  showed the error. `--read-as` repeats it on purpose. (That the audit made the same error is an inference;
  [`docs/STRIP_TEST.md`](docs/STRIP_TEST.md), part 2, says what fits it and what does not.)
- **Two more faults of the new tool, found before publication.** It counted frame pairs that have no residual (a gray
  video has a flat color plane), and in a narrow frame it could count a mask that has no strip pair as the best one.
  Two rows of the table came out identical, and that showed it. The tool now counts only pairs and masks that have a
  value, and prints how many. (Two rows of the table are still identical in the color plane, for a reason that
  [`docs/STRIP_TEST.md`](docs/STRIP_TEST.md), part 2, gives: two gray videos share the one short part that has
  color.)
- **The first draft of the answer was rejected in review, and rewritten.** Two Claude agents read it before
  publication, one as a fact checker and one as a critic, and both said not to publish it. The draft stated as a fact
  that the audit had read its control videos in the wrong shape; that is an inference, and the entry now says so
  wherever it stands. The draft said that each of the audit's choices hides the grain; each one weakens it, and a
  table now shows them one at a time. The draft compared the offsets 36 and 1060 on different frame pairs. The
  rewrite starts with what needs no inference (the control videos' values at 31, 32 and 33 frames), tests a rival
  reading that a reviewer proposed (a correct read with a wider filter), adds the runs at 64, 96 and 128 frames, and
  the runs that change the strip width, the place of the strips and the number of the first strip, and lists the
  limits of the test.
- **The rewrite was rejected too, and corrected.** Two more Claude agents read it, again as a fact checker and as a
  critic on the audit's side. The critic ran the test at other control distances and found that the two controls of
  the tool, 31 and 33 frames, were poor ones. The way the tool takes the picture out puts a small part of the repeat,
  upside down, into every distance from 24 to 40 frames (-0.020 to -0.033), and at 31 and 33 frames something else,
  which we did not test, cancels most of it. With controls of 37 and 39 frames the tool printed FAIL on the drone
  video. The result at 32 frames did not change: it stands more than 0.32 above every other distance from 15 to 49
  frames that was run (a later run at 1 frame gives +0.086; see the next point). The tool now also prints 16 and 48
  frames, and it gives no PASS or FAIL when the control distances are chosen by hand. A table of the distances, with
  what the arithmetic gives for each, was added (it is now in [`docs/STRIP_TEST.md`](docs/STRIP_TEST.md)). Other
  corrections: the runs at 64, 96 and 128 frames follow from the orders at 32 frames and are a check on the same
  frames, not a second result; "the audit ran no control at another distance" became "reports none", because the code
  of its test is not public; two limits that were rounded to the nearest value are now rounded up; a sentence about
  the audit's program that was stated as a fact is now about what its strip counts fit; the summaries said that the
  audit's numbers are right, where the entry shows that for the drone video only; and the entry now says that the
  strips are resampled, and that a trace of the repeat is left even in the audit's form of the test (+0.033 against
  +0.017 where the rule gives XOR 1).
- **The third version was rejected as well, corrected, and split in two.** A third pair of Claude agents read it: a
  fact checker, and a critic who also read as a reader new to the subject. Neither found a wrong number. They found
  sentences that said more than the evidence, and an answer that was too long.
  - The entry said that the audit describes a filter step. The audit's text says that it tested the decoded
    brightness as it is, and only the title of one chart names a high-pass filter. That the audit's test was filtered
    is now marked as our reading of its numbers.
  - The entry said that our short wording stood in a caption. This round changed that: on the date that the audit
    gives for its copy, the wording stood only in the figure's own labels, and the caption with those words came a
    day later. The next round found that this change was wrong (below).
  - The entry gave a cause for the 0.02 that is added at 31 and 33 frames. No test stood behind it. The entry now
    says that the cause is not known, and a new check shows that it is not in the grain, and not in the step that
    takes the picture out: `--render` now also takes the picture out in time (4 frames on each side), and there 31
    and 33 frames give -0.139 and -0.140, where the arithmetic gives -0.135.
  - The entry did not say that its reviewers were AI agents. It now says so, and it grants the audit's point that
    such reviewers are not an independent check.
  - The entry answered the high values of the two control videos as if the audit took them for a repeat. The audit
    itself puts them down to the scene. The entry now says so, and says what a control at another distance adds.
  - This page said "every distance that was run" where the table held 15 to 49 frames; the README called the rows of
    a table frame distances; two pair counts that we had worked out stood among the audit's own numbers in
    [`data/strip_test.tsv`](data/strip_test.tsv); a range end was rounded inward; and the help text of the tool gave
    the poor controls as its example. All are corrected.
  - New runs: the other color plane (Cr: +0.237 at 32 frames, against +0.015, +0.021, +0.013 and +0.002 at 31, 33, 16
    and 48); the distances from 1 to 12 frames (+0.086 at 1 frame, where each frame is a neighbor frame of the
    other); the first 300 frames in the audit's form; and the audit's form with no rule and no offset (frames 0-1488:
    XOR 1 at 32 frames is above the mean of 31 and 33 frames in 42 of 46 blocks; after frame 1488 in 23 of 50).
  - The details moved to a page of their own, [`docs/STRIP_TEST.md`](docs/STRIP_TEST.md): the control distances, the
    settings changed one at a time, the full list of limits, and the tables for the two control videos. Entry 3 keeps
    the answer.
- **The fourth version was rejected too, corrected, and cut.** A fourth pair of Claude agents read it: a fact
  checker, and a critic on the audit's side who also read as a reader new to the subject. Neither found a wrong test
  number. They found three things that had to change, and more sentences that said more than the evidence.
  - The date of the audit's copy. The third round had used the date that the audit gives for its copy, 30 November,
    to say that our short wording stood only in the figure's labels then. The audit's own pages show a later copy:
    page 5 cites our change notes of 1 December, and page 20 cites the caption's last sentence as a sentence of
    `docs/ALGORITHM.md`, where the figure and its caption stand only since 1 December. So the copy that the audit
    read very probably held the caption with "neighbor strips swapped (XOR 1)". The entry now says that a caption of
    ours said what the audit tested.
  - A setting that the page with the rule did not have. The entry gave every setting of the stated form as fixed in
    the first public version. `docs/ALGORITHM.md` did not have the number of the first strip, 8, before 4 December,
    the day of the answer. (Round 4 took the number to be new on that day. Two other pages had it: see the end of
    this entry.) The entry now says so, and gives the run with the short form that the page had until then: +0.299 at
    32 frames, but the search over all offsets returns 1828 and not 36. At the offset 36, in the 160 frame pairs
    where the two forms give different orders, the exact form gives +0.331 and the short form +0.006.
  - The way the picture is taken out. The entry named a cause for the loss with the audit's filter (the picture left
    in the frame) that no run had tested, and its result rested on one way of taking the picture out, in time, which
    was chosen with the video in view. Four runs take the picture out in space, with each frame minus its own blur,
    so that the test reads only the two frames of a pair (the one with the 3 x 3 blur was in the result table
    already; the other three are new). They give +0.085 with a 3 x 3 blur, and +0.165, +0.302 and +0.348 with a blur
    of sigma 1.5, 4 and 8 pixels of the color plane; the search returns 36 in all four. Their controls are higher
    (+0.031 to +0.105). A wider blur leaves more of the picture in and gives more of the repeat, so the picture left
    in is not the cause of the loss. The entry now says that the cause was not tested.
  - The missing control. For the strip order alone, this repository had published no control on ordinary video before
    the audit. The entry now grants that. The first such controls are in it.
  - The quote. The entry quoted only the second sentence of the audit's verdict. It now quotes the whole verdict
    cell, in which the audit limits its verdict to its own test, and its summary says that the audit declares itself
    that it did not test the width of 21.33 pixels on the drone video, or the color planes.
  - The audit's point on framing. The audit says that a repository's own framing can make an outside result look like
    a departure from a standard. The entry now says that this holds for it too: "the stated form" is our standard.
  - Smaller corrections. "No mean above 0.012" became 0.013, and the audit's range became 0.027 to 0.484, because the
    sentence covers both strip widths. The check on the render shows that the addition at 31 and 33 frames is not in
    the grain and not in the step that takes the picture out; "not in the tool" said more than that. A count of 1,456
    "frame pairs" was a count of frames. A number in a file name of the audit's was given as a bit rate that the
    audit names. "With the generator" was wrong for the strip width and the strip order, which were first found on
    this video by a pattern search of the same kind as the new test. A summary gave the audit a sentence about frames
    1489-3281 that it did not write. A sentence of this page stood twice.
  - A result that the entry now reports, beside these: the search over all 2,048 offsets on the other videos (the
    best offset scores +0.019 at most on 23 videos, and +0.010 on the drone frames after 1488). These numbers, and
    the run with the short form, were in the result table already.
  - The length. The reviewers said that the entry was still too long, and we aimed at half the length. Entry 3 went
    from about 6,800 to about 5,900 words, a cut of 13 %: the points granted above, and those of the next round, took
    back much of what the cuts saved. The digits of our copy of the audit's test, the chart at 21.33 pixels, the full
    trace of the repeat in that copy, the larger tables for the two control videos and the full list of limits moved
    to [`docs/STRIP_TEST.md`](docs/STRIP_TEST.md), which grew from about 5,300 to about 8,700 words.
- **A last, narrow check of the fifth version.** One more Claude agent checked what round 4 had asked for, and
  whether the rewrite had made new errors. It found no wrong test number, and it found the three points of round 4
  that had to change resolved. It said not to publish the text as it stood, because of three more points. They are
  changed:
  - A sentence in the rewritten passage on the caption said that the exact rule was in `docs/ALGORITHM.md` from the
    first version. That page had the rule for the mask, and the strip order in the short form. The entry now says so.
    (We then checked the first version ourselves; what follows is not a finding of that agent. The seed formula with
    x + 256, from which the number 8 of the first strip follows, was in the first version, in the page and in the
    generator's code. The heading of round 4's finding had "first written down on 4 December". Its proposed fix named
    the seed formula of the first version too, and our fifth version had left that half out.)
  - The details page gave a cause, with no test, for a count that is high at 31 and 33 frames in the runs with a blur
    in space (29 to 59 %, against 18 to 34 % at 16 and 48 frames). The same runs speak against that cause. The page
    now gives both ranges and says that the cause was not tested.
  - The comparison of the exact and the short form of the strip order (+0.331 against +0.006) holds at the offset 36.
    With its own best offset, 1828, the short form gives +0.326 where the exact form gives +0.339, on the same 1,409
    frame pairs. Both pages now say so.
  - Smaller: the help text of the tool named 31 and 33 frames as clean controls; three summary sentences lacked a
    condition that the body has ("with the strips numbered from 8", "on the drone video"); one point of the audit was
    cited to three pages where one page makes it; and this page called runs new that were in the result table
    already, and said that the reviewers had asked for half the length.
- **The same agent read these changes and said to publish.** It found the points of its report resolved but for one
  leftover, and every changed number right. It left four small points, and they are changed: the sentence on round 4
  above, which had put our own omission on that reviewer; one more summary sentence that lacked "on the drone video";
  the generator's `column()` routine, which had the number 8 in the first version; and two ranges whose low ends had
  been rounded down.
- **One more error, which the review rounds had not found.** The entry said that no page gave the number 8 of the
  first strip before 4 December. The same agent checked that sentence, called it exact and proposed the same words
  for the README; its search was too narrow. A search of ours over the pages of every commit then found the number in
  `docs/SHARED.md`, added six hours after the first public version (commit `eb5b81b`, 28 November): the 60 strips of
  a drone frame carry the keys "(8 to 67) XOR (index / 32, rounded down)". We corrected the texts to "one page". The
  agent, sent back to check that correction, searched every text file of every commit and found a second page:
  `docs/CLEAN.md` has the key as a formula, (8 + c) XOR (F >> 5), since 30 November (commit `78d94c6`), and one
  worked pair of frames 32 apart since 1 December. So the number was in two pages and in two tools before the audit,
  and the sentence on the strip order in `docs/ALGORITHM.md` did not agree with them until 4 December. Review rounds
  4 and 5 and the fifth version of the entry had it as first written on 4 December. The entry, the details page and
  the README now say what the pages said, and that the page with the rule had the form that is not exact. The
  searches also found two pairs of frames 32 apart that are not XOR 1 in older pages: `docs/SITREC.md` since the
  first version (frames 658 and 690, XOR 3) and `docs/CLEAN.md` since 1 December (frames 0 and 32). The entry had
  said only that no page spelled out the masks for frames 32 apart; it now names both. These searches find wordings,
  not meanings, and they do not read figures.
- **How the reviews ended.** The agent's last word was not to publish the text as it stood, because of the second
  page, and that it would say yes with that changed, with no further round. Its wording for the change is in the
  texts. Only programs have checked the texts since then.
- **No number of an earlier test changed.**

## 2026-12-01, later: every page rewritten for a reader new to the subject

- **Why.** Mick West asked for pages that a high-school reader can follow: a reader who knows algebra and a first
  class in statistics, but no programming.
- **How.** A Claude agent in that role read every section of the README, `CONTRIBUTING.md` and `docs/` (not
  `docs/EXPECTED.md`, which `tools/compare_expected.py` reads) and said which sections were clear, partly clear or
  confusing. Claude agents rewrote each confusing section to start with a plain explanation, the key number and,
  where it helps, an analogy or a worked example, with the details after it; partly clear sections got only the
  fixes that the reader asked for. Every number, claim and caveat was kept. The same reader then read the new text,
  and no section was confusing. Other Claude agents, and then Codex, checked the rewrite against the sources and the
  tools; they found errors that the rewrite had made (dropped qualifiers, a wrong count, causes that the sources do
  not state, a test result stated as a general rule), and those are corrected.
- **Added: the figure `docs/figures/clean_frame_620.png` in the README** (a drone frame before and after cleaning).
  [`LICENSE`](LICENSE), exception 2, now names the figures `docs/figures/clean_*.png`, which show frames of the drone
  video.
- **Added by Mick West: [`docs/RESPONSES.md`](docs/RESPONSES.md), entry 2, says what Gorgon Stare is** (a
  multi-camera drone surveillance system).
- **Corrected: errors that were in the text before this rewrite.**
  - [`docs/METHOD.md`](docs/METHOD.md), weak point 1: the filters have 3 to 243 values for each output channel. It
    said 3 to 147; the satellite test's default filter is 9 x 9 pixels over 3 channels.
  - [`docs/SHARED.md`](docs/SHARED.md), "Which score is which": it gave the blur as the reason why the free search
    scores lower (median 0.60). The same blur gives 0.80 on 14 pairs. The free search differs in two other ways (size
    and turn from the other pictures of the view; left-out pixels count as zeros), and their shares were not measured.
  - [`docs/SHARED.md`](docs/SHARED.md): of the 126 pictures that the first search did not find, 88 were tested and
    38 were not tested.
  - [`docs/PASTE.md`](docs/PASTE.md): frame 1132's own grain near its airliner was given as 0.148, a number that no
    tool of this repository makes. It is now the measured 0.122 (40-80 px) and 0.206 (80-110 px).
  - README: the full run on GitHub takes 30 to 60 minutes, as the workflow says, not about 30.

## 2026-12-01: "How strong is this?" says the strength first

- **Rewritten: the README section "How strong is this?".** Mick West asked for a section that says at the start
  how strong the match is, and is shorter after that. It now starts with the two held-out results as odds against a coincidence
  (206 of 206 drone frames against five wrong settings each: about 1 in 10<sup>160</sup>; 24 of 24 satellite tests
  against 200 random keys each: about 1 in 10<sup>55</sup>), says how the odds are counted and what they are not,
  and puts the other numbers in shorter points after them. No number of a test changed.
- **Added: [`docs/figures/strength.png`](docs/figures/strength.png)**, every held-out frame and test, made by
  [`tools/make_figures.py`](tools/make_figures.py) with the new options `--scan` and `--holdout` from the outputs that
  `tools/run.sh` saves.
- Also corrected: "at normal zoom" for the drone frames 0-1488 now reads "at normal speed"; the camera zooms inside
  those frames.

## 2026-11-30, night: the drone video with its grain taken out

- **Added: [`docs/CLEAN.md`](docs/CLEAN.md), [`tools/clean_drone.py`](tools/clean_drone.py) and
  [`data/drone_palette_curve.csv`](data/drone_palette_curve.csv).** Mick West asked for the grain to be subtracted
  from the drone video. The tool computes each frame's grain with the generator, reads each pixel's place on the
  false-color ramp, fits each color channel's response to the grain there, and subtracts it from the whole picture.
- **Corrected the same day, before publication:** a mask that left 23 % of the picture uncleaned (Mick West saw it),
  a fit on all pixels that edges weakened, an over-subtraction in the wide shot, and a first method that moved each
  pixel along the color ramp and over-corrected luma and Cr. FatPhil's compression test (Metabunk) led to the last
  correction; the test is now a step of the tool.
- **Also before publication, after a review by a second AI agent:** the check used only the frames where the
  responses were fitted, so its "0.00 after" was largely by construction. It now also reports 213 held-out frames
  (median 0.01 after, 69 % of the variance removed), and the page leads with those.

## 2026-11-30, evening: two points from a reviewer

- **Corrected: the comparison step of the GitHub workflow could pass with a FAIL.** A reviewer ran
  `tools/compare_expected.py` with an output that must fail: it printed FAIL and exited 1, but the workflow's
  `... | tee -a "$GITHUB_STEP_SUMMARY"` returned 0, because GitHub's default shell (`bash -e`) does not set
  `pipefail`. The step now has `shell: bash`, which adds `-o pipefail`. All 16 comparison runs so far reported 0 FAIL,
  so no run was affected.
- **Corrected: the chance level of the free search in [`docs/SHARED.md`](docs/SHARED.md).** It said that "frame g - 35
  first" and "another frame with the same noise image first" each happen by chance in about 3 % of pictures. If each
  of the 1,489 drone frames were equally likely to come first, the first happens 1 time in 1,489 (0.07 %); only the
  second, about 46 frames with that noise image, is about 3 %. The counts (226 and 48 of 318; 40 and 42 of 126) do not
  change. SHARED, the README and EXPECTED now call these numbers counting baselines, not measured rates of false
  matches. The entry below repeats the old wording.

## 2026-11-30, later: a wrong commit message

The message of commit `7555543` says that the power check plants the generator's grain "before the encoding". That is
wrong: `tools/test_other_video.py --plant` adds the grain after the scaling and encoding, as
[`docs/RESPONSES.md`](docs/RESPONSES.md) says. The files of that commit are right; only its message
is wrong. A pushed commit is not rewritten, so the correction is here.

## 2026-11-30: the tool of the direct comparison, a free search with no head start, the pictures not found, a power check

A review by an AI agent, at Mick West's request, named three weak points of [`docs/SHARED.md`](docs/SHARED.md): its
tools were not in this repository; in the free search, the size and turn of each satellite picture had been fitted
against the drone frame under test; and why the late satellite views gave no match was open.

- **Added:** [`tools/shared_noise.py`](tools/shared_noise.py), which makes every number of the section "Compared
  directly" from the two videos (`search`, `pairs`, `free`, `index`, `late`; `bash tools/run.sh shared`, and a job
  of the GitHub workflow). Its `search` gives the analysis's result exactly (280 pictures, threshold 0.168, 192
  found), and [`docs/EXPECTED.md`](docs/EXPECTED.md) lists its results. The programs that drew the three videos are
  still not included.
- **Changed method, same result:** in the free search the size and turn of each picture now come from the other found
  pictures of its view, so the picture's own fit gives its pair frame no head start. Still 186 of 192 first, the same
  6 exceptions, and 192 of 192 above every frame with another noise image (smallest lead 0.039, was 0.053).
- **Added:** the pictures that the first search did not find. The free search on 126 of them: frame g - 35 first in
  40, and another frame with the same noise image first in 42 more (chance about 3 % each). The satellite noise alone
  against the generator picks index g + 1 among the 41 indices of its noise image in 109 of the 126 (chance about 3),
  in 102 of them at least 0.05 above every index with another noise image (`shared_noise.py index --pictures
  notfound`; a first run on 15 pictures chosen by hand gave 14 of 15). So most of them carry the same index rule; at
  the place where their noise lands, the drone noise is weaker in the drone frames that pair with them, and moving
  scene is one cause.
- **Added after two more AI reviews** (a reporter, and AgentAshton, a critic that argues the view of a prominent
  advocate that the videos are authentic, from that advocate's documented public positions): the README and "In
  short" now lead with the free search, in which every drone frame has the same freedom (226 of 318 first, 48 more
  with the same noise image); the table says that the nearby frames get the map fitted in frame g - 35; a paragraph
  says which score is which; the place of each pair follows the airliner's track (slope -0.85 to -1.04 in six views),
  so the satellite's grain layer moves with the airliner, found here with no generator (AgentAshton found it; `pairs`
  now prints it); the alias cases are counted (the lead of g - 35 over g - 35 + 512 is below 0.05 in 13 of 192); and
  "What it does not show" adds that the same order follows from any two renders with the default setting, and that
  a shared default links the tool, not the two scenes.
- **Added: a power check of the test on other videos** ([`docs/RESPONSES.md`](docs/RESPONSES.md)). The entry of 29
  November said that no power check was made. `tools/test_other_video.py --plant` adds the drone's own generated
  grain to each other video at the drone's level; offset 36 then comes first in 21 of 21 videos, and in 19 of 21 at
  half the level ([`data/other_videos_power.tsv`](data/other_videos_power.tsv)). In the two noisiest videos the
  margin is small.
- **Changed:** four source texts of [`data/other_videos.tsv`](data/other_videos.tsv) (PR051 now links its DVIDS
  page; the Gimbal, Senate-hearing and dashcam rows say that the copies come from the author's case files), as in
  the camera-shake repository.
- **Withdrawn:** "Why the late views give no match is open" and "The pictures that are not among the 192 were not
  searched".
- **Replaced:** the explainer video. Its step 3 is now one step, the same blur on both sides (it was two steps for
  the satellite noise and one for the drone noise; Mick West asked whether the "spread" was not just a blur, and it
  was). Its correlation bar runs from -1 to 1, and a fresh AI reader's 13 points on its stills were corrected (among
  them: the example pair is named by its rank, not "the middle one", and "added from one source" now says "by one
  noise generator, with one setting"). After an AI reporter's review it also says that the shared default setting
  does not show one maker, and a claim about the drone's false color, which this repository does not test, was
  removed from it.

## 2026-11-29: the shared noise shown directly, and two corrections of `docs/SHARED.md`

Mick West asked whether a pair of frames that share noise is really better than chance (the figure of commit
`a255fd6`, one pair at about 0.2, was taken back in `49467bd`). The direct comparison was then worked out, with no
noise generator in the comparison itself (its settings come from the generator fits): the satellite noise is shrunk,
turned and placed by one rigid map for each picture, and both noises get the same blur. Added to
[`docs/SHARED.md`](docs/SHARED.md): 192 pairs at a median correlation of 0.80, each the best of the drone frames within
5 frames, how those 192 pictures were chosen, and a free search of each of them over all 1,489 drone frames (the pair
frame first in 186 of 192, and in the other 6 the same noise image with its strips moved by 16). Three videos are in
[`docs/videos/`](docs/videos/); the LICENSE exception for frames now names them. The tools that made these numbers
and videos are not in this repository yet. An AI reviewer read the new text before publication; its points are in it.

- **Corrected:** "the grain of one video cannot be laid over the other" and "a direct comparison of the two videos'
  pixels would not find them" (the shared numbers). With the satellite noise shrunk to the drone's scale and both
  blurred alike, it does find them.
- **Removed:** an observation of the earlier analysis that the drone's texture shows faintly in the satellite noise
  at about 2.5 times the size across and 4.1 times down. The direct comparison measures the scale between the two
  noises as about 3.7 times across and 3.1 times down in the early views (close to the ratio of the two grain layers,
  3.73 across), and more in the late views; the earlier figures are not confirmed.
- **Corrected:** "the 60 strips across the picture" of a drone frame. The 60 strips span the whole frame; about 44 of
  them lie in the picture area between the black side bars.
- **Corrected** (a second reading, the same day): "the stretch down (1.213 times the stretch across)". The satellite's
  grain layer is stretched 1.213 times more across than down (2.5 and 2.05 video px for each grain px). The
  comparison used the right value; only the sentence was reversed. The text on the explainer's blur now says that its
  total blur is the same on both sides (about 11.3 px), in two steps for the satellite and one for the drone.

## 2026-11-29: the same test on other videos, after two public criticisms

Two posts on X asked for the same test on other videos, and one said that the result would be the same on an
ordinary MQ-9 Reaper video ([`docs/RESPONSES.md`](docs/RESPONSES.md) quotes and links both). Added:
[`tools/test_other_video.py`](tools/test_other_video.py) (the drone test on any video, scaled to the drone video's
size first) and its results on 21 other videos in [`data/other_videos.tsv`](data/other_videos.tsv). No other video
gives an offset that stands out, among them a real MQ-9 turret video. No claim changed. No power check was made: the
generator's grain was not planted in the other videos.

## 2026-11-29: issue 1, the start of six holds (DrestinBlack)

- **Challenge accepted.** Six of the nine holds of [`tools/satellite_test.py`](tools/satellite_test.py) (the stretches in which the background photo
  stands still) began one or two pictures before the camera pan had ended. Checked with two separate measurements here
  (a template match and the mean difference of neighbor pictures): the shifts agree with the issue to about 1 pixel.
  The starts are now 60, 112, 147, 196, 213 and 284 (were 59, 110, 146, 195, 212 and 283).
- **Effect.** The search and the frame-fixed control use the first hold, which was correct: unchanged. The hold-outs
  stay at 24 of 24, and their weakest tests become stronger: block 3 had used a picture with the end of a pan, and its
  strip -2 goes from 0.085 to 0.330 (2D copy). The NCC range of the predicted keys is now 0.088-0.460 (2D copy) and
  0.093-0.410 (left eye).
- **Safety.** A comment on the issue from a new account linked a file that the file host flags as malware; it was deleted.
  Comments from new accounts that link downloads are now hidden automatically ([`CONTRIBUTING.md`](CONTRIBUTING.md), "Safety").

## 2026-11-28: first review round, before publication

Three AI reviewers read the draft: one in the role of a newspaper reporter new to the case, one in the role of an
interested non-specialist, and one critic that argued, from his documented public positions, the view of a prominent
advocate that the videos are authentic (an AI, not the person).

- **Title and claims.** The title said that the grain "comes from After Effects' Add Grain"; it now says that the grain
  is the output of the Add Grain noise generator, because any program that contains the generator gives the same
  numbers. "Pixel by pixel" was removed. The plug-in builds that were read (2002, 2025, 2026) are named, and the ones
  between are stated as assumed.
- **Strength.** A plain section "How strong is this?" and three figures (the strip order, all 2,048 drone offsets, and
  measured against predicted grain) were added.
- **Coverage.** The parts of each video that are tested are stated (drone frames 0-1488 of 3,282; satellite pictures
  13-158, and to 203 in a second check, of about 410), with the events that are not explained (drone frames
  1195-1196).
- **Fitted values.** [`docs/METHOD.md`](docs/METHOD.md) lists every value that was fitted or chosen, and where it came from.
- **A new control.** The satellite search was run with the grain fixed to the frame instead of moving with the
  airliner: the best of 2,048 keys at ten positions scores 0.094, against 0.480 for the moving layer. The critic had
  named, before the run, a best score below 0.10 as a result that would move it toward "the videos are composites".
- **Corrections.** In [`docs/PASTE.md`](docs/PASTE.md): the control range at 40-80 px (0.014-0.025, not -0.025-0.025) and the RMS of the
  copied airliner (both fits, 2.13 and 2.62, against 2.36-3.47 for one picture encoded twice). In [`docs/STEREO.md`](docs/STEREO.md): the
  dates of the archived watch pages (May 2014 for the satellite video, August 2014 for the drone video).
- **Sources.** Links to every quoted social-media post; numbers that come from the earlier analysis and have no tool
  here are labeled.
- **Who and how.** The author is named; the AI agents that did most of the work, and what each one did, are named and
  described; a license was added (MIT, with exceptions for the videos, video frames in figures, quotations and
  third-party software and names). The README now opens with a remembrance of the 239 people aboard MH370 and a
  condemnation of the exploitation of their loss.
- **Readers.** A one-minute summary, Questions, a Glossary, a Timeline, setup help, a shortest path, a guide to Sitrec's
  Noise Pattern Detection, and these contribution guidelines.
- **Earlier conclusion withdrawn** (before this repository): that After Effects' noise effects show no repeating pattern.
  It came from tutorial videos; renders of Add Grain on 27 November 2026 showed the repeat.
