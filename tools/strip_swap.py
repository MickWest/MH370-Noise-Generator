"""The strip test: does a video's noise come back 32 frames later with its strips in another order?

This test uses no noise generator and no fitted filter. It compares the frames of a video with each other. The
rule and its settings (the strip width, the plane, the frames, the offset, the number of the first strip) are put in.

Add Grain shows 32 noise pictures in turn, and it builds each picture from vertical strips that are 32 layer pixels
wide (docs/ALGORITHM.md). A frame and the frame 32 later hold the same strips, but in another order: strip k of the
earlier frame is strip k XOR d of the later frame. The strip number k counts from 8 at the layer's left edge (the
seed uses x + 256, and 256 / 32 = 8). The mask d comes from the two frame indices: d = (F1 >> 5) XOR (F2 >> 5). For
two frames 32 apart, d is 1 in every second block of 32 frames. In the other blocks it is 3, 7, 15, 31, 63 or 127,
in the order of the marks on a ruler: 1, 3, 1, 7, 1, 3, 1, 15, ...

The test, for each pair of frames 32 apart:
  1. Take the scene out of each frame: the frame minus the mean of the 8 frames before it and the 8 frames after it.
  2. Cut what is left into vertical strips. A strip of 21.33 pixels is brought to 32 columns by linear
     interpolation, so that strips can be compared column by column.
  3. Correlate each strip of the earlier frame with one strip of the later frame: the same strip, or the strip that
     a mask gives (1, 3, 7, 15, 31, 63, 127).
  4. Take the mean over the strips. That is one number for each frame pair and each mask.
Then three things are read from those numbers:
  - the mean at the mask of the rule (frame index = video frame + OFFSET), against the same at four control
    distances: 31 and 33 frames (one frame off) and 16 and 48 frames (far off);
  - in how many frame pairs the rule's mask is the best of the six masks 1 to 63 (the same count at the control
    distances shows what the video gives with no repeat; one in six, 16.7 %, is only a rough guide, because the masks
    do not use the same number of strips);
  - which of 2,048 offsets gives the highest mean. The scan uses no stated offset: the masks of each offset are
    looked up in the numbers of step 4. The tool then compares the next offsets with the best one, pair by pair.
    (The first two readings use the stated offset, 36.)

Defaults: the drone video in the form that this repository states for its grain (docs/ALGORITHM.md; claim G4 of
docs/VERIFY.md): the blue-difference plane (Cb), strips of 21.33 video pixels (32 layer pixels at 2/3 size), frames
0-1488, frame index = video frame + 36.

  python3 tools/strip_swap.py                     # the drone video (under a minute); prints PASS or FAIL
  python3 tools/strip_swap.py --render            # a known Add Grain render (data/render_samples); PASS or FAIL
  python3 tools/strip_swap.py VIDEO               # any other video, the same test (no verdict: read the numbers)
  python3 tools/strip_swap.py VIDEO --size 1280x720     # the same, with the video scaled to the drone's size first

A phone video that was shot upright is often stored on its side with a rotation flag. This tool reads it upright,
as a viewer sees it (FFmpeg's default); --as-stored reads the frame on its side, as the file holds it.

The controls. At 16 and 48 frames no noise picture comes back, so a video with this grain gives about zero there. A
distance that is 1 to 8 frames off the repeat (24 to 40, but for 32) is a poor control: step 1 puts a sixteenth of
each of a frame's 16 neighbor frames into its residual with a minus sign, so such a frame pair holds a little of the
repeat upside down (about -0.02 to -0.03 in the drone video). At 31 and 33 frames the drone video reads near zero all
the same, because a second small effect nearly cancels this one there, so these two are poor controls alone
(docs/STRIP_TEST.md has the numbers). A distance of 8 frames or less is a poor control too: there each frame is one
of the 16 neighbor frames of the other, and neighbor frames of a video are alike (in the drone video the mean at the
rule's masks is +0.09 at 1 frame and about -0.035 at 5 to 8 frames). --controls gives other distances; the tool then
prints the numbers and no PASS or FAIL.

Another form of the test, close to the one that an audit of this repository used (docs/RESPONSES.md, entry 3):
brightness (FFmpeg's gray picture), each frame minus its own 3 x 3 blur, strips of 32 video pixels, the whole clip.
The code of the audit's test is not public; the 3 x 3 blur is a guess at its filter. This form gives the audit's
means and medians for the drone video to within 0.005, and its largest values to within 0.04:

  python3 tools/strip_swap.py --plane gray --residual blur3 --strip 32 --frames 0:

--decoder opencv reads the frames with OpenCV's own video reader and gray conversion in place of FFmpeg's gray
picture. The two differ a little, and the difference shows in the change from one frame to the next.

--read-as WxH reads the raw frames with a wrong width and height, on purpose. It repeats a decoding error, so
that anyone can see what the error does to the numbers (docs/RESPONSES.md, entry 3). Use it for nothing else.

Checks of the choices that the test makes (each one changes one thing; docs/STRIP_TEST.md has the results):

  python3 tools/strip_swap.py --strip 20          # another strip width
  python3 tools/strip_swap.py --shift 10.667      # the strip grid moved by half a strip
  python3 tools/strip_swap.py --first-strip 0     # the strips numbered from 0, not from 8
  python3 tools/strip_swap.py --lag 64            # frames 64 apart: the rule gives the masks 2, 6, 14, 30, 62

What the test does not do. It does not find a grain whose strips have another width or another place than the ones
given. It ignores the half-pixel offset between the color planes and the brightness plane. A video with a still
camera and a still scene can give a high value for "the same strip" at every lag (the scene and the sensor's fixed
pattern come back): that is why the control distances are printed beside lag 32. A gray video (most
infrared sensor videos) has a flat color plane: the tool counts only the frame pairs that have a residual, and it
stops if there is none (use --plane y for such a video).

Needs FFmpeg, and the same Python packages as the other tools.
"""
import os
import sys
import json
import hashlib
import argparse
import collections
import subprocess
import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, VIDEOS, check_file  # noqa: E402

KEY0 = 8                                   # the number of the first strip of the layer: (0 + 256) >> 5
MASKS = (1, 3, 7, 15, 31, 63, 127)         # every mask that two frames 32 apart can have, up to 7 bits
HALF = 8                                   # the scene is the mean of HALF frames before and HALF after
RENDER_HALF = 4                            # the same for the render check: its 48 frames leave no pair with 8
LAG = 32
RENDER = os.path.join(DATA, "render_samples", "addgrain_seed0_frames0-47.npz")


def frame_size(path, size, as_stored):
    """Width and height of the frames that FFmpeg gives. A phone video that was shot upright is often stored on its
    side with a rotation flag; FFmpeg turns it upright unless it is told not to (as_stored)."""
    if size:
        return size
    cmd = ["ffmpeg", "-v", "error", "-nostdin"] + (["-noautorotate"] if as_stored else []) + [
        "-i", path, "-frames:v", "1", "-f", "image2pipe", "-c:v", "pgm", "-"]
    head = subprocess.run(cmd, capture_output=True, check=True).stdout[:64].split()
    if len(head) < 3 or head[0] != b"P5":
        sys.exit("cannot decode a frame of %s" % path)
    return int(head[1]), int(head[2])


def decode(path, plane, first, last, size, as_stored=False, read_as=None):
    """Yield (frame number, one plane as uint8) for frames first..last-1, decoded in order (8 bit). Planes y, cb
    and cr are the planes of the video as stored (yuv420p). Plane gray is FFmpeg's "gray" picture: the brightness,
    which FFmpeg 7 stretches from the video range 16-235 to 0-255.
    read_as = (w, h): read the bytes of each frame as if the frame had that size. It must have the same number of
    pixels. This is wrong on purpose: it repeats a decoding error (docs/RESPONSES.md, entry 3)."""
    w, h = frame_size(path, size, as_stored)
    cw, ch = (w + 1) // 2, (h + 1) // 2
    ysz, csz = w * h, (0 if plane == "gray" else cw * ch)
    if read_as:
        if read_as[0] * read_as[1] != w * h or (w % 2) or (h % 2):
            sys.exit("--read-as %dx%d does not hold the pixels of a %dx%d frame" % (read_as + (w, h)))
        w, h = read_as
        cw, ch = w // 2, h // 2
    cmd = ["ffmpeg", "-v", "error", "-nostdin"] + (["-noautorotate"] if as_stored else []) + ["-i", path]
    if size:
        cmd += ["-vf", "scale=%d:%d:flags=bicubic" % size]
    cmd += ["-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "gray" if plane == "gray" else "yuv420p", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    i = 0
    try:
        while last is None or i < last:
            buf = p.stdout.read(ysz + 2 * csz)
            if len(buf) < ysz + 2 * csz:
                break
            if i >= first:
                a = np.frombuffer(buf, np.uint8)
                if plane in ("y", "gray"):
                    yield i, a[:ysz].reshape(h, w)
                elif plane == "cb":
                    yield i, a[ysz:ysz + csz].reshape(ch, cw)
                else:
                    yield i, a[ysz + csz:].reshape(ch, cw)
            i += 1
    finally:
        p.kill()
        p.stdout.close()
        p.wait()


def opencv_capture(path, as_stored):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        sys.exit("OpenCV cannot open %s" % path)
    if as_stored:
        cap.set(cv2.CAP_PROP_ORIENTATION_AUTO, 0)
    return cap


def frame_size_opencv(path, as_stored):
    cap = opencv_capture(path, as_stored)
    ok, f = cap.read()
    cap.release()
    if not ok:
        sys.exit("OpenCV cannot decode a frame of %s" % path)
    return f.shape[1], f.shape[0]


def decode_opencv(path, first, last, as_stored=False, read_as=None):
    """The same as decode() for the plane "gray", with OpenCV's own video reader and its BGR-to-gray conversion in
    place of FFmpeg's gray picture. The two give slightly different numbers for the same video."""
    cap = opencv_capture(path, as_stored)
    i = 0
    try:
        while last is None or i < last:
            ok, f = cap.read()
            if not ok:
                break
            if i >= first:
                g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
                yield i, (g.reshape(read_as[1], read_as[0]) if read_as else g)
            i += 1
    finally:
        cap.release()


def with_change(frames, change):
    """Pass the frames on, and note the mean of |frame - frame before| for each frame after the first."""
    prev = None
    for i, f in frames:
        g = f.astype(np.int16)
        if prev is not None:
            change.append(float(np.abs(g - prev).mean()))
        prev = g
        yield i, f


def residuals(frames, kind, sigma):
    """Yield (frame number, float32 residual). kind "time": the frame minus the mean of the HALF frames before it
    and the HALF after it (the first and last HALF frames have none). kind "blur": the frame minus its own Gaussian
    blur of `sigma` pixels. kind "blur3": the frame minus its blur with a 3 x 3 Gaussian kernel (OpenCV's default
    for that size, sigma 0.8). kind "none": the plane as it is."""
    if kind == "none":
        for i, f in frames:
            yield i, f.astype(np.float32)
        return
    if kind in ("blur", "blur3"):
        for i, f in frames:
            f = f.astype(np.float32)
            yield i, f - (cv2.GaussianBlur(f, (3, 3), 0) if kind == "blur3" else cv2.GaussianBlur(f, (0, 0), sigma))
        return
    buf = collections.deque()
    total = None
    for i, f in frames:
        f = f.astype(np.int32)
        total = f.copy() if total is None else total + f
        buf.append((i, f))
        if len(buf) == 2 * HALF + 1:
            k, c = buf[HALF]
            yield k, (c.astype(np.float32) - (total - c) / (2.0 * HALF)).astype(np.float32)
            total = total - buf.popleft()[1]


def cut(resid, n, width, shift=0.0):
    """Cut a residual (h, w) into n vertical strips, each `width` plane pixels wide; the first strip starts `shift`
    plane pixels from the left edge. Each strip is resampled to 32 columns (linear), centered, and scaled to unit
    length, so that a product of two strips is their correlation. Returns the strips (n, h * 32) and, for each,
    whether it holds anything."""
    h, w = resid.shape
    x = np.clip((np.arange(n * 32) + 0.5) * (width / 32.0) - 0.5 + shift, 0, w - 1)
    i0 = np.minimum(np.floor(x).astype(np.int64), w - 2)
    f = (x - i0).astype(np.float32)
    a = resid[:, i0] * (1 - f) + resid[:, i0 + 1] * f
    a = a.reshape(h, n, 32).transpose(1, 0, 2).reshape(n, -1).astype(np.float64)
    a -= a.mean(1, keepdims=True)
    norm = np.linalg.norm(a, axis=1)
    ok = norm > 1e-9
    a[ok] /= norm[ok, None]
    a[~ok] = 0
    return a, ok


def pair_values(a, b, n, masks=MASKS, key0=KEY0):
    """Strips of the earlier frame against the strips of the later frame. For each mask d (0 = the same strip):
    the correlations of the strips that have a partner inside the layer. key0 is the number of the first strip."""
    (A, oka), (B, okb) = a, b
    C = A @ B.T
    c = np.arange(n)
    out = {}
    for d in (0,) + tuple(masks):
        p = ((c + key0) ^ d) - key0
        m = (p >= 0) & (p < n)
        m &= oka & okb[np.clip(p, 0, n - 1)]
        out[d] = C[c[m], p[m]]
    return out


def listing(items):
    """a, b, c and d"""
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def rule_mask(frame_index, step=1):
    """The mask of two frames 32 * step apart, from the frame index of the earlier one."""
    b = np.asarray(frame_index) >> 5
    return b ^ (b + step)


def masks_for(step):
    """Every mask that two frames 32 * step apart can have, up to 7 bits. For step 1: 1, 3, 7, 15, 31, 63, 127."""
    b = np.arange(4096)
    return tuple(int(d) for d in np.unique(b ^ (b + step)) if d < 128)


def at_mask(table, masks):
    """table: {mask: values for each pair}; masks: the mask of each pair. Returns the value at each pair's mask
    (no value where the table has no such mask)."""
    out = np.full(len(masks), np.nan)
    for d in table:
        if d:
            sel = masks == d
            out[sel] = table[d][sel]
    return out


def compare_offsets(table, t, best, other, step=1):
    """Two offsets, pair by pair: in how many frame pairs they give different masks, in how many of those both
    masks have a value, and how often the mask of `best` is the higher one."""
    ma, mb = rule_mask(t + best, step), rule_mask(t + other, step)
    va, vb = at_mask(table, ma), at_mask(table, mb)
    differ = ma != mb
    both = differ & ~np.isnan(va) & ~np.isnan(vb)
    only_best = differ & ~np.isnan(va) & np.isnan(vb)
    only_other = differ & np.isnan(va) & ~np.isnan(vb)
    mean = lambda v, m: float(v[m].mean()) if m.any() else None  # noqa: E731
    return {"offset": int(other), "pairs_that_differ": int(differ.sum()), "both_have_a_value": int(both.sum()),
            "best_is_higher": int((va[both] > vb[both]).sum()), "mean_best": mean(va, both),
            "mean_other": mean(vb, both), "only_best_has_a_value": int(only_best.sum()),
            "mean_only_best": mean(va, only_best), "only_other_has_a_value": int(only_other.sum()),
            "mean_only_other": mean(vb, only_other),
            "frames_that_differ": [int(t[differ].min()), int(t[differ].max())] if differ.any() else None}


def name_of(d):
    return "same strip" if d == 0 else "XOR %d" % d


def run_video(a):
    default = a.video is None
    path = a.video or os.path.join(VIDEOS, "drone.mp4")
    if not os.path.exists(path):
        sys.exit("%s is missing (see docs/SOURCES.md, or give a video)" % path)
    if default:
        sha = check_file(path)
    else:
        sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
        print("input %s: SHA-256 %s" % (os.path.basename(path), sha))
    size = tuple(int(v) for v in a.size.lower().split("x")) if a.size else None
    read_as = tuple(int(v) for v in a.read_as.lower().split("x")) if a.read_as else None
    opencv = a.decoder == "opencv"
    if opencv and (a.plane != "gray" or size):
        sys.exit("--decoder opencv works with --plane gray and without --size only")
    true_w, true_h = frame_size_opencv(path, a.as_stored) if opencv else frame_size(path, size, a.as_stored)
    if read_as and read_as[0] * read_as[1] != true_w * true_h:
        sys.exit("--read-as %dx%d does not hold the pixels of a %dx%d frame" % (read_as + (true_w, true_h)))
    w, h = read_as or (true_w, true_h)
    first, last = a.frames.split(":")
    first, last = int(first or 0), (int(last) if last else None)
    if a.lag < LAG or a.lag % LAG:
        sys.exit("--lag must be 32, 64, 96, ...: only such frames show the same noise picture")
    step = a.lag // LAG
    masks = masks_for(step)
    best_of = tuple(d for d in masks if d < 64)       # the masks that move most strips to a place inside the layer
    controls = a.controls if a.controls is not None else "%d,%d,%d,%d" % (a.lag - 1, a.lag + 1, a.lag - 16, a.lag + 16)
    lags = [a.lag] + [int(v) for v in controls.split(",") if v]
    standard = a.lag == LAG and a.first_strip == KEY0 and a.shift == 0
    full = a.plane in ("y", "gray")
    width = a.strip if full else a.strip / 2.0                    # strip width in pixels of the plane
    pw = w if full else (w + 1) // 2
    n = int(pw / width + 1e-6)
    if n < 4:
        sys.exit("the frame is too narrow for strips of %g pixels" % a.strip)
    how = ("the frame minus the mean of the %d frames before and the %d after" % (HALF, HALF) if a.residual == "time"
           else "the frame minus its own 3 x 3 Gaussian blur" if a.residual == "blur3"
           else "none (the plane as it is; only each strip's own mean is taken out)" if a.residual == "none"
           else "the frame minus its own Gaussian blur (sigma %g px)" % a.sigma)
    note = " (scaled)" if size else " (as stored, not turned upright)" if a.as_stored else ""
    if read_as:
        note += " (WRONG ON PURPOSE: frames of %dx%d read as %dx%d)" % (true_w, true_h, w, h)
    if not standard:
        print("NOT THE STATED FORM: frames %d apart, first strip number %d, strip grid moved by %g video px" % (
            a.lag, a.first_strip, a.shift))
    planes = {"y": "Y (brightness)", "gray": "gray (brightness, as FFmpeg's gray picture)", "cb": "Cb", "cr": "Cr"}
    if opencv:
        planes["gray"] = "gray (brightness, decoded and converted by OpenCV %s)" % cv2.__version__
    print("%dx%d%s; plane %s; residual: %s; strips %.4g video px (%d strips)" % (
        w, h, note, planes[a.plane], how, a.strip, n))

    keep = max(lags) + 1
    strips = collections.OrderedDict()
    frames_of = {lag: [] for lag in lags}
    table = {lag: {d: [] for d in (0,) + masks} for lag in lags}
    two = (0, masks[0])                                           # the same strip, and the smallest mask
    count = {lag: {d: np.zeros(4, np.int64) for d in two} for lag in lags}
    single = {lag: {d: [] for d in two} for lag in lags}          # every single strip's correlation
    shift = a.shift if full else a.shift / 2.0                    # in pixels of the plane
    sd, sd_of, change, done, last_frame = [], {}, [], 0, None
    source = with_change(decode_opencv(path, first, last, a.as_stored, read_as) if opencv
                         else decode(path, a.plane, first, last, size, a.as_stored, read_as), change)
    for i, r in residuals(source, a.residual, a.sigma):
        sd.append(float(r.astype(np.float64).std()))
        sd_of[i] = sd[-1]
        strips[i] = cut(r, n, width, shift)
        for lag in lags:
            if i - lag in strips:
                v = pair_values(strips[i - lag], strips[i], n, masks, a.first_strip)
                frames_of[lag].append(i - lag)
                for d in v:
                    table[lag][d].append(float(v[d].mean()) if v[d].size else np.nan)
                for d in two:
                    count[lag][d] += [v[d].size] + [int((np.abs(v[d]) >= th).sum()) for th in (0.1, 0.2, 0.3)]
                    single[lag][d].append(v[d])
        while len(strips) > keep:
            strips.popitem(last=False)
        done += 1
        last_frame = i
        if done % 250 == 0:
            print("  ... frame %d" % i, flush=True)
    if not frames_of[a.lag]:
        sys.exit("too few frames for a pair %d apart" % a.lag)
    change = np.array(change)
    print("frames with a residual: %d (to frame %d)" % (done, last_frame))
    print("change from one frame to the next, mean of |difference| over the plane: mean %.4f, SD %.4f, smallest %.4f, "
          "largest %.4f" % (change.mean(), change.std(), change.min(), change.max()))
    pooled = float(np.sqrt(np.mean(np.square(sd))))
    print("SD of the residual of a frame: mean over the frames %.4f, median %.4f; all frames together %.4f" % (
        np.mean(sd), np.median(sd), pooled))

    res = {"video": os.path.basename(path), "sha256": sha, "size": [w, h], "scaled": bool(size),
           "as_stored": bool(a.as_stored), "read_as": bool(read_as), "plane": a.plane, "decoder": a.decoder,
           "frame_change": [float(change.mean()), float(change.std()), float(change.min()), float(change.max())],
           "residual_sd": [float(np.mean(sd)), float(np.median(sd)), pooled],
           "residual": a.residual, "strip": a.strip, "strips": n, "offset": a.offset, "lag": a.lag,
           "first_strip": a.first_strip, "shift": a.shift, "lags": {}}
    rows = []
    for lag in lags:
        t = np.array(frames_of[lag])
        tab = {d: np.array(table[lag][d]) for d in table[lag]}
        rule = rule_mask(t + a.offset, step)
        at_rule = at_mask(tab, rule)
        print()
        # A frame pair counts only if it has a value: both frames need a strip with a residual (a gray video has a
        # flat color plane, and a held picture has no residual at all).
        has = ~np.isnan(tab[0])
        if not has.any():
            sys.exit("no frame pair %d apart has a residual in this plane (try --plane y)" % lag)
        print("%d frames apart%s: %d frame pairs, %d of them with a residual in both frames" % (
            lag, "" if lag == a.lag else " (control)", len(t), int(has.sum())))
        print("  %-10s %9s %9s %9s" % ("", "mean", "median", "largest"))
        entry = {"pairs": int(len(t)), "pairs_with_a_value": int(has.sum())}
        for d in (0,) + masks:
            if np.all(np.isnan(tab[d])):
                continue
            print("  %-10s %+9.5f %+9.5f %+9.5f" % (name_of(d), np.nanmean(tab[d]), np.nanmedian(tab[d]),
                                                   np.nanmax(tab[d])))
            entry[name_of(d)] = {"mean": float(np.nanmean(tab[d])), "median": float(np.nanmedian(tab[d]))}
        for d in two:
            c = count[lag][d]
            share = 100.0 * c[1:] / max(int(c[0]), 1)
            one = np.concatenate(single[lag][d]) if single[lag][d] else np.zeros(1)
            print("  %-10s single strips (%d): mean %+.5f, median %+.5f, largest %+.5f; with |r| at least 0.10, 0.20, "
                  "0.30: %.2f %%, %.2f %%, %.2f %%" % (name_of(d), c[0], one.mean(), np.median(one), one.max(),
                                                      share[0], share[1], share[2]))
            entry[name_of(d)]["share_010_020_030"] = [float(s) for s in share]
            entry[name_of(d)]["strip_samples"] = int(c[0])
            entry[name_of(d)]["single_strips"] = [float(one.mean()), float(np.median(one)), float(one.max())]
        label = "the mask of the rule" if lag == a.lag else "the masks that the rule gives at %d frames" % a.lag
        print("  %s (frame index = frame + %d): mean %+.5f, median %+.5f, smallest %+.5f" % (
            label, a.offset, np.nanmean(at_rule), np.nanmedian(at_rule), np.nanmin(at_rule)))
        entry["rule"] = {"mean": float(np.nanmean(at_rule)), "median": float(np.nanmedian(at_rule))}
        # The best of the masks below 64. A mask with no value (a narrow frame has no strip for a large mask, and a
        # pair can have no residual) is never the best, and a pair counts only if the rule's own mask has a value.
        stack = np.stack([tab[d] for d in best_of])
        best = np.array(best_of)[np.argmax(np.where(np.isnan(stack), -np.inf, stack), 0)]
        in_set = np.isin(rule, best_of) & ~np.isnan(at_rule)
        testable = int((~np.isnan(stack)).any(1).sum())
        agree = float(np.mean(best[in_set] == rule[in_set])) if in_set.any() else float("nan")
        print("  that mask is the best of the masks %d to %d in %.1f %% of the %d pairs that have it%s" % (
            best_of[0], best_of[-1], 100 * agree, int(in_set.sum()),
            " (%d of the %d masks can be tested in this frame; the controls below show what this video gives with "
            "no repeat)" % (testable, len(best_of)) if lag == a.lag else ""))
        entry["rule_is_best"] = agree
        entry["rule_is_best_pairs"] = int(in_set.sum())
        entry["masks_that_can_be_tested"] = testable
        if lag == a.lag:

            # blocks of 32 frames in which the rule gives one mask
            block = (t + a.offset) >> 5
            good, total, lines, block_table = 0, 0, [], []
            for b in np.unique(block):
                sel = (block == b) & in_set
                if sel.sum() < 8:
                    continue
                d_rule = int(rule[sel][0])
                vals, counts = np.unique(best[sel], return_counts=True)
                top = int(vals[np.argmax(counts)])
                total += 1
                good += top == d_rule
                row = {"first": int(t[sel][0]), "last": int(t[sel][-1]), "rule_mask": d_rule, "most_often_best": top,
                       "count": int(counts.max()), "pairs": int(sel.sum()),
                       "mean_rule": float(np.nanmean(at_rule[sel])), "mean_same": float(np.nanmean(tab[0][sel])),
                       "residual_sd": float(np.median([sd_of[int(k)] for k in t[sel]]))}
                block_table.append(row)
                lines.append("    frames %4d-%4d: rule %2d, most often best %2d (%2d of %2d pairs); mean at the rule's "
                             "mask %+.3f, the same strip %+.3f; residual SD %5.2f%s" % (
                                 row["first"], row["last"], d_rule, top, row["count"], row["pairs"], row["mean_rule"],
                                 row["mean_same"], row["residual_sd"], "" if top == d_rule else "   <--"))
            print("  blocks of 32 frames: the mask that is most often the best is the rule's in %d of %d blocks" % (
                good, total))
            if a.blocks:
                print("    (residual SD: the median, over the block's frames, of the SD of a frame's residual)")
                print("\n".join(lines))
            entry["blocks"] = [int(good), int(total)]
            entry["block_table"] = block_table

            # every offset: the mean at the masks that this offset gives, over the pairs in which that mask has a
            # value. Two offsets can give the same mask in most pairs, so the next offsets are then compared with the
            # best one in the pairs where their masks differ.
            with np.errstate(all="ignore"):
                means = np.array([np.nanmean(at_mask(tab, rule_mask(t + o, step))) for o in range(2048)])
            means = np.where(np.isnan(means), -np.inf, means)
            order = np.argsort(-means, kind="stable")
            print("  all 2,048 offsets, mean at the masks of each: best %d (%+.5f); then %s; median %+.5f" % (
                order[0], means[order[0]], ", ".join("%d (%+.5f)" % (o, means[o]) for o in order[1:5]),
                np.median(means)))
            print("  the next offsets against the best one, in the frame pairs where the two give different masks:")
            compare = [compare_offsets(tab, t, int(order[0]), int(o), step) for o in order[1:5]]
            for c in compare:
                line = "    offset %d: %d pairs differ" % (c["offset"], c["pairs_that_differ"])
                if c["both_have_a_value"]:
                    line += "; both masks have a value in %d, and the mask of %d is the higher one in %d of them " \
                            "(means %+.3f against %+.3f)" % (c["both_have_a_value"], order[0], c["best_is_higher"],
                                                            c["mean_best"], c["mean_other"])
                else:
                    line += "; in none of them do both masks have a value: the two offsets cannot be compared there"
                if c["only_best_has_a_value"]:
                    line += "; only the mask of %d has a value in %d (mean %+.3f)" % (
                        order[0], c["only_best_has_a_value"], c["mean_only_best"])
                if c["only_other_has_a_value"]:
                    line += "; only the mask of %d has a value in %d (mean %+.3f)" % (
                        c["offset"], c["only_other_has_a_value"], c["mean_only_other"])
                print(line)
            entry["offset_best"] = int(order[0])
            entry["offset_best_mean"] = float(means[order[0]])
            entry["offset_next"] = [[int(o), float(means[o])] for o in order[1:5]]
            entry["offset_next_compare"] = compare
            entry["offset_median"] = float(np.median(means))
            entry["offset_rank_of_given"] = int(np.where(order == a.offset)[0][0]) + 1 if a.offset < 2048 else None
        res["lags"][str(lag)] = entry
        for k in range(len(t)):
            rows.append([lag, int(t[k]), int(rule[k])] + [float(tab[d][k]) for d in (0,) + masks])

    e = res["lags"][str(a.lag)]
    controls = [res["lags"][str(lag)]["rule"]["mean"] for lag in lags if lag != a.lag]
    stated = default and standard and a.plane == "cb" and a.residual == "time" and abs(a.strip - 64 / 3.0) < 1e-3 \
        and a.frames == "0:1489" and a.offset == 36 and not size and not read_as and not a.as_stored and not opencv
    if stated and a.controls is None:
        ok = e["rule"]["mean"] >= 0.25 and max(abs(c) for c in controls) <= 0.03 and e["offset_best"] == 36 \
            and e["rule_is_best"] >= 0.8
        print()
        print("%d frames apart, the strips come back in the order of the rule (mean %+.3f); at %s frames they do not "
              "(%s); of 2,048 offsets the best is %d." % (LAG, e["rule"]["mean"],
                                                         listing([str(lag) for lag in lags if lag != LAG]),
                                                         ", ".join("%+.3f" % c for c in controls), e["offset_best"]))
        print("PASS" if ok else "FAIL")
        res["pass"] = bool(ok)
    else:
        print()
        mean = e["rule"]["mean"]
        if mean is not None and np.isfinite(mean) and controls:
            best = e.get("offset_best")
            print("%d frames apart: mean at the rule's mask %+.3f; at %s frames: %s%s." % (
                a.lag, mean, listing([str(lag) for lag in lags if lag != a.lag]),
                ", ".join("%+.3f" % c for c in controls),
                "" if best is None else "; of 2,048 offsets the best is %d" % best))
        why = "the control distances were given by hand" if stated else "it is not the stated form on the drone video"
        print("No verdict for this run: %s. A video with this grain has a mean at the rule's mask far above its "
              "controls (the drone video in the stated form: +0.335 at 32 frames; -0.006, -0.003, +0.007 and -0.001 "
              "at 31, 33, 16 and 48)." % why)
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1)
    if a.pairs:
        with open(a.pairs, "w") as f:
            f.write("lag,frame,rule_mask,same," + ",".join("xor%d" % d for d in masks) + "\n")
            for r in rows:
                f.write("%d,%d,%d," % tuple(r[:3]) + ",".join("%.5f" % v for v in r[3:]) + "\n")
    return 0 if res.get("pass", True) else 1


def run_render(a):
    """The same test on a render that is known to come from Add Grain: 48 frames, Random Seed 0, a crop of the
    layer that holds six whole strips (32 layer pixels each, no scaling). The render has no scene, so nothing is
    taken out but each channel's mean."""
    z = np.load(RENDER, allow_pickle=False)
    rgb = z["rgb16"].astype(np.float32)
    x0 = int(z["layer_x0"])
    frames, h, w, _ = rgb.shape
    n = w // 32
    first_key = KEY0 + x0 // 32
    print("%s: %d frames, %dx%d, layer columns %d-%d: strips %d to %d" % (
        os.path.basename(RENDER), frames, w, h, x0, x0 + w - 1, first_key, first_key + n - 1))
    res = {}
    for lag in (LAG, 31, 33, 16):
        same, swap = [], []
        for t in range(frames - lag):
            for ch in range(3):
                A, _ = cut(rgb[t, :, :, ch] - rgb[t, :, :, ch].mean(), n, 32.0)
                B, _ = cut(rgb[t + lag, :, :, ch] - rgb[t + lag, :, :, ch].mean(), n, 32.0)
                C = A @ B.T
                for c in range(n):
                    p = ((c + first_key) ^ 1) - first_key
                    same.append(C[c, c])
                    if 0 <= p < n:
                        swap.append(C[c, p])
        same, swap = np.array(same), np.array(swap)
        print("%2d frames apart%s: %d frame pairs; same strip mean %+.4f (%+.4f to %+.4f); XOR 1 mean %+.4f "
              "(%+.4f to %+.4f)" % (lag, "" if lag == LAG else " (control)", frames - lag, same.mean(), same.min(),
                                    same.max(), swap.mean(), swap.min(), swap.max()))
        res[lag] = (float(same.mean()), float(swap.mean()), float(swap.min()))
    print("(frames 0-15 and 32-47 are in blocks 0 and 1, so the mask of every pair 32 apart is 1)")
    ok = res[LAG][2] >= 0.9 and abs(res[LAG][0]) <= 0.05 and all(abs(res[k][1]) <= 0.05 for k in (31, 33, 16))
    # The same render with the step that takes the picture out of a video: each frame minus the mean of its neighbor
    # frames. A residual holds 1 / (2 * half) of each neighbor with a minus sign, so a frame pair whose distance is
    # 1 to `half` frames off 32 must hold a part of the repeat upside down. A render has no compression and no
    # picture, so this arithmetic alone must give the values at those distances. It has no free value.
    half = RENDER_HALF
    nb = [k for k in range(-half, half + 1) if k]

    def share(m):
        """The part of the value at 32 frames that the residual puts at a distance m frames off 32."""
        m = abs(m)
        pairs = sum(1 for x in nb for y in nb if y - x == m)
        return ((1.0 if m == 0 else 0.0) + (-2.0 / len(nb) if 1 <= m <= half else 0.0)
                + pairs / float(len(nb) ** 2)) / (1 + 1.0 / len(nb))

    resid = {t: rgb[t] - (rgb[t - half:t + half + 1].sum(axis=0) - rgb[t]) / float(len(nb))
             for t in range(half, frames - half)}
    print("the same render with each frame minus the mean of the %d frames before it and the %d after it (%d each "
          "side leave no pair 32 apart in %d frames):" % (half, half, HALF, frames))
    in_time = {}
    for lag in (LAG, 31, 33, 30, 34, 28, 36, 16):
        swap, count = [], 0
        for t in sorted(resid):
            if t + lag not in resid:
                continue
            count += 1
            for ch in range(3):
                A, _ = cut(resid[t][:, :, ch], n, 32.0)
                B, _ = cut(resid[t + lag][:, :, ch], n, 32.0)
                C = A @ B.T
                for c in range(n):
                    p = ((c + first_key) ^ 1) - first_key
                    if 0 <= p < n:
                        swap.append(C[c, p])
        in_time[lag] = {"pairs": count, "xor1": float(np.mean(swap))}
    for lag, e in in_time.items():
        e["arithmetic"] = in_time[LAG]["xor1"] * share(LAG - lag)
        print("  %2d frames apart: %2d frame pairs; XOR 1 mean %+.4f%s" % (
            lag, e["pairs"], e["xor1"], "" if lag == LAG else "; the arithmetic of the residual gives %+.4f" %
            e["arithmetic"]))
    print("PASS" if ok else "FAIL")
    if a.out:
        json.dump({"render": os.path.basename(RENDER), "lags": {str(k): {"same": v[0], "xor1": v[1], "xor1_min": v[2]}
                                                                 for k, v in res.items()},
                   "residual_in_time": {"frames_each_side": half, "lags": {str(k): v for k, v in in_time.items()}},
                   "pass": bool(ok)}, open(a.out, "w"), indent=1)
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", nargs="?", help="a video file (default: videos/drone.mp4)")
    ap.add_argument("--render", action="store_true", help="run on the known Add Grain render in data/render_samples")
    ap.add_argument("--plane", default="cb", choices=("y", "gray", "cb", "cr"),
                    help="y = brightness as stored; gray = brightness as FFmpeg's gray picture; cb, cr = color "
                         "(default cb)")
    ap.add_argument("--residual", default="time", choices=("time", "blur", "blur3", "none"),
                    help="time: the frame minus the mean of the 8 frames before and after (default); "
                         "blur: the frame minus its own Gaussian blur of --sigma pixels; "
                         "blur3: the frame minus its own 3 x 3 Gaussian blur; none: the plane as it is")
    ap.add_argument("--decoder", default="ffmpeg", choices=("ffmpeg", "opencv"),
                    help="ffmpeg (default), or opencv: OpenCV's own video reader and gray conversion (--plane gray "
                         "only)")
    ap.add_argument("--sigma", type=float, default=1.0, help="for --residual blur: the blur, in pixels of the plane")
    ap.add_argument("--strip", type=float, default=64 / 3.0, help="strip width in video pixels (default 21.33)")
    ap.add_argument("--frames", default="0:1489", help="FIRST:END, END not included; '0:' = to the end of the video")
    ap.add_argument("--controls", help="other distances in frames, as controls, for example 15,17,47,49 (default: 1 "
                                       "and 16 frames less and more than --lag, so 31,33,16,48); with this option "
                                       "the tool prints no PASS or FAIL")
    ap.add_argument("--lag", type=int, default=LAG,
                    help="the distance of the two frames: 32 (default), 64, 96, ... The rule gives other masks for "
                         "each")
    ap.add_argument("--first-strip", type=int, default=KEY0,
                    help="the number of the strip at the left edge (default 8, from the plug-in's seed; 0 = plain "
                         "strip XOR mask)")
    ap.add_argument("--shift", type=float, default=0.0,
                    help="move the strip grid to the right by this many video pixels (default 0: the first strip "
                         "starts at the left edge of the frame)")
    ap.add_argument("--offset", type=int, default=36, help="frame index = video frame + OFFSET (default 36)")
    ap.add_argument("--size", help="scale the video to WxH first, for example 1280x720")
    ap.add_argument("--as-stored", action="store_true",
                    help="do not turn a video upright that is stored on its side with a rotation flag")
    ap.add_argument("--read-as", metavar="WxH",
                    help="WRONG ON PURPOSE: read the raw frames as if they were W wide and H high. It repeats a "
                         "decoding error for docs/RESPONSES.md, entry 3")
    ap.add_argument("--blocks", action="store_true", help="print one line for each block of 32 frames")
    ap.add_argument("--out", help="write the summary as JSON")
    ap.add_argument("--pairs", help="write one row for each frame pair as CSV")
    a = ap.parse_args()
    return run_render(a) if a.render else run_video(a)


if __name__ == "__main__":
    sys.exit(main())
