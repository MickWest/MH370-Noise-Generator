# Responses to public criticism

Each entry quotes a public post about this work, or sums it up, with its date, and answers it with numbers and the
work that it led to. New work that a criticism led to is in this repository, so that anyone can repeat it. A
correction that a criticism leads to is also listed in [`../CHANGES.md`](../CHANGES.md). To raise a criticism here, see
[`../CONTRIBUTING.md`](../CONTRIBUTING.md).

The camera shake of the drone video is the subject of another repository,
https://github.com/MickWest/MH370x-Camera-Shake. The parts of these posts about the shake are answered there:
https://github.com/MickWest/MH370x-Camera-Shake/blob/main/docs/RESPONSES.md. This page answers the grain.

## 1. "The same test on a random video"

> If you don't see he's forcing AI to mimick the wiggle frequency, I don't know what to tell you.
>
> If he was sure of his noise debunk, he'd make the same test on a random video with same parameters, but he
> won't, same as @alexboge who only tested sat and drone, no random video.

pyevwry on X, 29 November 2026: https://x.com/pyevwry/status/2127144371040506345

**The claim, for the grain:** the noise result was tested only on the satellite and the drone video, never on
another video with the same settings. (The first paragraph is about the camera shake: see the link above.)

**Done.** In 21 other videos no frame offset stands out; in the drone video offset 36 stands far above the rest (table
below).

[`tools/test_other_video.py`](../tools/test_other_video.py) runs the drone test of this repository
(`tools/drone_test.py search`: Random Seed 0, all 2,048 frame offsets, one frame, three fitted weights and a shift of
up to 1 px for each offset) on any video, with nothing changed. The three weights set how much each of the generator's
three channels counts. Every offset gets the same freedom, so the other 2,047 offsets are the controls. The tool first
scales the video to 1280x720, the size of the drone video, and encodes it again, so that the crop, the band and the
geometry of the test are the same. The check: the drone video itself, through the same scaling and encoding, keeps its
match at offset 36.

**The videos.** 21 other videos. 13 are real: hand-held phone and camcorder videos (by day, at dusk and through night
vision), a dashcam, a hand-held camera on a walk, and military airborne sensor videos, among them a real MQ-9 Reaper
turret video (DOW-UAP-PR051) and the Navy "Gimbal" video. 5 were made with After Effects by their makers' own
account, in the title or the description of the upload: three UFO hoaxes, a film-grain tutorial and a film-grain test.
3 are other UFO videos whose tool is not known: a made-up video by a visual-effects studio, which does not name its
tools, and two uploads of a 2011 video from Jerusalem. The test uses one frame of
each: frame 994, as for the drone video, or a frame inside a shorter video (150 to 700). Every row is in
[`../data/other_videos.tsv`](../data/other_videos.tsv), with the source of each video and the SHA-256 of the copy
used. The other videos are not in this repository; they belong to their makers. Readers who get the same files from
the sources can repeat each row.

| Best of 2,048 frame offsets (NCC) | Best | Next-best offset |
|---|---|---|
| The MH370 drone video, frame 994 (the check) | **0.123** (offset 36) | 0.031 |
| The same, through the same scaling and encoding as the other videos | **0.116** (offset 36) | 0.034 |
| 21 other videos | 0.022 to 0.040, each at a different offset | within 0.008 of the best |

In the drone video one offset stands far above the other 2,047. In the other videos the best offset is a chance
value, and the next best is nearly as high. Why about 0.03 is chance: the best of 2,048 tries is a little above 0 even
when no offset matches, as the 21 other videos show (0.022 to 0.040). What marks a match is one offset far above all
the others.

**The limits.**

- **A power check (added on 30 November 2026).** Would the test find the grain if it were there?
  `tools/test_other_video.py --plant` adds the drone video's own grain, made with the generator, to each other video
  after the scaling and encoding (in its decoded blue-difference plane, frames 0-1488), at the level of the drone's
  grain: the part of the drone's noise that the generator explains (SD 0.095 gray levels in the test's band, at frame
  994). Then the same test runs. Offset 36 comes first in **21 of 21** videos at that level, and in 19 of 21 at half
  of it. It is lost at half in two noisy videos: Bradshaw (an After Effects UFO hoax) and 50nFit (an upload of the
  2011 Jerusalem video). In those two the margin is small at the full level too (0.039 against 0.036, and 0.048
  against 0.037). So for most videos the test would find the generator's grain at the drone's level, and in the
  noisiest it would only just find it. Results: [`../data/other_videos_power.tsv`](../data/other_videos_power.tsv);
  the drone itself, with nothing planted, gives its own 0.116, and with a second copy of its grain 0.228.

  The grain was not planted before the encoding. The planted part is only about 0.1 gray level, below one step of
  8-bit video. An encoding at CRF 12 removes most of it when it is added alone (`--plant-before-encoding` shows it).
  In the drone video the same part rides on its whole grain (SD about 0.8) and keeps 94 % through the same encoding.
  So that order would test the encoder, not the method.
- **The settings are the drone video's.** The test looks for Random Seed 0 at the drone video's grain scale. A video
  made with Add Grain and other settings (another seed, another size, another layer scale) need not match it. So a
  chance value in an After Effects video does not show that its maker did not use Add Grain.

**What this shows and does not show.** It shows that the test does not make a match from any video: in 21 other
videos, among them a real Reaper video and five After Effects videos, no offset stands out. It does not show that no
other video holds this grain. A video that someone made with the same generator and the same settings would match:
that is the point of the test. If you have a video that you think matches, run the tool on it and report the result
([`../CONTRIBUTING.md`](../CONTRIBUTING.md)).

## 2. "Run his repo on just a regular reaper video"

> Micks work is hallucinating - seriously Run his repo on just a regular reaper video , it will tell you the same..
> find one that looks to be gorgon stare. The AI thinks its something else .. easy to compare .. do it?

marklarforever on X, 29 November 2026: https://x.com/marklarforever/status/2127153916056158631

**The claim:** the tests would find the same result in an ordinary video from an MQ-9 Reaper drone.

**Done, and they do not.** DOW-UAP-PR051 is an infrared video from an MQ-9 turret (2021), which the Department of
War released on 22 May 2026. Frame 994 of it gives 0.035 at offset 1973, with the next-best offset at 0.034. The MH370
drone video gives 0.123 at offset 36, with the next-best offset at 0.031.

Five more military airborne sensor videos gave chance values too: the two AARO "South Asia" videos (0.023 and
0.030), a video shown at the Senate hearing of 19 April 2023 (0.022), the Mexican Air Force FLIR video of 2004
(0.036), and the Navy "Gimbal" video (0.034). In each, the next-best offset is within 0.002 of the best. All rows are
in [`../data/other_videos.tsv`](../data/other_videos.tsv).

**"Gorgon Stare".** We have no public video that is known to come from a Gorgon Stare system (a multi-camera drone
surveillance system). The tool runs on any video, so anyone who has one can test it and report the result.

**"Hallucinating".** The results are numbers that code computes from the video file. No step depends on an AI's
judgment of a picture. The generator matches After Effects' own renders (step 1 of the README), and a second
implementation in C gives the same numbers. GitHub's machines repeat the steps from the archived videos. A test that
hallucinated a match would also find one in the Reaper video. It does not.

The work: the tool and the table above.

## 3. "No consistent strip-swap signal"

> Not supported under this test. No consistent strip-swap signal appeared across the full video.

The source is an audit of this repository by Arwen (@arwenevenstarr_ on X), of 4 December 2026:
https://github.com/arwenevenstarmh370x/MW-Repo-Audit-Noise-Grain. It is a PDF of 40 pages, `MW GitHub Audit - Noise
Grain.pdf`. We read it at commit `70fc4ea` (a commit is one saved state of a repository). The SHA-256 of the PDF, a
fingerprint that changes if one byte of the file changes, is
`ac648ba45bdbc77bcad9610c57850ccdfbd017081bb598ddcd754103e411badf`. The two sentences above are the whole verdict
cell of the table on page 23: the audit itself limits its verdict to its own test. The rest of the audit is given
here in our own words, with its page numbers and its numbers.

**Added on 5 December 2026.** After we read it, the audit's repository added a Markdown version of the audit and a
folder with the name `MW Noise Generator scripts`. We looked at both at its commit `93ba89d`. Its README calls the
folder its analysis scripts and pipeline. The folder holds 17 code files. Each is a copy of a file of this
repository's `tools/` and `aftereffects/` folders, byte for byte: it has the same Git hash (Git's fingerprint of a
file's content) as our file in our commits `a4e96df` to `8c20038`, of 1 to 4 December. With them are a description of
our tools and a Word file of objections to them, which this entry does not answer. On its page 14 the audit names
three scripts of its own. None of the three is in the folder. So the code of the audit's test is not public, and the
sentences below that say so still hold. The PDF is the same file as before.

This entry answers the audit's test and its two control videos (pages 13 to 37). Pages 2 to 12 are about how the
README and the other pages of this repository word and order their claims. A reader can judge that from those pages,
and this entry does not answer it. Three points of those pages are taken up at the end. The details, with every run,
are on a page of their own: [`STRIP_TEST.md`](STRIP_TEST.md).

### In short

This repository claims that the grain (the fine noise) of a video that was put on YouTube in 2014, here called the
drone video, was made by Add Grain, an effect of the program Adobe After Effects. Add Grain does not make new noise
for each frame. It has 32 noise pictures and shows them in turn. Each picture is built from vertical strips. When a
picture comes back 32 frames later, its strips are in another order, and a rule gives that order for each pair of
frames ([`ALGORITHM.md`](ALGORITHM.md)). The claim is for frames 0-1488 of the drone video, in one of its two color
planes (called Cb), with strips 21.33 pixels wide, and with the frames counted as frame index = video frame + 36 (the
frame index is the grain's own count of frames). Below, that is **the stated form**.

The audit looked for the repeat in the drone video and did not find it. It also reports high strip correlations for
two iPhone videos, which have no added grain, and it concludes that such a check gives false alarms on ordinary
video. (A correlation says how alike two patterns are; the words are explained below.)

- **The audit tested what a caption and a code comment of ours said, not the exact rule.** Its test differs from the
  stated form in five ways: the strip width, the color plane, the way the picture is taken out of the frames, the
  strip order, and the frames. The audit says itself that it did not test the width of 21.33 pixels on the drone
  video, or the color planes. In our copy of its test, each of the five weakens the repeat, and together they nearly
  hide it.
- **In the stated form the repeat is there.** A new tool, [`tools/strip_swap.py`](../tools/strip_swap.py), uses no
  copy of Add Grain's random numbers: it compares the frames of the video with each other. For frames 32 apart, the
  strips match in the rule's order with a correlation of **+0.335**. For frames 16 and 48 apart, where no noise
  picture comes back, it gives +0.007 and -0.001.
- **The audit's two iPhone videos give nothing in the same test** (-0.009 to +0.005). Their high values in the
  audit's test are not a repeat, and the audit does not say that they are: it puts them down to the scene (pages 25
  and 34). A control at another distance shows that directly. In every way that we read the two files, the value at
  32 frames is nearly the value at 31 and at 33 frames (within 0.013). The audit reports no value for another
  distance than 32 frames.
- **How the audit got values as high as it reports is not known.** The code of its test is not public. Of the ways of
  reading the two files that we tried, one comes near its numbers: the frames read in the wrong shape, which
  scrambles the picture. This is an inference and not a fact.
- **What the audit has right.** Its sentence holds for the second part of the video, frames 1489-3281, where our test
  finds no repeat either. Our copy of its test repeats its numbers for the drone video closely. A strip correlation
  with no control proves little. And for the strip order alone, we had published no control on ordinary video before
  this entry.
- **How sure this is.** The strip test is a second method on the same video, not new data. Its settings were found on
  this video before, and one of them, the number of the first strip, stood in two forms in our pages until this
  answer, and the page that gives the rule had the one that is not exact. It does not name the generator. Nobody
  outside this project has run it yet, and the reviewers of this entry were AI agents of this project.

**The words used here.** A *correlation* is a number from -1 to +1 that says how alike two patterns are: +1 for the
same pattern, and about 0 for noise that is new in each frame. A *control* is the same measurement in a place where
the effect cannot be: here at another distance than 32 frames, or on another video. What counts is how far a result
stands from its controls. The *residual* of a frame is what is left when the picture is taken out of it, so that
mostly noise remains. A *filter* is one way to do that: a frame minus a *blur* (a smoothed copy) of itself keeps only
the fine detail. A *mask* is a number that names a strip order. XOR 1 trades each strip with its neighbor, in the
pairs 0-1, 2-3, 4-5. XOR 3 turns each group of four strips around (0 1 2 3 becomes 3 2 1 0), XOR 7 each group of
eight, and so on up to XOR 63 ([`ALGORITHM.md`](ALGORITHM.md) explains XOR). A *block* is 32 frames in a row that
have the same strip order. The *offset* (here 36) says where the video starts in the grain's count of frames. A
*noise generator* is the program that makes the random numbers of the grain. A correlation "in size" is taken without
its sign.

### What the audit tested

The audit read the files of this repository, and it ran a test of its own on the drone video and on two iPhone
videos. The test, as the audit describes it (pages 21 to 23, 33 and 36): take the decoded brightness of each frame,
cut it into vertical strips 32 pixels wide, and correlate each strip with a strip of the frame 32 later. That strip
is the same strip, or its neighbor in the pairs 0-1, 2-3, 4-5 (XOR 1). It uses no generator.

One step is our reading, not the audit's words. The audit's text says that the test ran on the decoded brightness as
it is. A title inside a chart on page 31 says high-pass brightness, which is a frame with the picture filtered out.
Our copy of the test gives the audit's numbers only with such a filter. With each frame minus its 3 x 3 blur (a blur
over the nearest pixels), it gives 0.178 for the same strip and 0.018 for XOR 1, where the audit has 0.180 and 0.015.
With no filter it gives 0.39 and 0.30. So we read the audit's test as filtered, and the 3 x 3 blur is our guess at
its filter. (The audit does compute a high-pass residual, but it reports it as a measure of fine detail of its own,
on pages 14 and 21, and not as a step of the strip test.)

The audit reports:

1. **No swap in the drone video.** Over all 3,250 frame pairs, the mean correlation with the XOR 1 neighbor is 0.015.
   With the same strip it is 0.180 (pages 21 and 23).
2. **Ordinary video gives high values.** Two iPhone videos with no added grain give 0.043 and 0.479 for the same
   strip, and 0.028 and 0.437 for XOR 1 (page 25). The audit puts these values down to the scene: strips that lie
   side by side share content, motion and compression (pages 25 and 34). It also counts the single strips with a
   correlation of 0.30 or more in size, and calls their share a false-positive rate (13 % and 53 % with strips 21.33
   pixels wide, page 27). It concludes that a check of this kind gives false alarms on ordinary video (page 18).
3. **Faults in this repository** (pages 33 and 34): no proper negative controls; a scene that stays may be taken for
   a strip swap; the self-test of the generator shows only that the code agrees with itself; and the later stages of
   the plug-in were not read.
4. **The dates.** The archived drone file has a tag of 2016, and the capture of the page is of 2014 (pages 15 and
   37).

The audit also says what it did not test: strips of a scaled width such as 21.33 pixels on the drone video, the color
planes, and fitted filters (pages 15, 21, 24, 29 and 36). (Its charts on pages 17 and 19 show a run at 21.33 pixels
on the drone video all the same.)

On page 30 the audit sets out rules for a test at 21.33 pixels: fix the settings first, run the same test on the
control videos, and count a result only if it stands above the same strip and above the controls. The strip test
below was built with those rules in view. Four of its settings were stated before the audit, in the first public
version of this repository (commit `8e6ff83` of 28 November 2026): the 21.33 pixels in `docs/ALGORITHM.md`, the Cb
plane in `docs/METHOD.md`, and frames 0-1488 and "video frame + 36" in the README.

**One setting stood in two forms in our pages before the audit: the number of the first strip.** Add Grain numbers
the strip at the left edge 8, not 0. That follows from the seed formula, which has x + 256, and 256 / 32 = 8. The
formula was in the first public version, in [`ALGORITHM.md`](ALGORITHM.md) and in the generator's code, and the
code's `column()` routine has the 8 too. [`SHARED.md`](SHARED.md), added six hours after the first version (commit
`eb5b81b`), gives the 60 strips of a drone frame the keys "(8 to 67) XOR (index / 32, rounded down)": that is the
exact form. [`CLEAN.md`](CLEAN.md) has given the key as a formula, (8 + c) XOR (F >> 5), since 30 November (commit
`78d94c6`), and the cleaning tool of that commit builds the grain of each drone frame with it. Since 1 December
(commit `fea95ac`) that page also works one pair out: column 0 of drone frame 32 is column 3 of frame 0. But the
sentence on the strip order in `ALGORITHM.md`, the page that gives the rule, was shorter: strip c shows the tiles of
strip c XOR d. It does not say that c counts from 8, and the page's examples (since 1 December) count the strips from
0; read that way (the short form), it is not exact from d = 15 on. These pages did not agree with that sentence until
4 December, the day of this answer ("Counted exactly"), and a reader who followed it would most likely have built the
short form. With the short form the repeat is still there (+0.299 at 32 frames, against -0.006 and -0.002 at 31 and
33), but the search over all offsets (below) returns 1828 and not 36. At the offset 36, in the 160 frame pairs where
the two forms give different orders, the exact form gives +0.331 and the short form +0.006. With its own best offset,
1828, the short form does much better: +0.326 over the 1,409 frame pairs where it has a value, where the exact form
at the offset 36 gives +0.339. So the video fits the exact form better, but by a margin that is small when the short
form may choose its offset ([`STRIP_TEST.md`](STRIP_TEST.md) has the pairs where they differ). The order for any pair
of frames follows from those keys (strip c shows the tiles of strip ((c + 8) XOR d) - 8). That formula, and the list
of the masks for frames 32 apart, we first wrote on 4 December.

### What is right in it

- **No hidden text.** The audit searched every Markdown file for text that a reader does not see, such as
  instructions to an AI, and found none (pages 13 and 36). There is none.
- **Its numbers for the drone video can be repeated closely.** Our copy of its test gives its two means for the drone
  video to within 0.004 (0.002 and 0.003; [`STRIP_TEST.md`](STRIP_TEST.md) has the digits, and what does not
  fit). Its result is right for the test that it ran, and the audit itself limits the result to that test. We do not
  dispute it.
- **Its sentence holds for the second part of the video.** Frames 1489-3281, 55 % of all frames, are replays of
  parts of frames 0-1488 and black frames ([`METHOD.md`](METHOD.md#how-much-of-each-video-is-tested)). The strip
  test finds no repeat there (+0.004, +0.006, +0.002 at 32, 31 and 33 frames). The claim of this repository is for
  frames 0-1488.
- **A strip correlation with no control proves little, because a scene gives one too.** The audit says that the
  strips of ordinary video correlate over 32 frames because they share the scene (pages 25 and 34), and that the high
  value for the same strip in the drone video comes from stretches where the picture stands still (pages 21 and 22).
  Both are right. A picture that stays comes back 32 frames later too. That is why the strip test prints the same
  numbers for other distances than 32 frames.
- **For the strip order alone, we had published no control on ordinary video.** The controls that this repository had
  before the audit are controls of the tests with the generator (entry 1). For the claim that a noise picture comes
  back with its strips in another order, no page gave a number for an ordinary camera video. On that point the audit
  was right (its page 33). The first such controls are in this entry.
- **The self-test and the 2016 tag.** `addgrain_noise.py --selftest` shows that the code does what it says, and no
  more. The evidence about the videos is in the other tests, and [`ALGORITHM.md`](ALGORITHM.md) lists what was not
  read in the plug-in. The archived drone file is YouTube's own re-encode (a second compression) of August 2016 of
  the 2014 upload, as [`PROVENANCE.md`](PROVENANCE.md) says.
- **A caption and a code comment of ours said what the audit tested.** The figure "How the grain repeats" says in its
  own labels that 32 frames later strip c holds strip c XOR 1. Since 1 December its caption in
  [`ALGORITHM.md`](ALGORITHM.md) also said "neighbor strips swapped (XOR 1)". That is right for the first block of 32
  frames, from which the figure counts, and not for every pair of frames 32 apart. A comment in the self-test of the
  generator, [`tools/addgrain_noise.py`](../tools/addgrain_noise.py), said the same from the first version: "frame +
  32: strip c shows strip c XOR 1". It is right for the pair of frames that the self-test checks, 5 and 37, and it
  did not name them. The audit ran that self-test (its pages 14 and 21). The audit gives 30 November as the date of
  its copy (pages 1 and 5), but the copy very probably held that caption: page 5 cites our change notes of 1
  December, and page 20 cites the caption's last sentence, "Camera noise never does this", as a sentence of
  `docs/ALGORITHM.md`. The rule for the mask, d = (F1 >> 5) XOR (F2 >> 5), was in that page from the first version,
  and two pages have shown one pair of frames 32 apart that is not XOR 1: [`SITREC.md`](SITREC.md) since the first
  version (frames 658 and 690, XOR 3), and [`CLEAN.md`](CLEAN.md) since 1 December (frames 0 and 32, where column 0
  shows column 3). But no page spelled out what the rule gives for all frames 32 apart, and the figure and its
  caption said XOR 1. So the audit tested what our figure and our comment said. Both pages now have a note under the
  figure, and since 5 December the comment names its pair of frames and gives the rule for the mask. And the README
  gave the strip width only as "about 21 pixels".

### The drone video

**The audit's test differs from the stated form in five ways.**

1. **The strip width.** The grain layer is shown at 2/3 size, so its 32-pixel strips are 21.33 pixels wide in the
   video ([`ALGORITHM.md`](ALGORITHM.md); claim G4 of [`VERIFY.md`](VERIFY.md)). The audit used 32 pixels, and says
   so (pages 21, 23 and 36). A strip of the wrong width holds parts of two or more strips of the grain.
2. **The plane.** The drone video is in false color (a thermal picture shown in a color palette), and its grain is
   clearest in the Cb plane ([`METHOD.md`](METHOD.md)). The audit used the brightness, and says so.
3. **The way the picture is taken out.** The strip test takes the picture out in time: each frame minus the mean of
   the 8 frames before it and the 8 after it. Our reading of the audit's filter is each frame minus its own 3 x 3
   blur. Why that filter costs so much of the repeat was not tested. The cause is not the picture that it leaves in
   the frame: a wider blur leaves more of the picture in, and it gives more of the repeat (below).
4. **One strip order of six.** For two frames 32 apart the rule gives XOR 1 only in every second block of 32 frames.
   In the other blocks of frames 0-1488 it gives XOR 3, 7, 15, 31 or 63. A test of XOR 1 alone looks at half of the
   frames.
5. **The frames.** The audit took the mean over all 3,282 frames. The claim is for frames 0-1488.

And the audit reports no value for another distance than 32 frames. Without one, a repeat cannot be told from a
picture that stays.

From the stated form to the audit's test, one change at a time. Each number is the mean correlation over the strips
of a frame pair, and then over the frame pairs.

| The stated form with one thing changed | Frames 32 apart | 31 apart (control) | 33 apart (control) |
|---|---:|---:|---:|
| Nothing changed | +0.335 | -0.006 | -0.003 |
| Strips of 32 pixels | +0.074 | -0.005 | -0.001 |
| The brightness (FFmpeg's gray picture) in place of the Cb plane | +0.171 | +0.002 | +0.009 |
| Each frame minus its own 3 x 3 blur, in place of the mean of its neighbor frames | +0.085 | +0.033 | +0.033 |
| XOR 1 for every frame pair | +0.183 | -0.006 | -0.002 |
| All 3,282 frames | +0.161 | 0.000 | 0.000 |
| Only the frames after 1488 (replays and black frames) | +0.004 | +0.006 | +0.002 |
| All five changes together: our copy of the audit's test | +0.017 | +0.013 | +0.013 |
| The audit's own number (page 23; a mean over all single strips) | 0.015 | not reported | not reported |

Each of the five changes alone leaves a value above its controls. (The row for the frames after 1488 is not one of
the five: those frames have no repeat to find.) All five together leave +0.017 against +0.013 and +0.013. A small
trace of the repeat is left even so: in our copy of the audit's test, XOR 1 at 32 frames stands above the mean of 31
and 33 frames in 42 of 46 blocks of frames 0-1488, and in 23 of 50 blocks after them. So, as far as our copy shows,
the five changes nearly hide the repeat, and they do not remove it.

**What the stated form finds.** The tool uses no generator and no fitted filter; the rule and the settings above are
put in. The runs behind each point are in [`STRIP_TEST.md`](STRIP_TEST.md).

- **The repeat is there.** In frames 0-1488 the mean at the rule's mask is **+0.335** over 1,441 frame pairs. For
  frames 16 and 48 apart it is +0.007 and -0.001; for frames 31 and 33 apart, -0.006 and -0.003. The same strip, with
  no change of order, gives +0.050 at 32 frames. (The audit's page 30 asks for the same strip beside each result.)
- **The order is the rule's order.** In 91.9 % of the frame pairs, the rule's mask gives the highest value of the six
  masks. At 31, 33, 16 and 48 frames the same count is 13.6 %, 14.8 %, 15.0 % and 14.7 %.
- **The repeat does not need the frames around a pair.** With each frame minus its own blur (sigma 4 pixels of the
  color plane) in place of the mean of its neighbor frames, the test reads only the two frames of a pair. It gives
  +0.302 at 32 frames, against +0.066, +0.066, +0.049 and +0.042 at 31, 33, 16 and 48. The controls are higher there.
  Our reading: such a filter leaves a part of the picture in, and a picture gives about the same at every distance.
  (With this filter 31 and 33 frames stand 0.017 to 0.025 above 16 and 48. We did not test why.)
- **A search over all 2,048 offsets returns 36**, the offset that the generator search found on frame 994 by another
  method. This holds with the strips numbered from 8. On the 23 other videos of this entry the same search finds
  +0.019 at most. The search does not fix the offset alone: many offsets share strip orders with 36.
- **The controls at 31 and 33 frames are poor controls alone.** Taking the picture out in time puts a small part of
  the repeat, with a minus sign, into every distance from 24 to 40 frames. At 31 and 33 frames something that we did
  not identify adds about 0.02, so those two read near zero because two small effects nearly cancel. The controls at
  16 and 48 frames are outside that range. An AI reviewer of this entry (a Claude agent) found this. The value at 32
  frames stands more than 0.24 above every other distance from 1 to 49 frames that we ran.
- **More checks.** The repeat is there again at 64, 96 and 128 frames (+0.379, +0.313 and +0.353), in the orders that
  the rule gives for those distances. These orders follow from the orders at 32 frames, so this is a check and not a
  second result. The other color plane, Cr, shows the repeat too (+0.237). A known Add Grain render, which has no
  picture and was never compressed, gives +0.974 at 32 frames, and -0.003, -0.002 and -0.004 at 31, 33 and 16. The
  drone video gives less. Our reading, which we did not test with this tool: the video compression removed a part of
  its grain.

### The two control videos

The audit's README links a Google Drive folder with its two iPhone videos, and says that the location data was
removed from them. We downloaded the copies there (`iphone_control_720p30_nometadata.mov` and
`iphone_control_4k24_nometadata.mov`; their SHA-256 are in [`../data/strip_test.tsv`](../data/strip_test.tsv)). Both
are hand-held pans across a blue sky, with trees at the edge of the picture; the second also passes the sun.

Both are upright (portrait) videos that are stored on their side. The file holds frames of 1280 x 720 and 3840 x 2160
pixels and a flag that tells a player to turn them by 90 degrees. A player then shows 720 x 1280 and 2160 x 3840. So
a program can read these files in three ways. "Upright" means the frames as a player shows them. "As stored" means
the frames as the file holds them; vertical strips of the stored frame are horizontal bands of the upright one. The
"wrong shape" is an error: the pixels of the upright frame, which is 720 pixels wide, are put into rows of the stored
width, 1280 pixels. The picture is then scrambled (more on this below).

**What does not depend on how the audit read them.** The table gives the audit's kind of test on both videos:
brightness, strips of 32 pixels, means over single strips. Each cell holds three numbers: for frames 32, 31 and 33
apart.

| How the frames are read, and the filter | Video 1: the same strip | Video 1: XOR 1 | Video 2: the same strip | Video 2: XOR 1 |
|---|---:|---:|---:|---:|
| Upright, no filter | 0.613 / 0.618 / 0.607 | 0.612 / 0.618 / 0.607 | 0.686 / 0.689 / 0.684 | 0.686 / 0.689 / 0.684 |
| Upright, each frame minus its 3 x 3 blur | 0.001 / 0.001 / 0.001 | 0.001 / 0.001 / 0.001 | 0.010 / 0.010 / 0.009 | 0.009 / 0.009 / 0.009 |
| Wrong shape, 3 x 3 blur | 0.042 / 0.049 / 0.033 | 0.022 / 0.029 / 0.017 | 0.488 / 0.490 / 0.486 | 0.449 / 0.451 / 0.447 |

In every cell the three numbers are nearly the same. So whatever a row measures, it is not something that comes back
after 32 frames. It is the picture: a strip of sky looks like the same strip a second later, and like the strip
beside it. That is the audit's own account of such values (pages 25 and 34), and it is right. We made 60 runs on the
two videos in all, 30 forms of the test on each ([`STRIP_TEST.md`](STRIP_TEST.md), part 2). In every one, the value
at 32 frames is within 0.013 of the values at 31 and 33 frames, and it is never above both by more than 0.002.

**The stated form on the two videos.** The mean at the rule's mask in the Cb plane, for frames 32, 31 and 33 apart:

| The strip test in the stated form | Video 1 (720p30): 32 / 31 / 33 | Video 2 (4K24): 32 / 31 / 33 |
|---|---:|---:|
| Upright | -0.005 / -0.003 / -0.003 | -0.004 / -0.005 / -0.003 |
| As stored (on its side) | +0.005 / +0.005 / +0.005 | +0.002 / +0.001 / +0.004 |
| Scaled to the drone video's frame size, 1280 x 720 (this squeezes an upright frame) | -0.008 / -0.006 / -0.008 | -0.006 / -0.008 / -0.003 |
| Scaled and encoded again, aimed at the drone file's bit rate | -0.009 / -0.008 / -0.008 | -0.008 / -0.009 / -0.007 |

In every cell 32 frames gives what the controls give. The drone video gives +0.335 against -0.006 and -0.003. In the
brightness plane the last two rows give -0.029 to +0.002. The last row follows a rule of the audit's page 30: a
control that was encoded again like the video under test ([`STRIP_TEST.md`](STRIP_TEST.md), part 2, says how we made
it). The test with the generator (`tools/test_other_video.py`) finds nothing in the two videos either: its best of
2,048 offsets scores 0.035 and 0.038, inside the range of the 21 other videos of entry 1 (0.022 to 0.040), where the
drone video gives 0.123. And on those 21 videos the strip test gives -0.003 to +0.007 at 32 frames, -0.010 to +0.007
at 31 and -0.004 to +0.004 at 33 in the Cb plane.

**How the audit got values as high as it reports is not known. What follows is an inference.** The audit does not
publish the code of its test, and it does not say what program decoded the frames. Nobody but its author can confirm
what follows. A correct read of the two files, upright or as stored, with the filter that fits the audit's drone
numbers, gives no mean above 0.013, where the audit has 0.027 to 0.484. Of 8 combinations of a way of reading and a
filter that we tried, one comes near the audit's numbers for both videos: the wrong shape. With FFmpeg's frames it
gives the audit's 12 means, medians and largest values of page 25 to within 0.017. The audit's own strip counts fit
frames of the stored width, and not vertical strips cut from upright frames. The fit is near and not exact, and some
things do not fit. Our numbers are above the audit's in 30 of 36. And OpenCV's frames, which fit the audit's
frame-change numbers better than FFmpeg's, fit its strip numbers worse in the wrong shape. Part 2 of
[`STRIP_TEST.md`](STRIP_TEST.md) has the tables, what does not fit, and two FFmpeg commands that show the scrambled
picture.

We know this error because our own first run made it. That run read FFmpeg's frames, which are upright (720 x 1280),
in the size that the file reports (1280 x 720). It gave numbers close to the audit's, and we took them for a repeat
of the audit's result. The finished tool takes the size from a decoded frame. Its values were many times smaller, and
that is how the error was found. The tool can repeat the error on purpose (`--read-as`).

If the inference is right, the audit's numbers for the iPhone videos measure a scrambled picture and not ordinary
video. If it is wrong, the first part of this section still stands. The drone video has no rotation flag, so none of
this touches the audit's numbers for the drone video. We ask the author to publish the code of the test. Short of
that, three things would settle it: which program and version read the frames, which filter was used, and one decoded
frame of each control video as that program delivers it. If the frames were read correctly, we will correct this
entry.

### The audit's other points

- **Negative controls** (page 33). For the strip order alone the audit was right, as said above. The tests with the
  generator had controls of two kinds before the audit: wrong settings on the same pixels (the 2,047 other offsets of
  the search, and 200 random settings of the generator in each of 24 satellite tests), and the 21 other videos of
  entry 1, 13 of them real camera and sensor videos.
- **Shares above a threshold** (pages 27 and 33). The audit gives the share of single strips whose correlation is
  above a threshold in size, and calls it a false-positive rate. No test of this repository uses a threshold on a
  single strip. Each test asks whether the predicted setting scores above wrong settings on the same pixels.
- **"Camera noise never does this"** (the caption of the figure "How the grain repeats"; the audit, pages 20 and 29).
  "This" is a noise picture that comes back 32 frames later with its strips in another order. When the audit read
  that sentence, no measurement on a camera video stood beside it. One does now: in the stated form, the audit's two
  iPhone videos and the 21 other videos of entry 1 give -0.009 to +0.007 at 32 frames, and -0.010 to +0.007 at 31 and
  33 frames. That is 23 videos, not every camera. The audit's counter-example is its 4K24 control (0.479 and 0.437).
  The audit itself puts those values down to the scene (page 25), and they are nearly the same at 31 and 33 frames in
  every reading. So they are not a noise picture that comes back after 32 frames.

### The limits

The main ones, in short. The full list, with the numbers, is in [`STRIP_TEST.md`](STRIP_TEST.md).

- **A second method on the same video, not new data.** The repeat, its strip width and its strip order were first
  found on this video by a pattern search of the same kind (Sitrec's Noise Pattern Detection; see the README). The
  tool adds fixed settings, a command line and controls.
- **Not everything was fixed in advance:** the number of the first strip stood in two forms in our pages, and the
  page that gives the rule had the one that is not exact (above); and the way the picture is taken out was chosen for
  the tool with the video in view. The runs that change one setting at a time were made after the result was known.
- **No error bar.** The frame pairs are not independent, and the blocks of 32 frames are not equal measurements:
  their means run from -0.037 to +0.646, and they are lower where the residual is larger (a correlation of -0.73).
- **The test does not name the generator.** Any generator that put its strips in this order would pass. That the
  random numbers are Add Grain's is the result of the tests with the generator (README, steps 3 and 4).
- **One file.** The only drone file here is YouTube's re-encode of 2016 of the 2014 upload.
- **What we say about the audit's own runs is a reading.** The code of its test is not public. That its test used a
  filter, and that its control videos were read in the wrong shape, are inferences from its numbers. Our copy of its
  test is close to its numbers, not equal.
- **Nobody outside this project has run the test.**

### What this shows and does not show

Our copy of the audit's test gives the audit's negative result for the drone video. The stated form, on the same
file, finds the repeat at 32 frames and not at 16, 31, 33 or 48. So, as far as our copy shows, the audit's negative
result comes from the form of its test, and the audit itself limits its verdict to that form. The audit's two control
videos give no repeat at 32 frames, in the audit's kind of test or in ours. This entry does not show how the audit
got its numbers for those videos: the wrong shape is an inference. It does not show who made the videos or when; the
README says what the grain result shows and what it does not.

Three points of the audit's first pages hold for this entry too. The audit says that this repository checks itself
with its own files, tools and expected numbers (page 3). It says that the reviewers of this repository are AI agents
in roles, which cannot stand in for an independent person (pages 3 and 9). And it says that a repository's own
framing can make an outside result look like a departure from a standard (page 3; page 12 makes a kindred point,
about who decides and records the answers, and page 40 puts it to readers as a question). This entry is a case of all
three. The strip test is ours. "The stated form" is our standard, and the entry measures the audit's test against it.
The answer is written, decided and recorded by us, in our own file. The reviewers of this entry were AI agents of
this project (Claude agents; [`../CHANGES.md`](../CHANGES.md) says what each round found). Nobody outside the project
has checked the work yet. A check with other code is welcome ([`VERIFY.md`](VERIFY.md),
[`../CONTRIBUTING.md`](../CONTRIBUTING.md)).

The work: [`../tools/strip_swap.py`](../tools/strip_swap.py), [`STRIP_TEST.md`](STRIP_TEST.md),
[`../data/strip_test.tsv`](../data/strip_test.tsv),
[`../data/strip_test_distances.tsv`](../data/strip_test_distances.tsv), the exact strip order in
[`ALGORITHM.md`](ALGORITHM.md), and the entry of 4 December 2026 in [`../CHANGES.md`](../CHANGES.md).

## 4. "Hard-coded" settings of the drone test

A post on X of 6 December 2026 lists the settings of the drone test and asks whether it reads the code right. The
post is in a thread that also quotes the audit of entry 3. Its points, in our words (we do not link the post here):

1. `tools/run.sh` does not run [`tools/test_other_video.py`](../tools/test_other_video.py), and
   [`tools/compare_expected.py`](../tools/compare_expected.py) does not grade the other videos. (A post of 5 December
   in the same thread said that `run.sh` "scrubs" the tests on other videos.)
2. [`tools/drone_test.py`](../tools/drone_test.py) searches frame 994 only, and fits its filter of 75 values on
   frames 994 and 1026.
3. The code changes almost every hour.
4. The test uses one color plane of low resolution (Cb), smooths it heavily, and sets by hand the frame (994), the
   scale (2/3), the offset (36) and the frames (0-1488, the first half of the video).
5. The After Effects scripts came on 5 December, five days after the video was called synthetic.
6. The post of 5 December said that this repository calls a frame a match when 1 of its 44 strips matches. The new
   post agrees that this was too simple.

### In short

**What the post gets right.** Points 1 and 2, and part of point 4. Each setting of the drone test was one choice, and
the tools gave no way to change most of them. `run.sh` did not run the test on other videos, and nothing graded it.
The search read 100 rows of the frame that were fixed in the code, and the scan fitted its filter on two frames that
were fixed in the code. Before this post we had not run the public search on other frames, and it has a weakness that
we did not know: where the airliner is in those 100 rows, the search loses offset 36 (2 of 14 frames) or finds it by
a small margin (4 of 14).

**What is new.** Each setting is now an option of the tool, and `run.sh` runs and grades the other videos. The runs
below change one setting at a time:

- **Frames.** Where the search reads the emptiest 100 rows of each frame, offset 36 is first of 2,048 offsets in 14
  of 14 frames (every 100th frame).
- **Fit frames.** Fitted on other frames, the 75 values give the published result: 206 of 206 held-out frames.
- **Plane and band.** In Cr and in brightness the match is weaker, because the grain is 3 to 10 times weaker there,
  and it is there: 199 and 200 of 206 frames in the scan. With no fine blur, or with a wider band, 206 of 206.
- **Scale.** At a wrong layer scale no offset stands out.
- **Other videos.** The graded step, on our copies of the 21 videos: no match in 21 of 21, as in entry 1, and the
  drone video through the same scaling keeps offset 36.

**What does not change: the 75 values cannot make a match.** They describe how the grain shows in the video: its
blur, and how much each of the generator's three channels moves Cb. They are fitted on two frames and then frozen.
Fitted at offset 36 they score a median of 0.167 on 206 other frames. Fitted in the same way at a wrong offset (37,
100 or 1000), they fit their two frames near the level of chance (0.018 to 0.024; 75 values fitted to random numbers
give about 0.016 on these 296,360 values) and score about 0 on the 206 other frames (medians -0.001 to 0.007). And
the search, which finds offset 36, fits 3 values for each offset, the same for all 2,048 offsets.

### Point by point

**1. The other videos were not in `run.sh`, and nothing graded them. Right.** No version of `tools/run.sh` has run
`tools/test_other_video.py` (`git log -p -- tools/run.sh`), and [`EXPECTED.md`](EXPECTED.md) said "not in
`tools/run.sh`". So the tool was not taken out ("scrubs"); it was never in. But a reader who ran `run.sh` got no test
on another video and no grade, and that was a gap. The results on the 21 videos were in
[`../data/other_videos.tsv`](../data/other_videos.tsv) and in entry 1.

New: `bash tools/run.sh other [VIDEO ...]` runs the drone video through the same scaling and encoding as the other
videos, then each video given (by default every file in `videos/other/`).
[`tools/compare_expected.py`](../tools/compare_expected.py) grades each output. The drone must give offset 36 (NCC
0.116, within 0.010). Any other video must give no match: offset 36 not first, and the best offset below 0.06 (the 21
videos of entry 1 gave 0.022 to 0.040). The step is part of `bash tools/run.sh long` and of the GitHub workflow. The
21 videos are not in this repository (they belong to their makers), so on GitHub the step runs the drone only. We ran
it on our copies of all 21 (below).

**2. One frame for the search, two frames for the filter. Right.** Frame 994 was the default of `--frame`, so a
reader could give another frame. But the search read crop rows 100-200, fixed in the code, and the scan's two fit
frames were fixed in the code. New options: `search --frame` takes a list of frames (each one is searched alone), and
`search --rows` takes other rows, or `auto`: the 100 rows with the smallest residual, which are the emptiest sky (the
rule looks at the frame only, not at any prediction). `scan --fit` takes other fit frames.

**3. "Almost every hour". Not right.** The repository has 30 commits in the 9 days from 28 November to 6 December, at
most 6 in a day. The three files that compute the drone test,
[`tools/addgrain_noise.py`](../tools/addgrain_noise.py), [`tools/common.py`](../tools/common.py) and
[`tools/drone_test.py`](../tools/drone_test.py), are those of the first commit; the two later commits to them changed
one comment each. The other commits added tests, pages and answers to criticism, and [`../CHANGES.md`](../CHANGES.md)
lists each one. This entry adds options to `drone_test.py`. With no option it computes what it computed before: the
search on frame 994 and the scan give the published numbers again.

**4. The settings.** Three of the six are choices of the test: the frame, the plane and the band-pass. The runs below
change each one. Three are not choices:

- **The scale 2/3** was measured on the video, from the width of the noise strips (21.33 pixels = 32 x 2/3,
  [`METHOD.md`](METHOD.md)), and it is what a 1920 x 1080 layer in a 1280 x 720 video gives. No step searches or fits
  it. New: `--grain-px` sets another scale (below).
- **The offset 36** is the output of the search: the best of 2,048 offsets, each with the same freedom. The camera
  shake of the same video gives frame 36 too, from the motion and with no grain
  (https://github.com/MickWest/MH370x-Camera-Shake).
- **Frames 0-1488** are the first section of the video at normal speed. After it come black frames and replays of
  parts of frames 0-1488, which carry the grain of the frames that they copy
  ([`METHOD.md`](METHOD.md#how-much-of-each-video-is-tested); [`tools/replays.py`](../tools/replays.py) checks it).
  So Add Grain's noise for the frame numbers 1489-3281 is not in those frames. New: the two slow replays were cleaned
  with the grain of their source frames ([`CLEAN.md`](CLEAN.md#the-slow-replays)). With nothing fitted on the
  replays, that grain takes 75 % of the variance of their fine detail away, and a wrong grain adds to it in 69 of 69
  held pictures.

**"Heavily smoothed": not right.** The band-pass is a Gaussian blur of 0.6 Cb pixels minus a blur of 2.5 Cb pixels.
It takes the scene away and keeps the fine detail. New: `--band` sets another band-pass (below).

**Cb: right, and the reason.** The video is false color, and the grain went on before the color ramp. So one unit of
grain moves Cb 3.4 to 3.8 times as far as Cr, and 8.2 to 9.6 times as far as brightness
([`EXPECTED.md`](EXPECTED.md), row `fit` of the cleaning: Cb -83.8 / -67.5 / -64.4 levels for each unit of grain at
three places on the ramp, Cr +24.4 / +18.0 / +17.0, brightness -9.7 / -8.2 / -6.7). Cb has half the resolution of the
brightness (640 x 360), because the file stores color at half resolution. New: `--plane Y` or `Cr` (below).

**5. The After Effects scripts. Right about the date, not about what came before.** The test inside After Effects,
[`aftereffects/drone_grain_test.jsx`](../aftereffects/drone_grain_test.jsx), came on 5 December (commit `c8bcbe4`), 7
days after the repository was published on 28 November. The first commit already had
[`aftereffects/make_renders.jsx`](../aftereffects/make_renders.jsx), the render samples that it made, and
[`tools/check_render.py`](../tools/check_render.py): the generator against renders of After Effects itself (step 1 of
the README, NCC 0.949 to 0.977).

**6. "1 of 44 strips". Withdrawn by the post.** No test here calls a frame a match from one strip. The search
compares the whole crop (478 x 100 Cb pixels) with the prediction for each offset. The strip test takes the mean over
every strip of every frame pair ([`STRIP_TEST.md`](STRIP_TEST.md)).

### The new runs

All with [`tools/drone_test.py`](../tools/drone_test.py) on the drone video in `videos/`, on 6 December 2026 (numpy
2.4.6, OpenCV 5.1.0). Each run changes one setting and keeps the others. The outputs are not in the repository; the
commands at the end of this entry make them again.

**The search on 14 frames** (`search --frame 100,200,...,1400`: every 100th frame, chosen before the runs). Each
frame is searched alone, over all 2,048 offsets, each with its own 3 weights and shift. The residual SD is the
standard deviation of what the search reads, in gray levels: about 0.8 in empty sky, more where the airliner or its
contrail is in the rows. The emptiest rows are the 100 rows with the smallest residual SD (`--rows auto`).

| Frame | Rows 100-200: residual SD | Offset 36 | Best other offset | Rank of 36 | Emptiest rows | Residual SD | Offset 36 | Best other offset | Rank of 36 |
|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| 100 | 0.95 | 0.101 | 0.036 | 1 | 0-100 | 0.76 | 0.058 | 0.034 | 1 |
| 200 | 1.00 | 0.093 | 0.033 | 1 | 50-150 | 0.89 | 0.111 | 0.035 | 1 |
| 300 | 1.44 | 0.081 | 0.032 | 1 | 0-100 | 0.86 | 0.113 | 0.034 | 1 |
| 400 | 2.38 | 0.039 | 0.034 | 1 | 0-100 | 0.80 | 0.110 | 0.032 | 1 |
| 500 | 3.56 | 0.032 | 0.037 | 3 | 0-100 | 0.75 | 0.121 | 0.032 | 1 |
| 600 | 4.74 | 0.040 | 0.038 | 1 | 250-350 | 0.75 | 0.163 | 0.029 | 1 |
| 700 | 0.83 | 0.119 | 0.032 | 1 | 0-100 | 0.77 | 0.110 | 0.033 | 1 |
| 800 | 3.00 | 0.043 | 0.038 | 1 | 250-350 | 0.80 | 0.130 | 0.034 | 1 |
| 900 | 4.15 | 0.034 | 0.031 | 1 | 25-125 | 0.97 | 0.106 | 0.034 | 1 |
| 1000 | 0.81 | 0.121 | 0.033 | 1 | 0-100 | 0.74 | 0.097 | 0.030 | 1 |
| 1100 | 5.75 | 0.010 | 0.030 | 1,859 | 250-350 | 0.85 | 0.126 | 0.035 | 1 |
| 1200 | 3.04 | 0.045 | 0.028 | 1 | 25-125 | 0.72 | 0.160 | 0.032 | 1 |
| 1300 | 0.79 | 0.140 | 0.034 | 1 | 0-100 | 0.76 | 0.140 | 0.031 | 1 |
| 1400 | 1.72 | 0.051 | 0.033 | 1 | 0-100 | 0.73 | 0.101 | 0.035 | 1 |

With rows 100-200, offset 36 is first in 12 of 14 frames. In frames 400, 600, 800 and 900 its lead is small (0.002 to
0.005), and in frames 500 and 1100 it loses (rank 3 and rank 1,859). In seven frames the residual SD in rows 100-200
is 2.4 to 5.8, and we looked at each: the airliner is in those rows. They are the six weak frames and frame 1200,
where offset 36 wins at 0.045 against 0.028. In the other seven frames (SD 0.79 to 1.72) it wins at 0.051 to 0.140.
In the emptiest rows of the same 14 frames, offset 36 is first in 14 of 14, at 0.058 to 0.163, against 0.029 to 0.035
for the best other offset. The published search (frame 994, rows 100-200, residual SD 0.77) is one of the clean
cases.

**The scan with other settings** (`scan`): the 75 values fitted on two frames and frozen, then 206 other frames
scored at the offset and at five control offsets (one frame off, and 32 and 64 frames off).

| Run | Fit on its two frames (NCC) | Held-out frames: median NCC (lowest to highest) | Above all five controls | Controls: medians |
|---|---:|---|---:|---|
| As published: Cb, band 0.6-2.5, fit 994 and 1026, offset 36 | 0.323 | 0.167 (0.027 to 0.394) | 206 of 206 | -0.012 to +0.017 |
| Fit on frames 300 and 332 | 0.218 | 0.166 (0.027 to 0.399) | 206 of 206 | -0.011 to +0.016 |
| Fit on frames 1300 and 1332 | 0.358 | 0.166 (0.026 to 0.400) | 206 of 206 | -0.012 to +0.016 |
| Brightness (Y) in place of Cb | 0.127 | 0.050 (0.006 to 0.184) | 200 of 206 | -0.005 to +0.007 |
| Cr in place of Cb | 0.162 | 0.089 (-0.006 to 0.203) | 199 of 206 | -0.007 to +0.014 |
| No fine blur (band 0-2.5) | 0.250 | 0.135 (0.021 to 0.314) | 206 of 206 | -0.009 to +0.014 |
| A wider band (0-6) | 0.486 | 0.245 (0.044 to 0.524) | 206 of 206 | -0.026 to +0.017 |
| Fitted at offset 37 (wrong) | 0.024 | 0.007 (-0.015 to 0.037) | 0 of 206 | +0.000 to +0.127 |
| Fitted at offset 100 (wrong) | 0.018 | -0.001 (-0.017 to 0.015) | 28 of 206 | +0.000 to +0.004 |
| Fitted at offset 1000 (wrong) | 0.021 | -0.000 (-0.018 to 0.019) | 31 of 206 | -0.001 to +0.001 |

- **The fit frames do not matter.** Fitted on frames 300 and 332, or on 1300 and 1332, the scan gives 206 of 206 and
  a median of 0.166, as with 994 and 1026 (0.167).
- **Brightness and Cr** hold less of the grain, and the scan finds it there too, at a lower level: medians 0.050 and
  0.089, above all five controls in 200 and 199 of 206 frames.
- **The band-pass** is not tuned to the result. With no fine blur the median is 0.135. A wider band gives 0.245, more
  than the published 0.167. Both give 206 of 206.
- **The overfit control.** Fitted at a wrong offset, the 75 values fit their two frames near the level of chance
  (0.018 to 0.024) and score about 0 on the 206 other frames (medians -0.001 to 0.007). Above all five controls: 0,
  28 and 31 frames, where chance alone gives about 1 in 6 (34 frames). So the filter does not make a match where the
  noise is wrong.

One number of the control at offset 37 needs a word. The filter fitted at offset 37 scores a median of 0.127 at
offset 36, the true offset. Our reading, an inference that we did not test: the 75 values describe how the grain
shows, not which grain it is, and each frame of the video holds a little of its neighbor frames' grain. The filter
fitted at 36 scores 0.017 and 0.008 at offsets 35 and 37, against -0.012 to 0.000 at the far controls. In After
Effects' own render, one frame's noise against the next frame's noise gives -0.024 ([`AE_TEST.md`](AE_TEST.md)), so
that small part comes from the video, not from the generator. In this reading, the small part of the grain of offset
37 in each frame gives the filter the shape of the response, and the shape then finds the grain of offset 36. In
every reading, the match is at offset 36: the filter fitted at 37 scores 0.007 at 37.

**The search in the other planes and at other layer scales:**

| Search | Frames | Offset 36 first | Offset 36: NCC | Best other offset: NCC | Where offset 36 is not first |
|---|---|---:|---|---|---|
| Cr, emptiest rows | 100, 300, 500, 700, 900, 994, 1100, 1300 | 8 of 8 | 0.039 to 0.070 | 0.033 to 0.039 | none |
| Brightness (Y), emptiest rows | 100, 300, 500, 700, 900, 994, 1100, 1300 | 7 of 8 | 0.023 to 0.051 | 0.033 to 0.040 | frame 900: rank 138 |
| Layer at 100 % (2 grain px for each Cb px), rows 100-200 | 994, 700 | 0 of 2 | 0.013 to 0.014 | 0.036 to 0.039 | frame 994: rank 1,800; frame 700: rank 1,701 |
| Layer at 1/2 (4 grain px for each Cb px), rows 100-200 | 994, 700 | 0 of 2 | 0.016 to 0.021 | 0.030 | frame 994: rank 127; frame 700: rank 865 |

In Cr the search finds offset 36 in 8 of 8 frames, with a lead of 0.006 to 0.035. In brightness it is weak: first in
7 of 8, with a lead of 0.005 to 0.016, and it loses in frame 900. Brightness holds 8 to 10 times less grain than Cb,
and the search reads 100 rows, not the 310 rows of the scan. At a wrong layer scale no offset stands out in either
frame: the best offset is at a chance value, and offset 36 is far down the list.

**The other videos** (`bash tools/run.sh other`, on our copies of the 21 videos of entry 1, each at the frame of its
row in [`../data/other_videos.tsv`](../data/other_videos.tsv), and the drone video through the same scaling and
encoding):

The comparison of step 5 graded all 22 outputs PASS, and none FAIL. The drone video through the scaling and encoding
gives offset 36 at 0.116, the next best offset 0.034. Each of the 21 other videos gives no match: offset 36 is not
first, and the best offset is at 0.022 to 0.040, with the next best within 0.007 of it. Each of the 21 repeats its
row of the table: the same best offset and the same two values to three decimals (21 of 21).

### The limits

- **These runs came after the post, with the published result known.** The frames (every 100th) and the settings of
  each run were set before the runs. The rule for the emptiest rows was written after a first check of the same day
  had shown where rows 100-200 fail. Every one of the 2,048 offsets reads the same rows, so the rule cannot favor one
  offset.
- **The rule for the emptiest rows is simple.** The pixels of the screen overlay are masked (set to 0). In the top
  rows (0-100) 15.7 % of the pixels are masked, against 2.9 to 4.7 % in the bands from row 50 down. The zeros lower
  the SD, so the rule leans to the top rows (it chose rows 0-100 in 8 of the 14 frames), where there is less grain to
  read. In frame 100 those rows gave 0.058, against 0.101 in rows 100-200; we did not test why.
- **14 frames for the search.** The scan scores 206 frames, but with the 75 values fitted once.
- **Brightness is weak in the search** (above). The result does not rest on it.
- **The reason for the 0.127 at offset 36** (above) is an inference.
- **Nobody outside this project has run these.**

### What this shows and does not show

It shows that the match does not depend on frame 994, on the two fit frames, on the Cb plane or on the band-pass. It
depends on the noise: at offset 36, with Random Seed 0, at the measured scale, the generator's grain is in the drone
video, and at the other offsets, seeds and scales that we tried it is not. The one real weakness that the post led us
to was the fixed rows of the search, which can hold the airliner. It shows that the 75 values do not make a match:
fitted at a wrong offset, they fit at chance and find nothing. It does not show more than the README says about what
the grain result means.

The work: the options of [`tools/drone_test.py`](../tools/drone_test.py), the step `other` of
[`tools/run.sh`](../tools/run.sh) and its grade in [`tools/compare_expected.py`](../tools/compare_expected.py), the
cleaning of the slow replays in [`tools/clean_drone.py`](../tools/clean_drone.py) and [`CLEAN.md`](CLEAN.md), and the
entry of 6 December 2026 in [`../CHANGES.md`](../CHANGES.md). To repeat the runs (a search takes about 5 minutes for
each frame, a scan about 6 minutes; README, step 3):

```bash
python3 tools/drone_test.py search --frame 100,200,300,400,500,600,700,800,900,1000,1100,1200,1300,1400 --workers 7
python3 tools/drone_test.py search --frame 100,200,300,400,500,600,700,800,900,1000,1100,1200,1300,1400 --rows auto --workers 7
python3 tools/drone_test.py scan --fit 300,332
python3 tools/drone_test.py scan --offset 37
python3 tools/drone_test.py --plane Y scan
python3 tools/drone_test.py --band 0:6 scan
python3 tools/drone_test.py --plane Cr search --frame 100,300,500,700,900,994,1100,1300 --rows auto --workers 4
python3 tools/drone_test.py --grain-px 2 search --frame 994,700 --workers 2
bash tools/run.sh other videos/other/*
```

## 5. "Random pattern" or repeating?

> I asked an AI since I know nothing about After Effects. It claims the Grain effect is/was a random pattern. On
> older versions there was a Noise effect which creates repeating patterns. So, which is it?

EnjoyTheDecline on X, 9 December 2026: https://x.com/EnjoyTheDecline/status/2130612385492987936

### In short

**Both words fit Add Grain.** Its grain looks random, but it comes from a fixed recipe for random numbers (`ran2` of
*Numerical Recipes*), which starts again from a seed made from the Random Seed setting and the frame number. So the
same settings give the same grain every time, and the grain repeats: frame 0 and frame 32 show the same grain with
its strips of 32 pixels in another order, and so on for any two frames 32 apart ([`ALGORITHM.md`](ALGORITHM.md), "Why this gives
the loop seen in the videos"). The drone video shows this repeat. Its grain in frames 0-1488 is this output at Random
Seed 0, with a frame number 36 ahead of the video ([`../README.md`](../README.md)).

**This was read and measured, not taken from a description.** We read the recipe in the plug-in's machine code, and
we rendered Add Grain in After Effects 2026 and compared the renders with the recipe ([`METHOD.md`](METHOD.md), step
1, and [`AE_TEST.md`](AE_TEST.md)).

**The Noise effect does not make this grain.** The test of [`AE_TEST.md`](AE_TEST.md) put four other noise effects of After
Effects 2026 in place of Add Grain: Noise, Noise HLS, Fractal Noise and Turbulent Noise. None of them matches the
drone video (median r -0.006 to +0.006 on 48 frames, against +0.733 for Add Grain at its stated settings). We did not
test whether the Noise effect repeats, or the Noise effect of older versions.

**Older versions of Add Grain have the same generator.** The plug-in of After Effects CC 12.2.1 (January 2014) has
it, with one very small difference (below). So do the Windows demo of Grain Surgery 2.0 for After Effects (2002), the
Visual Infinity plug-in that Add Grain comes from, and the builds of 2025 and 2026.

**We once made the AI's mistake.** Before this repository, this analysis concluded from tutorial videos that the
noise effects of After Effects show no repeating pattern. Renders of Add Grain on 27 November 2026 showed the repeat,
and the conclusion was withdrawn ([`../CHANGES.md`](../CHANGES.md)). We think that the repeat is hard to see by eye, because the
strips change order; a measurement finds it. A description, from an AI or from a tutorial, does not test this. A
render does (below).

### How the 2014 plug-in was compared with the 2026 plug-in

**The record was weak until 8 December 2026.** One sentence of the README said that the 2014 plug-in has the same
generator. Under it was one reading of the 2014 machine code by an AI agent, on 29 November 2026. The pages gave no
addresses for 2014, so nobody could check that reading, and it missed one difference.

**What is new.**

- A second reading, on 8 December 2026, put each step of the 2014 code beside the same step of the 2026 code, in the
  same machine language (x86_64). [`ALGORITHM.md`](ALGORITHM.md), "How the 2014 build was compared with the 2026
  build", gives each step with its address in both builds.
- A new tool, [`../tools/plugin_facts.py`](../tools/plugin_facts.py), finds the constants and the key operations in
  any copy of the plug-in and prints them with their addresses, for one build or for two side by side. A reader with
  a Mac can check the claim on their own copy, without our word. The same section says how to take the 2014 plug-in
  out of Adobe's installer without installing or running it.
- A separate AI agent then checked every address and every claim of that section against the code. It found no wrong
  claim and four imprecise details, which are now fixed ([`../CHANGES.md`](../CHANGES.md), 8 December 2026).

**What is the same.** The 12 integer constants of the random-number routine, the 7 floating-point constants of the
uniform and Gaussian steps, the seed of each frame and of each tile, the restart at each strip, and the parameter
numbers. So the same settings give the same random numbers in the same order, and the same repeat.

**One difference.** The Gaussian step of 2014 takes a logarithm in 64-bit (`log`); the 2025 and 2026 builds take it
in 32-bit (`logf`). Only the last bits of a value can change, and a change does not carry on to the next value.
[`../tools/log_precision.py`](../tools/log_precision.py) repeats both forms on 12,407,642 values, with `logf` modelled
as the 64-bit log rounded to 32 bits. 11.5 % of the values differ, by at most 2.38 x 10^-7, and in 8 bits 4 of the
12,407,642 values change by one level. The generator of this repository differs from the 2014 form by at most 2.08 x
10^-7, and from the 2026 form by at most 2.64 x 10^-7. A change of this size moves a correlation score by less than
10^-6 (a calculation, not a run of the tests), and this repository gives its scores to 3 decimal places. Two more
differences are in branches that this work never reaches (a tile seed of 0, and the seed of -2^31); the section
gives the reasons.

So "the same generator" means the same seeds, the same random numbers and the same order, with values that agree to
about 2 x 10^-7. It does not mean bit for bit. The README and [`ALGORITHM.md`](ALGORITHM.md) now say so. The drone
test compares the video with the generator of this repository, not with the 2014 plug-in; the 2014 reading answers
whether the After Effects of 2014 could make this grain. The code says that it could.

### The limits

- **Nothing from 2014 was run.** This work has no render from an After Effects of 2014 or earlier, and the 2014
  machine code was not run in an emulator. The comparison reads the code; it does not measure its output.
- **Few builds.** The builds of 2002 (a Windows demo), January 2014, 2025 and 2026 were read. After Effects CC 2014
  (13.0) to 2024 were not, and of the Windows builds only the 2002 demo was read.
- **AI agents only.** Both readings and the check were made by AI agents. No person who reads x86-64 machine code has
  checked them ([`VERIFY.md`](VERIFY.md), task 1).
- **The later stages** of Add Grain (blur and color) were not compared between builds.
- **The other noise effects** were tested only in After Effects 2026, and only for a match with the drone grain.

### What would settle it

A render of Add Grain in an After Effects of 2014 or earlier. [`../aftereffects/make_renders.jsx`](../aftereffects/make_renders.jsx)
makes the renders, and [`../tools/check_render.py`](../tools/check_render.py) tests them against the generator of this
repository (README, step 1c), the repeat included. The script has not been run in exactly this form (its parts ran in
After Effects 2026). If it fails in an old version, please send a report ([`../CONTRIBUTING.md`](../CONTRIBUTING.md)).
Such a render would test the seeds, the constants and the later stages together. It would not show the logarithm
difference, which is too small.

The work: section "How the 2014 build was compared with the 2026 build" of [`ALGORITHM.md`](ALGORITHM.md), the two
tools above, and the entry of 8 December 2026 in [`../CHANGES.md`](../CHANGES.md). To repeat it on a Mac (the commands
for the 2014 plug-in are in that section):

```bash
python3 tools/plugin_facts.py "/Applications/Adobe After Effects 2026/Plug-ins/Effects/AddGrain.plugin"
python3 tools/log_precision.py
```
