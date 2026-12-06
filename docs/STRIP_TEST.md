# The strip test in detail: the drone video, and the audit's two control videos

This page holds the details behind entry 3 of [`RESPONSES.md`](RESPONSES.md), which answers an audit of this
repository (a PDF of 4 December 2026; the entry has the link). The entry says what the audit tested and what the
answer is. This page has the runs: part 1 for the drone video, part 2 for the two iPhone videos that the audit gives
as controls. Every number on this page comes from [`../tools/strip_swap.py`](../tools/strip_swap.py). The runs are in
[`../data/strip_test.tsv`](../data/strip_test.tsv) and
[`../data/strip_test_distances.tsv`](../data/strip_test_distances.tsv). The audit is given in our own words, with its
page numbers.

**The test in brief.** This repository claims that the grain of the drone video was made by Add Grain, an effect of
Adobe After Effects. Add Grain has 32 noise pictures. When a picture comes back 32 frames later, its vertical strips
are in another order, and a rule gives that order for each pair of frames ([`ALGORITHM.md`](ALGORITHM.md)). A number
called the *mask* names each order: XOR 1 trades each strip with its neighbor, XOR 3 turns each group of four strips
around, XOR 7 each group of eight, and so on up to XOR 63. The tool takes the picture out of each frame: each frame
minus the mean of the 8 frames before it and the 8 after it. What is left is called the *residual*; this one is a
residual in time. The tool cuts the residual into strips and correlates each strip with the strip that the rule's
order gives in the frame 32 later. (A *correlation* is a number from -1 to +1 that says how alike two patterns are;
noise that is new in each frame gives about 0.) It prints the same for *control* distances, where no noise picture
comes back. It uses no noise generator. **The stated form** is the form of this repository's claim: frames 0-1488 of
the drone video, the Cb plane (one of the two color planes of the file), strips 21.33 pixels wide, and frame index =
video frame + 36.

**More words.** A *block* is 32 frames in a row that have the same strip order. The *offset* says where the video
starts in the grain's own count of frames: frame index = video frame + offset. A *filter* is another way to take the
picture out of a frame. A *blur* is a smoothed copy of a frame, and a frame minus its blur keeps only the fine detail
(this is called a high-pass filter). A 3 x 3 blur smooths over the nearest pixels. A wide blur smooths over many, and
its *sigma* is its reach in pixels. A *decoder* is a program that turns a video file into pictures; FFmpeg and OpenCV
are two such programs. *SD* (standard deviation) says how far values spread; for a picture it is in gray levels of 0
to 255. *Cr* is the other color plane; the third plane, Y, is the brightness. A correlation "in size" is taken
without its sign. A number "over single strips" is a mean over every strip of every frame pair; the other means here
are taken over the strips of each frame pair first, and then over the frame pairs. The two kinds differ a little. A
*render* is a video that a program made; this repository has one that Add Grain made and that was never compressed.

    python3 tools/strip_swap.py                 # the drone video in the stated form (under a minute)
    python3 tools/strip_swap.py --render        # a known Add Grain render
    python3 tools/strip_swap.py VIDEO           # any other video

## Part 1. The drone video

### What the stated form finds

The tool uses no generator and no fitted filter: it compares the frames of the video with each other. The rule and
the number of the first strip are put in, and for its first two results the stated offset, 36. Its scan of offsets
does not use the offset.

- **The repeat is there.** In frames 0-1488 the mean at the rule's mask is **+0.335** over 1,441 frame pairs. (The
  residual in time has no value for the first and the last 8 frames, so this test has fewer pairs than the copy of
  the audit's test.) For frames 31 and 33 apart it is -0.006 and -0.003, and for frames 16 and 48 apart +0.007 and
  -0.001. The same strip, with no change of order, gives +0.050 at 32 frames, and -0.009 and -0.006 at 31 and 33.
  (The audit's rules on page 30 ask for the same strip beside each result.)
- **The order is the rule's order.** In 91.9 % of the frame pairs, the rule's mask gives the highest value of the six
  masks 1 to 63. At 31 and 33 frames the same count is 13.6 % and 14.8 %, and at 16 and 48 frames 15.0 % and 14.7 %.
  Block by block, the mask that is most often the best is 3, 1, 7, 1, 3, 1, 15, 1, 3, 1, 7, 1, 3, 1, 31, 1, and so
  on, with 63 in frames 956-987: the rule's mask in 43 of 46 blocks. (The list starts with 3 and not with 1 because
  the video starts inside the second block of the grain's count.)
- **Where it is weak.** In five blocks in a row, frames 1052-1211 (44 to 50 seconds into the video), the mean is
  +0.069, +0.104, -0.002, -0.037, +0.125. The other 41 blocks give +0.120 to +0.646. Three of the five, frames
  1084-1179, are the blocks that fail the count above. In that stretch the picture moves fast, and the residual still
  holds much of it: these are the five blocks with the largest residual. Its SD is 12.6 to 23.9 there (on the plane's
  scale of 0 to 255), and 2.7 to 10.7 in the other blocks. The audit's own chart on page 31 shows the largest
  frame-to-frame changes of the first 1,489 frames in the same stretch. Our reading, which is not a test: in that
  stretch most of the residual is moving picture, and the grain is a small part of it. (The stretch also holds frame
  1083 and frames 1195 and 1196, which the README lists as edited or moved. Those are single frames.)
- **The scan of offsets returns 36, with the strips numbered from 8.** The rule's mask for a frame pair depends on
  the offset. Of all 2,048 offsets, the one whose masks give the highest mean is **36** (+0.335). That is the offset
  that the generator search found on frame 994 by another method (README). The scan is a weaker statement than it
  looks. The median of all offsets is +0.122, and the lowest is +0.034: many offsets give the same mask as 36 in a
  part of the frame pairs (the median over the offsets is 443 of the 1,441 pairs). Only 32 offsets share no mask with
  36, and they give +0.039 or less. The nearest rivals differ from 36 in few pairs. Offsets 35 and 37 differ in 45
  pairs each, and there the mask of 36 is the higher one in 43 and 41. Offset 1060, which is 36 + 1,024, differs in
  one block only, frames 956-987. There 36 gives the mask 63, which the video shows (+0.646). Offset 1060 gives the
  mask 127 there, which the test cannot score, because it pairs strips that lie outside the picture. So that one
  block decides between 36 and 1060. With the strips numbered from 0, as the short form of the rule numbers them, the
  scan returns 1828 (see "The number of the first strip" below). The same scan has the same freedom on a video with
  no such grain, and there it finds little: the best of 2,048 offsets gives +0.012 at most on the 21 other videos of
  entry 1, +0.019 at most on the audit's two control videos (four forms of each), and +0.010 (offset 1498) on frames
  1489-3281 of the drone video.
- **Frames 64, 96 and 128 apart.** The same noise pictures come back at these distances too, and the rule gives other
  masks for them (2, 6, 14, 30 and 62 for 64 frames). At 64 frames the mean at the rule's mask is **+0.379**, against
  +0.001 and -0.003 at 63 and 65 frames, and -0.001 and +0.009 at 48 and 80; the rule's mask is the best of the five
  in 94.1 % of the pairs (at 63 and 65 frames: 18.2 % and 18.0 %), and in 44 of 45 blocks. At 96 frames: +0.313,
  against -0.001 and 0.000 at 95 and 97, and +0.007 and +0.002 at 80 and 112. At 128 frames: +0.353, against 0.000
  and 0.000 at 127 and 129, and +0.002 and 0.000 at 112 and 144. In all three the scan of offsets returns 36. These
  orders are not new facts: the order at 64 frames is the order of one step of 32 frames followed by the order of the
  next step, and the runs use the same frames. What they add: the repeat holds at full strength over two, three and
  four cycles.
- **The other color plane.** In the Cr plane, which no test of this repository had used, the stated form gives +0.237
  at 32 frames, against +0.015, +0.021, +0.013 and +0.002 at 31, 33, 16 and 48. The rule's mask is the best of six in
  87.5 % of the pairs and in 43 of 46 blocks, and the scan returns 36. (An AI reviewer of entry 3 ran this first; we
  ran it again.) The controls at 31 and 33 frames are higher there than in the Cb plane.
- **On a known Add Grain render** (`--render`), which has no picture and was never compressed, XOR 1 gives +0.974 at
  32 frames, and -0.003, -0.002 and -0.004 at 31, 33 and 16 frames. That run takes nothing out of a frame but its
  mean, and its strips are 32 pixels wide. (A second run on the render, with the picture taken out in time as for a
  video, is under "The control distances" below.) The drone video gives less (+0.335). Our reading, which we did not
  test with this tool: the video compression removed a part of its grain.

### Another way to take the picture out

The residual in time is a setting of the test that was chosen with the video in view, and it reads frames outside the
pair. So we ran the stated form with a filter in space in its place: each frame minus its own blur. Such a run reads
only the two frames of a pair. Sigma is in pixels of the Cb plane, which is half as wide as the picture: a strip is
10.67 of its pixels wide. The last three columns are for frames 32 apart.

| How the picture is taken out | 32 frames | 31 | 33 | 16 | 48 | The rule's mask is the best | Blocks | The scan returns |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| In time: the frame minus the mean of the 8 frames before and the 8 after (the stated form) | **+0.335** | -0.006 | -0.003 | +0.007 | -0.001 | 91.9 % | 43 of 46 | 36 |
| The frame minus its own 3 x 3 blur | +0.085 | +0.033 | +0.033 | +0.035 | +0.031 | 87.5 % | 42 of 46 | 36 |
| The frame minus its own blur, sigma 1.5 pixels | +0.165 | +0.054 | +0.054 | +0.052 | +0.046 | 87.8 % | 42 of 46 | 36 |
| The frame minus its own blur, sigma 4 pixels | +0.302 | +0.066 | +0.066 | +0.049 | +0.042 | 85.7 % | 40 of 46 | 36 |
| The frame minus its own blur, sigma 8 pixels | +0.348 | +0.105 | +0.104 | +0.092 | +0.076 | 86.7 % | 41 of 46 | 36 |

What the runs show:

- **The repeat does not need the residual in time.** With a blur of sigma 4 or 8 pixels, the value at 32 frames
  stands more than 0.23 and 0.24 above the highest of its four controls. In every row the scan of offsets returns 36.
- **The controls are higher than in the stated form.** Our reading: a filter in space leaves a part of the picture
  in, and a picture gives about the same at every distance. The same strip, with no change of order, shows it: with
  sigma 4 pixels it gives 0.173 at 32 frames and 0.209, 0.207, 0.231, 0.201 at 31, 33, 16 and 48. At the rule's mask
  the four controls are not equal: with the two wider blurs, 31 and 33 frames stand 0.01 to 0.03 above 16 and 48
  (with the two narrower ones the four are within 0.009 of each other).
- **A 3 x 3 blur, our guess at the audit's filter, gives the least.** Why was not tested. The cause is not the
  picture that it leaves in: the wider blurs leave more of the picture in and give more of the repeat. A possible
  cause, which we did not test: a 3 x 3 filter keeps only the finest detail, and little of the grain is left there
  after the video compression.
- **With a filter in space, the count "the rule's mask is the best" is high at 31 and 33 frames.** There it is 29 to
  59 %, against 18 to 34 % at 16 and 48 frames, and in each of the four runs it is higher at 31 and 33 frames than at
  16 and 48 (with sigma 4 pixels: 39.4 % and 39.7 % against 20.2 % and 19.0 %). In the stated form it is 13.6 % and
  14.8 %, against 15.0 % and 14.7 %; one mask in six is 17 %. We did not test why. A shared scene cannot be the whole
  cause, because the scene is shared at 16 and 48 frames too. A possible reading, which fits the addition at 31 and
  33 frames in the next section: a frame holds a little of the grain of the frames next to it, so a pair of frames 31
  or 33 apart holds a little of the repeat. So the table gives the count for 32 frames only, and 31 and 33 frames are
  poor controls with a filter in space too. An AI reviewer of entry 3 found this.

### The control distances

The residual of a frame is the frame minus the mean of its 16 neighbors, so it holds a sixteenth of each neighbor
with a minus sign. Take two frames 30 apart. The frame that lies 2 before the first one is 32 frames from the second
one, and the residual of the first frame holds a sixteenth of it, with a minus sign. So such a pair must show a small
part of the repeat, with a minus sign. The same holds for every distance from 24 to 40 frames. The second column of
the table is what this arithmetic gives, from the +0.335 at 32 frames and nothing else. The third and the fourth are
measured: the mean at the rule's mask, and how often the rule's mask is the best of the six.

The arithmetic in full, for a residual made from N neighbor frames, h on each side (here N = 16 and h = 8). A repeat
at a distance of 32 frames shows at a distance of L frames with the factor

    ( [1 if m = 0]  -  [2/N if m is 1 to h]  +  k(m) / N^2 )  /  (1 + 1/N),      m = the difference between L and 32

where k(m) counts the pairs of neighbor frames, one of each frame of the pair, that lie exactly 32 frames apart. The
arithmetic takes the grain as new in each frame. The middle term is the dip. The last term is small and has a plus
sign. From 9 to 16 frames away from the repeat it is all that is left: that is the small plus at 22, 23, 41 and 42
frames in the table.

| Frames apart | The arithmetic of the residual gives | Mean at the rule's mask | The rule's mask is the best |
|---|---:|---:|---:|
| 15, 16, 17 | 0.000 to +0.002 | 0.000 to +0.007 | 15.0 to 16.1 % |
| 22, 23 | +0.009 to +0.010 | +0.009 to +0.014 | 22.6 to 24.6 % |
| 24 to 30 | -0.031 to -0.023 | -0.030 to -0.022 | 3.5 to 5.3 % |
| 31 | -0.022 | -0.006 | 13.6 % |
| **32** | (the repeat itself) | **+0.335** | **91.9 %** |
| 33 | -0.022 | -0.003 | 14.8 % |
| 34 to 40 | -0.031 to -0.023 | -0.033 to -0.020 | 3.4 to 4.5 % |
| 41, 42 | +0.009 to +0.010 | +0.005 to +0.013 | 21.1 to 22.8 % |
| 47, 48, 49 | 0.000 to +0.002 | -0.003 to +0.001 | 13.0 to 16.2 % |

The dip from 24 to 40 frames has the size and the width that the arithmetic gives, with no fitted value. Over its 14
distances the measured mean is -0.027, the arithmetic gives -0.027, and no single distance is off by more than 0.008.
Two distances do not fit: 31 and 33 frames stand about 0.02 above the arithmetic. So something adds about 0.02 there.
We did not test what. A second run on the Add Grain render narrows it down. That render was never compressed. With
the picture taken out in time, as for a video, it gives -0.139 and -0.140 at 31 and 33 frames, where the arithmetic
gives -0.135 (`--render`; the six distances that the tool prints there, from 28 to 36 frames, fit within 0.005). So
the addition is not in the grain, and not in the step that takes the picture out. That run differs from the run on
the drone video in more than the compression: 4 neighbor frames on each side (the render has only 48 frames), strips
of 32 pixels with no resampling, the mask 1 only, and 8 frame pairs. A possible cause, which we did not test: the
video compression builds most frames from their neighbor frames (of frames 0-1488, 762 can be built from frames on
both sides, 712 from earlier frames, and 15 are stored whole), so a frame can hold a little of its neighbors' grain.
Whatever the cause, 31 and 33 frames are poor controls alone: they read near zero because the dip and this addition
nearly cancel.

The far controls, 16 and 48 frames, are outside the dip: the arithmetic gives +0.001 there. Distances of 8 frames or
less are poor controls for another reason. There each frame is one of the 16 neighbors of the other, and neighbor
frames of a video are alike: the mean at the rule's masks is +0.086 at 1 frame, +0.045 at 2 frames, and -0.035,
-0.038 and -0.034 at 5, 6 and 8 frames. The value at 32 frames stands more than 0.32 above every other distance in
the table, and more than 0.24 above every distance that we ran (the highest is 1 frame). The run at 64 frames shows
the same dip (-0.037 to -0.022 from 56 to 72 frames, but for 63, 64 and 65). An AI reviewer of entry 3 (a Claude
agent; see [`../CHANGES.md`](../CHANGES.md)) found the dip. The tool now prints 16 and 48 frames beside 31 and 33,
and it gives no PASS or FAIL when the control distances are chosen by hand. Every distance is in
[`../data/strip_test_distances.tsv`](../data/strip_test_distances.tsv), and `--controls` with a list of distances
repeats them.

### The settings of the test, each changed alone

The audit warns that a free strip width and a free place of the strips give a test more ways to find something by
chance (page 15). The tool does not search over them: it uses the values of the stated form. We ran it with each one
changed, after the result was known. Every run is in [`../data/strip_test.tsv`](../data/strip_test.tsv). In short:

- **The strip width** (stated: 21.33 pixels). 16 px: +0.117; 19 px: +0.129; 20 px: +0.113; 20.67 px: +0.132; 21 px:
  +0.218; 21.2 px: +0.308; **21.33 px: +0.335**; 21.47 px: +0.322; 21.67 px: +0.240; 22 px: +0.141; 22.67 px: +0.111;
  24 px: +0.119; 32 px: +0.074. From 20.67 to 22 pixels the scan of offsets still returns 36. A wrong width still
  gives a value above its controls (-0.007 to -0.001 at 31 and 33 frames, for every width).
- **The place of the strips** (stated: the first strip starts at the left edge of the frame). Moved by half a strip
  to the left and to the right: +0.210 and +0.227, and the scan still returns 36. Moved by a whole strip to the
  right: +0.076, and the rule's mask is the most frequent best in 3 of 46 blocks.
- **The number of the first strip** (8, from the way Add Grain numbers its strips; the keys in
  [`SHARED.md`](SHARED.md) and [`CLEAN.md`](CLEAN.md), and [`ALGORITHM.md`](ALGORITHM.md), "Counted exactly"). Of all
  64 numbers from 0 to 63, 8 gives the highest mean; the four highest are 8 (+0.335), 40 (+0.328), 24 (+0.312), 56
  (+0.312). The test can hardly tell these four apart, because they give the same strip order for most masks: 40
  differs from 8 in one block only. Every odd number, which pairs the wrong neighbors, gives +0.076 or less. Until 4
  December the sentence on the strip order in `ALGORITHM.md` was shorter: strip c shows the tiles of strip c XOR d.
  It does not say that c counts from 8, and the page's examples (since 1 December) count the strips from 0; read that
  way it is the short form (`--first-strip 0`), which is not exact from d = 15 on. The 8 was in the repository before
  the audit all the same. The seed formula of the first public version has x + 256, from which the 8 follows, in that
  page and in the generator's code, and the code's `column()` routine has the 8 too. [`SHARED.md`](SHARED.md) has
  given the 60 strips of a drone frame the keys "(8 to 67) XOR (index / 32, rounded down)" since 28 November 2026
  (commit `eb5b81b`, six hours after the first version): that is the exact form. [`CLEAN.md`](CLEAN.md) has given the
  key as a formula, (8 + c) XOR (F >> 5), since 30 November (commit `78d94c6`), and the cleaning tool of that commit
  builds the grain of each drone frame with it; since 1 December (commit `fea95ac`) that page also works one pair out
  (column 0 of drone frame 32 is column 3 of frame 0). So these pages did not agree with the sentence in
  `ALGORITHM.md` until 4 December, and a reader who followed that sentence would most likely have built the short
  form. With the short form the repeat is still there: +0.299 at 32 frames, against -0.006 and -0.002 at 31 and 33;
  the rule's mask is the best of the six in 81.5 % of the frame pairs and the most frequent best in 38 of 46 blocks.
  But the scan of offsets then returns 1828 (+0.326) and not 36. The two forms differ only where the rule gives the
  mask 15, 31 or 63. In those 160 frame pairs, at the offset 36, the exact form gives +0.331 and the short form
  +0.006. At its own best offset, 1828, the short form does much better. In 32 of the 160 pairs it then asks for an
  order that the frame is too narrow to hold (XOR 127), and the test has no value. In the other 128 it gives +0.223,
  where the exact form at the offset 36 gives +0.373. Over all 1,409 frame pairs where both have a value, it gives
  +0.326 against +0.339. So the video fits the exact form better, but by a margin that is small when the short form
  may choose its offset. The order for any pair of frames follows from those keys (strip c shows the tiles of strip
  ((c + 8) XOR d) - 8). That formula, and the list of the masks for frames 32 apart, were first written on 4
  December.
- **The strips are resampled.** A strip of 21.33 pixels does not hold a whole number of pixels. The tool brings each
  strip to 32 columns, each a mix of the two nearest pixel columns. The audit names this as one more choice of such a
  test (pages 15, 26 and 28). It is a choice, and we did not try another method. The control distances, the two
  iPhone videos and the 21 other videos go through the same step.

The strip order was already found without a generator: Sitrec's Noise Pattern Detection view reports it (README, "See
the repeat yourself in Sitrec"). The tool adds a command-line test with controls that anyone can run.

### The audit's form of the test on the drone video

Our copy of the audit's test: FFmpeg's gray picture, each frame minus its own 3 x 3 blur, strips of 32 pixels, the
same strip and XOR 1, frames 32 apart, all frames.

- **How close the copy is.** With FFmpeg's gray picture, the change from one frame to the next comes out as mean
  1.3771, SD 3.1541, smallest 0.0000, largest 47.7065 (in gray levels of 0 to 255): the audit's four numbers to the
  last digit (page 25). So, very probably, the audit's drone file decodes to the same picture as ours. For the filter
  we tried 12 guesses. The nearest, by the SD of the residual over all frames, is each frame minus its own 3 x 3
  blur. With it, XOR 1 over single strips gives 0.018, 0.011, 0.372 (mean, median, largest), where the audit has
  0.015, 0.007 and 0.333. The same strip gives 0.178, 0.018, 1.000, where the audit has 0.180, 0.017 and 0.999. The
  residual has an SD of 0.41, where the audit has 0.42. A check on numbers that the guess was not chosen on: for the
  first 300 frames the audit gives a frame change of 0.7505 and a residual SD of 0.9361 (page 33), and our copy gives
  0.7505 and 0.927. That is close and not equal: ours is a copy of the audit's test, not the same program.
- **The same strip is high at every distance.** It gives 0.175 at 32 frames, 0.178 at 31, 0.177 at 33, and 0.204 and
  0.172 at 16 and 48 (means over the frame pairs). Over single strips its mean is 0.178, its median is 0.018 and its
  largest value is 1.000: a few stretches where the picture stands still carry the mean. The audit says the same
  (pages 21 and 22).
- **The audit's chart at 21.33 pixels.** The chart on page 17 shows a run at 21.33 pixels on the drone video. It
  gives no mean, only the share of single strips with a correlation above a threshold: 17.07 % at 0.10 or more in
  size, for XOR 1. Our copy of that run gives 18.88 % at 32 frames, 13.73 % at 31 and 13.58 % at 33. So of our copy's
  18.88 points at 32 frames, about 13.66 (72 %) are there at 31 and 33 frames too, and do not come from a repeat.
- **A trace of the repeat is left.** In our copy of the audit's test, for the 1,456 frames in frames 0-1488 that have
  a partner 31, 32 and 33 frames later, XOR 1 at 32 frames stands +0.010 above the mean of 31 and 33 frames, and it
  stands above it in 42 of 46 blocks of 32 frames. After frame 1488 the difference is 0.000, and 23 of 50 blocks
  stand above. That count uses no rule and no offset. Split by what the rule gives, with the offset 36: where the
  rule gives XOR 1, XOR 1 gives +0.033 at 32 frames, against +0.017 and +0.017 at 31 and 33; where the rule gives
  another mask, +0.020, against +0.017 and +0.016. We made these counts after the answer was known. The trace is
  small, and it is not even: the first 300 frames show none (0.034, 0.035 and 0.034 at 32, 31 and 33 frames). So over
  frames 0-1488 as a whole, the five changes nearly hide the repeat, and they do not remove it.

### The limits of the test

- **The strip test is a second method on the same video**, not new data. The repeat, its strip width and its strip
  order were first found on this video by a pattern search of the same kind (Sitrec's Noise Pattern Detection; see
  the README). The plane, the frames and the offset 36 were found on this video before too. The tool adds fixed
  settings, a command line and controls.
- **Not everything was fixed in advance.** The number of the first strip stood in two forms in our pages until the
  day of the answer, and the page that gives the rule had the one that is not exact (above). The way the picture is
  taken out (8 frames before and after), the count over the six masks 1 to 63, and the limits at which the tool
  prints PASS (they count the controls at 31 and 33 frames too) were chosen for the tool, with the video in view. The
  runs that change the width, the place of the strips, the number of the first strip, the plane and the way the
  picture is taken out were made after the result was known.
- **The size of the result depends on the way the picture is taken out:** +0.085 with a 3 x 3 filter in space, +0.165
  to +0.348 with wider ones, +0.335 with the residual in time. We did not test why the narrow filter gives so little.
- **The runs at 64, 96 and 128 frames are not independent of the result at 32 frames.** Their strip orders follow
  from the orders at 32 frames, and they use the same frames.
- **The controls at 31 and 33 frames are poor controls alone**, and we do not know what adds about 0.02 there
  (above). The arithmetic of the dip takes the grain as new in each frame. It also gives both frames of a pair the
  mask of the earlier frame's block; near a block edge that is wrong for one neighbor frame, which makes the true dip
  a little shallower at 24 and 40 frames (by 0.005 at most).
- **The result has no error bar.** The frame pairs are not independent: each frame is in two pairs, and the residuals
  share neighbor frames. The blocks are not equal measurements either. Over the 46 blocks, the block means run from
  -0.037 to +0.646 (mean +0.339, SD 0.170), and they are lower where the residual is larger, which is where the
  picture moves (a correlation of -0.73 between a block's mean and the SD of its residual). So the SD over the
  blocks, divided by the root of their number, is not an error bar.
- **It does not name the generator.** Any generator that put its strips in this order would pass. That the random
  numbers are Add Grain's is the result of the tests with the generator (README, steps 3 and 4).
- **One file, one encode, one decoder.** The only drone file here is YouTube's re-encode of 2016 of the 2014 upload.
  Nothing was run on another copy, and the stated form was run with FFmpeg's frames only.
- **The key frames of the file have no cycle of 32 frames.** A key frame is a frame that the file stores whole. The
  drone file has one every 120 frames (28 of them) and 26 more between those, 54 in all. This is a count from the
  file, and it is the only test that we made of the encoder as a cause.
- **The scan of offsets does not fix the offset alone.** One block decides between the first strip numbers 8 and 40,
  and with the strips numbered from 0 the scan returns another offset (above).
- **Three blocks of 46 fail the count**, in a stretch of five weak blocks where the picture moves fast. That the
  motion is the cause is a reading of the residual's size, not a test.
- **The same strip also gives a little at 32 frames:** +0.050, against -0.009 and -0.006 at 31 and 33 frames. Over
  all 46 blocks it is +0.073 in the blocks where the rule's order is XOR 1, +0.036 where it is XOR 3, +0.026 for XOR
  7, and +0.014 for the larger masks. A likely cause, which we did not test: the grain that survives the compression
  is blurred over a good part of a strip, so each strip holds some of its neighbor's noise.
- **The frames after 1488** (replays and black frames) give no repeat. The replays carry the grain of the frames
  that they copy ([`METHOD.md`](METHOD.md#how-much-of-each-video-is-tested)): enlarged 1.36 or 6 times, so its strips
  are wider, or held for 5 or 20 frames, so that frames 32 apart do not hold frames 32 apart of the first part. This
  test does not look for either.
- **The render control is small:** 48 frames that were never scaled or compressed, with the mask 1 only: 16 frame
  pairs, and 8 with the residual in time.
- **No test with planted grain was made for this tool.** Entry 1 has one for the generator test. The two copies that
  were encoded again (part 2) are the only control here for the compression.
- **The count "best of six masks" has no fixed chance level**, because the masks do not use the same number of
  strips. The same count at the control distances is its control: 15.0 % and 14.7 % at 16 and 48 frames.
- **The satellite video was not tested this way.** Its grain layer moves with the airliner, so its strips are not
  fixed columns of the frame.

## Part 2. The audit's two control videos

The audit gives two iPhone videos as controls, with high strip correlations (its pages 25 and 27). We used the copies
in the audit's folder. Both are upright (portrait) videos that are stored on their side, so a program can read them
in three ways, which entry 3 explains: upright, as a player shows them; as stored, on their side; and in the wrong
shape, an error that puts the pixels of the upright frame into rows of the stored width and scrambles the picture.
This part has the tables for three things that entry 3 gives in short: what does not depend on how the audit read the
files, what the stated form finds in them, and how the audit's numbers may have come about.

### The audit's kind of test at 32, 31 and 33 frames

Brightness, strips of 32 pixels, the same strip and XOR 1, means over single strips. The rows are the three ways of
reading the frames, with several filters. Each cell holds three numbers: for frames 32, 31 and 33 apart.

| How the frames are read, and the filter | Video 1: the same strip | Video 1: XOR 1 | Video 2: the same strip | Video 2: XOR 1 |
|---|---:|---:|---:|---:|
| Upright, no filter | 0.613 / 0.618 / 0.607 | 0.612 / 0.618 / 0.607 | 0.686 / 0.689 / 0.684 | 0.686 / 0.689 / 0.684 |
| As stored (on its side), no filter | 0.278 / 0.290 / 0.266 | 0.276 / 0.289 / 0.264 | 0.490 / 0.493 / 0.487 | 0.487 / 0.490 / 0.484 |
| Upright, each frame minus its 3 x 3 blur | 0.001 / 0.001 / 0.001 | 0.001 / 0.001 / 0.001 | 0.010 / 0.010 / 0.009 | 0.009 / 0.009 / 0.009 |
| As stored, 3 x 3 blur | 0.004 / 0.004 / 0.003 | 0.003 / 0.004 / 0.003 | 0.012 / 0.012 / 0.012 | 0.012 / 0.012 / 0.012 |
| As stored, a wide blur (sigma 40 pixels) | 0.067 / 0.068 / 0.065 | 0.064 / 0.066 / 0.061 | 0.041 / 0.041 / 0.040 | 0.034 / 0.034 / 0.033 |
| Wrong shape, 3 x 3 blur | 0.042 / 0.049 / 0.033 | 0.022 / 0.029 / 0.017 | 0.488 / 0.490 / 0.486 | 0.449 / 0.451 / 0.447 |
| Wrong shape, no filter | 0.546 / 0.553 / 0.539 | 0.537 / 0.543 / 0.531 | 0.667 / 0.669 / 0.664 | 0.645 / 0.648 / 0.643 |

In every cell the three numbers are nearly the same. The largest difference in a cell is about 0.025, and it is
between 31 and 33 frames. Where the numbers differ by 0.001 or more, the value falls from 31 to 32 to 33 frames, as
it does for a picture that changes slowly. In no cell is the value at 32 frames above both of the others by as much
as 0.001. We made 60 runs on the two videos in all, 30 forms of the test on each: the rows of this table and of the
next one, and runs with other strip widths, filters and decoders (every run is in
[`../data/strip_test.tsv`](../data/strip_test.tsv)). In every one, the value at 32 frames is within 0.013 of the
values at 31 and 33 frames, and it is never above both by more than 0.002.

### The stated form on the two videos, and on 21 other videos

The mean at the rule's mask, for frames 32, 31 and 33 apart:

| The strip test in the stated form | Video 1 (720p30): 32 / 31 / 33 | Video 2 (4K24): 32 / 31 / 33 |
|---|---:|---:|
| Upright | -0.005 / -0.003 / -0.003 | -0.004 / -0.005 / -0.003 |
| As stored (on its side) | +0.005 / +0.005 / +0.005 | +0.002 / +0.001 / +0.004 |
| Scaled to the drone video's frame size, 1280 x 720 (this squeezes an upright frame) | -0.008 / -0.006 / -0.008 | -0.006 / -0.008 / -0.003 |
| The brightness plane (Y), scaled | -0.025 / -0.024 / -0.027 | -0.002 / -0.002 / 0.000 |
| Scaled and encoded again, aimed at the drone file's bit rate | -0.009 / -0.008 / -0.008 | -0.008 / -0.009 / -0.007 |
| The same, in the brightness plane | -0.027 / -0.026 / -0.029 | -0.001 / -0.003 / +0.001 |

No value in the table is outside -0.029 to +0.005 (in the rows of the color plane: -0.009 to +0.005), and in every
cell 32 frames gives what the controls give. The last two rows follow a rule of the audit's page 30: run the same
test on a copy of the control that was encoded again. The audit names such a copy of its first control, with 883k in
its file name (pages 13 and 36); 883 kb/s is the bit rate of the drone file. It reports no result for that copy, and
its folder did not hold it when we read it. So we made copies of both videos with FFmpeg:

    ffmpeg -i VIDEO -vf scale=1280:720:flags=bicubic -an -c:v libx264 -profile:v main -b:v 883k -pix_fmt yuv420p COPY.mp4

That we also scaled the copies to the drone video's frame size is our reading of the audit's words about the same
scale. The copies came out at 699 and 984 kb/s: an encoder aims at a bit rate and does not hit it exactly. We did not
test other bit rates.

**The 21 other videos of entry 1**, each scaled to 1280 x 720: the mean at the rule's mask is -0.003 to +0.007 at 32
frames, -0.010 to +0.007 at 31 and -0.004 to +0.004 at 33 in the Cb plane. In the brightness plane (Y): -0.012 to
+0.009, -0.011 to +0.011 and -0.014 to +0.008. The drone video gives +0.335 (Cb) and +0.174 (Y) at 32 frames. (Y is
the brightness plane as the file stores it. The table in entry 3 uses FFmpeg's gray picture, a brightness picture
that differs a little from Y, and gives +0.171.) Two of the 21 are the "South Asia" videos of AARO, the office of the
United States that collects reports of unidentified objects. They are gray pictures, so their color plane is flat,
but for one short part that is the same in both videos. In the Cb plane the two therefore give the same numbers, from
the same 58 frame pairs.

### How the audit's numbers may have come about (an inference)

The audit does not publish the code of its test, and it does not say what program decoded the frames. (The folder of
scripts that its repository added on 5 December 2026 holds copies of our own tools, and not that code: see the start
of entry 3.) Nobody but its author can confirm what follows. We tried to repeat its numbers (page 25) in each way of
reading the frames that we could think of. The tables give the audit's kind of test for frames 32 apart, over single
strips, for three of the 8 combinations of a way of reading and a filter that we tried; the others are in
[`../data/strip_test.tsv`](../data/strip_test.tsv). "Residual SD" is the SD of what the filter leaves, which the
audit calls the spatial high-pass residual.

Video 1 (`720p30`):

| How the frames are read, and the filter | Residual SD | The same strip: mean, median, largest | XOR 1: mean, median, largest |
|---|---:|---:|---:|
| The audit (page 25) | 14.30 | 0.043, 0.036, 0.741 | 0.028, 0.012, 0.746 |
| Upright, 3 x 3 blur | 4.12 | 0.001, 0.000, 0.143 | 0.001, 0.000, 0.090 |
| As stored, 3 x 3 blur | 4.12 | 0.004, 0.002, 0.151 | 0.003, 0.002, 0.211 |
| **Wrong shape, 3 x 3 blur** | 13.74 | 0.042, 0.038, 0.745 | 0.022, 0.017, 0.748 |

Video 2 (`4K24`):

| How the frames are read, and the filter | Residual SD | The same strip: mean, median, largest | XOR 1: mean, median, largest |
|---|---:|---:|---:|
| The audit (page 25) | 20.29 | 0.479, 0.329, 0.967 | 0.437, 0.301, 0.964 |
| Upright, 3 x 3 blur | 2.89 | 0.010, 0.002, 0.447 | 0.009, 0.002, 0.391 |
| As stored, 3 x 3 blur | 2.89 | 0.012, 0.003, 0.203 | 0.012, 0.003, 0.255 |
| **Wrong shape, 3 x 3 blur** | 20.09 | 0.488, 0.343, 0.969 | 0.449, 0.317, 0.966 |

The same with strips of 21.33 pixels: the share of single strips with a correlation of 0.10, 0.20 and 0.30 or more in
size, for XOR 1 (the shares that the audit calls false-positive rates, page 27):

| How the frames are read, and the filter | Video 1 (720p30) | Video 2 (4K24) |
|---|---:|---:|
| The audit (page 27) | 49.29 / 24.10 / 13.30 % | 91.03 / 80.61 / 52.94 % |
| Upright, 3 x 3 blur | 0.05 / 0.00 / 0.00 % | 0.78 / 0.11 / 0.03 % |
| As stored, 3 x 3 blur | 0.16 / 0.01 / 0.00 % | 0.73 / 0.02 / 0.00 % |
| **Wrong shape, 3 x 3 blur** | 53.93 / 26.69 / 14.94 % | 91.57 / 82.35 / 56.40 % |

What the runs show:

- **One reading comes close to the audit's numbers for both videos: the wrong shape.** A frame has the same number of
  bytes in both shapes, so no program complains. The picture is scrambled: the sky becomes fine horizontal lines, and
  each tree appears many times side by side. With the 3 x 3 blur, the filter that fits the audit's drone numbers, and
  with FFmpeg's frames, this reading gives the audit's 12 means, medians and largest values of page 25 to within
  0.017, its four largest values to within 0.005, and its six shares to within 5 points. The other numbers of page 27
  fit as well: the 12 means, medians and largest values at 21.33 pixels to within 0.015, and the six shares for the
  same strip to within 3.5 points. The residual SDs are 13.74 and 20.09, where the audit has 14.30 and 20.29.
- **A correct read with the same filter gives far smaller values.** Upright or as stored, at either strip width, no
  mean is above 0.013, and the residual SDs are 4.12 and 2.89. The upright frame squeezed to the stored size gives no
  more (0.006 at most).
- **A correct read with a wider blur does not fit either.** A wider blur leaves more of the picture in the residual,
  and all values rise. For video 1, a blur of 20 pixels gives the audit's residual SD (14.31), but a mean of 0.019
  where the audit has 0.043, and 12 % of the single strips at 0.10 or more where the audit has 49 %. A blur of 40
  pixels gives a mean of 0.067, above the audit's, and a share of 37 %. For video 2, a blur of 80 pixels comes near
  the audit's residual SD (20.57 against 20.29) and gives a mean of 0.113, where the audit has 0.479. No width of
  blur gives the SD, the mean and the shares of video 2 together. We tried blurs only. Another kind of filter for the
  controls is a reading that we did not test: the audit lists separate scripts, whose names point to the whole clip
  and to the controls (page 14), so its filters may differ.
- **The audit's strip counts fit the stored width.** The audit gives 337 and 293 frames for the two videos (pages 13,
  25 and 27). That leaves 305 and 261 pairs of frames 32 apart. It counts 8,845 and 23,229 strip samples at 21.33
  pixels (page 27). That is 29 pairs of strips in each of 305 frame pairs, and 89 in each of 261. Frames 1,280 and
  3,840 pixels wide hold 60 and 180 such strips: 30 and 90 pairs, or 29 and 89 if the last strip is left out. Upright
  frames, 720 and 2,160 pixels wide, hold 33 and 101 strips: 16 and 50 pairs. So the counts do not fit vertical
  strips cut from upright frames. They fit the read as stored and the wrong shape alike. The audit itself lists the
  two videos as 1280 x 720 and 3840 x 2160 (pages 13, 16 and 24), which is the stored size, and it nowhere says that
  the videos are upright or turned.
- **The control videos seem to have gone through another program than the drone video, with another decoder.** The
  audit's table marks the drone column as an earlier run (page 25). The change from one frame to the next shows which
  decoder made the frames, because it does not depend on the shape of the frame. Each cell: mean / SD / smallest /
  largest.

  | Change from one frame to the next | The audit (page 25) | FFmpeg's gray picture | OpenCV's reader and gray conversion |
  |---|---:|---:|---:|
  | The drone video | 1.3771 / 3.1541 / 0.0000 / 47.7065 | 1.3771 / 3.1541 / 0.0000 / 47.7065 | 1.3649 / 3.0913 / 0.0000 / 47.0401 |
  | Control video 1 | 6.0031 / 5.1218 / 0.3945 / 23.3136 | 5.9628 / 5.1608 / 0.3245 / 23.3764 | 6.0033 / 5.1217 / 0.3924 / 23.3132 |
  | Control video 2 | 9.2558 / 7.6488 / 0.6816 / 22.1485 | 9.2465 / 7.7081 / 0.6061 / 22.2321 | 9.2564 / 7.6483 / 0.6819 / 22.1480 |

  For the drone video the audit's numbers are FFmpeg's, to the last digit. For the control videos they are not (they
  differ by up to 0.084); they are within 0.003 of OpenCV's.
- **What does not fit, or is not explained.** Our numbers in the wrong shape are near the audit's, not equal to them,
  and the difference has a direction: ours are above the audit's in 30 of the 36 numbers of pages 25 and 27. For the
  small numbers of video 1 the misfit is large in proportion (XOR 1: a mean of 0.022 against 0.028, and a median of
  0.017 against 0.012). With OpenCV's frames, which fit the audit's frame-change numbers better, the wrong shape fits
  its strip numbers worse: the largest values of video 1 are 0.769 and 0.775, where the audit has 0.741 and 0.746,
  and the 12 values of page 25 are within 0.029. And OpenCV's reader, in the version that we used (5.1), turns such a
  video upright and reports the upright size, so that reader alone does not make this error. If the error was made,
  it was in a step that we cannot see.

Anyone with FFmpeg can see both pictures. The first command writes a frame of control video 1 as FFmpeg delivers it.
The second hands the same pixels to a reader that expects the stored size:

    ffmpeg -i VIDEO -frames:v 1 upright.png
    ffmpeg -i VIDEO -frames:v 1 -f rawvideo -pix_fmt gray - | ffmpeg -f rawvideo -pix_fmt gray -s 1280x720 -i - wrong.png

Entry 3 says how we came to know this error (our own first run made it), what follows if the inference is right or
wrong, and what would settle the question: which program and version read the frames, which filter was used, and one
decoded frame of each control video as that program delivers it. If the frames were read correctly, we will correct
this page and entry 3.

### The limits of what we know about the audit's test

- **The code of the audit's test is not public, and its text says that its test used no filter.** That it used one is
  our reading of its numbers and of a title inside one chart (entry 3, "What the audit tested"). The 3 x 3 blur is
  our guess at the filter, the nearest of 12 that we tried by the SD of the residual over all frames (the other 11
  are not in the tool). It gives the audit's means and medians for the drone video to within 0.005, its largest
  values to within 0.04, and a residual SD of 0.41 against 0.42.
- **Our copy counts each pair of neighbor strips from both sides:** strip c of the earlier frame with its neighbor in
  the later frame, and the neighbor in the earlier frame with strip c in the later one. Its sample counts are
  therefore about twice those of the audit's chart on page 17 (129,160 against 64,575, if a sample there is one pair
  of neighbor strips, which is our reading). The two sides are two correlations, so a mean or a share over both is
  not exactly that over one side. We did not compute one side alone.
- **The wrong shape is an inference.** It fits better than each other reading that we tried, and it does not fit
  exactly. A reading that we did not think of may fit as well. One that we thought of and did not test: a correct
  read as stored, with another kind of filter for the controls only.
- **The control videos are the copies in the audit's folder**, with the location data removed. The audit's table
  names the originals.
- **The audit holds numbers from more than one run.** Page 18 gives 0.029 (XOR 1) and 0.285 (the same strip) for the
  drone video, where page 23 gives 0.015 and 0.180; we do not know which frames page 18 is for. Page 17 gives -0.041
  and -0.045 for an iPhone control, where the table on page 25 gives 0.043 and 0.028. Its text says that no run at
  21.33 pixels was made on the drone video, and its charts on pages 17 and 19 show one. We compared with the tables
  on pages 23, 25 and 27 and with the chart on page 17.
