"""What the drone video holds after frame 1488, and whose grain it carries there.

The tests of this repository use drone frames 0-1488 only (docs/METHOD.md). This tool checks what the frames after
1488 are, and why Add Grain's noise for their own frame numbers does not fit them. Each check compares a frame after
1488 with a frame of the first part (its "source frame") and with the source frame's neighbors. Neighbor frames share
the scene but not the grain, so only the grain can make one of them stand out. The grain is measured as the fine
detail of the blue channel: a blur of 1.5 pixels minus a blur of 12 pixels, both made larger by the enlargement.

  1. Black frames: the frames in which every pixel of the picture has luma 0.
  2. The slow replays: in frames 2369-2583 and 2612-3131 the picture changes only every 5 or 20 frames. Each held
     picture is compared with its stated source frame (1242-1288) and with the source frames one before and one after.
  3. The 1.36 x replay: frames 1510, 1530, 1550, 1580 and 1610 (of 1506-1628) against frames of the first part
     enlarged 1.36 times: the 8 source frames within 4 frames of 399 + 0.4 x (frame - 1506), a replay at 0.4 times
     the speed.
  4. The close-ups: frames 1660, 1700, 1800, 2000, 2300 and 2360 (of 1646-2368). The tool finds the place of each
     close-up in frames 0-1488 with the picture made 6 times smaller, and then compares the close-up with that
     source frame and the 3 frames on each side, enlarged 6 times. (Frame 2200 is left out: its picture is too
     plain to place.)

  python3 tools/replays.py                  # the drone video in videos/ (about a minute)
"""
import argparse
import os
import subprocess
import sys
import time

import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import VIDEOS, check_file, decode_gray, dog, ncc  # noqa: E402

W, H = 1280, 720
X0, X1 = 160, 1120            # the 960 x 720 picture inside the frame
N, LAST = 3282, 1488
BLACK = [(1489, 1505), (2584, 2611), (3132, 3281)]
SLOW = [(2369, 2583, 5, 1242), (2612, 3131, 20, 1263)]  # first, last, frames per picture, first source frame
ENLARGED_FRAMES, SCALE = [1510, 1530, 1550, 1580, 1610], 1.36
CLOSEUPS, ZOOM = [1660, 1700, 1800, 2000, 2300, 2360], 6


def scan(path, templates):
    """One pass over the video: the largest luma inside the picture and the mean absolute change from the frame
    before, for every frame; and for each template, the frame of 0-LAST where it matches best, and where."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-fps_mode", "passthrough", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    top, change, prev, i = [], [], None, 0
    best = {k: (-2.0, None, None) for k in templates}
    try:
        while True:
            buf = p.stdout.read(W * H)
            if len(buf) < W * H:
                break
            y = np.frombuffer(buf, np.uint8).reshape(H, W)[:, X0:X1].astype(np.float32)
            top.append(float(y.max()))
            change.append(float(np.abs(y - prev).mean()) if prev is not None else np.nan)
            if i <= LAST:
                for k, T in templates.items():
                    _, mx, _, loc = cv2.minMaxLoc(cv2.matchTemplate(y.copy(), T.copy(), cv2.TM_CCOEFF_NORMED))
                    if mx > best[k][0]:
                        best[k] = (mx, i, loc)
            prev, i = y, i + 1
    finally:
        p.stdout.close()
        p.wait()
    return np.array(top), np.array(change), best


def decode_blue(path, frames):
    """The blue channel (RGB, as FFmpeg converts it) of the given frame numbers."""
    sel = "+".join("eq(n\\,%d)" % f for f in frames)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "select=" + sel, "-fps_mode", "passthrough",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    if len(a) != len(set(frames)):
        sys.exit("decoded %d frames, asked for %d" % (len(a), len(set(frames))))
    return {f: a[k, :, :, 2].astype(np.float32) for k, f in enumerate(sorted(set(frames)))}


def runs(mask):
    out, start = [], None
    for i, m in enumerate(list(mask) + [False]):
        if m and start is None:
            start = i
        if not m and start is not None:
            out.append((start, i - 1))
            start = None
    return out


def inner(b):
    return b[40:-40, X0 + 40:X1 - 40]


def report(label, scores):
    """scores: {source frame: NCC}. The best one must be the stated one and stand out from the others."""
    best = max(scores, key=scores.get)
    others = [v for s, v in scores.items() if s != best]
    print("   %s: best source frame %d, NCC %.3f; the other %d source frames %d-%d: %.3f to %.3f" %
          (label, best, scores[best], len(others), min(scores), max(scores), min(others), max(others)))
    return best, scores[best] > max(others) + 0.05


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", nargs="?", default=os.path.join(VIDEOS, "drone.mp4"))
    a = ap.parse_args()
    t0 = time.time()
    check_file(a.video)
    ok = True

    small = decode_gray(a.video, CLOSEUPS, crop=(X0, 0, X1 - X0, H))
    templates = {f: np.ascontiguousarray(cv2.resize(small[f], ((X1 - X0) // ZOOM, H // ZOOM),
                                                    interpolation=cv2.INTER_AREA)[2:-2, 2:-2]) for f in CLOSEUPS}
    top, change, place = scan(a.video, templates)
    if len(top) != N:
        sys.exit("decoded %d frames, expected %d" % (len(top), N))

    print("\n1. Black frames (luma 0 in every pixel of the picture)")
    found = runs(top == 0)
    print("   found:  " + ", ".join("%d-%d" % r for r in found) + "  (%d frames)" % sum(b - a_ + 1 for a_, b in found))
    print("   stated: " + ", ".join("%d-%d" % r for r in BLACK))
    print("   the darkest of the other frames: its brightest pixel has luma %.0f" % top[top > 0].min())
    ok &= found == BLACK

    print("\n2. Slow replays (each picture held, at its own size)")
    for first, last, hold, src0 in SLOW:
        n_pic = (last - first + 1) // hold
        inside = [change[first + k * hold + j] for k in range(n_pic) for j in range(1, hold)]
        steps = [change[first + k * hold] for k in range(1, n_pic)]
        print("   frames %d-%d: %d pictures, %d frames each; change from the frame before, mean absolute luma: "
              "inside a hold at most %.2f, at a new picture at least %.2f" %
              (first, last, n_pic, hold, max(inside), min(steps)))
        ok &= max(inside) < min(steps)
        firsts = [first + k * hold for k in range(n_pic)]
        srcs = [src0 + k for k in range(n_pic)]
        B = decode_blue(a.video, firsts + list(range(src0 - 1, src0 + n_pic + 1)))
        band = {f: inner(dog(b, 1.5, 12)) for f, b in B.items()}
        right = [ncc(band[f], band[s]) for f, s in zip(firsts, srcs)]
        wrong = [ncc(band[f], band[s + d]) for f, s in zip(firsts, srcs) for d in (-1, 1)]
        print("   fine detail of each held picture against its stated source frame %d-%d: NCC %.3f to %.3f "
              "(median %.3f); against the source frames one before and one after: %.3f to %.3f" %
              (srcs[0], srcs[-1], min(right), max(right), float(np.median(right)), min(wrong), max(wrong)))
        ok &= min(right) > max(wrong)

    print("\n3. The 1.36 x replay: replay frames against source frames enlarged %.2f times" % SCALE)
    srcs = list(range(396, 453))
    B = decode_blue(a.video, ENLARGED_FRAMES + srcs)
    M = np.float32([[SCALE, 0, 0], [0, SCALE, 0]])
    big = {s: dog(cv2.warpAffine(B[s], M, (int(W * SCALE) + 2, int(H * SCALE) + 2), flags=cv2.INTER_LINEAR), 2, 12)
           for s in srcs}
    for f in ENLARGED_FRAMES:
        T = np.ascontiguousarray(dog(B[f], 2, 12)[160:560, 360:920])
        pred = 399 + (f - 1506) * 0.4
        scores = {s: float(cv2.matchTemplate(big[s].copy(), T.copy(), cv2.TM_CCOEFF_NORMED).max())
                  for s in srcs if abs(s - pred) <= 4}
        ok &= report("replay frame %d" % f, scores)[1]

    print("\n4. The close-ups: each one against frames 0-%d made %d times smaller (the scene), then against its "
          "source frame and 3 frames on each side, enlarged %d times (the grain)" % (LAST, ZOOM, ZOOM))
    B = decode_blue(a.video, CLOSEUPS + [place[f][1] + d for f in CLOSEUPS for d in range(-3, 4)])
    for f in CLOSEUPS:
        mx, s0, (x, y) = place[f]
        print("   close-up %d: the scene matches frame %d best (NCC %.3f), at x %d, y %d of the picture" %
              (f, s0, mx, x - 2, y - 2))
        cb = np.ascontiguousarray(dog(B[f][:, X0:X1], 9, 72)[60:-60, 60:-60])
        scores = {}
        for s in range(s0 - 3, s0 + 4):
            x0, y0 = max(X0 + x - 2 - 8, 0), max(y - 2 - 8, 0)
            region = B[s][y0:y0 + H // ZOOM + 16, x0:x0 + (X1 - X0) // ZOOM + 16]
            bb = dog(cv2.resize(region, None, fx=ZOOM, fy=ZOOM, interpolation=cv2.INTER_LINEAR), 9, 72)
            scores[s] = float(cv2.matchTemplate(np.ascontiguousarray(bb), cb.copy(), cv2.TM_CCOEFF_NORMED).max())
        best, good = report("   its grain", scores)
        ok &= good and best == s0

    print("\n%s (%.0f s)" % ("PASS: the frames after 1488 are as stated" if ok else "FAIL: see above",
                             time.time() - t0))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
