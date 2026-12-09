# The grain in the 2014 MH370 "UFO" videos is the output of the Add Grain noise generator

> **In memory of the 239 people aboard Malaysia Airlines Flight 370**, 227 passengers and 12 crew, lost on 8 March 2014
> on their way from Kuala Lumpur to Beijing. Their families have waited more than twelve years for a full answer, and
> the main wreckage has never been found.
>
> Videos that claim to show how they died, made to look like secret footage of their last moments, exploit that loss.
> They turn a real tragedy into entertainment, and sometimes into attention and money for those who make and spread
> them, and they put false stories in front of families who are still waiting for the truth. We condemn that
> exploitation, by whoever made these videos and by anyone who presents them as genuine footage of the flight. This
> repository exists to show, with evidence that anyone can check, what these two videos are.

## In one minute

In 2014 two videos appeared on YouTube that claimed to show the airliner MH370 being taken by three orbs: a stereo
"satellite" video (posted 19 May 2014) and a thermal "drone" video (posted 12 June 2014). Both videos carry a faint
grain, like film grain. Real camera noise is new and random in every frame. This grain is not: the same grain comes
back after 32 new images (in the drone video, every 32 frames), with its vertical strips (narrow bands of the grain) in
a new order. A real camera is like rolling new dice for every frame. This grain is like a deck of 32 cards, dealt in
the same order again and again; each time the deck comes round, a fixed rule puts the strips of each card in a new
order.

This repository shows where that grain comes from. It is the output of the random-number generator of **Add Grain**, a
grain effect sold since 2002 (first as Visual Infinity's Grain Surgery, today built into Adobe After Effects). Add
Grain exists to make clean or computer-made pictures look as if a camera filmed them. The generator was rebuilt from
the plug-in's machine code (a plug-in is an add-on to a video program; its machine code is the program in the form
that the computer runs). With its default **Random Seed 0** (a setting of the effect that changes which random numbers
it makes), the rebuilt generator predicts the grain of each frame of both videos, in frames that were not used to fit
any of its settings, and 2,047 wrong settings do not (all 2,048 possible starting points were tried; see the third
figure below).

One drone frame also shows how the video was edited. The airliner seen at 00:45 was copied from the frame at 00:47,
two seconds later in the video, then shrunk and pasted in, together with the grain around it. So that frame was edited
after the grain was on.

What this means: the published videos went through visual-effects software, and the grain is a known effect, not
the noise of a sensor. Together with the stock explosion and the stock cloud photos of the satellite video, found by
others in 2023, and a stock cloud photo in the drone video, found in 2026 (see Timeline), the videos are composites.
This repository does not show who made them, with which program, or how much of the airliner footage was real; and it
says nothing about what happened to MH370.

Words such as frame, picture, strip, key and seed are explained in the [Glossary](#glossary) near the end.

![How the grain repeats](docs/figures/strips.png)

*How the grain repeats. Add Grain has 32 noise pictures. After 32 frames the same picture comes back, but its 32-pixel
strips are in a new order, set by the frame number (by the block number: the frame number divided by 32, rounded
down). Each box is one strip, and its number says which strip of the top row it holds. Follow strip 0: 32 frames later
it is in the second place, 64 frames later in the third, and 96 frames later in the fourth. Camera noise never does
this.*

The figure counts from the first block of 32 frames (the first pass through the 32 noise pictures). From a later
block to the block after it, the new order is not always the one in the second row, where neighbor strips trade
places in pairs (XOR 1 in the [Glossary](#glossary)). For two frames 32 apart, that order holds in every second block
only; in the others the strips turn around in groups of 4, 8, 16, 32, 64 or more (XOR 3, 7, 15, 31, 63, ...; in the
drone video XOR 127 occurs once, for pairs of frames on both sides of frame 2012).
[`docs/ALGORITHM.md`](docs/ALGORITHM.md) has the exact rule. (Note added on 4 December 2026, after an audit tested
the order of the second row for every pair of frames 32 apart; [`docs/RESPONSES.md`](docs/RESPONSES.md), entry 3.)

![The predicted grain is the grain in the video](docs/figures/grain.png)

*One drone frame that no fit used. Left: the color grain in the video. Middle: the grain that the rebuilt generator
predicts for this frame. Right: the same computation with other random numbers. The middle and left panels share their
shapes; the right one does not.*

![One setting fits](docs/figures/offsets.png)

*The generator can be started at any frame number. The effect counts frames with its own counter, which need not
start at the first frame of the published video (see "Why + 36?" below), so the start had to be found. All 2,048
possible starting points were tried on one drone frame. One fits: "video frame + 36". The other 2,047 stay at the level
of chance. It is like finding the page of a book of random numbers at which the video starts to read.*

**Look at it yourself, in After Effects.** The strip pattern of the first figure is how the grain was found. The
check is the match with the generator, and the simplest form of that check needs no statistics: make Add Grain's
noise in After Effects at these settings, and subtract it from the video. The blotches of grain disappear. The noise
of the next frame, subtracted the same way, makes the frame noisier. Two After Effects scripts do this with no part
of our Python ([`docs/AE_TEST.md`](docs/AE_TEST.md)). The first measures the match and changes one setting at a time:
one frame or one seed away, the match is gone, and all 41 of its rules, set before the first run, passed. The second
subtracts the grain from the color video, with gains fitted on some frames and checked on others.

![The video's fine detail, Add Grain's noise, the difference, and a control, all made in After Effects](docs/figures/ae_test_frame620.jpg)

*Drone frame 620, as After Effects draws it. 1: the frame's fine detail (each pixel minus the mean of the 8 frames
before and the 8 after, blue channel, contrast raised). 2: Add Grain's noise, made in After Effects with Random Seed
0, blurred. 3: panel 1 minus panel 2: the blotches are gone, and the moving airliner, orbs and contrails stay. 4:
panel 1 minus the noise of one frame later: noisier than panel 1.*

**A video of the check** (3.5 minutes, captions, no sound) goes through the four steps, the control, each setting
changed alone, and the cleaning of the color video. Each picture panel in it comes from After Effects renders of the
scripts' comps:

https://github.com/user-attachments/assets/1a5d1945-898b-41af-8e5c-f7173dcf6c55

## How strong is this?

**Astronomically strong. The match cannot be a coincidence.** The generator's setting was fixed first, on a small
part of each video. Then it was tested on other parts that no fit or search used (they were "held out"), each time
against wrong settings that got the same pixels and the same freedom, so that each had the same chance to win. It
never lost:

- **Drone video: 206 wins in 206 frames.** In each frame the setting competed with five wrong settings, so a win by
  luck happens one time in six. The chance of 206 wins by luck is about **1 in 10<sup>160</sup>**: a 1 followed by
  160 zeros. For comparison, the whole observable universe holds about 10<sup>80</sup> atoms.
- **Satellite video: 24 wins in 24 tests.** In each test the predicted key (the generator's number for one strip of
  grain, which sets that strip's random numbers) competed with 200 random keys. The chance of 24 wins by luck is about
  **1 in 10<sup>55</sup>**.

![The setting wins every held-out test](docs/figures/strength.png)

*Left: the 206 drone frames that no fit used. Blue: the generator's setting (video frame + 36). Gray: the five wrong
settings in the same frame, from lowest to highest. Right: the 24 satellite tests, with nothing fitted. Blue: the
predicted key. Gray: 200 random keys, from their median to the best of them. In every frame and every test, the blue
dot is above the gray line.*

**Details:**

- **The score** is a correlation, the normalized cross-correlation (NCC): 1 means identical, 0 means no relation. In
  the 206 drone frames the setting scores 0.027-0.394 (median 0.167), and the wrong settings stay near 0 (medians
  -0.012 to 0.017, highest 0.054). In the 24 satellite tests the predicted key scores 0.088-0.460, and the best random
  key 0.029-0.057.
- **The search came first, on other frames.** On drone frame 994, offset 36 scores 0.123, and the best of the other
  2,047 offsets scores 0.031: about 20 standard deviations above their mean (figure above). The wrong offsets show how
  far chance scatters the score; offset 36 lies far outside that scatter. In the satellite video, key 29 scores 0.480,
  and the best of the other 2,047 keys scores 0.074. The tests above leave out the frames and pictures that these
  searches used.
- **How the odds are counted.** Each frame or test counts as one trial. Drone frames 32 apart use the same noise
  picture in another strip order, so the 206 frames show only 31 different noise pictures. If only those 31 count, the
  chance is still about 1 in 10<sup>24</sup>. These odds are the chance that the match is a coincidence. They are not a
  probability that the videos are fake (see "What this shows" below).
- **Why the scores are below 1.** The grain is faint, and YouTube's compression and the picture bury most of it. On a
  clean After Effects render (Add Grain on a plain gray picture, with no scene and no YouTube compression; step 1 of
  "Run it on your computer") the same generator scores 0.95-0.98. What decides is how far the score stands above every
  wrong setting (in the drone frames, a median of 0.167 against medians near 0), on the same pixels and with the same
  freedom.
- **Other videos.** On 21 other videos (real hand-held, dashcam and military sensor video, among them a real MQ-9
  Reaper video; five videos made with After Effects; three other UFO videos), the drone test finds no offset that
  stands out: the best scores 0.022-0.040, and the next best is within 0.008 of it. With the drone's own grain added
  at the drone's level (`--plant`), offset 36 comes first in all 21, and in 19 of 21 at half that level. So the test
  does not make a match out of any video, and it finds this grain where it is
  ([`docs/RESPONSES.md`](docs/RESPONSES.md)).
- **A test with no generator** (added on 4 December 2026). [`tools/strip_swap.py`](tools/strip_swap.py) uses no
  generator: it compares the frames of the video with each other. It takes the picture out of each frame, cuts what
  is left of the Cb color plane into strips, and compares frames 32 apart with the strips in the order that the XOR
  rule gives for "video frame + 36". In the drone video (frames 0-1488) the mean correlation is **+0.335**. For
  frames 16 and 48 apart, where no noise picture comes back, it is +0.007 and -0.001; for frames 31 and 33 apart,
  -0.006 and -0.003 (these two are poor controls alone; [`docs/STRIP_TEST.md`](docs/STRIP_TEST.md) says why). A
  search over all 2,048 frame offsets, with none put in, returns **36**, the offset that the generator search found.
  That holds with the strips numbered from 8, as Add Grain numbers them. [`docs/SHARED.md`](docs/SHARED.md) has had
  that number since 28 November and [`docs/CLEAN.md`](docs/CLEAN.md) since 30 November; the sentence on the strip
  order in [`docs/ALGORITHM.md`](docs/ALGORITHM.md) was a short form without it until the day the tool was added. The
  search does not fix the offset alone: many other offsets share strip orders with it. The same search on 23 other
  videos finds +0.019 at most. On a known Add Grain render, which has no picture to take out, a test of the same kind
  gives +0.974. On 21 other videos, and on the two iPhone control videos of an audit of this repository, the test
  gives -0.009 to +0.007 at 32 frames. The strip width, the color plane, the frames and the offset were found on this
  video before, so this is a second method on the same video, not new data. Nobody outside this project has run it
  yet ([`docs/RESPONSES.md`](docs/RESPONSES.md), entry 3; the details are in
  [`docs/STRIP_TEST.md`](docs/STRIP_TEST.md)).

## The pasted airliner (00:45 and 00:47)

**One drone frame was edited after the grain was on.** The video has 24 frames per second, so frame 1083 is at 00:45
and frame 1132 at 00:47. The airliner in frame 1083 is a copy of the airliner in frame 1132, shrunk and pasted in.
Frames 1083 and 1132 have different predicted grain here, so the grain can test which of the two frames each part of
the picture matches.

![The airliner at 00:45 is a copy of the one at 00:47](docs/figures/paste.png)

*Drone frames 1132 (00:47) and 1083 (00:45). Right: the generator's map of frame 1083, where each place is colored by
the grain that it holds. Orange: frame 1132's grain, shrunk with the airliner. Blue: frame 1083's own grain. Dark:
neither (the airliner itself, and its moving edges).*

This was found in November 2023 by @EOTS_Comic on X: the same grain around the plane in two frames, at two scales. The
generator now shows whose grain is where. Near the airliner, frame 1083 holds frame 1132's grain and none of its own;
farther out it holds its own. So the copy was cut from frame 1132 after its grain was on and placed over frame 1083.
Had the grain been added after the paste, frame 1083 would hold its own grain everywhere, over the pasted part too. It
is like pages that each have their own printed background pattern: a piece cut from one page and glued onto another
still shows the first page's pattern. Details: [`docs/PASTE.md`](docs/PASTE.md).

## What this shows, and what it does not show

**In short:** the grain shows that both published videos went through visual-effects software. It does not show who
made them or with which program, whether the scenes under the grain were real, or anything about the fate of MH370.

Visual-effects programs build a picture from **layers**, stacked like sheets of glass: for example a background photo,
an airliner, and a sheet of grain. Each layer can be moved and scaled on its own. The **grain layer** is the layer that
holds the grain.

It shows:

- **The generator.** How Add Grain makes its random numbers ([`docs/ALGORITHM.md`](docs/ALGORITHM.md)). The rule explains the 32-picture
  repeat, the strips that change order, and their width. Read in the plug-in builds of 2002 (Grain Surgery 2.0 for
  After Effects, a Visual Infinity plug-in), January 2014 (After Effects CC 12.2.1, Mac), 2025 and 2026; all have the
  same generator. The builds in between were not read and are assumed to be the same. The 2014 build computes one
  logarithm with more precision than the 2025 and 2026 builds, so its values can differ in their last bits (at most
  2.4 x 10^-7); how the builds were compared, and what was not checked, is in [`docs/ALGORITHM.md`](docs/ALGORITHM.md),
  "How the 2014 build was compared with the 2026 build".
- **The drone video, frames 0-1488** (the first 62 seconds at normal speed; 1,489 of 3,282 frames): the grain is this
  generator's output with Random Seed 0 and frame number = video frame + 36, on a full-frame grain layer (a grain layer
  that covers the whole frame) shown at 2/3 size.
- **The drone frames 1083 and 1132**: a pasted airliner, edited after the grain was on ([`docs/PASTE.md`](docs/PASTE.md)).
- **The satellite video, pictures 13-158** (tested here) **and to 203** (a second check): the grain is this
  generator's output with Random Seed 0 and frame number = picture + 1, on a layer that moves with the airliner while
  the background stands still. So the grain belongs to the airliner's own layer; it was not laid over the finished
  picture (see "Could someone have added the grain to genuine footage later?" below). With the grain fixed to the frame
  instead, nothing fits: the best of 2,048 keys at ten positions scores 0.094, at the level of chance, against 0.480 for
  the moving layer.
- **The stereo of the satellite video** is YouTube's automatic 2D-to-3D conversion, not a second camera
  ([`docs/STEREO.md`](docs/STEREO.md)).

It does not show:

- **Which program or person added the grain.** Any program that contains this generator gives the same numbers: Add
  Grain in After Effects, Grain Surgery in other programs, or a grain plate made with them.
- **Whether the scenes under the grain were real or rendered.** A synthetic grain layer and one edited frame show
  that the published files went through a compositor; other evidence (the stock explosion and the stock clouds)
  addresses the scenes.
- **The rest of each video.** The drone video after frame 1488 holds replays of parts of frames 0-1488 and black
  frames. The replays carry the grain of the frames that they copy, enlarged or held with the picture
  ([`docs/METHOD.md`](docs/METHOD.md#how-much-of-each-video-is-tested)). The search and the scan were not run on
  them. The two slow replays were cleaned with the grain of their source frames (added on 6 December 2026): that
  grain takes 75 % of the variance of their fine detail away, and a wrong grain adds to it in 69 of 69 held
  pictures ([`docs/CLEAN.md`](docs/CLEAN.md#the-slow-replays)). The strip test with no generator (added on 4
  December 2026) was run on the frames after 1488: in the stated form it finds no repeat there (+0.004 at 32
  frames, against +0.006 and +0.002 at 31 and 33). In the satellite video after picture 203 (of about 410) the
  fixed model (one strip size and angle for the whole video) stops working; the
  earlier pattern analysis saw the grain strips grow and turn there, but no model of that is fitted yet. (The direct
  comparison of the two videos, [`docs/SHARED.md`](docs/SHARED.md), reaches the later pictures with a free place.) At
  drone frames 1195 and 1196 the grain layer is 160 pixels away from its place, for one frame each; why is not known.
- **The orb motion, and whether the two videos show one consistent scene.** This repository does not test them. It
  tests only whether the two videos carry the same noise ([`docs/SHARED.md`](docs/SHARED.md)).
- **Anything about the fate of MH370.**

## The drone video with its grain taken out

Because the grain is known number for number, it can be subtracted again. [`docs/CLEAN.md`](docs/CLEAN.md) does this
for frames 0-1488 (the first 62 s) of the drone video, over the whole picture. The video is false color: underneath
it is a gray "heat" picture, colored with a fixed ramp of colors (black and purple for cold, through blue and green to
yellow for hot). So the grain is subtracted from each color channel by its own measured amount, which depends on each
pixel's place on the color ramp.

The checks:

- **The fine detail.** On 213 frames that the fit did not use, the fine detail of the flat parts loses 69 % of its
  variance, and what remains no longer correlates with the grain. So in a typical frame most of the fine detail in
  the flat parts was the grain. What remains in flat sky is mostly the square block pattern of the video compression.
- **A compression test.** A compression test proposed on Metabunk (by FatPhil) passes in the Cb plane (the
  blue-difference color channel, where most of the grain is). The idea: if the subtracted grain is really in the
  picture, the picture minus the grain should compress to a smaller file, and the wrong grain should make it larger.
  In Cb, with JPEG compression (quality 95 and 90), the right grain makes each of six test frames smaller, and the
  grain of another frame makes it larger. With lossless compression (PNG, WebP) every version grows, because the
  subtraction adds a little rounding noise that a lossless file must store ([`docs/CLEAN.md`](docs/CLEAN.md)).

The page shows the videos and the method, and links to the shake repository, where the grain-free video is also
stabilized. Tool: [`tools/clean_drone.py`](tools/clean_drone.py).

The same can be done inside After Effects, with Add Grain itself in place of our generator:
[`aftereffects/drone_grain_clean.jsx`](aftereffects/drone_grain_clean.jsx) subtracts the grain with a gain for each
color channel and each of 5 brightness classes, fitted on 48 frames and checked on 48 others. On the check frames the
blue channel's fine detail falls from 8.15 to 5.14 levels of 255 (60 % of its variance), and what remains no longer
follows the grain (r +0.013). A scan of the grain's settings in the same script finds none that beats the stated
settings by more than 0.0004 in r ([`docs/AE_TEST.md`](docs/AE_TEST.md)).

![Drone frame 620 before and after the grain is taken out](docs/figures/clean_frame_620.png)

*Frame 620, with the airliner and two orbs, shown as gray (each pixel's place on the color ramp). Top: the original,
the grain that was subtracted from the Cb plane, and the picture with the grain removed. Bottom: the same for a detail
of plain sky. With the grain gone, a dark arc in the sky is much easier to see.*

## Questions

**Does this prove that the videos are fake?** It proves that the grain is a visual-effects grain and that one drone frame
was edited after the grain was applied. With the stock explosion and the stock cloud photos that others found, the
videos are composites. This repository alone does not prove that every element in them was made by computer.

**Could a real camera, YouTube, or video compression make this pattern?** No. A camera's noise is new in every frame.
Compression does not invent a random-number sequence; it can only blur the grain ([`docs/METHOD.md`](docs/METHOD.md)). The numbers that
fit are those of one specific generator, `ran2` of *Numerical Recipes* (a random-number routine published in that
book), seeded in Add Grain's own way.

**Could someone have added the grain to genuine footage later?** Grain added over finished footage would sit still on
the frame. In the satellite video it does not: the grain moves with the airliner while the background photo stands
still. The search and the hold-out fit only that way, and with the grain fixed to the frame instead (`--layer frame`)
the best of 2,048 keys at ten positions scores 0.094, at chance, against 0.480. So in the satellite video the grain
belongs to the airliner's own layer: the airliner and the background were separate layers of a composite. In the drone
video the grain is fixed to the frame, as grain laid over finished footage would be, so the grain alone does not
decide this there; other evidence addresses the scenes (see "What this shows").

**Couldn't you find a "match" by trying enough settings?** Every wrong setting gets the same pixels and the same
freedom as the right one. The right one is not just the best: it stands far above all of them, and it then predicts
other frames and other blocks with nothing changed. See [`docs/METHOD.md`](docs/METHOD.md).

**Why "+ 36"?** It is what the search found: the effect's own frame counter started 36 frames before the first frame of
the published drone video, for example because the project's timeline started earlier. For the satellite video it is
+1 picture.

**Why is the drone file from 2016?** The only archived copy of the drone video is YouTube's own re-encode of 2016,
captured in 2019 ([`docs/PROVENANCE.md`](docs/PROVENANCE.md)). A re-encode can blur the grain, but it cannot add these random numbers.

**Why does the satellite part stop at picture 203?** There the grain strips change width and angle (the earlier pattern
analysis saw this); the model here uses one fixed size and angle. A model of the change is open work.

**Do the drone and the satellite videos use the same noise?** Yes. They use the same generator with the same default
seed, and overlapping frame indices (satellite picture g has the index of drone frame g - 35). So the two videos carry
the same random numbers, at different sizes and in different places. A shared default seed does not show that both
videos came from one project. See [`docs/SHARED.md`](docs/SHARED.md).

- **Compared directly.** With the satellite noise shrunk, turned and blurred to the drone's scale, the two videos can
  be compared directly, with no generator in the comparison itself (its settings come from the generator fits).
- **Found by a search.** Searched over all 1,489 drone frames, with the same freedom for each frame, satellite picture
  g finds drone frame g - 35 first for 226 of the 318 pictures that could be tested, and a frame with the same noise
  image for 48 more. If each of the 1,489 frames were equally likely to come first, that would happen for about 0.2
  and about 10 pictures (counting baselines, not measured rates of false matches).
- **How well they match.** Placed in that frame and blurred alike, the two noises match at a median correlation of
  0.80 (1 would be the same pattern, 0 no relation) in the 192 pairs that a first search found.
- **The layer.** Where the satellite noise lands also follows the airliner, so its grain layer moves with the
  airliner, here with no generator.
- **See it and repeat it.** Three videos show it: [all the pairs](docs/videos/shared_noise_pairs.mp4), [the pairs with
  the generator's prediction](docs/videos/shared_noise_pairs_predicted.mp4), and [a step-by-step
  explanation](docs/videos/shared_noise_explainer.mp4) (it places each picture with a map that was made with the
  generator), and [`tools/shared_noise.py`](tools/shared_noise.py) repeats the numbers.

**Who checked this?** See "Status" below.

## See the repeat yourself in Sitrec, with nothing installed

Sitrec, a free browser tool, has a Noise Pattern Detection view (Sitrec 2.180.0 or later): open
https://www.metabunk.org/sitrec, drag [`videos/drone.mp4`](videos/drone.mp4) onto the page, open **Video > Forensics > Noise Pattern
Detection** and press **Run**. In a few seconds it reports that the noise repeats every 32 frames, in frames 0-1488,
with strips about 21 pixels wide that change order by the XOR rule, and it shows each frame pair. It finds the repeat; it
does not use the generator. A guide to what each part of the view means: [`docs/SITREC.md`](docs/SITREC.md).

## Run it on GitHub, with nothing installed

You need a GitHub account. On GitHub, press **Fork** to make your own copy of this repository, then open
**Actions > verify > Run workflow** (in your copy: the Actions tab, the workflow named verify, then the Run workflow
button). GitHub's machines then run every step below (30 to 60 minutes, in parallel), compare each result with
[`docs/EXPECTED.md`](docs/EXPECTED.md), and show a table of PASS and FAIL on the run's summary page; all outputs are
attached to the run. The table has one row for each check: our number, this run's number, and PASS, FAIL or NOT RUN. A
last line counts them. Each push to the repository runs steps 1 and 2, the paste check and the strip test (a few
minutes). The workflow
is [`.github/workflows/verify.yml`](.github/workflows/verify.yml); it runs the same commands as
[`tools/run.sh`](tools/run.sh). You can also open the repository in a GitHub Codespace (a Linux computer in the
browser) and type the steps below.

## Run it on your computer

**What this section gives:** the commands that repeat the tests of this page, in five steps. You type each command in
a terminal window, in this folder, and it prints its results as text. Step 5 compares the results that
[`tools/run.sh`](tools/run.sh) saves with ours, and marks each check PASS, FAIL or NOT RUN.

**If you run only two things:** `python3 tools/paste_check.py` (10 seconds) and the drone search of step 3 (5 minutes).

**What you need.** Python 3.10 or later, FFmpeg 5.1 or later (the tools use its `-fps_mode` option), a C compiler for
check 1b of step 1, and the packages in [`requirements.txt`](requirements.txt). Run every command from this folder.

- **Mac:** `xcode-select --install` (the C compiler), FFmpeg from https://ffmpeg.org or `brew install ffmpeg`.
- **Linux:** `sudo apt install ffmpeg gcc python3-venv`.
- **Windows:** use WSL (Windows Subsystem for Linux) and follow the Linux line, or use a Codespace.
- Then, in a fresh Python environment (the headless OpenCV package clashes with a normal `opencv-python` in the same
  environment): `python3 -m venv .venv && . .venv/bin/activate && python3 -m pip install -r requirements.txt`. Without
  the packages, Python stops with `ModuleNotFoundError: No module named 'numpy'`.

**All steps at once.** `bash tools/run.sh all` runs every step one after the other (about 2 hours), saves the outputs
in `out/` under the names that the comparison of step 5 reads, and ends with that comparison. `bash tools/run.sh`
lists the single steps. Times below are for one laptop core. Nothing writes outside `out/`, apart from Python's own
cache folder, `tools/__pycache__`.

**Step 1. The generator** (seconds; no network). Three checks, 1a, 1b and 1c (the letters in the comments):

```bash
python3 tools/addgrain_noise.py --selftest      # (a) the rule's own properties
python3 tools/crosscheck_c.py                   # (b) the Python and the C implementation agree
python3 tools/check_render.py                   # (c) the generator against After Effects renders
```

What you will see: 1a prints "selftest passed", with the mean and the standard deviation of the raw noise. 1b prints
how many tiles (pieces of grain one row high and 32 pixels wide) it compared and the largest difference between the
two implementations, then PASS or FAIL. 1c prints, for each of the first 16 frames of a Random Seed 7 render, the
frame of the Random Seed 0 render that matches it best and the frame that the rule predicts; then the generator's
scores on frames that its filter did not use, against a control; and ends with PASS or FAIL.

Step 1c uses crops of our After Effects 2026 renders ([`data/render_samples/`](data/render_samples/)). To use your own
renders, run [`aftereffects/make_renders.jsx`](aftereffects/make_renders.jsx) in After Effects (not yet run in exactly
this form) and give the files to [`check_render.py`](tools/check_render.py) (see `--help`).

**Step 2. The videos** are in [`videos/`](videos/): the drone video and the satellite video in two renditions, stereo
and 2D, as archived by the Wayback Machine ([`docs/PROVENANCE.md`](docs/PROVENANCE.md)). Two checks:

```bash
python3 tools/check_provenance.py     # 1-3 minutes; needs the network
python3 tools/stereo_check.py         # seconds
```

`python3 tools/check_provenance.py` downloads the archived copies (about 42 MB) and checks them against the archive's
own digests (fingerprints of the files) (1-3 minutes; writes `out/provenance.json`). It ends with "all checks PASSED"
or "all checks FAILED". `python3 tools/stereo_check.py` shows that the stereo file is the 2D file made into two views
(seconds); it prints, for four frames, how well the 2D picture matches each eye.

**Step 3. The drone video:**

```bash
python3 tools/paste_check.py --out out/paste_check.csv --png out/paste_check.png           # 10 s
python3 tools/strip_swap.py --out out/strip_swap.json                                        # under 1 min
python3 tools/strip_swap.py --lag 64 --out out/strip_swap_64.json                            # under 1 min
python3 tools/drone_test.py --out out/drone_search.csv search --frame 994 --offsets 0:2048   # 5 min
python3 tools/drone_test.py --out out/drone_scan.csv scan --offset 36 --step 7              # 6 min
```

The paste check scores frame 1083 against its own grain and against frame 1132's pasted grain, by distance from the
airliner, and prints a table of the scores; it also draws a map like the one in the figure above
(`out/paste_check.png`). The strip test uses no generator: it compares frames 32 apart, strip by strip, in the order
that the XOR rule gives, and prints the mean correlation beside the same for frames 31, 33, 16 and 48 apart (`--lag
64` does the same for frames 64 apart, where the rule gives other orders; `python3 tools/strip_swap.py --render` runs
the test on a known Add Grain render, and `python3 tools/strip_swap.py VIDEO` on any other video). The search tries
every starting frame of the generator on one frame, and prints the best offsets with their scores. The scan fixes one
filter on two frames, then scores 206 other frames at the found setting and at five wrong ones, and tests the Random
Seed, the layer position and the two frames where the layer jumps. It prints in how many frames the found setting
beats all five wrong ones, then the other tests. Options change one setting at a time: the frames of the search
(`search --frame 100,200,300 --workers 3`), its rows (`--rows auto`), the fit frames of the scan
(`scan --fit 300,332`), the plane (`--plane Y` or `Cr`), the band-pass (`--band 0:2.5`) and the layer scale
(`--grain-px 2`). [`docs/RESPONSES.md`](docs/RESPONSES.md), entry 4, has the results. To run the search on other
videos: `bash tools/run.sh other VIDEO ...`; step 5 grades them
([`docs/EXPECTED.md`](docs/EXPECTED.md#the-drone-test-on-other-videos)).

**Step 4. The satellite video:**

```bash
python3 tools/satellite_test.py --out out/sat_search.csv search --pictures 13:29:2 --stripe -3   # 15 min
python3 tools/satellite_test.py holdout --key 29 --sv 2.05 --offset 2074                       # 25 min
python3 tools/satellite_test.py --view eye holdout                                             # 25 min, the check
```

Two words first. A **key** is the generator's number for one strip of grain; it sets that strip's random numbers. A
**block** is 32 pictures in a row, one pass through the 32 noise pictures. Within one block each strip keeps its key,
and the XOR rule gives the keys of the next block.

The search tries all 2,048 strip keys on one strip (`--stripe -3`: the third strip to the left of the airliner) in 9
pictures of one 32-picture block, and prints the best keys with their scores. The hold-out predicts the keys of four
later blocks from the XOR rule, with nothing fitted, and scores each against 200 random keys. It ends with the number
of tests in which the predicted key beats every random key. The tests use the 2D file, the closest copy of the upload
that is available; `--view eye` repeats them on the left eye of the stereo file. `--layer frame` runs the search with
the grain layer fixed to the frame instead of moving with the airliner (a control).

**The two videos against each other** ([`docs/SHARED.md`](docs/SHARED.md)):

```bash
python3 tools/shared_noise.py all     # about 35 min with 6 worker processes; or the steps one by one:
                                      # search, pairs, free, index, late (each reads the one before from out/)
```

`search` finds the satellite pictures that can be placed in drone frame g - 35, `pairs` scores each pair with the same
blur on both sides, `free` searches each picture over all drone frames, `index` matches the satellite noise alone
against the generator, and `late` measures the drone noise where the pictures that were not found land. Each step
prints a summary of its results.

**Step 5. Compare.** Our numbers are in [`docs/EXPECTED.md`](docs/EXPECTED.md); to work blind, read it only after
your own run. `python3 tools/compare_expected.py out/` checks the outputs that [`tools/run.sh`](tools/run.sh) saved
(it knows them by those names). It prints a table with one row for each check (our number, your number, and PASS, FAIL
or NOT RUN) and a last line that counts them. NOT RUN means that the check's output is not in `out/`; it is not a
failure. [`docs/VERIFY.md`](docs/VERIFY.md) has tasks and a report form for an independent check, with or without our
tools.

`python3 tools/make_figures.py --search out/drone_search.csv --scan out/drone_scan.csv --holdout out/satellite-holdout.txt --outdir out/figures`
makes the figures of this page from the outputs that `bash tools/run.sh all` saves (needs `python3 -m pip install
matplotlib`). Without `--scan` and `--holdout` it leaves out [`strength.png`](docs/figures/strength.png).

## Status: who made this, and who checked it

**Author:** Mick West, Metabunk (https://www.metabunk.org). **Status: draft.** One outside check so far, made with AI
assistants and described below; no person has yet written their own code for these measurements.

Most of the analysis, code, figures and text were produced by AI coding agents, directed by the author:

- **Claude** (Anthropic's AI model, working in the Claude Code tool) read the plug-in's machine code (a static reading of
  the compiled plug-in; nothing of it was run), wrote the Python generator and every tool in this repository, made the
  predictions and ran the tests, checked the provenance of the videos in the Internet Archive, searched the forum and
  the web for earlier work, made the figures and wrote the documents.
- **Codex** (OpenAI's coding agent) made a second, separate reading of the plug-in, wrote the C generator in
  [`tools/reference_c/`](tools/reference_c/) and ran its own pixel tests. It had seen the first agent's claims, so it is a replication, not a
  blind test.
- **Claude**, in three reviewer roles (a reporter new to the case, an interested non-specialist, and a critic who argues
  that the videos are authentic), reviewed the draft; [`CHANGES.md`](CHANGES.md) lists what changed.
- **The author** chose the questions, ran After Effects for the renders of November 2026 (then the agents could not
  start desktop programs), made the decisions recorded here, and reviewed the results.
- **Claude** wrote the two After Effects scripts of [`docs/AE_TEST.md`](docs/AE_TEST.md) on 5 December 2026 and ran
  them itself in the author's After Effects 2025, through a local connection that lets an agent run scripts there.
  It also made the video of that check from After Effects renders of the scripts' comps.

**The outside check.** Alex Boge (DrestinBlack on GitHub, who also reported issue 1) directed two AI assistants
(Claude and ChatGPT), each with its own code, to test the published predictions without our generator, and published
the result on 29 November 2026: https://github.com/DrestinBlack/mh370-grain-analysis (we read it at commit `d3b7e99`).
The second assistant did not see the first one's numbers, but it knew the hypotheses. The check reports: in the drone
video, the predicted strip order wins 65-66 % of the searches among 44 strips at 32 frames, against 3.6 % at 31
frames, and a scan of the distances 1 to 96 with no formula puts 32, 64 and 96 first. In the satellite video, to
picture 203, 123 and 207 clear matches (in two counts) follow the airliner, none follows the background, and 97 and
131 follow neither; after picture 203 the fixed strip spacing fails, as it does in our own tests
([`docs/METHOD.md`](docs/METHOD.md#weak-points), item 4). One assistant also ran our drone search and our paste check
again and got our numbers. Its limits, which are also ours: it tests our hypotheses with our geometry, and it does not
show which program made the grain or how the videos were edited. We did not run its files or recompute its counts.

No person has yet repeated the measurements with code of their own. [`docs/VERIFY.md`](docs/VERIFY.md) asks for exactly that, and
[`CONTRIBUTING.md`](CONTRIBUTING.md) says how to report it; reports are welcome as issues here or in the Metabunk thread.

Draft reviews by AI reviewers in three roles (a reporter new to the case, an interested non-specialist, and a critic
who argues that the videos are authentic) led to this version.

## Timeline

| When | What |
|---|---|
| 2002 | Visual Infinity sells Grain Surgery 2.0 for After Effects, with Add Grain; its demo is archived in June 2002 |
| 19 May and 12 Jun 2014 | "RegicideAnon" posts the satellite and the drone videos on YouTube |
| 26 May 2014; 7 Jan 2019 | The Wayback Machine captures the satellite video (stereo and 2D) and, later, the drone video |
| Aug 2023 | The videos go viral; on Metabunk, doctorpangloss names After Effects' Add Grain as the grain, by eye |
| Aug-Dec 2023 | Others find that the explosion is a stock effect from the Pyromania pack and that the clouds of the satellite video are stock photos (Textures.com Aerials0028) |
| 19 Nov 2023 | @EOTS_Comic finds the same grain around the plane at 00:45 and 00:47 |
| 17 Oct 2026 | The 32-frame repeat and its strip order are posted on Metabunk |
| 27 Nov 2026 | Renders of Add Grain show the same repeat. An earlier conclusion of this analysis, that After Effects' noise effects show no such repeat (drawn from tutorial videos), is withdrawn |
| 28 Nov 2026 | The generator is read from the plug-in code and predicts the grain of both videos; this repository |
| 29 Nov 2026 | The Add Grain plug-in of After Effects CC 12.2.1 (January 2014) is read: the same generator |
| 8 Dec 2026 | A second reading puts the 2014 plug-in beside the 2026 plug-in, with a tool that any reader can run on their own copy: the same generator, except one logarithm in 32-bit since 2025 (values differ by at most 2.4 x 10^-7) |
| 3 Dec 2026 | Part of the drone video's distant clouds is the stock photo Textures.com Aerials0022, which the stock site showed in 2010 (https://github.com/MickWest/MH370x-Drone-Clouds) |

**What is new here:** the generator itself, its prediction of the grain of both videos, the test of whose grain is where
in the pasted frame, the archived 2D copy of the satellite video, and tools that let anyone repeat all of it.

## Glossary

| Word | Meaning here |
|---|---|
| Frame | One image of a video file (24 per second), counted from 0 |
| Picture | One new image of the scene. The satellite video shows a new picture every 4 frames (6 per second) |
| Grain, noise | The fine random speckle over the picture |
| Layer, grain layer | Visual-effects programs build a picture from a stack of layers, like sheets of glass; each layer can be moved and scaled on its own. The grain layer is the layer that holds the grain |
| Noise picture | One of Add Grain's 32 grain images; the frame number picks which one |
| Strip | A 32-pixel-wide vertical band of the grain layer, where the generator restarts. The tools call it a stripe |
| Key | The number of a strip in the generator; it sets the random numbers of that strip. The same key, in the same noise picture, always gives the same strip of grain |
| XOR | "Exclusive or": a bit-by-bit rule that combines two whole numbers. Written in binary, it flips the bits of one number where the other has a 1. Here it decides which strip goes where: strip c XOR 1 swaps neighbor strips in pairs (0 and 1, 2 and 3, ...) |
| Random Seed | A setting of Add Grain; 0 is the default |
| Frame offset | The generator's frame number minus the video's frame number (36 for the drone video) |
| NCC | Normalized cross-correlation: 1 = identical, 0 = unrelated. Measured on the grain only, after the scene is removed |
| Band-pass | A filter that lets through only details within a band of sizes. Here it keeps the fine grain and removes larger shapes of the scene |
| Cb | The blue-difference color channel of the video, where the grain is clearest |
| Control | The same test with a wrong setting; it shows what chance gives |
| Hold-out | A test on frames or blocks that no fit used |
| Effective geometry | The size and place of the grain layer that the tests use. It gives the measured grain, but other, equivalent sizes and places give it too, so it need not be the one that the maker used |

## Layout

**Where to start:** for a first read, open these five files. [`docs/ALGORITHM.md`](docs/ALGORITHM.md): how the
generator works, in plain words first. [`docs/METHOD.md`](docs/METHOD.md): each test, and its weak points.
[`docs/PASTE.md`](docs/PASTE.md): the pasted airliner. [`docs/SHARED.md`](docs/SHARED.md): the two videos compared
with each other. [`docs/RESPONSES.md`](docs/RESPONSES.md): public criticisms and the answers. The table lists every
file.

| Path | Holds |
|---|---|
| [`videos/drone.mp4`](videos/drone.mp4), [`videos/satellite.mp4`](videos/satellite.mp4), [`videos/satellite_2d.mp4`](videos/satellite_2d.mp4) | The videos, byte for byte as archived: the drone video (YouTube's 2016 re-encode of the 2014 upload), and the satellite video in its stereo and 2D renditions |
| [`CONTRIBUTING.md`](CONTRIBUTING.md), [`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE/), [`.github/pull_request_template.md`](.github/pull_request_template.md) | How to challenge, replicate or improve this work |
| [`CHANGES.md`](CHANGES.md) | What changed after each challenge or review |
| [`LICENSE`](LICENSE) | MIT, with the exceptions for the videos and other third-party material |
| [`docs/figures/`](docs/figures/) | The figures of this page |
| [`docs/ALGORITHM.md`](docs/ALGORITHM.md) | The generator, where it is in the plug-in, and why it gives the repeat |
| [`docs/METHOD.md`](docs/METHOD.md) | Each test: what is measured, what is fitted and where it came from, the controls, the weak points |
| [`docs/PASTE.md`](docs/PASTE.md) | Frames 1083 and 1132: the pasted airliner and its grain, with the 2023 finders |
| [`docs/SHARED.md`](docs/SHARED.md), [`tools/shared_noise.py`](tools/shared_noise.py) | Whether the drone and the satellite videos use the same noise, the direct comparison, and the tool that makes its numbers |
| [`docs/videos/`](docs/videos/) | Three videos of the direct comparison: [all 192 pairs](docs/videos/shared_noise_pairs.mp4), [the same with the generator's prediction](docs/videos/shared_noise_pairs_predicted.mp4), [a step-by-step explanation](docs/videos/shared_noise_explainer.mp4) |
| [`docs/CLEAN.md`](docs/CLEAN.md), [`tools/clean_drone.py`](tools/clean_drone.py), [`data/drone_palette_curve.csv`](data/drone_palette_curve.csv) | The drone video with its grain subtracted: the method, the videos, the checks, FatPhil's compression test, and the measured color ramp |
| [`docs/AE_TEST.md`](docs/AE_TEST.md), [`aftereffects/drone_grain_test.jsx`](aftereffects/drone_grain_test.jsx), [`aftereffects/drone_grain_clean.jsx`](aftereffects/drone_grain_clean.jsx) | The check inside After Effects alone: the drone video against Add Grain's own noise, each setting changed alone, and the grain subtracted from the color video |
| [`docs/STEREO.md`](docs/STEREO.md) | How YouTube made the stereo satellite video from the 2D one |
| [`docs/PROVENANCE.md`](docs/PROVENANCE.md), [`docs/provenance_check_2026-11-28.json`](docs/provenance_check_2026-11-28.json) | Where the videos come from, how that was checked, and the record |
| [`docs/SITREC.md`](docs/SITREC.md) | A guide to Sitrec's Noise Pattern Detection view |
| [`docs/SOURCES.md`](docs/SOURCES.md) | The videos, the plug-in builds and the other sources, with SHA-256 |
| [`docs/EXPECTED.md`](docs/EXPECTED.md) | Our numbers for each step |
| [`docs/VERIFY.md`](docs/VERIFY.md) | How to check this independently, and how to report |
| [`tools/addgrain_noise.py`](tools/addgrain_noise.py) | The generator (raw noise of Add Grain), with a self-test |
| [`tools/reference_c/addgrain_tiles.c`](tools/reference_c/addgrain_tiles.c), [`tools/crosscheck_c.py`](tools/crosscheck_c.py) | A second implementation in C, and the comparison |
| [`tools/check_render.py`](tools/check_render.py) | Step 1c: the generator against After Effects renders |
| [`tools/plugin_facts.py`](tools/plugin_facts.py), [`tools/log_precision.py`](tools/log_precision.py) | The facts of the recipe in your own copy of the plug-in (macOS), for one build or side by side; and the size of the one difference between the 2014 and the 2026 builds |
| [`tools/check_provenance.py`](tools/check_provenance.py), [`tools/stereo_check.py`](tools/stereo_check.py) | Step 2 |
| [`tools/paste_check.py`](tools/paste_check.py), [`tools/drone_test.py`](tools/drone_test.py) | Step 3 |
| [`tools/replays.py`](tools/replays.py) | What the drone video holds after frame 1488, and whose grain it carries there |
| [`tools/strip_swap.py`](tools/strip_swap.py), [`data/strip_test.tsv`](data/strip_test.tsv), [`data/strip_test_distances.tsv`](data/strip_test_distances.tsv) | Step 3, with no generator: the strip order of frames 32 apart (or 64, 96 and so on), in the drone video, in a known render and in any other video; its results on the drone video, 21 other videos and the two control videos of an audit; and the drone video at 65 frame distances (75 rows) |
| [`tools/satellite_test.py`](tools/satellite_test.py) | Step 4 |
| [`tools/test_other_video.py`](tools/test_other_video.py), [`data/other_videos.tsv`](data/other_videos.tsv), [`data/other_videos_power.tsv`](data/other_videos_power.tsv) | The drone test on any other video, its results on 21 other videos with the source and the SHA-256 of each video copy, and the power check (the drone's grain planted in each) |
| [`docs/RESPONSES.md`](docs/RESPONSES.md) | Public criticisms, quoted and linked, with the answers and the work they led to |
| [`docs/STRIP_TEST.md`](docs/STRIP_TEST.md) | The details behind entry 3 of `docs/RESPONSES.md`: what the strip test finds in the drone video, the same with another way to take the picture out, its control distances, its settings changed one at a time, the audit's form of the test on that video, and the limits; and the two control videos of an audit, with our reading of how the audit got its numbers for them (an inference) |
| [`tools/run.sh`](tools/run.sh), [`tools/compare_expected.py`](tools/compare_expected.py) | Run the steps into `out/`; compare with [`docs/EXPECTED.md`](docs/EXPECTED.md) |
| [`tools/make_figures.py`](tools/make_figures.py) | The figures of this page |
| [`tools/common.py`](tools/common.py) | Shared helpers |
| [`.github/workflows/verify.yml`](.github/workflows/verify.yml) | The steps on GitHub's machines |
| [`.github/workflows/hide-download-links.yml`](.github/workflows/hide-download-links.yml), [`.github/scripts/hide_download_links.sh`](.github/scripts/hide_download_links.sh) | Hides comments from new accounts that link downloads ([`CONTRIBUTING.md`](CONTRIBUTING.md), "Safety") |
| [`aftereffects/make_renders.jsx`](aftereffects/make_renders.jsx) | Makes your own Add Grain renders for step 1c |
| [`data/`](data/) | Add Grain's default filter, crops of our renders, the airliner track of the satellite video, and the results on other videos |

The plug-ins are not in this repository. **License:** MIT for the code, documents, figures and data made for this
repository, with exceptions ([`LICENSE`](LICENSE)): the videos belong to their maker and are included, unchanged, as fair use for
scholarship and research, so that the analysis can be repeated on the exact files; video frames in figures, quotations
of others and third-party software and names are excluded too. None of them is under the MIT License.

## Independent visualizations

Pictures and videos of these results that other people made with their own tools. Each one is its maker's work, and
the link goes to the maker's own post. For each one we say what it shows and what we checked. A listing here is not a
check of the maker's method, and it does not endorse anything else that the maker says. To add one, post the link in
an issue or in the Metabunk thread ([`CONTRIBUTING.md`](CONTRIBUTING.md)). The cloud repository has a list of its own:
https://github.com/MickWest/MH370x-Drone-Clouds#independent-visualizations.

- **The drone grain made again in After Effects, with the settings** (Tony Adams, adams_at_mh370 on X, 30 November
  2026). A video of 96 slides (https://x.com/adams_at_mh370/status/2127204875708551618). Each slide puts a patch of the
  grain measured in the drone video (in the Cb plane, the blue-difference color channel) beside the grain that After
  Effects makes for the frame 36 frames later on its timeline. A card in the reply
  (https://x.com/adams_at_mh370/status/2127204877189169620) gives the settings: Add Grain at its defaults with Random
  Seed 0, on a 1920 x 1080 layer at 66.6667 % in a 1280 x 720 comp, with the layer started 36 frames early; then
  Channel Mixer to gray, and Fast Box Blur (radius 7.5, 3 iterations), which the card says approximates a Gaussian
  blur of 8 px. These are the settings of this repository's result. The card says that its blur and contrast steps
  were not calibrated in After Effects, and that they are "not the original effect stack", so it does not settle
  which control made the blur (we did not read those stages of the plug-in either:
  [`docs/ALGORITHM.md`](docs/ALGORITHM.md#what-was-not-read)). We checked the slides as posted:
  the two patches of a slide correlate at 0.77-0.95 (median 0.90), and patches of different slides at 0.20 or less
  (480 pairs). We did not check how the measured patches were made, or where in the frame they are.
- **The drone grain taken out in After Effects, step by step** (Warren, HometownBuffett on X, 3 December 2026,
  https://x.com/HometownBuffett/status/2128453577396150383). A screen recording of 2 minutes 45 seconds, with a caption
  for each step. Add Grain goes on a 1920 x 1080 gray layer (Random Seed 0, Intensity 20), then Fast Box Blur (radius
  11.5, 3 iterations), Channel Mixer (the grain into the blue channel only) and Invert. That layer goes on the drone
  footage at 66.7 %, in Linear Light mode, with its time 36 frames ahead (`time + framesToTime(36)`). These are the
  seed, the offset and the scale of this repository's result; by our arithmetic the blur is about 8 px of the video
  after the scale, as in the result. In the blue channel of a paused frame the mottling becomes weaker. The video's own
  control, 37 frames in place of 36, brings it back. The video does not say how the strength (Intensity 20) was chosen.
  We checked the frames as posted. In the paused frame, the pattern that the +36 layer takes away correlates with the
  frame's fine structure at 0.31-0.50 (three filter sizes; the clouds are in that structure too, so a perfect match
  also stays below 1), and the pattern of the +37 layer at 0.03-0.05. In the side-by-side playback at the end, the fine
  structure of the corrected side is 0.64-0.67 of the original's (median). This checks the demonstration, not how its
  values were found.

## Credits and responses

On 17 August 2023 the Metabunk member doctorpangloss named After Effects' Add Grain as the source of the drone grain, by
eye, and recreated its look (https://www.metabunk.org/posts/298824/). The pasted airliner was found by @EOTS_Comic on 19
November 2023 (https://x.com/EOTS_Comic/status/1726367977447035324). The 32-picture repeat and its strip order were found
in this analysis and posted in the Metabunk noise thread
(https://www.metabunk.org/threads/mh370-teleportation-video-synthetic-repeating-noise.15140/). The main thread on the
videos is https://www.metabunk.org/threads/alleged-flight-mh370-ufo-teleportation-videos-hoax.13104/. Visual Infinity's
manual for Apple Shake (archived 16 August 2003) says that Add Grain "has an internal randomizer which silently changes
the positions of the noise pixels between frames". No earlier public description of the seed rule was found.

**Responses to public criticism**, quoted and linked, with the answer and the work that each one led to:
[`docs/RESPONSES.md`](docs/RESPONSES.md).

- **"make the same test on a random video with same parameters"** (pyevwry on X, 29 November 2026,
  https://x.com/pyevwry/status/2127144371040506345). Done: the drone test on 21 other videos finds no offset that
  stands out, with a new tool that runs it on any video.
- **"Run his repo on just a regular reaper video, it will tell you the same"** (marklarforever on X, 29 November 2026,
  https://x.com/marklarforever/status/2127153916056158631). Done on a real MQ-9 turret video (DOW-UAP-PR051) and five
  more military airborne sensor videos: chance values only.
- **An audit that found no strip swap in the drone video** (Arwen, @arwenevenstarr_ on X, 4 December 2026,
  https://github.com/arwenevenstarmh370x/MW-Repo-Audit-Noise-Grain). Its numbers for the drone video can be repeated
  closely, and a caption and a code comment of ours said what the audit tested. Its test differs from the stated
  claim in five ways: the strip width (32 pixels, where the grain's strips are 21.33), the plane (the brightness in
  place of the Cb color plane), the way the picture is taken out of the frames, the strip order (one of the six that
  the rule gives), and the frames (all of them in place of frames 0-1488). The audit says itself that it did not test
  the width of 21.33 pixels on the drone video, or the color planes, and it limits its verdict to its own test. In
  our copy of its test, each of the five weakens the repeat, and together they nearly hide it. The audit also reports
  no value for another distance than 32 frames. In the stated form, a new tool that uses no generator finds the
  repeat (+0.335, against +0.007 and -0.001 at 16 and 48 frames, and -0.006 and -0.003 at 31 and 33). The audit was
  right that, for the strip order alone, we had published no control on ordinary video; the first ones are in the
  answer. The audit gives two iPhone videos as controls, with high values, and it puts those values down to the
  scene. That is right: in every way that we read the two files, the values are nearly the same at 31, 32 and 33
  frames (within 0.013), so they are not a repeat after 32 frames, and in the stated form the two videos give values
  near zero. How the audit got values as high as it reports is not known, because the code of its test is not public;
  our reading of it is an inference ([`docs/RESPONSES.md`](docs/RESPONSES.md), entry 3).

The camera shake of the drone video, which these posts also name, is answered in
https://github.com/MickWest/MH370x-Camera-Shake.

If you think the videos are genuine, the strongest test of this work is your own: run the steps, try the controls, and
report what fails. The open questions above are real; they are listed so that they can be worked on. How to raise a
challenge, report a replication or propose a change: [`CONTRIBUTING.md`](CONTRIBUTING.md). What changed after earlier challenges:
[`CHANGES.md`](CHANGES.md).
