# Changes after challenges and reviews

Each entry: the date, what prompted the change, and what changed. Withdrawn or corrected claims stay listed here. See
[`CONTRIBUTING.md`](CONTRIBUTING.md) for how to raise a challenge.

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
