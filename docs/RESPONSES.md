# Responses to public criticism

Each entry quotes a public post about this work, with its link and its date, and answers it with numbers and the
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
