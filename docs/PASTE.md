# Drone frames 1083 and 1132 (00:45 and 00:47): a pasted airliner, and whose grain it carries

**In short.** At 00:45 the drone video shows the airliner of 00:47, shrunk to 0.86x and pasted in, with the grain
around it. In frame numbers: frame 1083 holds a copy of frame 1132's airliner, the orb at its nose and the sky within
about 110 pixels. The generator shows which grain each place carries. Near the airliner, frame 1083 has frame 1132's
grain, shrunk with the airliner, and none of its own; farther out it has its own grain. So frame 1132 had its grain
when the copy was cut, and the copy went on top of frame 1083's grain.

```bash
python3 tools/paste_check.py --out out/paste_check.csv --png out/paste_check.png     # about 10 seconds
```

![Frames 1132 and 1083, and the map of whose grain frame 1083 holds](figures/paste.png)

*Left and middle: the two frames. Right: frame 1083. Blue: the place holds the frame's own grain (frame index 1119).
Orange: it holds frame 1132's grain (index 1168), shrunk and moved by the airliner's paste transform. Dark: neither (the
airliner, and its moving edges).*

## The finding (2023)

On 19 November 2023 @EOTS_Comic posted two frames "49 frames apart ... with exactly the SAME NOISE PROFILE around the
plane" (https://x.com/EOTS_Comic/status/1726367977447035324), and Mick West relayed it the same evening: "Two different
frames of the MH370 UFO video, two seconds apart, scaled, show the exact same image of a plane composited with the
background. Notice the noise does not change around the plane." (https://x.com/MickWest/status/1726385274534679014). On
21 November @ophello replied with a mask view: "a frame masked over the original. It isn't just the noise that is a dead
ringer -- its the whole plane." (https://x.com/ophello/status/1726828364600840534). The orb at the nose was added by
@B3ardMonkey on 14 December 2024 (https://x.com/B3ardMonkey/status/1868026998016397403). Dates come from the post IDs;
the texts were read through X's public embed service on 28 November 2026. The finding is correct: no chance process
makes the same grain at two scales.

## What was measured before (the earlier analysis; no tool for these is in this repository)

The earlier analysis showed three things. The copy matches as closely as one picture encoded twice. The video
compression did not make it, so the copy was already in the pictures before they were encoded. And it went from frame
1132 into frame 1083, not the other way.

- Registered on the airliner, frame 1132 reduced by 0.85964 matches frame 1083 to the level of two encodes of one
  picture: RMS 2.13 or 2.62 grey levels with two registration methods, where one picture encoded twice differs by
  2.36-3.47 and any other frame by at least 7.62. It is the only such pair in the video. ("Registered" means that
  frame 1132 was moved and scaled until its airliner lay on frame 1083's airliner. RMS is the typical difference of
  one pixel, in grey levels from 0 to 255.)
- It is not a copy made by the video codec: 0 of 442 and 0 of 331 blocks of the airliner equal the H.264 prediction.
  (The codec, H.264, predicts each block of pixels from pixels that it has already coded and stores only the
  difference. A block that the codec copied from another frame would equal its prediction exactly. None of the
  tested airliner blocks equals its prediction.)
- The direction (1132 into 1083) and the extent (median 112 pixels from the airliner outline: how far around the
  airliner the copied area reaches) came from the grain of other frames of the video with the same noise picture.

## The generator test

The generator tells which grain each part of frame 1083 holds. Near the airliner, frame 1083 holds frame 1132's grain,
shrunk with the airliner; farther out, it holds its own grain. Wrong grain (the controls) scores about 0 everywhere.

The generator gives frame f the grain of frame index f + 36 (the offset found for the drone video,
[`METHOD.md`](METHOD.md), step 3). So frame 1083 has index 1119, and frame 1132 has index 1168. The tool predicts frame
1083's own grain (index 1119) and frame 1132's grain (index 1168) moved by the paste transform (fitted on the
airliner's pixels, not on the grain), and scores frame 1083 against both, by distance from the airliner outline (luma
pixels; the airliner body left out). The table is below the three findings.

- **Which random numbers.** The neighbor noise pictures (1167, 1169) and the same noise picture with its strips in
  another order (1232) score about 0. The pasted band holds the exact random numbers of frame 1132.
- **Not the grain's own loop.** The grain repeats a noise picture every 32 frames, at the same scale, with the strips
  in another order. Frames 1083 and 1132 are 49 frames apart (2.04 s, not a whole number of seconds or loops), and
  their indices 1119 and 1168 are different noise pictures (31 and 16 of the 32). The same grain at 0.86x can only be
  copied pixels. (1119 and 1168 leave the remainders 31 and 16 after dividing by 32, so they are noise pictures 31 and
  16.)
- **The order of the edit.** The pasted band holds index 1168 and none of index 1119. So the copy was cut from frame
  1132 after its grain was on, and it was placed over frame 1083's grain. For this frame the grain was not the last
  step of the edit.

How to read the table: each row is a ring around the airliner, at the distance in the first column. Each number is an
NCC score (1 = identical, 0 = unrelated) of frame 1083 against one prediction. In the rings from 40 to 110 px, frame
1132's pasted grain scores higher; from 110 px outward, frame 1083's own grain does. The controls are wrong
predictions: the noise pictures next to frame 1132's (indices 1167 and 1169) and the same noise picture with its strips
in another order (index 1232). The last column is the next frame, 1084, which has no paste.

| Distance (px) | Own grain (1119) | Frame 1132's grain, pasted (1168) | Controls: 1167, 1169, 1232 | Frame 1084, own grain |
|---|---:|---:|---:|---:|
| 40-80 | 0.018 | **0.151** | 0.014 to 0.025 | 0.149 |
| 80-110 | 0.037 | **0.222** | -0.007 to 0.016 | 0.230 |
| 110-150 | 0.227 | 0.100 | -0.044 to -0.023 | 0.336 |
| 150-250 | **0.321** | 0.035 | -0.011 to 0.000 | 0.368 |
| beyond 250 | **0.322** | -0.023 | -0.028 to -0.005 | 0.245 |

(NCC. "Frame 1084" is the next frame, which has no paste: it holds its own grain from 40 px outward, as frame 1083
would without the paste. Within 40 px of any airliner every frame scores near 0, because the airliner's moving edges
fill the measurement there and hide the grain. Frame 1132 itself scores 0.012 there and 0.122-0.366 farther out. That
is also why the pasted band scores less than the far zone: frame 1132's own grain, measured from its own airliner,
scores only 0.122 at 40-80 px and 0.206 at 80-110 px ([`EXPECTED.md`](EXPECTED.md), step 3).)

## What it does and does not show

It shows that one frame was patched with a scaled copy of another, after the grain was applied. It does not show how the
rest of the video was made, or why that frame was patched.
