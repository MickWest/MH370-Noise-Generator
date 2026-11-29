"""Run the drone grain test of this repository on any other video: a control that anyone can repeat.

The drone test (tools/drone_test.py, "search") takes one frame, predicts the grain of the generator with Random
Seed 0 for each of 2,048 frame offsets, fits three weights for each offset (and a shift of up to 1 px) so that
every offset has the same freedom, and prints the best match (NCC, a correlation). On the drone video, frame 994:
offset 36 at 0.123, and the best other offset at 0.031 (docs/EXPECTED.md).

This tool runs that test, unchanged, on another video. The video is first scaled to 1280x720, the size of the
drone video, and encoded again (H.264, CRF 12), so that the crop, the band and the geometry of the test are the
same. If the test found a "match" in any video, the match in the drone video would mean nothing. On a video whose
grain did not come from that generator, no offset stands out: the best is a chance value, about 0.02 to 0.04, and
the next best is nearly equal. The drone video itself, passed through the same scaling and encoding
(give videos/drone.mp4 as VIDEO), keeps its match: offset 36 at 0.116, next best 0.034.

  python3 tools/test_other_video.py --drone                 # the check: the drone video as it is, frame 994
  python3 tools/test_other_video.py videos/drone.mp4        # the check through the scaling and encoding
  python3 tools/test_other_video.py VIDEO --frame 994       # any other video

Our results on 21 other videos are in data/other_videos.tsv (docs/RESPONSES.md). About 5 minutes for each frame.
Needs FFmpeg, and the same Python packages as the other tools.
"""
import os
import sys
import io
import argparse
import tempfile
import contextlib
import subprocess
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drone_test as dt  # noqa: E402
from common import VIDEOS  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", nargs="?")
    ap.add_argument("--drone", action="store_true", help="the check: videos/drone.mp4 as it is, frame 994")
    ap.add_argument("--frame", type=int, default=994, help="the frame to test (it must be in the first %d frames)" % (dt.LAST + 1))
    ap.add_argument("--out", help="also save the scores of all 2,048 offsets here (CSV)")
    a = ap.parse_args()
    if not a.drone and not a.video:
        ap.error("give a video, or --drone")
    video = os.path.join(VIDEOS, "drone.mp4") if a.drone else a.video
    frame = 994 if a.drone else a.frame
    with tempfile.TemporaryDirectory() as tmp:
        src = video
        if not a.drone:                                         # the same size as the drone video
            src = os.path.join(tmp, "scaled.mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-nostdin", "-i", video, "-frames:v", str(dt.LAST + 1),
                            "-vf", "scale=1280:720,format=yuv420p", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast",
                            "-an", src], check=True)
        R = dt.residuals(src, {frame})
        if frame not in R:
            sys.exit("frame %d is not in the first %d frames of this video: give --frame" % (frame, dt.LAST + 1))
        out = a.out or os.path.join(tmp, "offsets.csv")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            dt.search(argparse.Namespace(frame=frame, offsets="0:2048", sigma=1.2, out=out), R)
        res = np.loadtxt(out, delimiter=",", skiprows=1)
    o = np.argsort(-res[:, 1])
    print(buf.getvalue().rstrip())
    print("%s, frame %d: best offset %d at NCC %.3f; next best %.3f; median of all 2,048 offsets %.3f" % (
        os.path.basename(video), frame, res[o[0], 0], res[o[0], 1], res[o[1], 1], np.median(res[:, 1])))
    print("(the drone video, frame 994: offset 36 at 0.123, next best 0.031; through the scaling and encoding: 0.116 and 0.034)")


if __name__ == "__main__":
    main()
