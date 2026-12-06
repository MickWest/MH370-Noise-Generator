"""Step 3: does the generator predict the noise of the 2014 "drone" video?

  python3 tools/drone_test.py search --frame 994 --offsets 0:2048      # about 5 minutes
  python3 tools/drone_test.py scan --offset 36 --step 7                 # about 6 minutes
The video is videos/drone.mp4; --video takes another copy.

Options that change the defaults, so that each choice can be tested (docs/RESPONSES.md, entry 4):
  search --frame 100,200,300 --workers 7     several frames, each searched alone (frames 0-1488)
  search --rows auto                         the 100 crop rows with the smallest residual (the emptiest sky), in
                                             place of rows 100-200 (where the airliner is in some frames)
  scan --fit 300,332                         fit the filter on other frames (two frames 32 apart share a noise picture)
  scan --offset 37                           fit the filter at a wrong offset and score there: the overfit control
                                             (the filter is fitted and scored at --offset; its controls are near it)
  --plane Y | Cr                             another plane: Y (luma, reduced 2 x 2 to the grid of Cb) or Cr
  --band 0:2.5                               another band-pass (Gaussian a - Gaussian b, Cb px; a = 0: no blur at all)
  --grain-px 2 | 4                           another layer scale: grain px for each Cb px (3 = a layer shown at 2/3;
                                             2 = shown at 100 %; 4 = shown at 1/2)

Measured noise: the Cb plane (640x360) of the video, crop x 81-558, y 5-354 (the picture area), band-passed
(Gaussian 0.6 - Gaussian 2.5 px), minus its mean over frames 0-1488 (removes the scene and the screen-fixed overlay),
with the overlay's pixels masked.
Prediction for video frame f and an offset o: raw noise with frame index f + o and Random Seed 0 on a 1920x1080 grain
layer whose origin is the frame origin, shown at 2/3 (one Cb pixel = 3 grain pixels): blurred (--sigma grain px; search
1.2, scan 0.8, the values of the original runs), reduced
to the Cb grid, band-passed like the video.
search: one frame, every offset; three channel weights are fitted anew for each offset (and a +-1 px shift), so every
        wrong offset has the same freedom. Each wrong offset is a control.
scan:   one 5x5 x 3-channel filter fitted on frames 994 and 1026 at the given offset, then frozen; every step-th frame of
        0-1488 is scored at the offset and at control offsets, except frames with the noise phase of the fit frames
        ((frame + offset) mod 32 the same); then Random Seed, layer position and frames 1193-1198. A step of 7 covers
        all 32 noise phases; a step of 16 (the first run) covers only 2.
"""
import os
import sys
import argparse
import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import addgrain_noise as gen  # noqa: E402
from common import VIDEOS, check_file, decode_yuv, dog, ncc  # noqa: E402

CROP = (81, 5, 478, 350)            # Cb plane: x, y, w, h
LAST = 1488                         # end of the first section (after it: replays, docs/METHOD.md)
BAND = (0.6, 2.5)
PLANE = "Cb"                        # the plane that is measured: Cb (default), Cr, or Y reduced to the Cb grid
GRAIN_PX = 3                        # grain pixels for each Cb pixel: 3 for a layer shown at 2/3 (--grain-px)


def residuals(video, keep):
    """Band-passed Cb crops of the frames in `keep`, minus the mean over frames 0-LAST, overlay pixels masked.
    With PLANE = "Cr" or "Y" the same crop of that plane (Y reduced 2 x 2 by area to the grid of Cb)."""
    x, y, w, h = CROP
    acc = np.zeros((h, w), np.float64)
    kept = {}
    n = 0
    for i, Y, U, V in decode_yuv(video, LAST + 1):
        P = U if PLANE == "Cb" else V if PLANE == "Cr" else cv2.resize(Y, (U.shape[1], U.shape[0]),
                                                                        interpolation=cv2.INTER_AREA)
        r = dog(P[y:y + h, x:x + w], *BAND)
        acc += r
        n += 1
        if i in keep:
            kept[i] = r
    mean = acc / n
    mask = np.abs(mean) > 5.0 * np.median(np.abs(mean)) + 1e-6
    out = {}
    for i, r in kept.items():
        r = r - mean
        r[mask] = 0.0
        out[i] = r
    return out


def predicted(F, seed, rows, sigma=0.8, x_shift=0.0, y_shift=0.0, k=None):
    """Three band-passed raw-noise channels on the Cb grid for crop rows r0..r1 (with an 8 px margin)."""
    k = GRAIN_PX if k is None else k
    x, y, cw, ch = CROP
    r0, r1 = rows
    m = 8
    X0, X1, Y0, Y1 = x - m, x + cw + m, y + r0 - m, y + r1 + m
    gx0 = int(np.floor((X0 * k + x_shift) / 32.0)) * 32
    gx1 = int(np.ceil((X1 * k + x_shift) / 32.0)) * 32
    gy0, gy1 = int(Y0 * k + y_shift), int(Y1 * k + y_shift)
    raw = gen.raw_noise(F, seed, gx0, gy0, gx1 - gx0, gy1 - gy0, 3).astype(np.float32)
    a = int(X0 * k + x_shift) - gx0
    raw = raw[:, a:a + int((X1 - X0) * k)]
    out = []
    for c in range(3):
        g = cv2.GaussianBlur(raw[..., c], (0, 0), sigma) if sigma > 0 else raw[..., c]
        out.append(dog(cv2.resize(g, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_AREA), *BAND))
    return np.stack(out), m


def frame_list(v):
    """--frame: one frame number, or several separated by commas."""
    return [int(v)] if isinstance(v, (int, np.integer)) else [int(t) for t in str(v).split(",") if t.strip()]


def search_rows(img, rows):
    """The crop rows that the search reads: "a:b", or "auto": the band of 100 rows (in steps of 25) whose residual
    has the smallest standard deviation. The rule looks at the frame's residual only, not at any prediction, so it
    picks the emptiest sky and leaves out the airliner, the orbs and the drone's nose. The masked overlay pixels (0)
    count too, so it leans to the top rows, where more of them are (docs/RESPONSES.md, entry 4)."""
    if rows != "auto":
        r0, r1 = [int(v) for v in rows.split(":")]
        return r0, r1
    starts = range(0, img.shape[0] - 100 + 1, 25)
    sd = [float(img[r:r + 100].std()) for r in starts]
    r0 = starts[int(np.argmin(sd))]
    return r0, r0 + 100


def search_frame(img, f, a, b, sigma, progress=True, rows="100:200"):
    """Every offset o in a..b-1 for frame f: the best NCC of three fitted channel weights over shifts of up to 1 px."""
    r0, r1 = search_rows(img, rows)
    target = img[r0:r1].astype(np.float64)
    target = (target - target.mean()).ravel()
    res = []
    for o in range(a, b):
        if progress and (o - a) % 256 == 0 and o > a:
            print("  offsets up to %d of %d done" % (o - 1, b - 1), flush=True)
        P, m = predicted(f + o, 0, (r0, r1), sigma=sigma)
        best = (-1.0, 0, 0)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                Q = P[:, m + dy:m + dy + (r1 - r0), m + dx:m + dx + CROP[2]].reshape(3, -1).T.astype(np.float64)
                Q = Q - Q.mean(0)
                c, *_ = np.linalg.lstsq(Q, target, rcond=None)
                best = max(best, (ncc(Q @ c, target), dx, dy))
        res.append((o, *best))
    return np.array(res)


_JOB = None


def _search_job(f):
    R, a, b, sigma, rows = _JOB
    return f, search_frame(R[f], f, a, b, sigma, progress=False, rows=rows)


def search(args, R):
    global _JOB
    a, b = [int(v) for v in args.offsets.split(":")]
    frames = frame_list(args.frame)
    workers = max(1, min(getattr(args, "workers", 1) or 1, len(frames)))
    rows = getattr(args, "rows", "100:200")
    if rows != "100:200":
        print("crop rows read: " + ", ".join("frame %d: %d-%d" % ((f,) + search_rows(R[f], rows)) for f in frames))
    if len(frames) == 1:
        results = {frames[0]: search_frame(R[frames[0]], frames[0], a, b, args.sigma, rows=rows)}
    else:
        print("searching %d frames with %d worker processes" % (len(frames), workers), flush=True)
        _JOB = (R, a, b, args.sigma, rows)
        results = {}
        if workers == 1:
            results = dict(_search_job(f) for f in frames)
        else:
            import multiprocessing as mp
            with mp.get_context("fork").Pool(workers) as pool:
                for f, res in pool.imap_unordered(_search_job, frames):
                    results[f] = res
                    print("  frame %d done" % f, flush=True)
    for f in frames:
        res = results[f]
        order = np.argsort(-res[:, 1])
        print("frame %d, %d offsets: median NCC %.3f, sd %.3f" % (f, len(res), np.median(res[:, 1]), res[:, 1].std()))
        for i in order[:5]:
            print("  offset %4d: NCC %.3f (shift %+d, %+d)" % (res[i, 0], res[i, 1], res[i, 2], res[i, 3]))
    if len(frames) > 1:
        print("summary: frame, the crop rows read and the SD of the residual in them (sky about 0.8; the airliner and "
              "clouds raise it), best offset, its NCC, the next best (another offset), the median of all offsets; "
              "offset 36: NCC, rank, and its NCC minus the best other offset in standard deviations of all offsets")
        first = 0
        for f in frames:
            res = results[f]
            order = np.argsort(-res[:, 1])
            i36 = np.where(res[:, 0] == 36)[0]
            if len(i36):
                v36 = res[i36[0], 1]
                other = res[res[:, 0] != 36, 1]
                rank = 1 + int((res[:, 1] > v36).sum())
                first += rank == 1
                tail = "offset 36: %.3f, rank %d, %+.1f sd" % (v36, rank, (v36 - other.max()) / res[:, 1].std())
            else:
                tail = "offset 36 not searched"
            r0, r1 = search_rows(R[f], rows)
            print("  frame %4d (noise phase %2d), rows %3d-%3d, SD %.2f: best %4d at %.3f, next %.3f, median %.3f; %s" % (
                f, (f + 36) % 32, r0, r1, R[f][r0:r1].std(), res[order[0], 0], res[order[0], 1], res[order[1], 1],
                np.median(res[:, 1]), tail))
        print("offset 36 is the best of %d offsets in %d of %d frames" % (b - a, first, len(frames)))
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        if len(frames) == 1:
            np.savetxt(args.out, results[frames[0]], delimiter=",", fmt=["%d", "%.5f", "%d", "%d"],
                       header="offset,ncc,dx,dy", comments="")
        else:
            rows = np.vstack([np.column_stack([np.full(len(results[f]), f), results[f]]) for f in frames])
            np.savetxt(args.out, rows, delimiter=",", fmt=["%d", "%d", "%.5f", "%d", "%d"],
                       header="frame,offset,ncc,dx,dy", comments="")


def scan(args, R):
    r0, r1, rad, off = 20, 330, 2, args.offset
    fit = tuple(frame_list(args.fit))
    controls = (off - 1, off + 1, off - 32, off + 32, off + 64)

    def X(F, seed=0, xs=0.0, ys=0.0):
        Q, m = predicted(F, seed, (r0, r1), sigma=args.sigma, x_shift=xs, y_shift=ys)
        A = np.stack([Q[c, m + dy:m + dy + (r1 - r0), m + dx:m + dx + CROP[2]].ravel() for c in range(3)
                      for dy in range(-rad, rad + 1) for dx in range(-rad, rad + 1)], 1).astype(np.float64)
        return A - A.mean(0)

    def y(f):
        t = R[f][r0:r1].astype(np.float64).ravel()
        return t - t.mean()
    A = np.vstack([X(f + off) for f in fit])
    b = np.concatenate([y(f) for f in fit])
    coef = np.linalg.lstsq(A, b, rcond=None)[0]
    print("filter fitted on frames %s at offset %d: NCC %.3f (%d coefficients)" % (fit, off, ncc(A @ coef, b), len(coef)))
    rows = []
    fit_phases = {(f + off) % 32 for f in fit}
    test = sorted(k for k in R if k % args.step == 0 and (k + off) % 32 not in fit_phases)
    print("held-out frames: every %d-th of 0-%d, %d frames, %d noise phases (fit phase %s left out)" % (
        args.step, LAST, len(test), len({(k + off) % 32 for k in test}), sorted(fit_phases)))
    for f in test:
        rows.append([f] + [ncc(X(f + o) @ coef, y(f)) for o in (off,) + controls])
    rows = np.array(rows)
    hi = rows[:, 2:].max(1)
    print("held-out frames: %d; offset %d above all five controls %s in %d; median %.3f (min %.3f, max %.3f)" % (
        len(rows), off, controls, (rows[:, 1] > hi).sum(), np.median(rows[:, 1]), rows[:, 1].min(), rows[:, 1].max()))
    for k, c in enumerate(controls):
        print("  control offset %4d: median %.3f, max %.3f" % (c, np.median(rows[:, 2 + k]), rows[:, 2 + k].max()))
    fs = [f for f in (578, 960, 1300) if f in R]
    print("Random Seed (seed XOR frame index), mean NCC over frames %s:" % fs,
          "  ".join("%d:%.3f" % (sd, np.mean([ncc(X(f + off, seed=sd) @ coef, y(f)) for f in fs]))
                    for sd in (0, 1, 2, 3, 7, 16, 32, 64, 99)))
    for axis in ("x", "y"):
        print("layer shift in %s (grain px):" % axis, "  ".join(
            "%+d:%.3f" % (s, np.mean([ncc(X(f + off, xs=s if axis == "x" else 0, ys=s if axis == "y" else 0) @ coef, y(f))
                                      for f in fs])) for s in (-64, -16, -6, -3, 0, 3, 6, 16, 64)))
    print("frames 1193-1198 with the layer moved by 0 | -240 | +240 grain px (= 0, +160, -160 video px):")
    for f in range(1193, 1199):
        print("  frame %d: %+.3f | %+.3f | %+.3f" % (f, *[ncc(X(f + off, xs=s) @ coef, y(f)) for s in (0, -240, 240)]))
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        np.savetxt(args.out, rows, delimiter=",", fmt="%.5f", comments="",
                   header="frame,offset%d,%s" % (off, ",".join("offset%d" % c for c in controls)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--video", default=os.path.join(VIDEOS, "drone.mp4"))
    ap.add_argument("--out", default="")
    sub = ap.add_subparsers(dest="mode", required=True)
    ap.add_argument("--plane", choices=("Cb", "Cr", "Y"), default="Cb",
                    help="the plane that is measured (Y: luma reduced 2 x 2 to the grid of Cb)")
    ap.add_argument("--band", default="0.6:2.5", help="band-pass: Gaussian a minus Gaussian b, in Cb px (a = 0: no blur)")
    ap.add_argument("--grain-px", type=int, default=3,
                    help="grain px for each Cb px: 3 = the layer shown at 2/3 (default), 2 = at 100 %%, 4 = at 1/2")
    s1 = sub.add_parser("search")
    s1.add_argument("--frame", default="994", help="a frame of 0-1488, or several separated by commas")
    s1.add_argument("--workers", type=int, default=1, help="worker processes for several frames")
    s1.add_argument("--rows", default="100:200",
                    help="the crop rows that the search reads (of 0-350): a:b, or auto (the 100 rows with the "
                         "smallest residual: the emptiest sky)")
    s1.add_argument("--offsets", default="0:2048")
    s1.add_argument("--sigma", type=float, default=1.2, help="blur of the predicted grain, grain px")
    s2 = sub.add_parser("scan")
    s2.add_argument("--offset", type=int, default=36, help="the offset that the filter is fitted at and scored at")
    s2.add_argument("--fit", default="994,1026", help="the frames that the filter is fitted on")
    s2.add_argument("--step", type=int, default=7)
    s2.add_argument("--sigma", type=float, default=0.8, help="blur of the predicted grain, grain px")
    args = ap.parse_args()
    global PLANE, BAND, GRAIN_PX
    PLANE = args.plane
    BAND = tuple(float(v) for v in args.band.split(":"))
    GRAIN_PX = args.grain_px
    check_file(args.video)
    if (PLANE, BAND, GRAIN_PX) != ("Cb", (0.6, 2.5), 3):
        print("plane %s, band Gaussian %g - Gaussian %g Cb px, %d grain px for each Cb px (the defaults are Cb, "
              "0.6 - 2.5 and 3)" % (PLANE, *BAND, GRAIN_PX))
    if args.mode == "search":
        frames = frame_list(args.frame)
        if not all(0 <= f <= LAST for f in frames):
            sys.exit("search frames must be in 0-%d" % LAST)
        if args.workers > 1 and len(frames) > 1:
            cv2.setNumThreads(1)    # before any OpenCV work: OpenCV's own threads can stall forked workers
        R = residuals(args.video, set(frames))
        search(args, R)
    else:
        keep = ({f for f in range(0, LAST + 1, args.step)} | set(frame_list(args.fit)) | {578, 960, 1300} |
                set(range(1193, 1199)))
        R = residuals(args.video, keep)
        scan(args, R)


if __name__ == "__main__":
    main()
