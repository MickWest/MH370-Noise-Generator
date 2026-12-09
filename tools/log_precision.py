"""How much the Gaussian values change between After Effects CC 12.2.1 (2014) and After Effects 2025/2026.

  python3 tools/log_precision.py                     # a few seconds
  python3 tools/log_precision.py --json out/log_precision.json

The 2014 plug-in computes the Gaussian factor with `log` (64-bit); the 2025 and 2026 plug-ins call `logf` (32-bit) at
the same place (tools/plugin_facts.py shows it; docs/ALGORITHM.md, "How the 2014 build was compared"). Everything
else in the Gaussian step is the same in both: the same uniform numbers, the same accept test, the same order of
32-bit and 64-bit operations. This tool repeats those operations in numpy for both builds, on the tile seeds of a
1280 x 720 layer at frame indices 0-31 (every 7th tile), and counts how many values differ and by how much.

A model, not a run of the plug-in: `logf` is modelled as the 64-bit log rounded to 32 bits. Apple's `logf` can differ
from that in rare cases by one unit in the last place, which would change the counts a little but not the size of
the differences. The repository's own generator (tools/addgrain_noise.py) computes the factor in 64-bit and does not
round to 32 bits; its distance from each build is printed too.
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from addgrain_noise import ran2_many  # noqa: E402

f32 = np.float32


def accepted_pairs(u):
    """v1, v2 and r = v1^2 + v2^2 of the accepted pairs, in the plug-in's arithmetic:
    v = 32-bit(2u - 1 in 64-bit)."""
    v = (2.0 * u.astype(np.float64) + (-1.0)).astype(f32)
    v1, v2 = v[:, 0::2], v[:, 1::2]
    rsq = (v1 * v1).astype(f32) + (v2 * v2).astype(f32)
    ok = (rsq < f32(1.0)) & (rsq != f32(0.0))
    return v1[ok], v2[ok], rsq[ok]


def gaussian_values(v1, v2, rsq, log_of_r):
    """fac = 32-bit(sqrt(log(r) x -2.0 / r)) x 0.5 (64-bit in between); values fac x v1 and fac x v2 in 32-bit."""
    t = (log_of_r * -2.0) / rsq.astype(np.float64)
    fac = np.sqrt(t).astype(f32) * f32(0.5)
    return np.concatenate([(fac * v1).astype(f32), (fac * v2).astype(f32)])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", help="write the numbers to this file")
    a = ap.parse_args()

    parts = []
    for frame in range(32):
        ys = np.arange(720)[:, None]
        xs = np.arange(0, 1280, 32)[None, :]
        seeds = (frame ^ (((ys + 256) << 16) | ((xs + 256) & 0xFFE0) | 1)).ravel()
        parts.append(accepted_pairs(ran2_many(seeds[::7], 120)))
    v1, v2, rsq = (np.concatenate([p[k] for p in parts]) for k in range(3))

    log64 = np.log(rsq.astype(np.float64))
    g2014 = gaussian_values(v1, v2, rsq, log64)
    g2026 = gaussian_values(v1, v2, rsq, log64.astype(f32).astype(np.float64))
    fac_repo = 0.5 * np.sqrt(-2.0 * log64 / rsq.astype(np.float64))
    g_repo = np.concatenate([fac_repo * v1.astype(np.float64), fac_repo * v2.astype(np.float64)])

    d = np.abs(g2014.astype(np.float64) - g2026.astype(np.float64))
    ulps = np.abs(g2014.view(np.int32).astype(np.int64) - g2026.view(np.int32).astype(np.int64))
    out = {
        "values": int(g2014.size),
        "values_that_differ": int((g2014 != g2026).sum()),
        "fraction_that_differ": float((g2014 != g2026).mean()),
        "largest_difference_in_last_place_units": int(ulps.max()),
        "largest_absolute_difference": float(d.max()),
        "largest_difference_repository_vs_2014": float(np.abs(g_repo - g2014.astype(np.float64)).max()),
        "largest_difference_repository_vs_2026": float(np.abs(g_repo - g2026.astype(np.float64)).max()),
        "one_minus_correlation_2014_2026":
            float(1.0 - np.corrcoef(g2014.astype(np.float64), g2026.astype(np.float64))[0, 1]),
    }
    for scale in (0.1, 0.25):     # a grain layer at 50 % grey, raw value x 2 x scale, rounded to 8 bits
        q = [np.clip(np.round((0.5 + scale * 2.0 * g.astype(np.float64)) * 255.0), 0, 255) for g in (g2014, g2026)]
        out[f"8bit_levels_changed_at_scale_{scale}"] = int((q[0] != q[1]).sum())

    print(f"{out['values']:,} Gaussian values (accepted pairs from {len(parts)} frame indices)")
    print(f"differ between the 2014 (log) and the 2025/2026 (logf) arithmetic: {out['values_that_differ']:,} "
          f"({100 * out['fraction_that_differ']:.1f} %), by at most {out['largest_difference_in_last_place_units']} "
          f"units in the last place of a 32-bit number ({out['largest_absolute_difference']:.3g})")
    print(f"correlation of the two sets of values: 1 - {out['one_minus_correlation_2014_2026']:.2g}")
    print(f"the repository's 64-bit generator differs from the 2014 arithmetic by at most "
          f"{out['largest_difference_repository_vs_2014']:.3g}, from the 2025/2026 arithmetic by at most "
          f"{out['largest_difference_repository_vs_2026']:.3g}")
    for scale in (0.1, 0.25):
        print(f"8-bit output levels changed (50 % grey, raw x 2 x {scale}): "
              f"{out[f'8bit_levels_changed_at_scale_{scale}']} of {out['values']:,}")
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        with open(a.json, "w") as fh:
            json.dump(out, fh, indent=1)
        print("wrote", a.json)


if __name__ == "__main__":
    main()
