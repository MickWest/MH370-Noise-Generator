# Sources

## The videos (in [`videos/`](../videos/))

These are the exact files that the tests use. The SHA-256 in the last column is a fingerprint of a file: if one byte
of the file changes, the fingerprint changes. So it lets you check that your copy is identical to ours.

| Video | YouTube | Archived copy that we used | Bytes | SHA-256 |
|---|---|---|---:|---|
| "Satellite Video: Airliner and UFOs", stereo side by side, 1280 x 720, 24 fps, 2,959 frames (content ends at frame 1641) | `5Ok1A1fSzxY`, posted 19 May 2014 by "RegicideAnon" | https://web.archive.org/web/2oe_/http://wayback-fakeurl.archive.org/yt/5Ok1A1fSzxY (capture of 26 May 2014, YouTube format 84) | 12,453,139 | `e657503400d3207f80d582cf3cd258dbe9da2315e9fd90f74940bbdbbe54dd55` |
| The same satellite video, 2D, one view of 1280 x 720, 24 fps, 2,959 frames | `5Ok1A1fSzxY` | https://web.archive.org/web/20140101000000oe_/http://wayback-fakeurl.archive.org/yt/5Ok1A1fSzxY (capture of 26 May 2014, YouTube format 22) | 12,517,633 | `02b487529131a7a2e9edd5fd87cc3ce1f0f8681cff3a7572da3172c57688f494` |
| "UAV-Captures Airliner and UFOs", thermal, 1280 x 720, 24 fps, 3,282 frames | `ShapuD290K0`, posted 12 June 2014 by "RegicideAnon" | https://web.archive.org/web/2oe_/http://wayback-fakeurl.archive.org/yt/ShapuD290K0 (capture of 7 January 2019, YouTube format 22; the stream is a YouTube re-encode of 21 August 2016) | 17,297,887 | `f11499cc30c23b6ab3cc3284bf601597c16f243e828b55d93a039fbecc07d251` |

[`videos/drone.mp4`](../videos/drone.mp4), [`videos/satellite.mp4`](../videos/satellite.mp4) and [`videos/satellite_2d.mp4`](../videos/satellite_2d.mp4) are byte for byte the same as these
archived copies: see
[`docs/PROVENANCE.md`](PROVENANCE.md), and run [`tools/check_provenance.py`](../tools/check_provenance.py) to check it yourself. Other copies (re-uploads, the Vimeo compilation of
August 2014, screen recordings) are other encodes: frame numbers can differ and the noise is weaker. The tools
print the SHA-256 of their input and say whether it is one of the files above.

YouTube stores each video in several renditions, each with a format number: format 84 is 720p stereo side by side,
and format 22 is 720p with one view ([`docs/PROVENANCE.md`](PROVENANCE.md)). The only archived copy of the drone video
is YouTube's own re-encode of 2016, captured in 2019. A re-encode can blur the grain, but it cannot add these random
numbers ([README](../README.md), "Why is the drone file from 2016?").

## The plug-in builds that were read (not in this repository)

The code of these plug-in files was read without running it (a static reading). They are not in this repository, and
no code from them is ([`LICENSE`](../LICENSE), exception 4, on third-party software). The SHA-256 identifies each file
that was read.

| Build | File | SHA-256 |
|---|---|---|
| After Effects 2026, version 26.5.0 (arm64 and x86_64) | `Adobe After Effects 2026/Plug-ins/Effects/AddGrain.plugin/Contents/MacOS/AddGrain` | `a7a76a26d5a1937bbe6d373bd23bf55093b81d64afc1edad4f1b0975a9370470` |
| After Effects 2025, version 25.6.6 | `Adobe After Effects 2025/Plug-ins/Effects/AddGrain.plugin/Contents/MacOS/AddGrain` | `4f9fd3c60ff8cfe5681b2ab692ebf8d60c67e6e58cfc7a3ab311ba4cc2ef3db3` |
| After Effects CC 12.2.1, Mac, January 2014 (x86_64; read on 29 November 2026, and beside the 2026 build on 8 December 2026) | `Assets1/universal/Professional/Plug-ins/Effects/AddGrain.plugin/Contents/MacOS/AddGrain` (353,936 bytes), in the archive inside the update installer below | `2128d78472dfc36d35f4abf9e8b27fce347dd4d5a74e3ab0f0bf0bbe41cdf358` |
| Grain Surgery 2.0 for After Effects, demo, Windows ("Add Grain 2.0", "Mar 28 2002") | `AddGrain_DEMO.aex` (1,097,728 bytes), inside the installer in the archive below | `f7257bcf598fecfc7e3183d4481d926fd993ea3e35fc15840a41c560a9665344` |

The 2014 build is inside Adobe's update installer of After Effects CC 12.2.1 for Mac,
https://download.adobe.com/pub/adobe/aftereffects/mac/12.x/AfterEffects_CC_12_2_1_ftr.dmg (415,375,792 bytes, SHA-256
`76c48c74860f853c3400c272f7beb7187ed6b6e92d53ea5ee45cb670d6b69ef9`), in the archive
`payloads/AdobeAfterEffects12AllTrial-290114014417/AdobeAfterEffects12AllTrial-290114014417.zip`. It can be read without
installing or running anything ([`ALGORITHM.md`](ALGORITHM.md), "How the 2014 build was compared with the 2026 build",
gives the commands). The camera-shake repository describes the same installer:
https://github.com/MickWest/MH370x-Camera-Shake/blob/main/docs/SOURCES.md.

The 2002 demo is the vendor's own download as archived by the Wayback Machine on 23 June 2002:
https://web.archive.org/web/20020623124157id_/http://www.visinf.com:80/user/GrainSurgeryFDV2Demo.zip?ID=106&ni
(SHA-256 of the ZIP: `26f282319ebf1a911d8382a5b704e2aaf33bc8918f8bca7814857f39ccad4732`). For experts: the installer
inside it (MindVision Installer VISE) can be unpacked without running it: its archive starts at the marker `ESIV` at
offset 69,632; each file is at its entry position + 69,632, with each byte pair swapped, then raw deflate. This is
given for scholarly research into a 24-year-old program; the demo is the vendor's own free download as archived in
2002, and it is not included here ([`LICENSE`](../LICENSE), exception 4).

## Our renders

**What these renders are for: a known-answer test of the generator.** We made Add Grain's grain in After Effects itself,
with known settings, and the rebuilt generator must reproduce it (step 1c of the [README](../README.md)). On the
Random Seed 0 render it scores 0.95-0.98 (NCC, where 1 means the same up to brightness and contrast). The render
with Random Seed 7 also tests claim G3 of [`docs/VERIFY.md`](VERIFY.md): that Random Seed 7 at frame k equals Random Seed 0 at frame
k XOR 7.

The settings: After Effects 2026 (26.5.0), macOS, a gray solid (a plain gray layer) of 720 x 540 at 24 fps with Add
Grain at default settings (Viewing Mode = Final Output), Apple ProRes 4444 (a high-quality video format).
[`data/render_samples/`](../data/render_samples/) holds crops (layer pixels x 64-255, y 64-191: 192 x 128 pixels of
each frame) as 16-bit RGB. The full renders are not included. Their SHA-256 lets anyone who has the full files check
that they are the same: Random Seed 0, 240 frames `16d2db2d81c114671b19fa600a51d9860e659f7fe0947295b886464516269664`;
Random Seed 7, 240 frames `720f3206dfb7586d662e924f9dc4b63dcc7f5a3c54877c0b2592ca6037a599e5`.

## References

- W. H. Press, S. A. Teukolsky, W. T. Vetterling, B. P. Flannery, *Numerical Recipes in C*, 2nd edition (Cambridge
  University Press, 1992), section 7.1 (`ran2`) and section 7.2 (`gasdev`). A public implementation of the same
  generator: GNU Scientific Library, https://sources.debian.org/src/gsl/2.6%2Bdfsg-2/rng/ran2.c
- P. L'Ecuyer, "Efficient and portable combined random number generators", *Communications of the ACM* 31 (1988).
- Visual Infinity, Grain Surgery documentation for Apple Shake, archived 16 August 2003:
  https://web.archive.org/web/20030816080255id_/http://www.visinf.com/gs/shake/doc/AGshake.jsp
- Metabunk, the main thread on the videos:
  https://www.metabunk.org/threads/alleged-flight-mh370-ufo-teleportation-videos-hoax.13104/ ; the noise thread:
  https://www.metabunk.org/threads/mh370-teleportation-video-synthetic-repeating-noise.15140/ ; doctorpangloss,
  17 August 2023: https://www.metabunk.org/posts/298824/
