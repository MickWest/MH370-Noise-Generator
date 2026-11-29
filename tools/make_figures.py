"""Make the explanation figures in docs/figures/ (needs matplotlib: python3 -m pip install matplotlib).

  python3 tools/make_figures.py --search out/drone_search.csv --outdir docs/figures      # about 4 minutes

  strips.png      how the grain repeats: the strip order of one noise picture in successive blocks of 32 frames
  offsets.png     all 2,048 frame offsets tried on drone frame 994 (needs the CSV of drone_test.py search)
  grain.png       measured grain beside the generator's prediction and a control, for held-out drone frame 960
  paste.png       frames 1132 and 1083, and the map of whose grain frame 1083 holds
  shared.png      satellite picture 132 and drone frame 97: the same random numbers (frame index 133) in both videos
"""
import os
import sys
import argparse
import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import addgrain_noise as gen  # noqa: E402
import drone_test as D  # noqa: E402
import paste_check as P  # noqa: E402
import satellite_test as S  # noqa: E402
from common import VIDEOS, decode_gray, dog, grain_rgb, load_filter, ncc  # noqa: E402

os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.environ.get("TMPDIR", "/tmp"), "mpl"))
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

S_T_REF, S_G_REF, S_SV = 2074, 13, 2.05          # satellite geometry of the search (offset, reference picture, scale)
SMOOTH = float(os.environ.get("GRAIN_SMOOTH", "3.5"))   # display smoothing of grain.png, Cb px
BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#dddddd"
CMAP = LinearSegmentedColormap.from_list("div", [BLUE, "#f3f3f3", ORANGE])
plt.rcParams.update({"font.size": 11, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})


def strips(path):
    n = 16
    rows = [(0, "one block of 32 frames: one of the 32 noise pictures, its strips in order"),
            (1, "the same noise picture 32 frames later: strip c now holds strip c XOR 1"),
            (2, "64 frames later: strip c holds strip c XOR 2"),
            (3, "96 frames later: strip c holds strip c XOR 3")]
    ramp = plt.get_cmap("Blues")(np.linspace(0.25, 0.95, n))
    fig, ax = plt.subplots(figsize=(10, 4.4), layout="constrained")
    for r, (u, label) in enumerate(rows):
        y = (len(rows) - 1 - r) * 1.35
        for c in range(n):
            src = c ^ u
            ax.add_patch(plt.Rectangle((c, y), 0.92, 0.9, color=ramp[src], lw=0))
            ax.text(c + 0.46, y + 0.45, str(src), ha="center", va="center", fontsize=9,
                    color="white" if src > 7 else INK)
        ax.text(0, y + 1.0, label, fontsize=10.5, color=INK, va="bottom")
    ax.set_xlim(-0.2, n + 0.2)
    ax.set_ylim(-1.3, len(rows) * 1.35 + 0.2)
    ax.axis("off")
    fig.suptitle("How the grain repeats: the same 32 noise pictures, with their 32-pixel strips in a new order",
                 fontsize=12.5, color=INK, x=0.02, ha="left")
    ax.text(0, -0.55, "16 strips shown. The number says which strip of the first block it holds. The new order "
            "follows the frame number\n(XOR with the number of the block). Camera noise is new random noise in every "
            "frame and never comes back like this.", fontsize=9.5, color=INK2, va="top")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def offsets(csv, path):
    d = np.genfromtxt(csv, delimiter=",", names=True)
    o, v = d["offset"].astype(int), d["ncc"]
    best = int(o[np.argmax(v)])
    others = v[o != best]
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.vlines(o[o != best], 0, others, color="#9a9a9a", lw=0.6)
    ax.vlines([best], 0, [v.max()], color=BLUE, lw=2)
    ax.plot([best], [v.max()], "o", color=BLUE, ms=8)
    ax.annotate("video frame + %d: %.3f" % (best, v.max()), (best, v.max()), xytext=(best + 60, v.max() - 0.004),
                color=INK, fontsize=11, va="center")
    ax.axhline(others.max(), color=INK2, lw=0.8, ls="--")
    ax.text(1100, others.max() + 0.004, "best of the other 2,047: %.3f; median %.3f" % (others.max(), np.median(others)),
            color=INK2, fontsize=10)
    ax.set_xlim(-20, 2068)
    ax.set_ylim(0, v.max() * 1.18)
    ax.set_xlabel("frame offset tried (After Effects frame number minus video frame number)")
    ax.set_ylabel("match with the measured grain (NCC)")
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_title("Drone frame 994: all 2,048 frame offsets of the generator tried, one fits", loc="left", fontsize=12.5,
                 color=INK)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def raw_on_grid(F, seed, sigma=0.8, k=3):
    x, y, cw, ch = D.CROP
    m = 8
    X0, X1, Y0, Y1 = x - m, x + cw + m, y - m, y + ch + m
    gx0 = int(np.floor(X0 * k / 32.0)) * 32
    gx1 = int(np.ceil(X1 * k / 32.0)) * 32
    raw = gen.raw_noise(F, seed, gx0, Y0 * k, gx1 - gx0, (Y1 - Y0) * k, 3).astype(np.float32)
    raw = raw[:, X0 * k - gx0:X0 * k - gx0 + (X1 - X0) * k]
    return np.stack([cv2.resize(cv2.GaussianBlur(raw[..., c], (0, 0), sigma), (X1 - X0, Y1 - Y0),
                                interpolation=cv2.INTER_AREA) for c in range(3)]), m


def grain(video, R, K, path, f=960):
    def pred(seed):
        U, m = raw_on_grid(f + P.OFFSET, seed)
        return P.band(sum(cv2.filter2D(U[c], -1, K[c], borderType=cv2.BORDER_CONSTANT) for c in range(3)), m)
    meas, p0, p8 = R[f], pred(0), pred(8)
    valid = meas != 0
    y0, x0, h, w = 110, 150, 120, 180
    sl = (slice(y0, y0 + h), slice(x0, x0 + w))
    sm = lambda a: cv2.GaussianBlur(a.astype(np.float32), (0, 0), SMOOTH)
    z = lambda a: (a - a.mean()) / a.std()
    panels = [("MEASURED in the 2014 video\n ", meas, ORANGE),
              ("PREDICTED by the generator\n(Random Seed 0, frame + 36)", p0, BLUE),
              ("CONTROL: other random numbers\n(Random Seed 8)", p8, INK2)]
    fig, axs = plt.subplots(1, 3, figsize=(12, 4.3), layout="constrained")
    for ax, (title, img, col) in zip(axs, panels):
        a = z(sm(img)[sl])
        ax.imshow(a, cmap=CMAP, vmin=-2.6, vmax=2.6, interpolation="bicubic")
        r = "\n " if img is meas else "\nmatch %.3f here; %.3f over the frame" % (
            ncc(sm(meas)[sl], sm(img)[sl]), ncc(meas[valid], img[valid]))
        ax.set_title(title + r, fontsize=10.5, color=col, loc="left")
        ax.set_xticks([])
        ax.set_yticks([])
    fig.suptitle("Drone frame %d (no fit used it): the generator's grain is the grain in the video" % f,
                 fontsize=12.5, color=INK, x=0.01, ha="left")
    fig.supxlabel("The color grain of one part of the frame (Cb channel), scene removed, all three smoothed alike "
                  "(%.1f px) so that the eye can compare them.\n'Here': this part; 'over the frame': the whole "
                  "picture, unsmoothed. The control is the same computation with other random numbers." % SMOOTH,
                  fontsize=9.5, color=INK2, x=0.01, ha="left")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def paste(video, R, K, path):
    M = P.crop_matrix(P.T)
    valid = (R[1083] != 0).astype(np.float32)
    u_own, m = P.filtered(1083 + P.OFFSET, K)
    u_src, _ = P.filtered(1132 + P.OFFSET, K)
    h, w = u_src.shape
    own = P.band(u_own, m)
    pasted = P.band(cv2.warpAffine(u_src, M, (w, h), flags=cv2.INTER_LINEAR), m)
    lo_own = P.local_ncc(R[1083], own, valid)
    lo_cross = P.local_ncc(R[1083], pasted, valid)
    x, y, cw, ch = D.CROP
    Y = decode_gray(video, [1083, 1132])
    pic = {f: Y[f][2 * y:2 * (y + ch), 2 * x:2 * (x + cw)] for f in Y}
    base = cv2.resize(Y[1083], (640, 360), interpolation=cv2.INTER_AREA)[y:y + ch, x:x + cw] / 255.0
    img = np.dstack([base] * 3) * 0.45
    ow = np.clip((lo_own - 0.15) / 0.5, 0, 1)[..., None]
    cr = np.clip((lo_cross - 0.15) / 0.5, 0, 1)[..., None]
    b = np.array([0x25, 0x7d, 0xe0]) / 255.0
    o = np.array([0xf4, 0x72, 0x30]) / 255.0
    img = np.clip(img * (1 - 0.75 * np.maximum(ow, cr)) + 0.75 * (ow * b + cr * o), 0, 1)
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.0), layout="constrained")
    axs[0].imshow(pic[1132], cmap="gray")
    axs[0].set_title("Frame 1132 (00:47)", loc="left", fontsize=11, color=INK)
    axs[1].imshow(pic[1083], cmap="gray")
    axs[1].set_title("Frame 1083 (00:45): the same airliner, 0.86x", loc="left", fontsize=11, color=INK)
    axs[2].imshow(img, interpolation="bicubic")
    axs[2].set_title("Frame 1083: whose grain is where?", loc="left", fontsize=11, color=INK)
    axs[2].legend(handles=[Patch(color=o, label="frame 1132's grain, shrunk with the airliner"),
                           Patch(color=b, label="frame 1083's own grain")],
                  loc="lower left", fontsize=9, framealpha=0.85)
    for a in axs:
        a.set_xticks([])
        a.set_yticks([])
    fig.suptitle("The airliner at 00:45 is a copy of the one at 00:47, pasted in with the grain around it",
                 fontsize=12.5, color=INK, x=0.01, ha="left")
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)


def shared(R, K, path, drone_video, sat_video, g=132, f=97, n_index=2048):
    """Satellite picture g and drone frame f = g - 35 have the same frame index F = g + 1 = f + 36, and both show layer
    columns 27-31 of the grain layer (the satellite strips -5 to -1) in overlapping rows. Each video's measured grain in
    that region is scored against the generator for every frame index from 0 to n_index - 1, at ONE fixed geometry for
    all indices: the drone's from the tests; the satellite's from the tests, moved by a shift that is fitted on the
    neighbor pictures g - 1 and g + 1 (other random numbers), not on picture g."""
    S.XS = 2
    tr, filt = S.track(), load_filter()
    F = g + 1
    LX0, LX1 = (27 - 8) * 32, (32 - 8) * 32                     # layer columns 27-31: layer x 608-767
    GX0, GW = LX0 - 64, LX1 - LX0 + 128                         # the generator block: layer x 544-831
    pitch = S.STRIPE * S.XS / 32.0                              # satellite 2D px per layer px across
    rs = np.arange(40, 680)                                     # satellite picture rows used
    SM = (40, 20)                                               # margins (columns, rows) for the band-pass

    def tt(gg):
        return S_T_REF - int(round(tr[gg][1] - tr[S_G_REF][1]))

    def to_sx(lx, gg, dx):
        return S.XS * (tr[gg][0] + S.S0) + (lx - 768 + 0.5) * pitch - 0.5 + dx

    def to_lx(X, gg, dx):
        return 768 + (X - dx - S.XS * (tr[gg][0] + S.S0) + 0.5) / pitch - 0.5

    def to_sr(ly, gg, dy):
        return (ly + 256 + 0.5) * S_SV - 0.5 - tt(gg) + 30 + dy

    def to_ly(r, gg, dy):
        return (tt(gg) + r - dy - 30 + 0.5) / S_SV - 0.5 - 256

    def sat_cols(gg):
        return np.arange(int(np.ceil(to_sx(LX0, gg, 0))), int(np.floor(to_sx(LX1, gg, 0))))

    def block(index, gy0, h):
        raw = gen.raw_noise(index, 0, GX0, gy0, GW, h, 3).astype(np.float32)
        rgb = grain_rgb(raw, filt)
        return raw, rgb, 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

    def sat_pred(lum, gy0, gg, dx, dy):
        xs_ = sat_cols(gg)
        X = np.arange(xs_[0] - SM[0], xs_[-1] + 1 + SM[0], dtype=np.float64)
        Yr = np.arange(rs[0] - SM[1], rs[-1] + 1 + SM[1], dtype=np.float64)
        mx, my = np.meshgrid((to_lx(X, gg, dx) - GX0).astype(np.float32), (to_ly(Yr, gg, dy) - gy0).astype(np.float32))
        full = S.bp(cv2.remap(lum, mx, my, cv2.INTER_LINEAR))
        return full, full[SM[1]:-SM[1], SM[0]:-SM[0]]

    def rows_for(gg, dys):
        lo = min(to_ly(rs[0] - SM[1], gg, d) for d in dys)
        hi = max(to_ly(rs[-1] + SM[1], gg, d) for d in dys)
        return int(np.floor(lo)) - 8, int(np.ceil(hi)) + 8

    def sat_meas(gg):
        M = S.hold_residual(sat_video, gg)[np.ix_(rs, sat_cols(gg))]
        return M, np.broadcast_to((np.abs(rs - tr[gg][1]) > 70)[:, None], M.shape)

    # 1. the satellite shift, fitted on the neighbor pictures with their own indices
    DX, DY = range(-4, 9), range(-9, 4)
    fit = {}
    for gg in (g - 1, g + 1):
        gy0, gy1 = rows_for(gg, DY)
        lum = block(gg + 1, gy0, gy1 - gy0)[2]
        M, kp = sat_meas(gg)
        for dx_ in DX:
            for dy_ in DY:
                fit[dx_, dy_] = fit.get((dx_, dy_), 0.0) + ncc(M[kp], sat_pred(lum, gy0, gg, dx_, dy_)[1][kp]) / 2
    dx, dy = max(fit, key=fit.get)
    if dx in (DX[0], DX[-1]) or dy in (DY[0], DY[-1]):
        print("shared.png: WARNING: the fitted satellite shift (%d, %d) is at the edge of the search" % (dx, dy))

    # 2. the measured regions of picture g and frame f
    xa, ya = tr[g]
    xs = sat_cols(g)
    ms, keep_s = sat_meas(g)
    ly0, ly1 = to_ly(rs[0], g, dy), to_ly(rs[-1], g, dy)
    cx, cy, cw, ch = D.CROP
    dcols = np.arange(int(np.ceil(LX0 / 3 - cx)), int(np.floor(LX1 / 3 - cx)))
    drows = np.arange(max(int(np.ceil(ly0 / 3 - cy)), 0), min(int(np.floor(ly1 / 3 - cy)) + 1, ch))
    md = R[f][np.ix_(drows, dcols)]
    keep_d = md != 0
    m = 12                                                       # Cb px of margin for the filters
    X0, X1 = cx + dcols[0] - m, cx + dcols[-1] + 1 + m           # full Cb plane coordinates
    Y0, Y1 = cy + drows[0] - m, cy + drows[-1] + 1 + m
    sy0, sy1 = rows_for(g, [dy])
    gy0, gy1 = min(Y0 * 3, sy0), max(Y1 * 3, sy1)

    def predict(index):
        raw, rgb, lum = block(index, gy0, gy1 - gy0)
        a_, b_ = X0 * 3 - GX0, Y0 * 3 - gy0                     # drone: as paste_check.raw_on_grid and filtered
        sub = raw[b_:b_ + (Y1 - Y0) * 3, a_:a_ + (X1 - X0) * 3]
        U = [cv2.resize(cv2.GaussianBlur(np.ascontiguousarray(sub[..., c]), (0, 0), 0.8), (X1 - X0, Y1 - Y0),
                        interpolation=cv2.INTER_AREA) for c in range(3)]
        pd = dog(sum(cv2.filter2D(U[c], -1, K[c], borderType=cv2.BORDER_CONSTANT) for c in range(3)), *D.BAND)
        return (rgb, pd[m:-m, m:-m]) + sat_pred(lum, gy0, g, dx, dy)

    # 3. every frame index, at that one geometry
    nd, ns = np.zeros(n_index), np.zeros(n_index)
    for i in range(n_index):
        _, pd, _, ps = predict(i)
        nd[i], ns[i] = ncc(md[keep_d], pd[keep_d]), ncc(ms[keep_s], ps[keep_s])
        if i % 512 == 511:
            print("shared.png: %d of %d frame indices scored" % (i + 1, n_index), flush=True)
    rgb, pd, ps_full, ps = predict(F)

    # 4. a check, not a test: the two measured grains laid directly over each other on the drone's Cb grid
    jj = cx + np.arange(dcols[0] - m, dcols[-1] + 1 + m)
    ii = cy + np.arange(drows[0] - m, drows[-1] + 1 + m)
    lxx, lyy = np.meshgrid(3 * jj + 1.0, 3 * ii + 1.0)

    def on_cb(img, ox=0.0, oy=0.0):
        a_ = cv2.GaussianBlur(img.astype(np.float32), (0, 0), sigmaX=0.87 * pitch, sigmaY=0.87 * S_SV)
        out = cv2.remap(a_, (to_sx(lxx, g, dx) - ox).astype(np.float32), (to_sr(lyy, g, dy) - oy).astype(np.float32),
                        cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return dog(out, *D.BAND)[m:-m, m:-m]

    kd = keep_d & (np.abs(to_sr(lyy, g, dy)[m:-m, m:-m] - ya) > 70)
    res = S.hold_residual(sat_video, g)
    direct = ncc(on_cb(res)[kd], md[kd])
    direct_ctrl = ncc(on_cb(res)[kd], R[f - 1][np.ix_(drows, dcols)][kd])
    both_pred = ncc(on_cb(ps_full, xs[0] - SM[0], rs[0] - SM[1])[kd], pd[kd])

    # 5. the figure
    dfr = decode_gray(drone_video, [f])[f]
    sfr = decode_gray(sat_video, [4 * g])[4 * g]
    fig = plt.figure(figsize=(15, 16), layout="constrained")
    top, mid, bot = fig.subfigures(3, 1, height_ratios=[4.3, 6.3, 3.2])
    for ax, img, title in zip(top.subplots(1, 2), (dfr, sfr), (
            "Drone video, frame %d (0:%02d)" % (f, f // 24), "Satellite video, picture %d (2D copy, frame %d)" % (g, 4 * g))):
        ax.imshow(img, cmap="gray", vmin=0, vmax=255)
        ax.set_title(title, fontsize=11, color=INK, loc="left")
        ax.set_xticks([])
        ax.set_yticks([])
    a0, a1 = top.axes
    a0.add_patch(plt.Rectangle((LX0 * 2 / 3, ly0 * 2 / 3), (LX1 - LX0) * 2 / 3, (ly1 - ly0) * 2 / 3, fill=False,
                               ec=BLUE, lw=2))
    a1.add_patch(plt.Rectangle((xs[0], rs[0]), len(xs), len(rs), fill=False, ec=BLUE, lw=2))
    a1.add_patch(plt.Rectangle((xs[0], ya - 70), len(xs), 140, fc="#bdbdbd", ec="none", alpha=0.55))

    def show(ax, img, sig, title, mask=None, lines=()):
        z = cv2.GaussianBlur(np.where(np.isfinite(img), img, 0.0).astype(np.float32), (0, 0), sigmaX=sig[0], sigmaY=sig[1])
        ok = np.ones(z.shape, bool) if mask is None else mask
        z = (z - z[ok].mean()) / z[ok].std()
        cm = CMAP.copy()
        cm.set_bad("#bdbdbd")
        ax.imshow(np.where(ok, z, np.nan), cmap=cm, vmin=-2.4, vmax=2.4, interpolation="bicubic", aspect="auto")
        for v in lines:
            ax.axvline(v, color=INK2, lw=0.8, alpha=0.6)
        ax.set_title(title, fontsize=10, color=INK, loc="left")
        ax.set_xticks([])
        ax.set_yticks([])

    src = rgb[int(round(ly0)) - gy0:int(round(ly1)) - gy0, LX0 - GX0:LX1 - GX0]
    src = np.stack([cv2.GaussianBlur(np.ascontiguousarray(src[..., c]), (0, 0), 1.2) for c in range(3)], -1)
    src = np.clip(0.5 + (src - src.mean((0, 1))) / (5.0 * src.std((0, 1))), 0, 1)
    w = [md.shape[1] / md.shape[0]] * 2 + [src.shape[1] / src.shape[0]] + [ms.shape[1] / ms.shape[0]] * 2
    axs = mid.subplots(1, 5, gridspec_kw={"width_ratios": w})
    dl = [(LX0 + 32 * k) / 3 - cx - dcols[0] - 0.5 for k in range(1, 5)]
    sl = [to_sx(LX0 + 32 * k - 0.5, g, dx) - xs[0] for k in range(1, 5)]
    show(axs[0], md, (0.6, 0.6), "DRONE frame %d:\nmeasured grain" % f, keep_d, dl)
    show(axs[1], pd, (0.6, 0.6), "DRONE: the generator's\nprediction (NCC %.3f)" % nd[F], None, dl)
    axs[2].imshow(src, interpolation="bicubic", aspect="auto")
    for v in [32 * k - 0.5 for k in range(1, 5)]:
        axs[2].axvline(v, color="white", lw=0.8, alpha=0.8)
    axs[2].set_title("THE SHARED NUMBERS:\nindex %d, in color" % F, fontsize=10, color=INK, loc="left")
    axs[2].set_xticks([])
    axs[2].set_yticks([])
    show(axs[3], ps, (3.7, 3.1), "SATELLITE: the generator's\nprediction (NCC %.3f)" % ns[F], keep_s, sl)
    show(axs[4], ms, (3.7, 3.1), "SATELLITE picture %d:\nmeasured grain" % g, keep_s, sl)
    mid.suptitle("Inside the blue boxes: the same 160 x %d pixels of the grain layer (layer strips 27-31; thin lines: "
                 "strip edges). Center: the generator's numbers for frame index %d,\nas Add Grain colors them. The drone "
                 "test reads their color difference (the Cb plane), small and fixed to the frame; the satellite test "
                 "reads their brightness,\nstretched and moving with the airliner. Gray: the screen overlay (drone) and "
                 "the airliner (satellite), left out." % (round(ly1 - ly0), F),
                 fontsize=10, color=INK2, x=0.01, ha="left")
    for ax, sc, name in zip(bot.subplots(1, 2, sharey=True), (nd, ns), ("drone frame %d" % f, "satellite picture %d" % g)):
        other = np.delete(np.arange(n_index), F)
        k2 = other[np.argmax(sc[other])]
        ax.plot(np.arange(n_index), sc, color=INK2, lw=0.5)
        ax.plot([F], [sc[F]], "o", color=BLUE, ms=7)
        ax.annotate("index %d: %.3f" % (F, sc[F]), (F, sc[F]), xytext=(12, -4), textcoords="offset points", fontsize=10,
                    color=INK)
        ax.axhline(sc[k2], color=GRID, lw=1, ls="--")
        ax.text(n_index - 1, sc[k2], "best of the other %s: %.3f" % (format(n_index - 1, ","), sc[k2]), ha="right",
                va="bottom", fontsize=9, color=INK2)
        ax.set_title("%s, against every frame index" % name.capitalize(), fontsize=10.5, color=INK, loc="left")
        ax.set_xlabel("frame index of the generator")
        ax.set_xlim(0, n_index - 1)
    bot.axes[0].set_ylabel("NCC")
    bot.supxlabel("Each score: the region in the blue box against the generator's prediction for one frame index, all "
                  "indices at the same geometry. Drone: the geometry and the filter of the tests.\nSatellite: the "
                  "geometry of the tests moved %d px %s and %d px %s, fitted on pictures %d and %d (other random "
                  "numbers), not on picture %d." % (abs(dx), "right" if dx >= 0 else "left", abs(dy),
                                                    "down" if dy >= 0 else "up", g - 1, g + 1, g),
                  fontsize=9.5, color=INK2, x=0.01, ha="left")
    fig.suptitle("Two videos, one set of random numbers: drone frame %d and satellite picture %d both carry frame index "
                 "%d of Add Grain's generator (Random Seed 0)" % (f, g, F), fontsize=13, color=INK, x=0.01, ha="left")
    fig.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(fig)
    print("shared.png: satellite shift (%d, %d) from pictures %d and %d; index %d: drone %.3f (best of the others %.3f), "
          "satellite %.3f (best of the others %.3f); measured over measured %.3f (drone frame %d: %.3f), prediction "
          "over prediction %.3f" % (dx, dy, g - 1, g + 1, F, nd[F], np.delete(nd, F).max(), ns[F],
                                    np.delete(ns, F).max(), direct, f - 1, direct_ctrl, both_pred))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", default=os.path.join(VIDEOS, "drone.mp4"))
    ap.add_argument("--search", default="", help="CSV of drone_test.py search (for offsets.png)")
    ap.add_argument("--sat-video", default=os.path.join(VIDEOS, "satellite_2d.mp4"))
    ap.add_argument("--outdir", default=os.path.join("out", "figures"))
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    strips(os.path.join(a.outdir, "strips.png"))
    if a.search:
        offsets(a.search, os.path.join(a.outdir, "offsets.png"))
    R = D.residuals(a.video, {960, 994, 1026, 1083, 1132, 96, 97})
    K = P.fit_filter(R)
    grain(a.video, R, K, os.path.join(a.outdir, "grain.png"))
    paste(a.video, R, K, os.path.join(a.outdir, "paste.png"))
    shared(R, K, os.path.join(a.outdir, "shared.png"), a.video, a.sat_video)
    print("figures in", a.outdir)


if __name__ == "__main__":
    main()
