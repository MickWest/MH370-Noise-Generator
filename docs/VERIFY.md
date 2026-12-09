# How to check this independently

This file is for a person or an agent who wants to test the result, with or without the tools in this repository.
The strongest check uses your own code and your own reading. A check that runs our tools tests the data path, not
the method.

## Rules for a blind check

- Do not read [`docs/EXPECTED.md`](EXPECTED.md) before you have your own numbers for a task, so that our numbers
  cannot steer yours.
- Write your own code for the part you check, so that your check tests the method and not only our code. You may read
  our tools to find inputs.
- Record your software versions, your random seeds and every control, so that others can repeat your check.
- If you read a plug-in, read it statically (read the file, do not run it) and record findings, not code: describe
  what the code does, as [`docs/ALGORITHM.md`](ALGORITHM.md) does. This repository cannot accept code of Adobe's or
  any other company's software ([`CONTRIBUTING.md`](../CONTRIBUTING.md)). Respect the license of the software you
  use. Do not run old installers ([`docs/SOURCES.md`](SOURCES.md) says how the 2002 demo can be unpacked without
  running its installer).

## The claims

**What this section shows:** the eight claims that a checker can test. First in plain words:

- **G1.** Add Grain makes its random numbers by the recipe in [`docs/ALGORITHM.md`](ALGORITHM.md).
- **G2.** That recipe, plus one simple filter, reproduces real After Effects renders of Add Grain on frames that were
  not used to fit the filter.
- **G3.** The Random Seed setting only changes which frame of the same noise you get: Random Seed 7 at frame k gives
  the noise of Random Seed 0 at frame k XOR 7.
- **G4.** The drone video's grain is the recipe's output at the default Random Seed, with the generator's frame number
  36 ahead of the video's, on a full-frame layer at 2/3 size (or an equivalent geometry).
- **G5.** The satellite video's grain is the recipe's output at the default Random Seed, on a grain layer that moves
  with the airliner, through at least picture 203.
- **G6.** The same recipe is in the 2002 version of the plug-in (Grain Surgery 2.0 for After Effects), in After
  Effects CC 12.2.1 of January 2014, and in the After Effects 2025 and 2026 versions. The 2014 version computes one
  logarithm with more precision, so its values can differ in their last bits (at most 2.4 x 10^-7; how this was
  found, and what was not checked: [`ALGORITHM.md`](ALGORITHM.md), "How the 2014 build was compared with the 2026
  build").
- **G7.** We found no public description of the seed rule from before this work. (This is the result of a search,
  and a search can miss one: task 6.)
- **G8.** The recipe explains the repeat that was measured in the videos: 32 noise pictures, the strip width, the strip
  order, and, with Animation Speed 0.25, 4-frame holds like those of the satellite video.

Terms in the table: `ran2` is a published random-number routine (*Numerical Recipes in C*, section 7.1); the polar
Gaussian is the method that turns its numbers into bell-curve (Gaussian) values (as `gasdev`, section 7.2); a tile
seed is the number from which the generator restarts, at the start of each row of each 32-pixel strip.

The claims exactly:

| ID | Claim |
|---|---|
| G1 | Add Grain's raw noise follows [`docs/ALGORITHM.md`](ALGORITHM.md): frame index, XOR with Random Seed, a restart on every row at every 32 pixels with the tile seed given there, `ran2`, the polar Gaussian, three values for each pixel. |
| G2 | The rule plus one linear filter reproduces an After Effects render of Add Grain on frames that the fit did not use. |
| G3 | Random Seed 7 at frame k equals Random Seed 0 at frame k XOR 7. |
| G4 | The drone video's noise is the rule's output with Random Seed 0, frame index = frame + 36, on a 1920 x 1080 layer at 2/3 size with its origin at the frame origin (an effective geometry). |
| G5 | The satellite video's noise (in the 2D copy, and the same in the stereo copy's left eye) is the rule's output with Random Seed 0, frame index = picture + 1, on a layer that moves with the airliner, about 1.244 eye pixels for each grain pixel across and 2.05 down, through at least picture 203. |
| G6 | The same rule is in Grain Surgery 2.0 for After Effects (March 2002), in After Effects CC 12.2.1 for Mac (January 2014), and in After Effects 2025 and 2026. The 2014 build calls `log` where 2025 and 2026 call `logf`; the values differ by at most 2.4 x 10^-7. |
| G7 | No public description of the seed rule from before this work was found in our searches (forum, web, code). |
| G8 | The rule explains the measured pattern: 32 noise pictures, 32-pixel strips of the layer, the XOR strip order, and the 4-frame holds at Animation Speed 0.25. |

## Tasks

**Who these tasks are for.** Tasks 2-4 need programming, and task 1 needs the skill of reading machine code.
Task 6 needs no code: it is a careful search. Parts of task 5 need only a careful reading of these documents. Task 7
needs only After Effects.

1. **Read the plug-in** (G1, G6), if the software license and the law where you live allow it (many places allow
   reading code for interoperability and research; check first). Find the tile restart, the seed formula, the generator, the Gaussian and how the
   frame index and the Random Seed enter. Compare with [`docs/ALGORITHM.md`](ALGORITHM.md) and note every difference.
   On a Mac, [`tools/plugin_facts.py`](../tools/plugin_facts.py) lists the constants and the key operations in your own copy of
   any version, with their addresses, as a place to start; it does not check how the operations are put together.
   Both readings so far were made by AI agents, so a reading by a person is the check that is most missing. If you
   have a version from 2014 to 2024, its facts are new information.
2. **Write your own generator and test it on renders** (G1-G3, G8). Use [`data/render_samples/`](../data/render_samples/), or make your own
   renders ([`aftereffects/make_renders.jsx`](../aftereffects/make_renders.jsx)). Test G3 without any generator.
3. **The drone video** (G4). Search the frame offset (the generator's frame number minus the video's; at least
   0-2047) on one frame, with the Random Seed, the layer position and the scale free. Then score many frames, in all 32
   noise phases (the 32 noise pictures), with a filter that you fix first. Look at frames 1195 and 1196.
   The strip order can also be tested with no generator: for two frames 32 apart (or 64 or 96), correlate each strip
   with the strip that the rule's mask gives, and compare with other distances (one frame less and more, and 16
   frames less and more). Ours is [`tools/strip_swap.py`](../tools/strip_swap.py); a blind checker writes their own.
4. **The satellite video** (G5). Make your own scene removal and band-pass (the steps that take away the picture and
   keep the fine grain), and your own key search (a search over the strip keys). The inputs from
   the earlier pattern analysis ([`docs/METHOD.md`](METHOD.md)) may be tested, not accepted. Then predict blocks that you did not
   fit. Optional: pictures after 203, and the right eye.
5. **Try to break it.** Can the filters, not the random numbers, make the match? Do training and test frames share
   random numbers? Are the controls fair: as free as the prediction, and not relatives of it (an offset of +64 is
   the same noise picture with other strips)? Does any number in these documents lack support in a tool's output?
6. **Search for earlier work** (G7). Any public description of the seed rule, of Add Grain's 32-picture repeat, or an
   earlier identification of this noise as Add Grain. Record the date and the exact words.
7. **Run the check in After Effects** (G4). No code is needed, only After Effects. Run
   [`aftereffects/drone_grain_test.jsx`](../aftereffects/drone_grain_test.jsx) in a new, empty project, and then
   [`aftereffects/drone_grain_clean.jsx`](../aftereffects/drone_grain_clean.jsx)
   ([`docs/AE_TEST.md`](AE_TEST.md) says how). Report your version of After Effects and the summary that each script
   writes, and compare with our numbers on that page. Look at the comps "LOOK 1" and "CLEAN" at frames of your own
   choice in frames 0-1488 (the frames after 1488 are replays and black frames, and the comps show them as they
   are). Better still, build the comparison yourself in After Effects, with settings that you choose.

## Report form

For each claim G1-G8: **confirmed**, **revised**, **refuted** or **not tested**; your own numbers; your code; the
controls you used; and every difference from these documents. Then list anything in the weak points of
[`docs/METHOD.md`](METHOD.md) that you could close, or that is worse than stated. Please send reports to the Metabunk noise thread
([`docs/SOURCES.md`](SOURCES.md)) or as an issue on this repository.
