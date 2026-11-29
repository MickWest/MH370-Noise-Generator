# Do the drone and the satellite videos use the same noise?

**In short.** Yes, in the sense that both draw on the same random numbers: they use the same generator with the same
setting, Random Seed 0 (Add Grain's default), and their frame indices overlap. But the same numbers appear at
different sizes, in different places and in different orders, so the grain of one video cannot be laid over the other.
And sharing the default seed does not show that both videos came from one project.

## The same numbers

The generator's output depends only on three things: the Random Seed, the frame index, and the position on the grain
layer ([`ALGORITHM.md`](ALGORITHM.md)). Both videos use seed 0, and their frame indices overlap:

| | Frame index | Indices in the tested part |
|---|---|---|
| Drone | video frame + 36 (a new index every frame) | 36-1524 (frames 0-1488) |
| Satellite | picture + 1 (a new index every 4 frames) | 1-411 (pictures 0-410) |

So indices 36-411 occur in both. Satellite picture g and drone frame g - 35 have the same index: for example, satellite
picture 35 and drone frame 0 are both index 36. At the same index and the same position on the layer, the random
numbers are identical.

There is also a looser sharing. The last 5 bits of the index pick one of only 32 noise pictures; the higher bits only
put the strips in another order. A strip's random numbers are set by its noise picture, its strip key (which already
includes the higher bits of the index) and the row. So any drone frame and any satellite picture with the same noise
picture contain identical strips wherever their keys are the same. In a drone frame, the 60 strips across the picture
carry the keys (8 to 67) XOR (index / 32, rounded down). The satellite tests use the keys 24-38: all of them are among
the 60 in 977 of the 1,489 tested drone frames, and some of them in every one.

## But not the same pixels

| | Drone video | Satellite video |
|---|---|---|
| Grain layer | the whole frame, fixed to it | moves with the airliner over a still background |
| Size on screen | 2/3: one grain pixel is 0.67 video pixel | about 2.5 video pixels across and 2.05 down for each grain pixel (2D copy) |
| New noise | every frame (24 a second) | every picture (6 a second) |
| Strips seen | 60 across the picture | the tests use about 7 near the airliner |

So the same random numbers appear at different sizes, in different places and in different strip orders. A direct
comparison of the two videos' pixels would not find them; the generator finds them because it knows each video's
setting.

This also explains an observation of the earlier analysis (no tool for it is in this repository): the drone's coarse
grain texture is faintly present in the satellite noise, at about 2.5 times the size across and 4.1 times down. Same
seed, overlapping strip keys: the two videos share random numbers wherever their 32-picture cycles line up.

## What it does not show

That both videos came from one project. Seed 0 is the default, so any two videos made with Add Grain's default
setting share these numbers. A shared non-default choice would link them more strongly. The settings that differ
here do not: the frame offset (+36 for the drone, +1 for the satellite) and the rate of new noise (every frame, against
every 4 frames).
