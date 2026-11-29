# Changes after challenges and reviews

Each entry: the date, what prompted the change, and what changed. Withdrawn or corrected claims stay listed here. See
[`CONTRIBUTING.md`](CONTRIBUTING.md) for how to raise a challenge.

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
  here are labelled.
- **Who and how.** The author is named; the AI agents that did most of the work, and what each one did, are named and
  described; a license was added (MIT, with exceptions for the videos, video frames in figures, quotations and
  third-party software and names). The README now opens with a remembrance of the 239 people aboard MH370 and a
  condemnation of the exploitation of their loss.
- **Readers.** A one-minute summary, Questions, a Glossary, a Timeline, setup help, a shortest path, a guide to Sitrec's
  Noise Pattern Detection, and these contribution guidelines.
- **Earlier conclusion withdrawn** (before this repository): that After Effects' noise effects show no repeating pattern.
  It came from tutorial videos; renders of Add Grain on 27 November 2026 showed the repeat.
