# The stereo satellite video: YouTube's automatic 2D-to-3D conversion

**In short.** The stereo copy of the satellite video ([`videos/satellite.mp4`](../videos/satellite.mp4)) is one picture made into two by YouTube,
after the upload. The left eye is the 2D picture ([`videos/satellite_2d.mp4`](../videos/satellite_2d.mp4)) squeezed to half width. The right eye is
the same picture moved sideways, by +6.40 to +6.55 pixels at the top of the frame and +2.65 to +3.40 pixels at the bottom, grain
included. YouTube's automatic converter made it. So the stereo is not evidence of a stereo satellite camera, and it is
not evidence about the maker's tools either.

Repeat the measurement:

```bash
python3 tools/stereo_check.py                              # frames 80, 320, 1000 and 1400; about a minute
python3 tools/stereo_check.py --frames 600,768 --out out/stereo.csv
```

## What YouTube did (published sources)

- **September 2011.** YouTube offered a one-click 2D-to-3D conversion that "measures the motion and color of a single
  video to simulate depth" (TechCrunch, 21 September 2011:
  https://techcrunch.com/2011/09/21/youtube-can-now-convert-2d-videos-to-3d-removes-15-minute-limit-for-verified-users/).
- **April 2012.** YouTube began "automatic 3D conversion for short-form videos uploaded in 1080p", using "color,
  spatial layout and motion to estimate a depth map for each frame" (YouTube blog, D. Mukherjee and C. Wu:
  https://blog.youtube/news-and-events/how-were-making-even-more-3d-video/).
- **Google's patents** describe the method. US 9,098,911 combines depth maps from color, spatial position and motion,
  with "large depth values for pixels near the top and sides", and says that "if the video frame 102 is used as a left
  frame, DIBR creates a right frame" (https://patents.google.com/patent/US9098911B2/en). US 8,644,596: "the original 2D
  image is the left view" (https://patents.google.com/patent/US8644596B1/en). DIBR (depth-image-based rendering) moves
  each pixel of the left picture sideways by an amount set by its depth. Patents describe possible implementations, not
  necessarily the exact one that YouTube ran in 2014.
- **The archived watch pages of 2014** (May for the satellite video, August for the drone video) list stereo formats
  (YouTube formats 82, 84 and 100) and a 1080p stream (format 137) for both videos. Both uploads were 1080p and about two minutes long (124 s and 137 s), so the automatic
  rule fits. Whether the uploader also asked for 3D is not known.

## What the files show

[`tools/stereo_check.py`](../tools/stereo_check.py), on frames 80, 320, 1000 and 1400. Every comparison is on band-passed pictures (Gaussian 1 px
minus Gaussian 6 px), so it includes the fine grain. (A band-pass is a filter that keeps the fine grain and removes
larger shapes of the scene.) Pixels are left-eye pixels (640 across).

1. **The frames line up one to one.** 2D frame f against stereo frame f: NCC 0.978-0.992. Against the picture before or
   after: 0.449-0.964 (high only where the scene, not the grain, fills the band). The two files are two encodes of the
   same upload, frame for frame.
2. **The left eye is the 2D picture**, squeezed 2:1 across, with a best shift of 0.00 px (NCC 0.978-0.992).
3. **The right eye is the 2D picture moved sideways**, by an amount that falls smoothly from the top to the bottom of
   the frame. The test cuts each frame into horizontal bands of 40 rows (rows 40-679; the 40 rows at the top and at the
   bottom edge are left out, so there are 16 bands in each frame) and looks for one sideways shift for each band. One
   shift fits every band (64 of 64 bands in the four frames): median NCC 0.968 after the shift, 0.421 with no shift.
   Frame 1000:

   | Rows | Shift (px) | NCC after the shift | NCC with no shift |
   |---|---:|---:|---:|
   | 40-79 (top) | +6.50 | 0.889 | 0.044 |
   | 200-239 | +5.80 | 0.987 | 0.542 |
   | 360-399 | +4.40 | 0.993 | 0.653 |
   | 520-559 | +2.90 | 0.968 | 0.770 |
   | 640-679 (bottom) | +2.85 | 0.979 | 0.818 |

   A positive shift puts the right-eye picture to the right of the left-eye picture: farther than the screen. (In a
   stereo picture, a thing that the right eye sees farther to the right than the left eye does appears behind the
   screen, and a larger shift puts it farther behind.) So the top of the frame is far and the bottom near, whatever the
   scene shows there: the position rule in the patent.
4. **Both eyes are black outside columns 25-614**, while the 2D picture is lit across its full width. The converter
   added these side masks after the shift.

Why this means "one picture, not two cameras": two cameras each have their own sensor noise, and they see true
parallax (near things move more than far things, and each camera sees parts that the other cannot). Here the fine grain
of the right eye is the left eye's grain, moved over, and the shift follows the height in the frame, not the objects.

## Finer points (from the earlier analysis; no tool for these is in this repository)

The depth is mostly, but not only, a function of height. Three small extras:

- Overlaid text sits about 1 pixel nearer than the rows around it.
- The depth field changes during camera pans.
- The part of the depth that the height rule does not explain follows the brightness of the picture.

These fit the published converter's color and motion cues. YouTube's converter did the same to an unrelated video that
the archive captured on the same day (a 65-second World Music Awards promo, also YouTube format 84, YouTube's number
for a 720p side-by-side stereo stream), with the same 25-pixel side masks. So the converter did this to other videos
too, not only to this one. The drone video also had stereo formats in 2014, but only a 2D stream of it is archived.

## What this means for the analysis

- The stereo is not evidence of a real stereo camera or satellite. It is also not evidence for or against any tool of
  the maker.
- **Use the 2D copy.** It is the closest copy of the upload that is available, for three reasons:
  - It was encoded first, 13 minutes before the stereo copy.
  - It has the full 1280 samples (pixel columns) across, where each eye of the stereo copy has 640. It holds 2.3 to 2.5
    times the fine horizontal detail of the left eye stretched to 1280, about as much as its own vertical detail at the
    same scale ([`stereo_check.py`](../tools/stereo_check.py), part 5).
  - It has the same bit rate as the stereo copy (the amount of data for each second of video), but spends it on one
    picture of 1280 samples across, not on two of 640.

  The left eye is the same picture squeezed to half width, and the right eye is the left eye shifted sideways. The
  noise tests use the 2D copy and repeat on the left eye (`--view eye`) as a check.
- Never count the two eyes, or the stereo and 2D files, as independent observations of the scene. They are one
  upload in two encodes. Neither file is the upload: that was 1080p (the 2014 watch pages list a 1080p stream), and
  YouTube's 1080p stream is not in the archive.

## Credits

The one-picture warp and the YouTube conversion were first pointed out on Metabunk and Reddit in 2023:
omaehamoushindeiru (13 August 2023, https://www.metabunk.org/posts/297897/), FatPhil (the format 84 download, 15 August
2023, https://www.metabunk.org/posts/298358/), Kyle McDonald (the depth map, https://www.metabunk.org/posts/298250/),
and a Reddit post (https://www.reddit.com/r/AirlinerAbduction2014/comments/16ui3c9/, not read: Reddit needs a login)
credited by redbluebottle (17 October 2023, https://www.metabunk.org/posts/303861/). This repository
adds the archived 2D rendition and the frame-for-frame comparison with it.
