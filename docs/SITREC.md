# See the repeat in Sitrec: Noise Pattern Detection

Sitrec is a free tool that runs in a web browser. Its Noise Pattern Detection view (Sitrec 2.180.0 or later) finds noise
that comes back, frame by frame, with nothing installed. It does not use the Add Grain generator: it finds the repeat
and the strip order by comparing the video with itself. So it is an independent way to see the pattern that the
generator then explains.

**Steps.**

1. Open https://www.metabunk.org/sitrec.
2. Drag [`videos/drone.mp4`](../videos/drone.mp4) from this repository onto the page.
3. Open **Video > Forensics > Noise Pattern Detection** and press **Run**. It takes a few seconds.

![Sitrec's Noise Pattern Detection on the drone video](figures/sitrec_noise_detection.jpg)

*Sitrec 2.211.4 with the drone video. Left: frame 690 with its strips drawn over it; the labels show where the same
noise was seen before (earlier frames such as 562, 594, 626 and 658, which are 32 frames apart, and strip numbers).
Right: the results, the repeat score by lag, where the repeat is, and one frame pair.*

**The short version:** if the first line says "The noise repeats every 32 frames", and the bar "Where the repeat is" is
green over frames 0-1488, the view has found the repeat.

**What the view shows** (values from the drone video, Sitrec 2.211.4):

| Part of the view | What it says | What it means |
|---|---|---|
| The first lines | "The noise repeats every 32 frames"; "Strength 30.6 (strong; a strength above 6 is unlikely without a repeat)", in the blue-difference (Cb) color plane | The noise of a frame comes back 32 frames later. The strength is a robust score of how far the repeat stands above the noise of the measurement |
| "Where" | "frames 0-1488 (1,481 of 2,180 tested frames match)" | The repeat is found in the first section of the video, at normal speed. Elsewhere the view finds no repeat (gray) or does not test (hatched) |
| "Strips" | "Strips 21.15 px wide change order by an XOR of their numbers (fits 12 of 12 refined pairs)" | When the noise comes back, its vertical strips are in a new order, by the XOR rule. Add Grain's strips are 32 pixels of its layer, which is 21.33 pixels in this 1280-pixel video |
| "Returns up to ... frames later" | "The same noise returns up to 1,632 frames later" | The repeat is not a short effect: the same noise is still there more than a minute later |
| Repeat score by lag (chart) | Peaks at 32, 64, 96, 128 ... frames; nothing in between | A camera's noise would give no peaks at all. The dashed line is the level that chance rarely passes |
| "Where the repeat is" (bar) | Green where the noise repeats, gray where it was tested and does not, hatched where it was not tested, yellow at the current frame | Click or drag on the bar to go to a frame |
| "Frame pair" | For example "Pair 658 -> 690 (lag 32): 339 of 501 strips match ... Strip c of the target shows strip c XOR 3 of the source" | One example of the repeat, with the strip order. Use **Blink** to switch between the two frames, and **Show on video** to see the strips drawn over the picture |
| The boxes on the video | Colored strips with numbers | Each strip is drawn with the number of the strip in the earlier frame that holds the same noise |

Two terms in the table, in plain words:

- **Strength** tells how far the repeat stands above the random scatter of the measurement. The view calls 30.6
  strong, and says that a strength above 6 is unlikely without a repeat.
- **XOR** is the bit rule of the [glossary](../README.md#glossary). "Strip c of the target shows strip c XOR 3 of the
  source" means: in the later frame, strip 0 shows the noise of strip 3 of the earlier frame, strip 1 shows strip 2,
  strip 2 shows strip 1, and strip 3 shows strip 0 (0 XOR 3 = 3, 1 XOR 3 = 2, 2 XOR 3 = 1, 3 XOR 3 = 0).

**What it does not show.** The view finds that the noise repeats and how its strips are reordered. It does not name the
software that made the noise; the generator in this repository does that, by predicting the noise itself
([`README.md`](../README.md)).
