// drone_grain_clean.jsx -- take Add Grain's noise out of the drone video, inside After Effects only.
//
// What it does (docs/AE_TEST.md has the full text and our numbers):
//   1. It makes Add Grain's noise in After Effects, with the settings that drone_grain_test.jsx tests: a gray solid,
//      1920 x 1080, Add Grain at its defaults (Random Seed 0), shown at 66.6667 %, layer start -36 frames, the three
//      channels mixed to gray, Fast Box Blur 7.5 (3 iterations). This script does not fit those settings. It scans each
//      one alone near its value (position, scale, blur radius and iterations, blur across and down, channel mix), and
//      reports whether another value would match better. It keeps the stated values.
//   2. The grain was added to the picture before its false colors. So it shows in each color channel with its own
//      gain, and the gain changes with the brightness of the pixel: in the sky the grain is mostly in blue; on the
//      bright wing and airliner it is in red, with the other sign. The script puts each pixel in one of 5 brightness
//      classes (luma with the Rec. 709 weights, from the video itself, blurred), and fits one gain for each color
//      channel and class. It fits them on "fit" frames only.
//   3. It checks the gains on "check" frames, which the fit did not use: the size of the video's fine detail (a frame
//      minus the mean of the 8 frames before and the 8 after) before and after, by channel and by class, and the
//      correlation that is left with the grain. A control subtracts the grain of one frame later, with the same gains.
//   4. It builds the comp "CLEAN: the video minus Add Grain's noise", and comps to look at. The subtraction runs in
//      frames 0-1488 only. Frames 1489-3281 are replays of parts of frames 0-1488, and black frames
//      (docs/METHOD.md). The replays carry the grain of the frames that they copy, enlarged or held with the
//      picture, so Add Grain's noise for their own frame numbers does not fit there, and subtracting it would add
//      noise. The comps show those frames as they are. (All fit, check and scan frames are in frames 0-1488.)
//
// How the subtraction works: one layer of the grain plate for each class, in the Linear Light blend mode. Linear
// Light adds 2 x (layer - 0.5), with no clipping in a 32-bit project. A Channel Mixer on each layer sets the gain of
// R, G and B. The layer of class k > 0 has a luma track matte that is 1 where the luma is at or above the class's
// lower edge, so the layers add up to each class's own gains. No part of the repository's Python is used.
//
// Run it: in a project with 32 bits per channel (the script sets it), File > Scripts > Run Script File..., choose this
// file, then choose videos/drone.mp4 of the repository. It can run in a new project, or after drone_grain_test.jsx in
// the same project. It sets the project to 32 bits per channel and adds one folder of comps; it changes nothing else,
// and it saves the project only if the project was empty at the start. With Settings > Scripting & Expressions >
// "Allow Scripts to Write Files and Access Network" on, it also asks for a folder and writes a log, a table and PNG
// frames there. A quick run took 48 s, a full run 103 s (After Effects 2025 on a Mac mini with an Apple M4 Pro).
//
// Without questions (for a run from another program): set $.global.MH370_GRAIN_CLEAN before the run, for example
//   $.global.MH370_GRAIN_CLEAN = {video: "/path/videos/drone.mp4", out: "/path/folder", mode: "quick"};

(function () {
    var CFG = $.global.MH370_GRAIN_CLEAN || {};
    var QUIET = !!CFG.video;                    // no dialogs
    var TOOL = "drone_grain_clean", DATE = "2026-12-06";
    var FPS = 24, W = 1280, H = 720;
    var HALF = 8;                               // neighbor frames on each side for the background
    var CLIP = 24;                              // the fine detail is clipped at +-24 levels of 255
    var CLAIM = {offset: 36, seed: 0, scale: 200 / 3, blur: 7.5, iterations: 3};
    var REGION = [640, 360, 476, 348];          // center x, y, half width, half height: columns 164-1115, rows 12-707
    var STEPS = [30, 36, 60, 140];              // luma (levels of 255) at which classes 1, 2, 3 and 4 begin
    var SOFT = 2;                               // each class edge goes from 0 to 1 over +-2 levels of luma
    var LUMABLUR = 3;                           // Gaussian Blur of the luma before the class edges
    var JUMPS = [[1194, 0], [1195, 160], [1196, -160], [1197, 0]];      // the grain layer moves in frames 1195 and 1196
    var LAST = 1488;                            // the last frame subtracted; frames 1489-3281 are replays
    var K = STEPS.length + 1;                   // number of classes
    var AG = "VISINF Grain Implant";            // Add Grain's match name (Visual Infinity)
    var N = {
        folder: "drone grain clean",
        video: "C1 video",
        bg: "C2 background: the mean of 16 neighbor frames",
        detail: "C3 video fine detail (color)",
        layer: "G1 Add Grain layer, 1920 x 1080",
        plate: "G2 grain plate",
        later: "G2 grain plate, one frame later (a wrong grain)",
        luma: "L luma (Rec. 709), blurred",
        step: "S luma at or above ",
        prod: "P ",
        measure: "M measure: fit",
        scan: "M measure: scan of the plate's settings",
        after: "R fine detail minus the fitted grain",
        afterWrong: "R fine detail minus the grain of one frame later (control)",
        measureAfter: "M measure: after",
        clean: "CLEAN: the video minus Add Grain's noise",
        look1: "LOOK 1: the video (left) and CLEAN (right)",
        look2: "LOOK 2: the middle enlarged 2 x, the video (left) and CLEAN (right)",
        look3: "LOOK 3: the fine detail before (left) and after (right)"
    };
    var CLASSNAMES = ["luma below 30 (sky)", "luma 30-35", "luma 36-59", "luma 60-139", "luma 140 and above (wing, airliner)"];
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
    function f2(x) { return x.toFixed(2); }
    function fx3(x) { return (x >= 0 ? "+" : "") + x.toFixed(3); }
    function pad(s, n) { s = String(s); while (s.length < n) s += " "; return s; }
    function lpad(s, n) { s = String(s); while (s.length < n) s = " " + s; return s; }
    function median(a) {
        var b = a.slice(0).sort(function (x, y) { return x - y; });
        var n = b.length;
        return n === 0 ? NaN : (n % 2 ? b[(n - 1) / 2] : (b[n / 2 - 1] + b[n / 2]) / 2);
    }
    function canWrite() {
        try {
            return app.preferences.getPrefAsLong("Main Pref Section", "Pref_SCRIPTING_FILE_NETWORK_SECURITY") === 1;
        } catch (e) { return false; }
    }
    function findItem(name) {                   // only inside this script's folder
        if (!S.folder) return null;
        for (var i = 1; i <= S.folder.numItems; i++) if (S.folder.item(i).name === name) return S.folder.item(i);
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
    function setLevels(layer, half, center, clip) {    // the values from center - half to center + half become 0 to 1
        fxp(layer, "contrast", "ADBE Easy Levels2-0003").setValue(center - half);
        fxp(layer, "contrast", "ADBE Easy Levels2-0004").setValue(center + half);
        fxp(layer, "contrast", "ADBE Easy Levels2-0008").setValue(clip ? 1 : 2);     // 1 = clip on, 2 = off
        fxp(layer, "contrast", "ADBE Easy Levels2-0009").setValue(clip ? 1 : 2);
    }
    function mixer(layer, name, m, k) {        // Channel Mixer: output channel c = m[c][0] R + m[c][1] G + m[c][2] B + k[c] (percent)
        addFx(layer, "ADBE CHANNEL MIXER", name);
        var first = [1, 5, 9];
        for (var c = 0; c < 3; c++) {
            for (var q = 0; q <= 3; q++) {
                var idx = first[c] + q;
                fxp(layer, name, "ADBE CHANNEL MIXER-00" + (idx < 10 ? "0" : "") + idx).setValue(q < 3 ? m[c][q] : k[c]);
            }
        }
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
    function rectMask(layer, x0, y0, x1, y1) {
        var m = layer.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
        var sh = new Shape();
        sh.vertices = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
        sh.closed = true;
        m.property("ADBE Mask Shape").setValue(sh);
    }
    function solve(A, b) {                      // Gaussian elimination with partial pivoting
        var n = b.length, M = [], i, j, k;
        for (i = 0; i < n; i++) { M.push(A[i].slice(0)); M[i].push(b[i]); }
        for (k = 0; k < n; k++) {
            var p = k;
            for (i = k + 1; i < n; i++) if (Math.abs(M[i][k]) > Math.abs(M[p][k])) p = i;
            var t = M[k]; M[k] = M[p]; M[p] = t;
            if (Math.abs(M[k][k]) < 1e-30) throw new Error("The fit has no solution: a brightness class is empty.");
            for (i = k + 1; i < n; i++) {
                var f = M[i][k] / M[k][k];
                for (j = k; j <= n; j++) M[i][j] -= f * M[k][j];
            }
        }
        var x = [];
        for (i = n - 1; i >= 0; i--) {
            var s = M[i][n];
            for (j = i + 1; j < n; j++) s -= M[i][j] * x[j - i - 1];
            x.unshift(s / M[i][i]);
        }
        return x;
    }
    function zeros(n, m) {
        var a = [];
        for (var i = 0; i < n; i++) {
            if (m === undefined) a.push(0);
            else { var r = []; for (var j = 0; j < m; j++) r.push(0); a.push(r); }
        }
        return a;
    }
    function list(first, step, count, last) {
        var a = [];
        for (var k = 0; k < count && first + step * k <= last; k++) {
            var f = first + step * k;
            if (f !== 1195 && f !== 1196) a.push(f);
        }
        return a;
    }

    // ------------------------------------------------------------------------------------------------- the comps
    function build(videoFile) {
        var proj = app.project, i;
        for (i = 1; i <= proj.numItems; i++) {
            if (proj.item(i).name === N.folder) {
                throw new Error("This project already has a folder '" + N.folder + "' from an earlier run. Delete it, or use " +
                                "a new project. The script did not change the project.");
            }
        }
        proj.bitsPerChannel = 32;
        S.folder = proj.items.addFolder(N.folder);
        var foot = null;
        for (i = 1; i <= proj.numItems; i++) {     // use the video if the project has it already
            var it = proj.item(i);
            if (it instanceof FootageItem && it.file && it.file.fsName === videoFile.fsName) { foot = it; break; }
        }
        if (!foot) {
            foot = proj.importFile(new ImportOptions(videoFile));
            foot.parentFolder = S.folder;
        }
        var frames = Math.round(foot.duration * foot.frameRate);
        log("video: " + foot.name + ", " + foot.width + " x " + foot.height + ", " + foot.frameRate + " frames a second, " +
            frames + " frames");
        if (foot.width !== W || foot.height !== H || Math.abs(foot.frameRate - FPS) > 0.01 || frames < 1489) {
            throw new Error("This script is written for the drone video: 1280 x 720, 24 frames a second, 3,282 frames.");
        }
        S.foot = foot;
        S.D = foot.duration;
        S.DG = foot.duration + 300 / FPS;

        // the video, its background in time, its fine detail
        var c1 = newComp(N.video, W, H, S.D);
        c1.layers.add(foot).name = "video";
        var c2 = newComp(N.bg, W, H, S.D), k = 0;
        for (var d = -HALF; d <= HALF; d++) {
            if (d === 0) continue;
            k++;                                // the k-th layer from below has the opacity 100 / k: an equal mean
            var nl = c2.layers.add(c1);
            nl.startTime = d / FPS;
            nl.name = "the frame " + Math.abs(d) + (d > 0 ? " before" : " after");
            tr(nl, "ADBE Opacity").setValue(100 / k);
        }
        var c3 = newComp(N.detail, W, H, S.D);
        c3.layers.add(c1).name = "video";
        var bg = c3.layers.add(c2);
        bg.name = "background, inverted, 50 %";
        addFx(bg, "ADBE Invert", "invert");
        tr(bg, "ADBE Opacity").setValue(50);    // 0.5 + (video - background) / 2
        var adj = c3.layers.addSolid([1, 1, 1], "contrast: Levels, clipped", W, H, 1, S.D);
        adj.adjustmentLayer = true;
        addFx(adj, "ADBE Easy Levels2", "contrast");
        setLevels(adj, CLIP / 2 / 255, 0.5, true);
        log("comps C1-C3: the video, the mean of the 8 frames before and the 8 after, and the fine detail: 0.5 + (video - " +
            "background) x 255 / " + (2 * CLIP) + ", clipped to 0-1 (+-" + CLIP + " levels)");

        // Add Grain
        var g1 = newComp(N.layer, 1920, 1080, S.DG);
        var sol = g1.layers.addSolid([0.5, 0.5, 0.5], "gray 50 %", 1920, 1080, 1, S.DG);
        addFx(sol, AG, "noise");
        fxp(sol, "noise", AG + "-0021").setValue(3);      // Viewing Mode: 3 = Final Output
        fxp(sol, "noise", AG + "-0013").setValue(CLAIM.seed);
        fxp(sol, "noise", AG + "-0039").setValue(1);      // Animation Speed
        fxp(sol, "noise", AG + "-0008").setValue(1);      // Intensity
        fxp(sol, "noise", AG + "-0007").setValue(1);      // Size
        fxp(sol, "noise", AG + "-0130").setValue(1);      // Softness
        fxp(sol, "noise", AG + "-0005").setValue(0);      // Monochromatic off
        function plate(name, offset) {
            var c = newComp(name, W, H, S.D);
            var g = c.layers.add(g1);
            g.name = "noise layer";
            g.startTime = -offset / FPS;        // first: keyframes move with the layer
            tr(g, "ADBE Anchor Point").setValue([0, 0]);
            tr(g, "ADBE Scale").setValue([CLAIM.scale, CLAIM.scale]);
            var p = tr(g, "ADBE Position");
            for (var j = 0; j < JUMPS.length; j++) p.setValueAtTime(JUMPS[j][0] / FPS, [JUMPS[j][1], 0]);
            for (var q = 1; q <= p.numKeys; q++) {
                p.setInterpolationTypeAtKey(q, KeyframeInterpolationType.HOLD, KeyframeInterpolationType.HOLD);
            }
            var a = c.layers.addSolid([1, 1, 1], "gray, blur, contrast", W, H, 1, S.D);
            a.adjustmentLayer = true;
            var third = 100 / 3;
            mixer(a, "gray", [[third, third, third], [third, third, third], [third, third, third]], [0, 0, 0]);
            addFx(a, "ADBE Box Blur2", "blur");
            fxp(a, "blur", "ADBE Box Blur2-0001").setValue(CLAIM.blur);
            fxp(a, "blur", "ADBE Box Blur2-0002").setValue(CLAIM.iterations);
            addFx(a, "ADBE Easy Levels2", "contrast");
            setLevels(a, 0.5, 0.5, false);     // set from the plate's own mean and spread later
            return c;
        }
        var g2 = plate(N.plate, CLAIM.offset);
        plate(N.later, CLAIM.offset + 1);
        log("comps G1, G2: Add Grain (Final Output, Random Seed 0), 66.6667 %, layer start -" + CLAIM.offset + " frames, moved " +
            "+160 and -160 px in frames 1195 and 1196; Channel Mixer (the mean of R, G, B), Fast Box Blur " + CLAIM.blur + " x " +
            CLAIM.iterations + ", Levels (no clipping). A copy with layer start -" + (CLAIM.offset + 1) + " is the control.");

        // the brightness classes
        var L = newComp(N.luma, W, H, S.D);
        var lv = L.layers.add(foot);
        lv.name = "video";
        mixer(lv, "luma", [[21.26, 71.52, 7.22], [21.26, 71.52, 7.22], [21.26, 71.52, 7.22]], [0, 0, 0]);
        addFx(lv, "ADBE Gaussian Blur 2", "blur");
        fxp(lv, "blur", "ADBE Gaussian Blur 2-0001").setValue(LUMABLUR);
        S.steps = [];
        for (var s = 0; s < STEPS.length; s++) {
            var sc = newComp(N.step + STEPS[s], W, H, S.D);
            var sl = sc.layers.add(L);
            sl.name = "luma";
            addFx(sl, "ADBE Easy Levels2", "contrast");
            setLevels(sl, SOFT / 255, (STEPS[s] - 0.5) / 255, true);
            S.steps.push(sc);
        }
        log("comps L, S: luma = 21.26 % R + 71.52 % G + 7.22 % B, Gaussian Blur " + LUMABLUR + "; class edges at luma " +
            STEPS.join(", ") + " (each over +-" + SOFT + " levels)");

        // products and the measure: for each class edge k (k = 0: the whole picture), the means of s, s B, s B B, s A,
        // s A B and s A A, where s is the edge's mask, A the fine detail (color) and B the plate (gray)
        function product(name, list) {
            if (list.length === 1) return list[0];
            var c = newComp(N.prod + name, W, H, S.D);
            for (var i2 = 0; i2 < list.length; i2++) {
                var l = c.layers.add(list[i2]);
                if (i2) l.blendingMode = BlendingMode.MULTIPLY;
            }
            return c;
        }
        S.keys = [];
        var src = [];
        for (var kk = 0; kk < K; kk++) {
            var f = kk ? [S.steps[kk - 1]] : [], t = "k" + kk + " ";
            if (kk) { src.push([t + "m", f[0]]); }
            src.push([t + "b", product(t + "s B", f.concat([g2]))]);
            src.push([t + "bb", product(t + "s B B", f.concat([g2, g2]))]);
            src.push([t + "a", product(t + "s A", f.concat([c3]))]);
            src.push([t + "ab", product(t + "s A B", f.concat([c3, g2]))]);
            src.push([t + "aa", product(t + "s A A", f.concat([c3, c3]))]);
        }
        S.nul = rig(N.measure, src, REGION);
        for (var q2 = 0; q2 < src.length; q2++) S.keys.push(src[q2][0]);
        log("comps P, M: " + src.length + " products (Multiply blend mode) and their means (sampleImage expressions)");
    }
    function rig(name, src, region) {           // a comp with one layer per source and a null that reads their means
        var m = newComp(name, W, H, S.D);
        for (var i = 0; i < src.length; i++) m.layers.add(src[i][1]).name = src[i][0];
        var nul = m.layers.addNull(S.D);
        nul.name = "numbers";
        for (var j = 0; j < src.length; j++) {
            addFx(nul, "ADBE Color Control", src[j][0]);
            fxp(nul, src[j][0], 1).expression = 'thisComp.layer("' + src[j][0] + '").sampleImage([' + region[0] + ", " + region[1] +
                "], [" + region[2] + ", " + region[3] + "], true, time)";
        }
        return nul;
    }
    function locate() {
        for (var i = 1; i <= app.project.numItems; i++) if (app.project.item(i).name === N.folder) S.folder = app.project.item(i);
        if (!S.folder) throw new Error("The comps of this script are not in the project.");
        S.c1 = findItem(N.video);
        S.c3 = findItem(N.detail);
        S.g2 = findItem(N.plate);
        S.later = findItem(N.later);
        S.foot = S.c1.layer("video").source;
        S.D = S.c1.duration;
        S.steps = [];
        for (var s = 0; s < STEPS.length; s++) S.steps.push(findItem(N.step + STEPS[s]));
        S.nul = findItem(N.measure).layer("numbers");
        S.keys = [];
        var parade = S.nul.property("ADBE Effect Parade");
        for (var j = 1; j <= parade.numProperties; j++) S.keys.push(parade.property(j).name);
    }

    // ------------------------------------------------------------------------------------------- the measure
    function read(nul, keys, frame) {
        var o = {};
        for (var i = 0; i < keys.length; i++) {
            var p = fxp(nul, keys[i], 1);
            o[keys[i]] = p.valueAtTime((frame + 0.1) / FPS, false);
            if (p.expressionError) throw new Error("expression error in '" + keys[i] + "': " + p.expressionError);
        }
        return o;
    }
    function plateGain(frame) {                 // Levels of the plates: the mean becomes 0.5, +-5 standard deviations fill 0 to 1
        var lay = [S.g2.layer("gray, blur, contrast"), S.later.layer("gray, blur, contrast")];
        for (var i = 0; i < 2; i++) setLevels(lay[i], 0.5, 0.5, false);
        var o = read(S.nul, ["k0 b", "k0 bb"], frame);
        var b = o["k0 b"][0], sd = Math.sqrt(Math.max(o["k0 bb"][0] - b * b, 0));
        if (!(sd > 0)) throw new Error("The grain plate is flat: Add Grain did not make noise.");
        for (var j = 0; j < 2; j++) setLevels(lay[j], 5 * sd, b, false);
        log("Levels of the plates (from frame " + frame + "): center " + b.toFixed(6) + ", half range " + (5 * sd).toPrecision(4) +
            " (standard deviation of the plate before Levels " + sd.toPrecision(3) + " of full scale)");
    }
    function moments(frame) {
        var o = read(S.nul, S.keys, frame), mo = [];
        for (var k = 0; k < K; k++) {
            var t = "k" + k + " ";
            mo.push({m: k ? o[t + "m"][0] : 1, b: o[t + "b"][0], bb: o[t + "bb"][0], a: o[t + "a"], ab: o[t + "ab"], aa: o[t + "aa"],
                     cover: Math.min(o[t + "b"][3], o[t + "a"][3])});
        }
        if (!(mo[0].cover > 0.9999)) throw new Error("The plate or the fine detail does not cover the measured region in frame " +
                                                     frame + " (alpha " + mo[0].cover + ").");
        return mo;
    }
    function stats(mo) {                        // covariances of x_k = s_k (B - 0.5) and of the fine detail A, per channel
        var G = zeros(K, K), ex = [], c = [[], [], []], vA = [], j, k, ch;
        for (k = 0; k < K; k++) ex.push(mo[k].b - 0.5 * mo[k].m);
        for (j = 0; j < K; j++) for (k = 0; k < K; k++) {
            var M = mo[Math.max(j, k)];         // the masks are nested: s_j s_k = s_max(j, k)
            G[j][k] = M.bb - M.b + 0.25 * M.m - ex[j] * ex[k];
        }
        for (ch = 0; ch < 3; ch++) {
            vA.push(mo[0].aa[ch] - mo[0].a[ch] * mo[0].a[ch]);
            for (k = 0; k < K; k++) c[ch].push(mo[k].ab[ch] - 0.5 * mo[k].a[ch] - ex[k] * mo[0].a[ch]);
        }
        return {G: G, c: c, vA: vA, mo: mo};
    }
    function resid(st, ch, w) {                 // variance of A - sum_k w_k x_k
        var v = st.vA[ch], j, k;
        for (k = 0; k < w.length; k++) v -= 2 * w[k] * st.c[ch][k];
        for (j = 0; j < w.length; j++) for (k = 0; k < w.length; k++) v += w[j] * w[k] * st.G[j][k];
        return v;
    }
    function lev(v) { return 2 * CLIP * Math.sqrt(Math.max(v, 0)); }   // a variance of A as a standard deviation in levels of 255

    // ------------------------------------------------------------------------------------------- the scan
    function scan(frames) {
        // Each setting of the plate, changed alone near its stated value. The score: the mean r of the blue fine detail
        // with the plate, on the scan frames, in a smaller region (columns 210-1069, rows 50-669) that every scanned
        // plate covers. The script keeps the stated values; the scan only shows whether another value would be better.
        var R2 = [640, 360, 430, 310];
        var nul = rig(N.scan, [["a", S.c3], ["b", S.g2], ["ab", findItem(N.prod + "k0 s A B")], ["aa", findItem(N.prod + "k0 s A A")],
                               ["bb", findItem(N.prod + "k0 s B B")]], R2);
        var g = S.g2.layer("noise layer"), adj = S.g2.layer("gray, blur, contrast"), cacheA = {}, out = [];
        function score() {
            var s = 0;
            for (var i = 0; i < frames.length; i++) {
                var f = frames[i], c = cacheA[f];
                if (!c) { var oa = read(nul, ["a", "aa"], f); c = cacheA[f] = {a: oa.a[2], va: oa.aa[2] - oa.a[2] * oa.a[2]}; }
                var o = read(nul, ["b", "bb", "ab"], f);
                if (!(o.b[3] > 0.9999)) throw new Error("A scanned plate does not cover the scan region (frame " + f + ").");
                s += (o.ab[2] - c.a * o.b[0]) / Math.sqrt(c.va * (o.bb[0] - o.b[0] * o.b[0]));
            }
            return s / frames.length;
        }
        function shift(dx, dy) {                // the position has keyframes (frames 1195, 1196): move the anchor point instead
            tr(g, "ADBE Anchor Point").setValue([-dx * 100 / CLAIM.scale, -dy * 100 / CLAIM.scale]);
        }
        function blur(r, n) {
            fxp(adj, "blur", "ADBE Box Blur2-0001").setValue(r);
            fxp(adj, "blur", "ADBE Box Blur2-0002").setValue(n);
        }
        function mix(w) {
            var first = [1, 5, 9];
            for (var c = 0; c < 3; c++) for (var q = 0; q < 3; q++) {
                var idx = first[c] + q;
                fxp(adj, "gray", "ADBE CHANNEL MIXER-00" + (idx < 10 ? "0" : "") + idx).setValue(w[q]);
            }
        }
        function stated() {
            shift(0, 0);
            tr(g, "ADBE Scale").setValue([CLAIM.scale, CLAIM.scale]);
            blur(CLAIM.blur, CLAIM.iterations);
            mix([100 / 3, 100 / 3, 100 / 3]);
        }
        var scanRows = [];
        function row(group, labelText, apply) {
            stated();
            if (apply) apply();
            var r = score();
            out.push({group: group, label: labelText, r: r});
            scanRows.push([group, labelText, r.toFixed(5)].join("\t"));
            writeFile(TOOL + "_scan.tsv", "setting\tvalue\tmean_r_blue\n" + scanRows.join("\n") + "\n");
        }
        log("Scan of the plate's settings, each alone (blue fine detail; mean r over " + frames.length + " frames: " + frames[0] + ", " +
            frames[1] + ", ... " + frames[frames.length - 1] + "):");
        var i, d = [-3, -2, -1, -0.5, 0.5, 1, 2, 3];
        row("stated", "the stated settings", null);
        for (i = 0; i < d.length; i++) row("position x", (d[i] > 0 ? "+" : "") + d[i] + " px", (function (v) { return function () { shift(v, 0); }; })(d[i]));
        for (i = 0; i < d.length; i++) row("position y", (d[i] > 0 ? "+" : "") + d[i] + " px", (function (v) { return function () { shift(0, v); }; })(d[i]));
        var sc = [66.3, 66.5, 66.6, 66.7, 66.8, 67.0];
        for (i = 0; i < sc.length; i++) {
            row("scale", sc[i] + " %", (function (v) { return function () { tr(g, "ADBE Scale").setValue([v, v]); }; })(sc[i]));
        }
        var rb = [6.5, 7, 7.25, 7.75, 8, 8.5];
        for (i = 0; i < rb.length; i++) row("blur radius, 3 iterations", String(rb[i]), (function (v) { return function () { blur(v, 3); }; })(rb[i]));
        // the same overall blur (variance of 3 boxes of radius 7.5) with 2 and with 5 iterations
        row("blur iterations", "2 x radius 9.3", function () { blur(9.3, 2); });
        row("blur iterations", "5 x radius 5.7", function () { blur(5.7, 5); });
        var mixes = [["36, 33, 31", [36, 33, 31]], ["31, 33, 36", [31, 33, 36]], ["30, 40, 30", [30, 40, 30]], ["40, 30, 30", [40, 30, 30]],
                     ["red only", [100, 0, 0]], ["green only", [0, 100, 0]], ["blue only", [0, 0, 100]],
                     ["Rec. 709 luma: 21.26, 71.52, 7.22", [21.26, 71.52, 7.22]]];
        for (i = 0; i < mixes.length; i++) row("mix of R, G, B (percent)", mixes[i][0], (function (v) { return function () { mix(v); }; })(mixes[i][1]));
        // blur across and blur down apart: a second Fast Box Blur, the first one across only, the second one down only
        var e = adj.property("ADBE Effect Parade").addProperty("ADBE Box Blur2");
        e.name = "blur down";
        adj.property("ADBE Effect Parade").property("blur down").moveTo(3);
        fxp(adj, "blur", "ADBE Box Blur2-0003").setValue(2);            // 2 = horizontal
        fxp(adj, "blur down", "ADBE Box Blur2-0003").setValue(3);       // 3 = vertical
        var xy = [[7.5, 7.5], [7, 8], [8, 7], [6.5, 7.5], [7.5, 6.5], [6.5, 8.5], [8.5, 6.5]];
        for (i = 0; i < xy.length; i++) {
            row("blur across x down", xy[i][0] + " x " + xy[i][1], (function (v) { return function () {
                fxp(adj, "blur", "ADBE Box Blur2-0001").setValue(v[0]);
                fxp(adj, "blur down", "ADBE Box Blur2-0001").setValue(v[1]);
                fxp(adj, "blur down", "ADBE Box Blur2-0002").setValue(CLAIM.iterations);
            }; })(xy[i]));
        }
        adj.property("ADBE Effect Parade").property("blur down").remove();
        fxp(adj, "blur", "ADBE Box Blur2-0003").setValue(1);            // 1 = horizontal and vertical
        stated();
        var base = out[0].r, best = out[0];
        for (i = 0; i < out.length; i++) if (out[i].r > best.r) best = out[i];
        var group = "";
        for (i = 0; i < out.length; i++) {
            if (out[i].group !== group) { group = out[i].group; log("  " + group + ":"); }
            log("    " + pad(out[i].label, 36) + out[i].r.toFixed(4) + "   (" + (out[i].r - base >= 0 ? "+" : "") + (out[i].r - base).toFixed(4) +
                " against the stated settings)");
        }
        log("  best: " + best.group + " " + best.label + ", " + best.r.toFixed(4) + " (the stated settings: " + base.toFixed(4) + ")  " + secs() + " s");
        return {base: base, best: best, rows: out};
    }

    // ------------------------------------------------------------------------------------------- the fit
    function fit(frames) {
        log("Fit on " + frames.length + " frames (" + frames[0] + ", " + frames[1] + ", ... " + frames[frames.length - 1] + "):");
        var all = {G: zeros(K, K), c: [zeros(K), zeros(K), zeros(K)]}, half = [{G: zeros(K, K), c: [zeros(K), zeros(K), zeros(K)]},
                   {G: zeros(K, K), c: [zeros(K), zeros(K), zeros(K)]}], sdB = [], j, k, ch;
        for (var i = 0; i < frames.length; i++) {
            var st = stats(moments(frames[i])), tg = [all, half[i % 2]];
            sdB.push(Math.sqrt(st.G[0][0]));
            for (var q = 0; q < 2; q++) {
                for (j = 0; j < K; j++) for (k = 0; k < K; k++) tg[q].G[j][k] += st.G[j][k];
                for (ch = 0; ch < 3; ch++) for (k = 0; k < K; k++) tg[q].c[ch][k] += st.c[ch][k];
            }
            if (i % 8 === 7 || i === frames.length - 1) log("  " + (i + 1) + " frames read  " + secs() + " s");
        }
        var res = {w: [], w1: [], half: [[], []], sdB: median(sdB)};
        for (ch = 0; ch < 3; ch++) {
            res.w.push(solve(all.G, all.c[ch]));
            res.w1.push(all.c[ch][0] / all.G[0][0]);
            for (var h = 0; h < 2; h++) res.half[h].push(solve(half[h].G, half[h].c[ch]));
        }
        // the gain of each class (the sum of the layers up to it), in levels of 255 for one standard deviation of the plate
        var unit = 2 * CLIP * res.sdB, names = ["red", "green", "blue"];
        res.gainTable = [];
        log("Fitted gains: the change of each channel, in levels of 255, for one standard deviation of the grain plate " +
            "(even / odd fit frames alone in brackets):");
        for (k = 0; k < K; k++) {
            var row = "  " + pad("class " + k + ": " + CLASSNAMES[k], 44), g = [];
            for (ch = 0; ch < 3; ch++) {
                var sum = 0, s0 = 0, s1 = 0;
                for (j = 0; j <= k; j++) { sum += res.w[ch][j]; s0 += res.half[0][ch][j]; s1 += res.half[1][ch][j]; }
                g.push(sum * unit);
                row += names[ch] + " " + lpad(fx3(sum * unit).replace(/(\.\d\d)\d$/, "$1"), 6) + " (" + (s0 * unit).toFixed(2) + " / " +
                       (s1 * unit).toFixed(2) + ")   ";
            }
            res.gainTable.push(g);
            log(row);
        }
        log("  one gain for the whole picture: red " + (res.w1[0] * unit).toFixed(2) + ", green " + (res.w1[1] * unit).toFixed(2) +
            ", blue " + (res.w1[2] * unit).toFixed(2) + "   " + secs() + " s");
        return res;
    }

    // ------------------------------------------------------------------------------------------- subtraction comps
    function subtract(name, base, plateComp, w, scale, w2) {
        // base minus sum_k w_k s_k (B - 0.5) for each channel, where w is in units of base per plate unit, times scale.
        // Linear Light adds 2 (layer - 0.5): the layer is 0.5 + g (B - 0.5) with g = -w scale / 2.
        var c = newComp(name, w2 || W, H, S.D);
        var b = c.layers.add(base);
        b.name = "picture";
        for (var k = 0; k < K; k++) {
            var p = c.layers.add(plateComp);
            p.name = "grain plate, " + (k ? "luma " + STEPS[k - 1] + " and above" : "the whole picture") + ", Linear Light";
            p.outPoint = (LAST + 1) / FPS;      // no subtraction in the replays (frames 1489-3281)
            rectMask(p, 160, 0, 1120, H);       // the picture: the black side bars stay as they are
            var m = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], kc = [0, 0, 0];
            for (var ch = 0; ch < 3; ch++) {
                var g = -w[ch][k] * scale / 2;
                m[ch][ch] = 100 * g;
                kc[ch] = 50 * (1 - g);
            }
            mixer(p, "gains", m, kc);
            p.blendingMode = BlendingMode.LINEAR_LIGHT;
            if (k) {
                var mt = c.layers.add(S.steps[k - 1]);
                mt.name = "matte: luma " + STEPS[k - 1] + " and above";
                mt.outPoint = (LAST + 1) / FPS;
                p.setTrackMatte(mt, TrackMatteType.LUMA);
            }
        }
        return c;
    }
    function makeComps(F) {
        var wA = F.w;
        var r = subtract(N.after, S.c3, S.g2, wA, 1);
        var rw = subtract(N.afterWrong, S.c3, S.later, wA, 1);
        function product(name, a, b) {
            var c = newComp(N.prod + name, W, H, S.D);
            c.layers.add(a);
            c.layers.add(b).blendingMode = BlendingMode.MULTIPLY;
            return c;
        }
        S.nulAfter = rig(N.measureAfter, [["r", r], ["rr", product("after: R R", r, r)], ["rB", product("after: R B", r, S.g2)],
                                          ["w", rw], ["ww", product("control: R R", rw, rw)]], REGION);
        var clean = subtract(N.clean, S.foot, S.g2, wA, 2 * CLIP / 255);   // one unit of A is 2 x CLIP / 255 of the video
        // pictures to look at
        var L1 = newComp(N.look1, 2 * W, H, S.D);
        tr(L1.layers.add(S.foot), "ADBE Position").setValue([W / 2, H / 2]);
        tr(L1.layers.add(clean), "ADBE Position").setValue([W + W / 2, H / 2]);
        label(L1, "The video", 24, 44, 30);
        label(L1, "CLEAN: the video minus Add Grain's noise", W + 24, 44, 30);
        var L2 = newComp(N.look2, W, H, S.D), srcs = [S.foot, clean];
        for (var i = 0; i < 2; i++) {
            var l = L2.layers.add(srcs[i]);
            tr(l, "ADBE Scale").setValue([200, 200]);
            tr(l, "ADBE Position").setValue([320 + 640 * i, 360]);
            rectMask(l, 480, 180, 800, 540);    // the middle 320 x 360 px of the video, enlarged 2 x
        }
        label(L2, "The video (middle, 2 x)", 24, 44, 26);
        label(L2, "CLEAN (middle, 2 x)", 664, 44, 26);
        var L3 = newComp(N.look3, 2 * W, H, S.D);
        tr(L3.layers.add(S.c3), "ADBE Position").setValue([W / 2, H / 2]);
        tr(L3.layers.add(r), "ADBE Position").setValue([W + W / 2, H / 2]);
        label(L3, "Fine detail of the video (frame minus its 16 neighbors, +-" + CLIP + " levels)", 24, 44, 26);
        label(L3, "The same, minus the fitted grain", W + 24, 44, 26);
        log("comps R, CLEAN, LOOK 1-3 made; the subtraction runs in frames 0-" + LAST + " only (frames " +
            (LAST + 1) + " on are replays, shown as they are)  " + secs() + " s");
        S.clean = clean;
        return {clean: clean, look: [L1, L2, L3]};
    }

    // ------------------------------------------------------------------------------------------- the check
    function check(frames, F) {
        log("Check on " + frames.length + " frames that the fit did not use (" + frames[0] + ", " + frames[1] + ", ... " +
            frames[frames.length - 1] + "):");
        var per = [], band = [], k, ch, i;
        for (k = 0; k < K; k++) band.push({m: 0, b: 0, bb: 0, a: [0, 0, 0], ab: [0, 0, 0], aa: [0, 0, 0]});
        var zero = [];
        for (k = 0; k < K; k++) zero.push(0);
        for (i = 0; i < frames.length; i++) {
            var f = frames[i], st = stats(moments(f)), o = read(S.nulAfter, ["r", "rr", "rB", "w", "ww"], f);
            var b0 = st.mo[0].b, vB = st.G[0][0], x = {frame: f, ch: []};
            for (ch = 0; ch < 3; ch++) {
                var w1 = zero.slice(0);
                w1[0] = F.w1[ch];
                var vr = o.rr[ch] - o.r[ch] * o.r[ch], vw = o.ww[ch] - o.w[ch] * o.w[ch];
                var wc = F.w[ch], num = 0, den = 0, a, bq;
                for (a = 0; a < K; a++) { num += wc[a] * st.c[ch][a]; for (bq = 0; bq < K; bq++) den += wc[a] * wc[bq] * st.G[a][bq]; }
                var y = {before: lev(st.vA[ch]), one: lev(resid(st, ch, w1)), classes: lev(resid(st, ch, wc)), direct: lev(vr),
                         wrong: lev(vw), own: lev(st.vA[ch] - num * num / den), factor: num / den,
                         rBefore: st.c[ch][0] / Math.sqrt(st.vA[ch] * vB), rAfter: (o.rB[ch] - o.r[ch] * b0) / Math.sqrt(vr * vB)};
                x.ch.push(y);
                rows.push([f, ["red", "green", "blue"][ch], y.before.toFixed(3), y.one.toFixed(3), y.classes.toFixed(3),
                           y.direct.toFixed(3), y.wrong.toFixed(3), y.own.toFixed(3), y.factor.toFixed(4), y.rBefore.toFixed(4),
                           y.rAfter.toFixed(4)].join("\t"));
            }
            per.push(x);
            for (k = 0; k < K; k++) {           // the classes as bands: mask k minus mask k + 1
                var lo = st.mo[k], hi = k + 1 < K ? st.mo[k + 1] : null;
                band[k].m += lo.m - (hi ? hi.m : 0);
                band[k].b += lo.b - (hi ? hi.b : 0);
                band[k].bb += lo.bb - (hi ? hi.bb : 0);
                for (ch = 0; ch < 3; ch++) {
                    band[k].a[ch] += lo.a[ch] - (hi ? hi.a[ch] : 0);
                    band[k].ab[ch] += lo.ab[ch] - (hi ? hi.ab[ch] : 0);
                    band[k].aa[ch] += lo.aa[ch] - (hi ? hi.aa[ch] : 0);
                }
            }
            writeFile(TOOL + "_rows.tsv", "frame\tchannel\tsd_before\tsd_one_gain\tsd_classes\tsd_classes_measured\tsd_wrong_grain\t" +
                      "sd_own_factor\tfactor\tr_before\tr_after\n" + rows.join("\n") + "\n");
            if (i % 8 === 7 || i === frames.length - 1) log("  " + (i + 1) + " frames read  " + secs() + " s");
        }
        // medians over the check frames
        var names = ["red", "green", "blue"], sum = {ch: []};
        log("Size of the fine detail (standard deviation in levels of 255, median of " + frames.length + " check frames):");
        log("  " + pad("channel", 9) + lpad("video", 8) + lpad("minus grain, one gain", 23) + lpad("by class", 10) +
            lpad("by class, measured", 20) + lpad("minus a wrong grain", 21) + lpad("r before", 10) + lpad("r after", 9));
        for (ch = 0; ch < 3; ch++) {
            var col = function (key) { var a2 = []; for (var q = 0; q < per.length; q++) a2.push(per[q].ch[ch][key]); return a2; };
            var ratio = [], larger = 0;
            for (var q = 0; q < per.length; q++) {
                ratio.push(per[q].ch[ch].direct / per[q].ch[ch].classes);
                if (per[q].ch[ch].wrong > per[q].ch[ch].before) larger++;
            }
            var m = {before: median(col("before")), one: median(col("one")), classes: median(col("classes")), direct: median(col("direct")),
                     wrong: median(col("wrong")), own: median(col("own")), factor: median(col("factor")), rBefore: median(col("rBefore")),
                     rAfter: median(col("rAfter")), ratio: median(ratio), larger: larger};
            sum.ch.push(m);
            log("  " + pad(names[ch], 9) + lpad(f2(m.before), 8) + lpad(f2(m.one), 23) + lpad(f2(m.classes), 10) + lpad(f2(m.direct), 20) +
                lpad(f2(m.wrong), 21) + lpad(fx3(m.rBefore), 10) + lpad(fx3(m.rAfter), 9));
        }
        log("  ('by class' is computed from the means; 'measured' is read from the comp '" + N.after + "'.)");
        log("  A factor for each frame, fitted on that frame itself (an upper limit of what it could add): blue " +
            f2(sum.ch[2].classes) + " -> " + f2(sum.ch[2].own) + "; the factor's median " + sum.ch[2].factor.toFixed(3));
        log("By brightness class (all check frames together; standard deviation in levels of 255, before -> after):");
        sum.band = [];
        for (k = 0; k < K; k++) {
            var B = band[k], row = "  " + pad("class " + k + ": " + CLASSNAMES[k], 44) + lpad((100 * B.m / frames.length).toFixed(2) + " % of px", 14) + "   ";
            var bd = [];
            for (ch = 0; ch < 3; ch++) {
                var Wk = 0;
                for (var j = 0; j <= k; j++) Wk += F.w[ch][j];
                var mu = B.a[ch] / B.m, vb = B.aa[ch] / B.m - mu * mu;
                var er = B.a[ch] - Wk * (B.b - 0.5 * B.m), er2 = B.aa[ch] - 2 * Wk * (B.ab[ch] - 0.5 * B.a[ch]) + Wk * Wk * (B.bb - B.b + 0.25 * B.m);
                var va = er2 / B.m - (er / B.m) * (er / B.m);
                bd.push([lev(vb), lev(va)]);
                row += names[ch] + " " + f2(lev(vb)) + " -> " + f2(lev(va)) + "   ";
            }
            sum.band.push({share: B.m / frames.length, sd: bd});
            log(row);
        }
        // the rules, written before the first run
        var okAlg = true, c2;
        for (c2 = 0; c2 < 3; c2++) if (Math.abs(sum.ch[c2].ratio - 1) > 0.01) okAlg = false;
        var okWrong = sum.ch[2].larger === frames.length;
        var okR = Math.abs(sum.ch[2].rAfter) <= 0.05;
        sum.rules = [
            ["the comp gives what the means give (measured / computed size, median, every channel, within 1 %)", okAlg,
             "red " + sum.ch[0].ratio.toFixed(4) + ", green " + sum.ch[1].ratio.toFixed(4) + ", blue " + sum.ch[2].ratio.toFixed(4)],
            ["the grain of one frame later makes blue's fine detail larger, in every check frame", okWrong,
             sum.ch[2].larger + " of " + frames.length],
            ["after the subtraction, blue's correlation with the grain is near 0 (median within +-0.05)", okR, fx3(sum.ch[2].rAfter)]
        ];
        for (i = 0; i < sum.rules.length; i++) log("  " + (sum.rules[i][1] ? "PASS" : "FAIL") + ": " + sum.rules[i][0] + ": " + sum.rules[i][2]);
        sum.pass = okAlg && okWrong && okR;
        sum.n = frames.length;
        return sum;
    }

    // ------------------------------------------------------------------------------------------- pictures
    function savePictures(frames, comps) {
        if (!OUT) { log("PNG files: not written (no folder)"); return; }
        var dir = new Folder(OUT + "/frames");
        if (!dir.exists) dir.create();
        var named = [["clean", comps.clean], ["look1", comps.look[0]], ["look2", comps.look[1]], ["look3", comps.look[2]]];
        var paths = [], i, k;
        try {
            for (k = 0; k < frames.length; k++) for (i = 0; i < named.length; i++) {
                var f = new File(dir.fsName + "/" + named[i][0] + "_frame" + frames[k] + ".png");
                if (f.exists) f.remove();
                named[i][1].saveFrameToPng((frames[k] + 0.1) / FPS, f);
                paths.push(f.fsName);
            }
        } catch (e) { log("PNG files: this After Effects did not write them (" + e.toString() + ")"); return; }
        var last = "", same = 0, waited = 0;    // After Effects writes them in the background: wait until the sizes stand still
        while (waited < 120000 && same < 4) {
            $.sleep(500);
            waited += 500;
            var now = [];
            for (i = 0; i < paths.length; i++) { var g = new File(paths[i]); now.push(g.exists ? g.length : -1); }
            var key = now.join(",");
            same = (key === last && key.indexOf("-1") < 0) ? same + 1 : 0;
            last = key;
        }
        log("PNG files: " + paths.length + " in " + dir.fsName + " (in a 32-bit project After Effects writes 16-bit files with " +
            "white at one tenth of the range: raise their levels to see them)  " + secs() + " s");
    }

    // ------------------------------------------------------------------------------------------- the report
    function report(F, C) {
        var t = [], names = ["red", "green", "blue"], k, ch;
        t.push(TOOL + ".jsx (" + DATE + "), After Effects " + app.version + ", " + new Date().toString());
        t.push("Mode: " + S.mode + ". Video: " + S.foot.name + ". Project: " + app.project.bitsPerChannel + " bits per channel.");
        t.push("Fit frames: " + S.fitFrames.length + " (" + S.fitFrames[0] + " + 31 k in a full run); check frames: " + S.checkFrames.length +
               " (" + S.checkFrames[0] + " + 31 k in a full run).");
        if (S.scan) {
            t.push("Scan of the plate's settings, each alone (" + S.scan.rows.length + " settings, " + S.scanFrames.length + " frames): the stated " +
                   "settings give r " + S.scan.base.toFixed(4) + "; the best scanned setting (" + S.scan.best.group + " " + S.scan.best.label +
                   ") gives " + S.scan.best.r.toFixed(4) + ". The script keeps the stated settings.");
        }
        t.push("");
        t.push("Gains (levels of 255 for one standard deviation of the grain plate):");
        for (k = 0; k < K; k++) {
            var row = "  " + pad("class " + k + ": " + CLASSNAMES[k], 44);
            for (ch = 0; ch < 3; ch++) row += names[ch] + " " + lpad(fx3(F.gainTable[k][ch]), 7) + "   ";
            t.push(row);
        }
        if (C) {
            t.push("");
            t.push("Size of the fine detail on the check frames (standard deviation, levels of 255, median of " + C.n + " frames):");
            for (ch = 0; ch < 3; ch++) {
                var m = C.ch[ch];
                t.push("  " + pad(names[ch], 7) + "the video " + f2(m.before) + "; minus the grain with one gain " + f2(m.one) +
                       "; with a gain for each class " + f2(m.classes) + " (measured in the comp: " + f2(m.direct) + "); minus a wrong " +
                       "grain " + f2(m.wrong) + ". r with the grain: " + fx3(m.rBefore) + " before, " + fx3(m.rAfter) + " after.");
            }
            t.push("By class, before -> after:");
            for (k = 0; k < K; k++) {
                var r2 = "  " + pad("class " + k + ": " + CLASSNAMES[k], 44) + lpad((100 * C.band[k].share).toFixed(2) + " %", 8) + "   ";
                for (ch = 0; ch < 3; ch++) r2 += names[ch] + " " + f2(C.band[k].sd[ch][0]) + " -> " + f2(C.band[k].sd[ch][1]) + "   ";
                t.push(r2);
            }
            t.push("");
            for (var i = 0; i < C.rules.length; i++) t.push((C.rules[i][1] ? "PASS" : "FAIL") + ": " + C.rules[i][0] + ": " + C.rules[i][2]);
            t.push((C.pass ? "PASS" : "FAIL") + ": every rule above. " + secs() + " s.");
        }
        var text = t.join("\n") + "\n";
        writeFile(TOOL + "_summary.txt", text);
        log("");
        for (var q = 0; q < t.length; q++) log(t[q]);
        return text;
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
        var video = CFG.video ? new File(CFG.video) : null, mode = CFG.mode || "quick";
        var wasEmpty = app.project.numItems === 0;
        if (!video) video = File.openDialog("Choose the drone video: videos/drone.mp4 of the repository");
        if (!video) return {stopped: "no video chosen"};
        if (!video.exists) throw new Error("No such file: " + video.fsName);
        if (CFG.out) OUT = new Folder(CFG.out).fsName;
        else if (!QUIET && canWrite()) {
            var fo = Folder.selectDialog("Choose a folder for the log, the table and the PNG frames");
            if (fo) OUT = fo.fsName;
        }
        if (!QUIET) mode = confirm("Quick run (16 + 16 frames)?\n\nYes: quick run. No: full run (48 + 48 frames, about twice as long).") ? "quick" : "full";
        S.mode = mode;
        log(TOOL + ".jsx (" + DATE + "), After Effects " + app.version + ", " + new Date().toString());
        log("mode " + mode + "; files " + (OUT ? "in " + OUT : "not written"));
        app.beginUndoGroup(TOOL);
        try {
            build(video);
            locate();
            S.fitFrames = CFG.fitFrames || (mode === "full" ? list(12, 31, 48, 1488) : list(12, 93, 16, 1488));
            S.checkFrames = CFG.checkFrames || (mode === "full" ? list(27, 31, 48, 1488) : list(27, 93, 16, 1488));
            for (var q = 0; q < S.checkFrames.length; q++) {
                if (S.checkFrames[q] > LAST) {
                    throw new Error("Check frame " + S.checkFrames[q] + " is after frame " + LAST +
                                    ": the comps do not subtract there.");
                }
            }
            plateGain(S.fitFrames[0]);
            S.scanFrames = CFG.scanFrames || (mode === "full" ? list(10, 61, 24, 1488) : list(10, 122, 12, 1488));
            S.scan = CFG.noScan ? null : scan(S.scanFrames);
            var F = fit(S.fitFrames);
            var comps = makeComps(F);
            var C = check(S.checkFrames, F);
            savePictures(CFG.pictureFrames || [120, 616, 1019, 1360], comps);
            var text = report(F, C);
            if (OUT && wasEmpty && !CFG.noSave) {
                try { app.project.save(new File(OUT + "/" + TOOL + ".aep")); log("project saved: " + OUT + "/" + TOOL + ".aep"); }
                catch (e2) { log("project not saved: " + e2.toString()); }
            }
            if (!QUIET) {
                comps.look[0].openInViewer();
                show(text);
            }
            return {pass: C.pass, seconds: secs(), out: OUT, summary: text};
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
