// drone_grain_test.jsx -- is After Effects' Add Grain in the drone video? A test that runs inside After Effects only.
//
// What it does (docs/AE_TEST.md has the full text and our numbers):
//   1. It makes Add Grain's noise in After Effects itself: a gray solid, 1920 x 1080, Add Grain at its defaults
//      (Random Seed 0), shown at 66.6667 %, layer start -36 frames, the three channels mixed to gray, blurred.
//   2. It takes the fine detail of the drone video with standard tools: the blue channel of a frame minus the mean of
//      the 8 frames before and the 8 frames after it, with the contrast raised and clipped by Levels.
//   3. It measures how well the two match in each frame: the Pearson correlation r. After Effects gives the numbers:
//      Multiply blend modes make the products, and the expression sampleImage() reads the mean of each picture.
//   4. It repeats the measure with one setting changed at a time (frame offset, Random Seed, Animation Speed, scale,
//      position, mirror, other noise effects). Those are the controls.
//   5. It leaves comps to look at: the video's fine detail, the grain, and the fine detail minus the grain.
// No part of the repository's Python is used. The video is the only input.
//
// Run it: open a new, empty project. File > Scripts > Run Script File..., choose this file, then choose
// videos/drone.mp4 of the repository. With Settings > Scripting & Expressions > "Allow Scripts to Write Files and
// Access Network" on, it also asks for a folder and writes a log, a table and the project there; with it off, it
// shows the result in a window. A quick run took 1 minute, a full run 5.5 minutes (After Effects 2025 on a Mac
// mini with an Apple M4 Pro); a slower computer can take several times as long.
//
// The script adds one folder of comps to the open project and sets the project to 32 bits per channel. It does not
// close, replace or save over a project: it stops if the open project is not empty.
//
// Without questions (for a run from another program): set $.global.MH370_GRAIN_TEST before the run, for example
//   $.global.MH370_GRAIN_TEST = {video: "/path/videos/drone.mp4", out: "/path/folder", mode: "quick"};

(function () {
    var CFG = $.global.MH370_GRAIN_TEST || {};
    var QUIET = !!CFG.video;                    // no dialogs
    var TOOL = "drone_grain_test", DATE = "2026-12-05";
    var FPS = 24, W = 1280, H = 720;
    var HALF = 8;                               // neighbor frames on each side for the background
    var CLIP = 12;                              // the fine detail is clipped at +-12 levels of 255
    var CLAIM = {offset: 36, seed: 0, speed: 1, scale: 200 / 3, blur: 7.5};
    var REGION = [640, 360, 476, 348];          // center x, y, half width, half height: columns 164-1115, rows 12-707
    var N = {
        folder: "drone grain test",
        c1: "1 video, one channel as gray",
        c2: "2 background: the mean of 16 neighbor frames",
        c3: "3 video fine detail",
        c4: "4 Add Grain layer, 1920 x 1080",
        c4big: "4 Add Grain layer, 2560 x 1440 (scale controls)",
        cNoise: "4 other effect: Noise",
        cHLS: "4 other effect: Noise HLS",
        cFractal: "4 other effect: Fractal Noise",
        cTurb: "4 other effect: Turbulent Noise",
        c5: "5 grain plate",
        c5later: "5 grain plate, one frame later (a wrong grain)",
        mix: "T mix of the two plates",
        rig: "6 video against grain",
        rigSelf: "T plate against itself",
        rigLater: "T plate against the plate one frame later",
        rigMix: "T mix against the plate",
        minusRight: "L fine detail minus the stated grain",
        minusWrong: "L fine detail minus a wrong grain (one frame later)",
        rigRight: "L size of the fine detail minus the stated grain",
        rigWrong: "L size of the fine detail minus a wrong grain",
        look1: "LOOK 1: the fine detail, the grain, and the fine detail minus the grain",
        look2: "LOOK 2: the video (left) and the video minus the grain (right; right for the sky only)"
    };
    var AG = "VISINF Grain Implant";            // Add Grain's match name (Visual Infinity)
    var lines = [], rows = [], S = {}, OUT = null, T0 = new Date().getTime();

    // ---------------------------------------------------------------------------------------------- small helpers
    function writeFile(name, text) {
        if (!OUT) return false;
        try {
            var f = new File(OUT + "/" + name);
            f.encoding = "UTF-8";
            f.lineFeed = "Unix";
            if (!f.open("w")) return false;
            f.write(text);
            f.close();
            return true;
        } catch (e) { return false; }
    }
    function log(s) {                           // the log file is written again after every line
        lines.push(s);
        writeFile(TOOL + "_log.txt", lines.join("\n") + "\n");
        try { writeLn(s.substring(0, 120)); } catch (e) {}
    }
    function secs() { return Math.round((new Date().getTime() - T0) / 100) / 10; }
    function fx3(x) { return (x >= 0 ? "+" : "") + x.toFixed(3); }
    function pad(s, n) { s = String(s); while (s.length < n) s += " "; return s; }
    function lpad(s, n) { s = String(s); while (s.length < n) s = " " + s; return s; }
    function median(a) {
        var b = a.slice(0).sort(function (x, y) { return x - y; });
        var n = b.length;
        return n === 0 ? NaN : (n % 2 ? b[(n - 1) / 2] : (b[n / 2 - 1] + b[n / 2]) / 2);
    }
    function minOf(a) { var m = a[0]; for (var i = 1; i < a.length; i++) if (a[i] < m) m = a[i]; return m; }
    function maxOf(a) { var m = a[0]; for (var i = 1; i < a.length; i++) if (a[i] > m) m = a[i]; return m; }
    function canWrite() {
        try {
            return app.preferences.getPrefAsLong("Main Pref Section", "Pref_SCRIPTING_FILE_NETWORK_SECURITY") === 1;
        } catch (e) { return false; }
    }
    function findItem(name) {
        for (var i = 1; i <= app.project.numItems; i++) if (app.project.item(i).name === name) return app.project.item(i);
        return null;
    }
    function addFx(layer, matchName, name) {    // an effect gets a name of its own: references are found again by it
        var parade = layer.property("ADBE Effect Parade");
        if (!parade.canAddProperty(matchName)) throw new Error("This After Effects has no effect " + matchName);
        var e = parade.addProperty(matchName);
        e.name = name;
        return e;
    }
    function fxp(layer, name, prop) { return layer.property("ADBE Effect Parade").property(name).property(prop); }
    function tr(layer, prop) { return layer.property("ADBE Transform Group").property(prop); }
    function newComp(name, w, h, dur) {
        var c = app.project.items.addComp(name, w, h, 1, dur, FPS);
        c.parentFolder = S.folder;
        return c;
    }

    // ------------------------------------------------------------------------------------------------- the comps
    function grainComp(name, w, h, matchName, setup) {
        var c = newComp(name, w, h, S.DG);
        var s = c.layers.addSolid([0.5, 0.5, 0.5], "gray 50 %", w, h, 1, S.DG);
        addFx(s, matchName, "noise");
        if (setup) setup(s);
        return c;
    }
    function makeRig(tag, a, b) {               // comps that give the means of A, B, A x B, A x A and B x B
        function product(name, x, y) {
            var c = newComp(tag + ": " + name, W, H, S.D);
            c.layers.add(x);
            c.layers.add(y).blendingMode = BlendingMode.MULTIPLY;
            return c;
        }
        var src = [a, b, product("product A x B", a, b), product("product A x A", a, a), product("product B x B", b, b)];
        var names = ["A", "B", "AB", "AA", "BB"];
        var m = newComp(tag + ": measure", W, H, S.D);
        for (var i = 0; i < 5; i++) m.layers.add(src[i]).name = names[i];
        var nul = m.layers.addNull(S.D);
        nul.name = "numbers";
        addFx(nul, "ADBE Slider Control", "half width");
        addFx(nul, "ADBE Slider Control", "half height");
        for (var k = 0; k < 5; k++) addFx(nul, "ADBE Slider Control", "mean " + names[k]);
        fxp(nul, "half width", 1).setValue(REGION[2]);
        fxp(nul, "half height", 1).setValue(REGION[3]);
        addFx(nul, "ADBE Slider Control", "alpha B");
        var head = 'var rx = effect("half width")(1).value, ry = effect("half height")(1).value;\n';
        var where = '.sampleImage([' + REGION[0] + ', ' + REGION[1] + '], [rx, ry], true, time)';
        for (var j = 0; j < 5; j++) {
            fxp(nul, "mean " + names[j], 1).expression = head + 'thisComp.layer("' + names[j] + '")' + where + '[0]';
        }
        fxp(nul, "alpha B", 1).expression = head + 'thisComp.layer("B")' + where + '[3]';
        return m;
    }
    function build(videoFile) {
        var proj = app.project;
        proj.bitsPerChannel = 32;
        S.folder = proj.items.addFolder(N.folder);
        var foot = proj.importFile(new ImportOptions(videoFile));
        foot.parentFolder = S.folder;
        var frames = Math.round(foot.duration * foot.frameRate);
        log("video: " + foot.name + ", " + foot.width + " x " + foot.height + ", " + foot.frameRate + " frames a second, " +
            frames + " frames");
        if (foot.width !== W || foot.height !== H || Math.abs(foot.frameRate - FPS) > 0.01 || frames < 1489) {
            throw new Error("This test is written for the drone video: 1280 x 720, 24 frames a second, 3,282 frames.");
        }
        S.foot = foot;
        S.D = foot.duration;
        S.DG = foot.duration + 300 / FPS;

        var c1 = newComp(N.c1, W, H, S.D);
        var v = c1.layers.add(foot);
        v.name = "video";
        addFx(v, "ADBE Shift Channels", "one channel");
        log("comp '" + N.c1 + "': the video with Shift Channels");

        var c2 = newComp(N.c2, W, H, S.D), k = 0;
        for (var d = -HALF; d <= HALF; d++) {
            if (d === 0) continue;
            k++;                                // the k-th layer from below has the opacity 100 / k: an equal mean
            var nl = c2.layers.add(c1);
            nl.startTime = d / FPS;
            nl.name = "the frame " + Math.abs(d) + (d > 0 ? " before" : " after");
            tr(nl, "ADBE Opacity").setValue(100 / k);
        }
        log("comp '" + N.c2 + "': 16 copies, moved by 1 to 8 frames each way, opacities 100 / k");

        var c3 = newComp(N.c3, W, H, S.D);
        c3.layers.add(c1).name = "video";
        var bg = c3.layers.add(c2);
        bg.name = "background, inverted, 50 %";
        addFx(bg, "ADBE Invert", "invert");
        tr(bg, "ADBE Opacity").setValue(50);    // 0.5 + (video - background) / 2
        var adj = c3.layers.addSolid([1, 1, 1], "contrast: Levels, clipped", W, H, 1, S.D);
        adj.adjustmentLayer = true;
        addFx(adj, "ADBE Easy Levels2", "contrast");
        log("comp '" + N.c3 + "': 0.5 + (video - background) / 2, then Levels");

        grainComp(N.c4, 1920, 1080, AG, null);
        grainComp(N.c4big, 2560, 1440, AG, null);
        grainComp(N.cNoise, 1920, 1080, "ADBE Noise", function (s) { fxp(s, "noise", "ADBE Noise-0001").setValue(20); });
        grainComp(N.cHLS, 1920, 1080, "ADBE Noise HLS2", function (s) {
            fxp(s, "noise", "ADBE Noise HLS2-0003").setValue(20);     // Lightness, percent
            fxp(s, "noise", "ADBE Noise HLS2-0006").expression = "time * 24 * 97";
        });
        grainComp(N.cFractal, 1920, 1080, "ADBE Fractal Noise", function (s) {
            fxp(s, "noise", "ADBE Fractal Noise-0010").setValue(5);
            fxp(s, "noise", "ADBE Fractal Noise-0023").expression = "time * 24 * 97";
        });
        grainComp(N.cTurb, 1920, 1080, "ADBE AIF Perlin Noise 3D", function (s) {
            fxp(s, "noise", "ADBE AIF Perlin Noise 3D-0010").setValue(5);
            fxp(s, "noise", "ADBE AIF Perlin Noise 3D-0020").expression = "time * 24 * 97";
        });
        log("comps '4 ...': gray solids with Add Grain (two sizes), Noise, Noise HLS, Fractal Noise, Turbulent Noise");

        var c5 = newComp(N.c5, W, H, S.D);
        var g = c5.layers.add(findItem(N.c4));
        g.name = "noise layer";
        tr(g, "ADBE Anchor Point").setValue([0, 0]);
        var adj5 = c5.layers.addSolid([1, 1, 1], "gray, blur, contrast", W, H, 1, S.D);
        adj5.adjustmentLayer = true;
        addFx(adj5, "ADBE CHANNEL MIXER", "gray");
        var mix = [1, 2, 3, 5, 6, 7, 9, 10, 11];
        for (var m = 0; m < mix.length; m++) {
            fxp(adj5, "gray", "ADBE CHANNEL MIXER-00" + (mix[m] < 10 ? "0" : "") + mix[m]).setValue(100 / 3);
        }
        addFx(adj5, "ADBE Box Blur2", "blur");
        addFx(adj5, "ADBE Easy Levels2", "contrast");
        log("comp '" + N.c5 + "': the noise layer, Channel Mixer (mean of R, G, B), Fast Box Blur, Levels");

        makeRig(N.rigSelf, c5, c5);
        makeRig(N.rig, c3, c5);
        log("comps '" + N.rig + ": ...': Multiply products and a null with sampleImage() expressions");
    }
    function locate() {                         // find everything again by name
        S.folder = findItem(N.folder);
        S.c1 = findItem(N.c1);
        S.c3 = findItem(N.c3);
        S.c5 = findItem(N.c5);
        if (!S.folder || !S.c1 || !S.c3 || !S.c5) throw new Error("The comps of the test are not in this project.");
        S.D = S.c1.duration;
        S.DG = S.D + 300 / FPS;
        S.foot = S.c1.layer("video").source;
        S.video = S.c1.layer("video");
        S.detail = S.c3.layer("contrast: Levels, clipped");
        S.g = S.c5.layer("noise layer");
        S.adj5 = S.c5.layer("gray, blur, contrast");
        S.rig = findItem(N.rig + ": measure").layer("numbers");
        S.rigSelf = findItem(N.rigSelf + ": measure").layer("numbers");
    }

    // ------------------------------------------------------------------------------------------- settings
    function noiseFx(prop) { return fxp(S.g.source.layer("gray 50 %"), "noise", prop); }
    function setSource(name) { var it = findItem(name); if (S.g.source.id !== it.id) S.g.replaceSource(it, false); }
    function place(offset, sx, sy, x, y) {
        S.g.startTime = -offset / FPS;
        tr(S.g, "ADBE Scale").setValue([sx, sy]);
        tr(S.g, "ADBE Position").setValue([x, y]);
    }
    function setBlur(r) { fxp(S.adj5, "blur", "ADBE Box Blur2-0001").setValue(r); }
    function setLevels(layer, half, center) {  // the values from center - half to center + half become 0 to 1
        if (center === undefined) center = 0.5;
        fxp(layer, "contrast", "ADBE Easy Levels2-0003").setValue(center - half);
        fxp(layer, "contrast", "ADBE Easy Levels2-0004").setValue(center + half);
        fxp(layer, "contrast", "ADBE Easy Levels2-0008").setValue(1);      // 1 = clip on
        fxp(layer, "contrast", "ADBE Easy Levels2-0009").setValue(1);
    }
    function setChannel(code) {                 // Shift Channels: 2 red, 3 green, 4 blue
        for (var i = 2; i <= 4; i++) fxp(S.video, "one channel", "ADBE Shift Channels-000" + i).setValue(code);
        S.cacheA = {};
    }
    function setClip(levels) {                  // Levels half range: +-levels of 255 in (video - background)
        setLevels(S.detail, levels / 2 / 255);
        S.cacheA = {};
    }
    function setRegion(rx) {
        fxp(S.rig, "half width", 1).setValue(rx);
        S.cacheA = {};
    }
    function addGrainDefaults() {
        setSource(N.c4);
        noiseFx(AG + "-0021").setValue(3);      // Viewing Mode: 3 = Final Output
        noiseFx(AG + "-0013").setValue(CLAIM.seed);
        noiseFx(AG + "-0039").setValue(CLAIM.speed);
        noiseFx(AG + "-0008").setValue(1);      // Intensity
        noiseFx(AG + "-0007").setValue(1);      // Size
        noiseFx(AG + "-0130").setValue(1);      // Softness
        noiseFx(AG + "-0005").setValue(0);      // Monochromatic
    }
    function setClaim() {                       // every setting back to the stated one
        addGrainDefaults();
        place(CLAIM.offset, CLAIM.scale, CLAIM.scale, 0, 0);
        setBlur(CLAIM.blur);
        if (S.plateHalf) setLevels(S.adj5, S.plateHalf, S.plateCenter);
    }

    // ------------------------------------------------------------------------------------------- the measure
    function val(nul, which, frame) {
        var p = fxp(nul, "mean " + which, 1);
        var x = p.valueAtTime((frame + 0.1) / FPS, false);
        if (p.expressionError) throw new Error("expression error in '" + which + "': " + p.expressionError);
        return x;
    }
    function plateStats(frame) {
        var b = val(S.rigSelf, "B", frame), bb = val(S.rigSelf, "BB", frame);
        return {mean: b, sd: Math.sqrt(Math.max(bb - b * b, 0))};
    }
    function autoGain(frame) {                  // Levels of the plate: its mean becomes 0.5, +-5 standard deviations fill 0 to 1
        setLevels(S.adj5, 0.5, 0.5);            // no change: 0 to 1 stays 0 to 1
        var raw = plateStats(frame);
        var half = Math.max(5 * raw.sd, 1e-6), center = raw.mean;
        setLevels(S.adj5, half, center);
        var st = plateStats(frame);
        if (st.sd > 0.01 && (st.sd < 0.07 || st.sd > 0.13)) {
            half *= st.sd / 0.1;
            setLevels(S.adj5, half, center);
            st = plateStats(frame);
        }
        return {half: half, center: center, raw: raw.sd, sd: st.sd};
    }
    function one(frame) {                       // Pearson r of the video's fine detail (A) and the plate (B)
        var key = "f" + frame, c = S.cacheA[key];
        if (!c) {
            var a = val(S.rig, "A", frame), aa = val(S.rig, "AA", frame);
            c = S.cacheA[key] = {a: a, va: aa - a * a};
        }
        var b = val(S.rig, "B", frame), bb = val(S.rig, "BB", frame), ab = val(S.rig, "AB", frame);
        var vb = bb - b * b, cov = ab - c.a * b, den = c.va * vb;
        if (!(den > 0)) return {r: NaN, slope: NaN, sdA: NaN, sdB: NaN};      // a picture with no detail at all
        return {r: cov / Math.sqrt(den), slope: cov / vb, sdA: Math.sqrt(c.va), sdB: Math.sqrt(vb)};
    }
    function series(section, label, kind, frames, apply, gain) {
        setClaim();
        if (apply) apply();
        if (gain) {
            var gn = autoGain(frames[0]);
            log("    Levels of this plate: center " + gn.center.toFixed(5) + ", half range " + gn.half.toPrecision(4) +
                " (standard deviation before Levels " + gn.raw.toPrecision(3) + ")");
        }
        var cover = fxp(S.rig, "alpha B", 1).valueAtTime((frames[0] + 0.1) / FPS, false);
        if (!(cover > 0.9999)) {                // empty pixels would make a false product
            throw new Error("The plate of '" + section + ", " + label + "' does not cover the measured region (alpha " + cover + ").");
        }
        var r = [], slope = [];
        for (var i = 0; i < frames.length; i++) {
            var m = one(frames[i]);
            r.push(m.r);
            slope.push(m.slope);
            rows.push([section, label, kind, frames[i], m.r.toFixed(4), m.slope.toFixed(4), m.sdA.toFixed(4), m.sdB.toFixed(4)].join("\t"));
        }
        var res = {section: section, label: label, kind: kind, n: r.length, r: r, median: median(r), min: minOf(r), max: maxOf(r),
                   slope: median(slope)};
        log("  " + pad(section, 26) + pad(label, 44) + pad(kind, 10) + lpad(res.n, 4) + " frames  median r " + fx3(res.median) +
            "  (" + fx3(res.min) + " to " + fx3(res.max) + ")  " + secs() + " s");
        writeFile(TOOL + "_rows.tsv", "section\tsetting\tkind\tframe\tr\tslope\tsd_video\tsd_plate\n" + rows.join("\n") + "\n");
        S.results.push(res);
        return res;
    }

    // ------------------------------------------------------------------------------------------- the phases
    function laterPlate() {                     // a copy of the stated plate, one frame later: a wrong grain
        var later = findItem(N.c5later);
        if (!later) {
            later = S.c5.duplicate();
            later.name = N.c5later;
            later.layer("noise layer").startTime = -(CLAIM.offset + 1) / FPS;
        }
        return later;
    }
    function selfTest(frame) {
        log("Self test of the measure, on cases with a known answer (frame " + frame + "):");
        setClaim();
        var g = autoGain(frame);
        S.plateHalf = g.half;
        S.plateCenter = g.center;
        log("  the stated plate: mean " + g.center.toFixed(5) + ", standard deviation " + g.raw.toPrecision(4) +
            " of full scale; Levels half range " + g.half.toPrecision(4) + "; standard deviation after Levels " + g.sd.toFixed(4));
        var later = laterPlate();
        if (!findItem(N.mix)) {
            var mixc = newComp(N.mix, W, H, S.D);
            mixc.layers.add(S.c5);
            tr(mixc.layers.add(later), "ADBE Opacity").setValue(50);
            makeRig(N.rigLater, later, S.c5);
            makeRig(N.rigMix, mixc, S.c5);
        }
        function r(tag) {
            var nul = findItem(tag + ": measure").layer("numbers");
            var a = val(nul, "A", frame), b = val(nul, "B", frame);
            var cov = val(nul, "AB", frame) - a * b, va = val(nul, "AA", frame) - a * a, vb = val(nul, "BB", frame) - b * b;
            return {r: cov / Math.sqrt(va * vb), sa: Math.sqrt(va), sb: Math.sqrt(vb)};
        }
        var m1 = r(N.rigSelf), m2 = r(N.rigLater), m3 = r(N.rigMix);
        var r1 = m1.r, r2 = m2.r, r3 = m3.r;
        var s = m2.sa / m2.sb;                  // the strength of the later plate against the stated plate's
        var want = (1 + r2 * s) / Math.sqrt(1 + s * s + 2 * r2 * s);        // r of (B + B') / 2 with B, from r2 and s
        var ok = Math.abs(r1 - 1) <= 0.001 && Math.abs(r2) <= 0.1 && Math.abs(r3 - want) <= 0.002;
        log("  the plate against itself:                  r " + r1.toFixed(5) + "   (must be 1)");
        log("  the plate against the plate 1 frame later: r " + fx3(r2) + "   (must be near 0); its strength is " + s.toFixed(4) +
            " of the stated plate's");
        log("  an equal mix of the two against the plate: r " + r3.toFixed(4) + "   (those two numbers give " + want.toFixed(4) + ")");
        log("  self test: " + (ok ? "PASS" : "FAIL") + "  " + secs() + " s");
        S.self = {r1: r1, r2: r2, r3: r3, want: want, ok: ok};
        return ok;
    }
    function controls(frames) {
        var c = CLAIM, sc = c.scale;
        function off(o) { return function () { place(o, sc, sc, 0, 0); }; }
        function seed(s) { return function () { noiseFx(AG + "-0013").setValue(s); }; }
        function speed(s) { return function () { noiseFx(AG + "-0039").setValue(s); }; }
        function big(s) { return function () { setSource(N.c4big); noiseFx(AG + "-0021").setValue(3); place(c.offset, s, s, 0, 0); }; }
        function pos(x, y) { return function () { place(c.offset, sc, sc, x, y); }; }
        function other(name) { return function () { setSource(name); }; }
        function ag(prop, v) { return function () { noiseFx(AG + prop).setValue(v); }; }
        var sec = "layer start";
        series(sec, "35 frames", "neighbor", frames, off(35));
        series(sec, "37 frames", "neighbor", frames, off(37));
        series(sec, "0 frames", "unrelated", frames, off(0));
        series(sec, "100 frames", "unrelated", frames, off(100));
        series(sec, "4 frames (36 - 32)", "relative", frames, off(4));
        series(sec, "68 frames (36 + 32)", "relative", frames, off(68));
        sec = "Random Seed";
        series(sec, "1", "neighbor", frames, seed(1));
        series(sec, "7", "neighbor", frames, seed(7));
        series(sec, "100", "unrelated", frames, seed(100));
        series(sec, "32", "relative", frames, seed(32));
        sec = "Animation Speed";
        series(sec, "0.5", "unrelated", frames, speed(0.5));        // the control's range is 0 to 1
        series(sec, "0.25", "unrelated", frames, speed(0.25));
        sec = "layer scale";
        series(sec, "66.6667 %, a larger layer (2560 x 1440)", "same", frames, big(sc));
        series(sec, "50 %", "unrelated", frames, big(50));
        series(sec, "65 %", "near", frames, big(65));
        series(sec, "68 %", "near", frames, big(68));
        series(sec, "100 %", "unrelated", frames, big(100));
        sec = "layer position";
        series(sec, "4 px to the right", "near", frames, pos(4, 0));
        series(sec, "8 px to the right", "near", frames, pos(8, 0));
        series(sec, "21.33 px to the right (one strip)", "near", frames, pos(64 / 3, 0));
        series(sec, "64 px to the right (three strips)", "unrelated", frames, pos(64, 0));
        series(sec, "64 px up, a larger layer (2560 x 1440)", "unrelated", frames, function () {
            setSource(N.c4big);                 // the larger layer still covers the picture when it is moved up
            noiseFx(AG + "-0021").setValue(3);
            place(c.offset, sc, sc, 0, -64);
        });
        series(sec, "mirrored left to right", "unrelated", frames, function () { place(c.offset, -sc, sc, W, 0); });
        sec = "another noise effect";
        series(sec, "Noise", "unrelated", frames, other(N.cNoise), true);
        series(sec, "Noise HLS", "unrelated", frames, other(N.cHLS), true);
        series(sec, "Fractal Noise", "unrelated", frames, other(N.cFractal), true);
        series(sec, "Turbulent Noise", "unrelated", frames, other(N.cTurb), true);
        sec = "same random numbers";
        series(sec, "Intensity 0.5", "spread", frames, ag("-0008", 0.5), true);
        series(sec, "Intensity 2", "spread", frames, ag("-0008", 2), true);
        series(sec, "Size 0.5", "spread", frames, ag("-0007", 0.5), true);
        series(sec, "Size 2", "spread", frames, ag("-0007", 2), true);
        series(sec, "Softness 0", "spread", frames, ag("-0130", 0), true);
        series(sec, "Softness 2", "spread", frames, ag("-0130", 2), true);
        series(sec, "Monochromatic on", "spread", frames, ag("-0005", 1), true);
    }
    function choices(frames) {                  // the choices of the measure itself; they are not Add Grain settings
        var blurs = [0, 2, 4, 6, 9, 12, 16], sec = "choice: blur radius";
        function bl(r) { return function () { setBlur(r); }; }
        for (var i = 0; i < blurs.length; i++) series(sec, "Fast Box Blur " + blurs[i], "choice", frames, bl(blurs[i]), true);
        sec = "choice: clip level";
        var clips = [6, 24, 96];
        for (var j = 0; j < clips.length; j++) {
            setClip(clips[j]);
            series(sec, "+-" + clips[j] + " levels", "choice", frames, null);
            series(sec, "+-" + clips[j] + " levels, layer start 37", "neighbor", frames, function () { place(37, CLAIM.scale, CLAIM.scale, 0, 0); });
        }
        setClip(CLIP);
        sec = "choice: video channel";
        setChannel(2);
        S.red = series(sec, "red", "choice", frames, null);
        setChannel(3);
        S.green = series(sec, "green", "choice", frames, null);
        setChannel(4);
    }
    function special() {                        // frames 1195 and 1196: the stated layer is moved by +160 and -160 px
        var sc = CLAIM.scale, sec = "frames 1195, 1196";
        function at(x) { return function () { place(CLAIM.offset, sc, sc, x, 0); }; }
        setRegion(300);                         // columns 340-939: covered by the layer at all three places
        series(sec, "frame 1195, layer moved +160 px (stated)", "claim", [1195], at(160));
        series(sec, "frame 1195, layer not moved", "unrelated", [1195], at(0));
        series(sec, "frame 1195, layer moved -160 px", "unrelated", [1195], at(-160));
        series(sec, "frame 1196, layer moved -160 px (stated)", "claim", [1196], at(-160));
        series(sec, "frame 1196, layer not moved", "unrelated", [1196], at(0));
        series(sec, "frame 1196, layer moved +160 px", "unrelated", [1196], at(160));
        series(sec, "frame 1194, layer not moved (stated)", "claim", [1194], at(0));
        series(sec, "frame 1197, layer not moved (stated)", "claim", [1197], at(0));
        setRegion(REGION[2]);
    }
    function label(comp, text, x, y, size) {
        var t = comp.layers.addText(text);
        var td = t.property("ADBE Text Properties").property("ADBE Text Document");
        var doc = td.value;
        doc.fontSize = size;
        doc.fillColor = [1, 1, 0];
        doc.applyStroke = true;
        doc.strokeColor = [0, 0, 0];
        doc.strokeWidth = 3;
        doc.strokeOverFill = false;
        td.setValue(doc);
        tr(t, "ADBE Position").setValue([x, y]);
        return t;
    }
    function maskToPicture(layer) {             // the picture is in the video columns 160-1119; the side bars stay as they are
        var m = layer.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
        var sh = new Shape();
        sh.vertices = [[160, 0], [1120, 0], [1120, H], [160, H]];
        sh.closed = true;
        m.property("ADBE Mask Shape").setValue(sh);
    }
    function look(slopeBlue, slopeRed, slopeGreen) {
        setClaim();
        var later = laterPlate();
        function minus(name, plate) {           // Linear Light adds 2 x (top - 0.5): the inverted plate takes the grain out
            var c = newComp(name, W, H, S.D);
            c.layers.add(S.c3).name = "video fine detail";
            for (var n = 1; n <= 2; n++) {      // two layers, each with half of the amount, so that the opacity stays under 100 %
                var p = c.layers.add(plate);
                p.name = "grain plate, inverted, Linear Light (" + n + " of 2)";
                maskToPicture(p);
                addFx(p, "ADBE Invert", "invert");
                p.blendingMode = BlendingMode.LINEAR_LIGHT;
                tr(p, "ADBE Opacity").setValue(Math.max(0, Math.min(100, 25 * slopeBlue)));
            }
            return c;
        }
        var m1 = minus(N.minusRight, S.c5);
        var m2 = minus(N.minusWrong, later);
        makeRig(N.rigRight, m1, m1);
        makeRig(N.rigWrong, m2, m2);
        var L = newComp(N.look1, 2 * W, 2 * H, S.D);
        var panes = [[S.c3, "1. The video's fine detail (blue channel, contrast raised)"],
                     [S.c5, "2. Add Grain, made here: Random Seed 0, 66.6667 %, layer start -36 frames, blurred"],
                     [m1, "3. The fine detail minus that grain"],
                     [m2, "4. Control: the fine detail minus the grain of one frame later"]];
        for (var i = 0; i < 4; i++) {
            var x = (i % 2) * W, y = Math.floor(i / 2) * H;
            var l = L.layers.add(panes[i][0]);
            tr(l, "ADBE Position").setValue([x + W / 2, y + H / 2]);
            label(L, panes[i][1], x + 24, y + 44, 30);
        }
        // color: the plate with a gain for each channel, Linear Light over the video
        var C = newComp(N.look2, 2 * W, H, S.D);
        var left = C.layers.add(S.foot);
        tr(left, "ADBE Position").setValue([W / 2, H / 2]);
        var right = C.layers.add(S.foot);
        tr(right, "ADBE Position").setValue([W + W / 2, H / 2]);
        var p2 = C.layers.add(S.c5);
        p2.name = "grain plate with a gain for each channel, Linear Light";
        tr(p2, "ADBE Position").setValue([W + W / 2, H / 2]);
        maskToPicture(p2);
        addFx(p2, "ADBE CHANNEL MIXER", "gain of each channel");
        var half = CLIP / 2 / 255, k = [slopeRed, slopeGreen, slopeBlue], first = [1, 5, 9];
        for (var ch = 0; ch < 3; ch++) {
            var mgain = -k[ch] * 4 * half / 2;  // the video's change for one unit of the plate, halved, with the sign turned
            var base = "ADBE CHANNEL MIXER-00";
            for (var q = 0; q < 3; q++) {
                var idx = first[ch] + q;
                fxp(p2, "gain of each channel", base + (idx < 10 ? "0" : "") + idx).setValue(q === ch ? 100 * mgain : 0);
            }
            var ci = first[ch] + 3;
            fxp(p2, "gain of each channel", base + (ci < 10 ? "0" : "") + ci).setValue(50 * (1 - mgain));
        }
        p2.blendingMode = BlendingMode.LINEAR_LIGHT;
        label(C, "The video", 24, 44, 30);
        label(C, "The video minus Add Grain's noise (switch the top plate layer off and on)", W + 24, 44, 30);
        log("LOOK comps made. Linear Light opacity 2 x " + (25 * slopeBlue).toFixed(1) + " %; channel gains (video change for one unit of " +
            "the plate, of full scale): red " + (slopeRed * 4 * half).toFixed(4) + ", green " + (slopeGreen * 4 * half).toFixed(4) +
            ", blue " + (slopeBlue * 4 * half).toFixed(4));
        return L;
    }

    function lookNumbers(frames) {              // how large is the fine detail before and after the subtraction
        function sd(nul, frame) {
            var a = val(nul, "A", frame), aa = val(nul, "AA", frame);
            return 2 * CLIP * Math.sqrt(Math.max(aa - a * a, 0));           // in levels of 255: the range 0 to 1 is 2 x CLIP levels
        }
        var n1 = findItem(N.rigRight + ": measure").layer("numbers"), n2 = findItem(N.rigWrong + ": measure").layer("numbers");
        var b = [], r = [], w = [], smaller = 0, larger = 0;
        for (var i = 0; i < frames.length; i++) {
            var x = sd(S.rig, frames[i]), y = sd(n1, frames[i]), z = sd(n2, frames[i]);
            b.push(x); r.push(y); w.push(z);
            if (y < x) smaller++;
            if (z > x) larger++;
            rows.push(["size of the fine detail", "video / minus stated grain / minus wrong grain", "look", frames[i], x.toFixed(3),
                       y.toFixed(3), z.toFixed(3), ""].join("\t"));
        }
        S.lookSd = {n: frames.length, before: median(b), right: median(r), wrong: median(w), smaller: smaller, larger: larger};
        S.lookSd.ok = smaller === frames.length && larger === frames.length;
        log("Size of the fine detail (standard deviation, levels of 255, median of " + frames.length + " frames): the video " +
            S.lookSd.before.toFixed(2) + "; minus the stated grain " + S.lookSd.right.toFixed(2) + " (smaller in " + smaller + " of " +
            frames.length + "); minus the grain of one frame later " + S.lookSd.wrong.toFixed(2) + " (larger in " + larger + " of " +
            frames.length + ")  " + secs() + " s");
    }
    function savePictures(frames) {             // PNG files: pictures to look at, and their sizes
        if (!OUT) { log("PNG files: not written (no folder)"); return; }
        var dir = new Folder(OUT + "/frames");
        if (!dir.exists) dir.create();
        var comps = [["fine_detail", S.c3], ["minus_stated_grain", findItem(N.minusRight)], ["minus_wrong_grain", findItem(N.minusWrong)],
                     ["look1", findItem(N.look1)], ["look2", findItem(N.look2)]];
        var paths = [], i, k;
        try {
            for (k = 0; k < frames.length; k++) for (i = 0; i < comps.length; i++) {
                var f = new File(dir.fsName + "/" + comps[i][0] + "_frame" + frames[k] + ".png");
                if (f.exists) f.remove();
                comps[i][1].saveFrameToPng((frames[k] + 0.1) / FPS, f);
                paths.push(f.fsName);
            }
        } catch (e) { log("PNG files: this After Effects did not write them (" + e.toString() + ")"); return; }
        var last = "", same = 0, waited = 0;    // After Effects writes them in the background: wait until the sizes stand still
        while (waited < 90000 && same < 4) {
            $.sleep(500);
            waited += 500;
            var now = [];
            for (i = 0; i < paths.length; i++) { var g = new File(paths[i]); now.push(g.exists ? g.length : -1); }
            var key = now.join(",");
            same = (key === last && key.indexOf("-1") < 0) ? same + 1 : 0;
            last = key;
        }
        var sizes = last.split(",");
        log("PNG files in " + dir.fsName + " (bytes; in a 32-bit project After Effects writes white at one tenth of the range):");
        log("  " + pad("frame", 8) + lpad("the fine detail", 22) + lpad("minus the stated grain", 26) + lpad("minus a wrong grain", 24));
        S.png = [];
        for (k = 0; k < frames.length; k++) {
            var a = sizes[k * comps.length], b = sizes[k * comps.length + 1], c = sizes[k * comps.length + 2];
            S.png.push([frames[k], a, b, c]);
            log("  " + pad(frames[k], 8) + lpad(a, 22) + lpad(b, 26) + lpad(c, 24));
        }
    }

    // ------------------------------------------------------------------------------------------- the report
    function verdicts() {
        var claim = null, out = [], pass = true, i, j;
        for (i = 0; i < S.results.length; i++) if (S.results[i].section === "stated setting") claim = S.results[i];
        var byFrame = {};
        for (i = 0; i < rows.length; i++) {
            var f = rows[i].split("\t");
            if (f[0] === "stated setting") byFrame[f[3]] = parseFloat(f[4]);
        }
        function below(res) {                   // in how many of its frames is this control below the stated setting
            var n = 0, tot = 0;
            for (var q = 0; q < rows.length; q++) {
                var f = rows[q].split("\t");
                if (f[0] === res.section && f[1] === res.label && byFrame[f[3]] !== undefined) {
                    tot++;
                    if (parseFloat(f[4]) < byFrame[f[3]]) n++;
                }
            }
            return [n, tot];
        }
        for (i = 0; i < S.results.length; i++) {
            var r = S.results[i], rule = "", ok = null, b;
            if (r.section === "stated setting") {
                rule = "median r at least 0.5, every frame at least 0.2";
                ok = r.median >= 0.5 && r.min >= 0.2;
            } else if (r.section === "frames 1195, 1196") {
                rule = r.kind === "claim" ? "r at least 0.2" : "r within +-0.15";
                ok = r.kind === "claim" ? r.median >= 0.2 : Math.abs(r.median) <= 0.15;
            } else if (r.kind === "unrelated" || r.kind === "neighbor") {
                b = below(r);
                rule = "median r within +-0.1, below the stated setting in every frame (" + b[0] + " of " + b[1] + ")";
                ok = Math.abs(r.median) <= 0.1 && b[0] === b[1];
            } else if (r.kind === "relative") {
                b = below(r);
                rule = "median r at most 0.2, below the stated setting in every frame (" + b[0] + " of " + b[1] + ")";
                ok = r.median <= 0.2 && b[0] === b[1];
            } else if (r.kind === "near") {
                rule = "median r below the stated setting's";
                ok = claim ? r.median < claim.median : null;
            } else if (r.kind === "same") {
                rule = "median r within 0.03 of the stated setting's";
                ok = claim ? Math.abs(r.median - S.claimOnControlFrames) <= 0.03 : null;
            }
            if (ok === false) pass = false;
            out.push(pad(r.section, 26) + pad(r.label, 44) + pad(r.kind, 10) + lpad(r.n, 4) + "  " + fx3(r.median) + "  " +
                     fx3(r.min) + "  " + fx3(r.max) + "  " + (ok === null ? "      " : (ok ? "PASS  " : "FAIL  ")) + rule);
        }
        return {lines: out, pass: pass, claim: claim};
    }
    function report() {
        var v = verdicts(), t = [];
        t.push(TOOL + ".jsx (" + DATE + "), After Effects " + app.version + ", " + new Date().toString());
        t.push("Mode: " + S.mode + ". Video: " + S.foot.name + ". Project: " + app.project.bitsPerChannel + " bits per channel.");
        t.push("");
        if (S.self) {
            t.push("Self test of the measure: plate against itself r " + S.self.r1.toFixed(5) + " (must be 1); against the plate one " +
                   "frame later r " + fx3(S.self.r2) + " (near 0); an equal mix against the plate r " + S.self.r3.toFixed(4) +
                   " (the arithmetic gives " + S.self.want.toFixed(4) + "): " + (S.self.ok ? "PASS" : "FAIL"));
            t.push("");
        }
        t.push(pad("section", 26) + pad("setting", 44) + pad("kind", 10) + lpad("n", 4) + "  median     min     max  result  rule");
        for (var i = 0; i < v.lines.length; i++) t.push(v.lines[i]);
        t.push("");
        if (S.lookSd) {
            t.push("Size of the fine detail (standard deviation in levels of 255, median of " + S.lookSd.n + " frames): the video " +
                   S.lookSd.before.toFixed(2) + "; minus the stated grain " + S.lookSd.right.toFixed(2) + " (smaller in " + S.lookSd.smaller +
                   " of " + S.lookSd.n + "); minus the grain of one frame later " + S.lookSd.wrong.toFixed(2) + " (larger in " +
                   S.lookSd.larger + " of " + S.lookSd.n + "): " + (S.lookSd.ok ? "PASS" : "FAIL"));
        }
        if (S.png) {
            t.push("PNG file sizes (bytes), a measure that does NOT show the grain (docs/AE_TEST.md says why):");
            for (var q = 0; q < S.png.length; q++) {
                t.push("  frame " + S.png[q][0] + ": the fine detail " + S.png[q][1] + "; minus the stated grain " + S.png[q][2] +
                       "; minus a wrong grain " + S.png[q][3]);
            }
        }
        t.push("");
        var all = v.pass && (!S.self || S.self.ok) && (!S.lookSd || S.lookSd.ok);
        if (v.claim) {
            t.push("The stated setting: median r " + fx3(v.claim.median) + " over " + v.claim.n + " frames. The square of r is the share of " +
                   "the fine detail's variance that the grain explains: " + Math.round(100 * v.claim.median * v.claim.median) + " % at the median.");
        }
        t.push((all ? "PASS" : "FAIL") + ": every rule above. " + secs() + " s.");
        var text = t.join("\n") + "\n";
        writeFile(TOOL + "_summary.txt", text);
        log("");
        for (var k = 0; k < t.length; k++) log(t[k]);
        return {text: text, pass: all, claim: v.claim};
    }
    function list(first, step, count, last) {
        var a = [];
        for (var k = 0; k < count && first + step * k <= last; k++) a.push(first + step * k);
        return a;
    }
    function show(text) {
        var w = new Window("dialog", TOOL + ": result (select all, copy)");
        var e = w.add("edittext", [0, 0, 1100, 600], text, {multiline: true, scrolling: true});
        e.active = true;
        w.add("button", undefined, "Close", {name: "ok"});
        w.show();
    }

    // ------------------------------------------------------------------------------------------- main
    function main() {
        var phases = CFG.phases || ["build", "selftest", "claim", "controls", "choices", "special", "look", "pictures"];
        function has(p) { for (var i = 0; i < phases.length; i++) if (phases[i] === p) return true; return false; }
        var video = CFG.video ? new File(CFG.video) : null, mode = CFG.mode || "quick";
        if (has("build")) {
            if (app.project.numItems > 0) {
                throw new Error("Open a new, empty project first (File > New > New Project), then run this script again. " +
                                "It did not change the open project.");
            }
            if (!video) video = File.openDialog("Choose the drone video: videos/drone.mp4 of the repository");
            if (!video) return {stopped: "no video chosen"};
            if (!video.exists) throw new Error("No such file: " + video.fsName);
        }
        if (CFG.out) OUT = new Folder(CFG.out).fsName;
        else if (!QUIET && canWrite()) {
            var fo = Folder.selectDialog("Choose a folder for the log, the table and the project file");
            if (fo) OUT = fo.fsName;
        }
        if (!QUIET) mode = confirm("Quick run (a few minutes)?\n\nYes: quick run. No: full run (about 5 times as long).") ? "quick" : "full";
        S.mode = mode;
        S.results = [];
        S.cacheA = {};
        log(TOOL + ".jsx (" + DATE + "), After Effects " + app.version + ", " + new Date().toString());
        log("mode " + mode + "; files " + (OUT ? "in " + OUT : "not written") + "; phases " + phases.join(", "));
        app.beginUndoGroup(TOOL);
        try {
            if (has("build")) build(video);
            locate();
            try {
                log("project: " + app.project.bitsPerChannel + " bits per channel; working space '" + app.project.workingSpace +
                    "'; linearize " + app.project.linearizeWorkingSpace + "; blend with gamma 1.0 " + app.project.linearBlending);
            } catch (e1) {}
            setChannel(4);
            setClip(CLIP);
            setClaim();
            var claimFrames = CFG.claimFrames || (mode === "full" ? list(10, 7, 400, 1480) : list(10, 61, 24, 1480));
            var ctlFrames = CFG.controlFrames || (mode === "full" ? list(10, 31, 48, 1480) : list(10, 123, 12, 1480));
            if (has("selftest")) selfTest(claimFrames[0]);
            else { var g0 = autoGain(claimFrames[0]); S.plateHalf = g0.half; S.plateCenter = g0.center; }
            if (has("claim")) {
                log("The stated setting (" + claimFrames.length + " frames) and the controls (" + ctlFrames.length + " frames):");
                S.claim = series("stated setting", "start -36, seed 0, speed 1, 66.6667 %", "claim", claimFrames, null);
                var onCtl = [];
                for (var i = 0; i < ctlFrames.length; i++) onCtl.push(one(ctlFrames[i]).r);
                S.claimOnControlFrames = median(onCtl);
                for (var j = 0; j < ctlFrames.length; j++) {
                    var inClaim = false;
                    for (var q = 0; q < claimFrames.length; q++) if (claimFrames[q] === ctlFrames[j]) inClaim = true;
                    if (!inClaim) rows.push(["stated setting", "start -36, seed 0, speed 1, 66.6667 %", "claim", ctlFrames[j],
                                             onCtl[j].toFixed(4), "", "", ""].join("\t"));
                }
                log("  the stated setting on the " + ctlFrames.length + " control frames: median r " + fx3(S.claimOnControlFrames));
            }
            if (has("controls")) controls(ctlFrames);
            if (has("choices")) choices(ctlFrames);
            if (has("special")) special();
            setChannel(4);
            setClip(CLIP);
            setClaim();
            var lookComp = null;
            if (has("look") && S.claim) {
                lookComp = look(S.claim.slope, S.red ? S.red.slope : 0, S.green ? S.green.slope : 0);
                lookNumbers(ctlFrames);
                if (has("pictures")) savePictures(CFG.pictureFrames || [133, 620, 1004, 1363]);
            }
            var rep = report();
            if (OUT && has("build") && !CFG.noSave) {
                try { app.project.save(new File(OUT + "/" + TOOL + ".aep")); log("project saved: " + OUT + "/" + TOOL + ".aep"); }
                catch (e2) { log("project not saved: " + e2.toString()); }
            }
            if (!QUIET) {
                if (lookComp) lookComp.openInViewer();
                show(rep.text);
            }
            return {pass: rep.pass, medianR: rep.claim ? rep.claim.median : null, seconds: secs(), out: OUT, summary: rep.text};
        } finally {
            app.endUndoGroup();
        }
    }

    try {
        return main();
    } catch (err) {
        log("STOPPED: " + err.toString() + (err.line ? " (line " + err.line + ")" : ""));
        if (!QUIET) alert(TOOL + " stopped:\n\n" + err.toString());
        return {error: err.toString(), line: err.line, log: lines.join("\n")};
    }
})();
