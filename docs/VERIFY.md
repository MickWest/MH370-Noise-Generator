# How to check this independently

This file is for a person or an agent who wants to test the result, with or without the tools in this repository.
The strongest check uses your own code and your own reading. A check that runs our tools tests the data path, not
the method.

## Rules for a blind check

- Do not read [`docs/EXPECTED.md`](EXPECTED.md) before you have your own numbers for a task.
- Write your own code for the part you check. You may read our tools to find inputs.
- Record your software versions, your random seeds and every control.
- If you read a plug-in, read it statically and record findings, not code. Respect the license of the software you
  use. Do not run old installers.

## The claims

| ID | Claim |
|---|---|
| G1 | Add Grain's raw noise follows [`docs/ALGORITHM.md`](ALGORITHM.md): frame index, XOR with Random Seed, a restart on every row at every 32 pixels with the tile seed given there, `ran2`, the polar Gaussian, three values for each pixel. |
| G2 | The rule plus one linear filter reproduces an After Effects render of Add Grain on frames that the fit did not use. |
| G3 | Random Seed 7 at frame k equals Random Seed 0 at frame k XOR 7. |
| G4 | The drone video's noise is the rule's output with Random Seed 0, frame index = frame + 36, on a 1920 x 1080 layer at 2/3 size with its origin at the frame origin (an effective geometry). |
| G5 | The satellite video's noise (in the 2D copy, and the same in the stereo copy's left eye) is the rule's output with Random Seed 0, frame index = picture + 1, on a layer that moves with the airliner, about 1.244 eye pixels for each grain pixel across and 2.05 down, through at least picture 203. |
| G6 | The same rule is in Grain Surgery 2.0 for After Effects (March 2002) and in After Effects 2025 and 2026. |
| G7 | No public description of the seed rule existed before this work. |
| G8 | The rule explains the measured pattern: 32 noise pictures, 32-pixel strips of the layer, the XOR strip order, and the 4-frame holds at Animation Speed 0.25. |

## Tasks

1. **Read the plug-in** (G1, G6), if the software license and the law where you live allow it (many places allow
   reading code for interoperability and research; check first). Find the tile restart, the seed formula, the generator, the Gaussian and how the
   frame index and the Random Seed enter. Compare with [`docs/ALGORITHM.md`](ALGORITHM.md) and note every difference.
2. **Write your own generator and test it on renders** (G1-G3, G8). Use [`data/render_samples/`](../data/render_samples/), or make your own
   renders ([`aftereffects/make_renders.jsx`](../aftereffects/make_renders.jsx)). Test G3 without any generator.
3. **The drone video** (G4). Search the frame offset (at least 0-2047) on one frame, with the Random Seed, the
   layer position and the scale free. Then score many frames, in all 32 noise phases, with a filter that you fix
   first. Look at frames 1195 and 1196.
4. **The satellite video** (G5). Make your own scene removal and band-pass, and your own key search. The inputs from
   the earlier pattern analysis ([`docs/METHOD.md`](METHOD.md)) may be tested, not accepted. Then predict blocks that you did not
   fit. Optional: pictures after 203, and the right eye.
5. **Try to break it.** Can the filters, not the random numbers, make the match? Do training and test frames share
   random numbers? Are the controls fair: as free as the prediction, and not relatives of it (an offset of +64 is
   the same noise picture with other strips)? Does any number in these documents lack support in a tool's output?
6. **Search for earlier work** (G7). Any public description of the seed rule, of Add Grain's 32-picture repeat, or an
   earlier identification of this noise as Add Grain. Record the date and the exact words.

## Report form

For each claim G1-G8: **confirmed**, **revised**, **refuted** or **not tested**; your own numbers; your code; the
controls you used; and every difference from these documents. Then list anything in the weak points of
[`docs/METHOD.md`](METHOD.md) that you could close, or that is worse than stated. Please send reports to the Metabunk noise thread
([`docs/SOURCES.md`](SOURCES.md)) or as an issue on this repository.
