#!/usr/bin/env python3
"""Compare group ERP traces in PMC12569192.1, Figures 3, 4 and supplementary 2s."""
import argparse
import io
import itertools
from pathlib import Path
import zipfile

import numpy as np
from PIL import Image

from figcheck import PDF_HASH, WAVES, ink, read_images
from sources import DOCX_SHA, source


# Time-axis coordinates of 0, 200, 400, 600 ms. See WAVEFORMS.md.
TICKS = {
    "3a": [449, 723, 993, 1266],
    "3b": [449, 723, 993, 1266],
    "4a": [212, 398, 585, 772],
    "4b": [1259, 1442, 1614, 1786],
}
TIMES = [0, 200, 400, 600]


def time_columns(panel, local, begin=350, end=650):
    """One sample per original Figure 4 column. Round to nearest Figure 3 column."""
    ref = "3" + panel[1]
    a, b = TICKS[panel], TICKS[ref]
    # End segment extrapolates linearly through 650 ms.
    if local:
        labels = [*TIMES, 800]
        a = [*a, 2*a[-1] - a[-2]]
        b = [*b, 2*b[-1] - b[-2]]
    else:
        labels = [0, 800]
        a, b = ([ticks[0], ticks[0] + (ticks[3]-ticks[0]) * 800/600]
                for ticks in (a, b))
    x4 = np.arange(a[0], int(a[-1]), dtype=int)
    ts = np.interp(x4, a, labels)
    valid = (ts >= begin) & (ts <= end)
    t = ts[valid]
    x3 = np.rint(np.interp(t, labels, b)).astype(int)
    return list(zip(t, x3, x4[valid]))


def strips(im, panel, group, threshold):
    """Segment ink once for every potentially relevant x-coordinate."""
    x0, x600, y0, y12, _, _ = WAVES[panel]
    scale = (y0-y12) / 12
    top, bottom = round(y0-14*scale), round(y0+8*scale)
    left, right = x0+(x600-x0)//6, x600+(x600-x0)//6
    pixels = ink(im[top:bottom, left:right], group, threshold)
    out = {}
    for i in range(right-left):
        rows = np.flatnonzero(pixels[:, i]) + top
        # Join one-pixel gaps. Delete singletons.
        runs = [r for r in np.split(rows, np.flatnonzero(np.diff(rows) > 2)+1)
                if len(r) >= 2]
        if len(runs) == 2:
            hi, lo = runs
            center = (y0 - np.array([np.median(hi), np.median(lo)])) / scale
            # Bounds using observed ink edges and ±2 pixels per y-axis anchor.
            near, far = lo[0] - hi[-1], lo[-1] - hi[0]
            bounds = near*12/(y0-y12+4), far*12/(y0-y12-4)
            out[left+i] = (near, center, bounds, (hi, lo))
    return out


def compare(cols, strip3, strip4, min_distance):
    values = []
    for t, x3, x4 in cols:
        if x3 not in strip3 or x4 not in strip4:
            continue
        near3, (hi3, lo3), (a3, b3), _ = strip3[x3]
        near4, (hi4, lo4), (a4, b4), _ = strip4[x4]
        if min(near3, near4) < min_distance:
            continue
        gap3, gap4 = hi3 - lo3, hi4 - lo4
        outside = max(a3, a4) > min(b3, b4)
        values.append((t, gap3, gap4, hi3-lo3-hi4+lo4, outside, hi3, lo3, hi4, lo4))
    return np.asarray(values)


def audit(images):
    print("Source PMC12569192.1.pdf | SHA-256 " + PDF_HASH)
    print("Figures 3 and 4 | separation of same-color waveforms | 350–650 ms")
    print("One comparison per Figure 4 column with two resolved runs in each panel.")
    print("Diagnostics in uV. A match in magnitude alone cannot verify stimulus labels.")
    print("outside = disjoint gap ranges from ink edges and +/-2 px per y anchor")
    print("base = endpoints for x, color threshold 90, edge separation >=6 px")
    for site, suffix in (("FCz", "a"), ("Pz", "b")):
        for group in ("NH", "CI"):
            print(f"\n{site} {group}")
            print("x scale    hue edge  kept/total   median |gap3-gap4|   max abs   outside")
            for threshold in (90, 60, 120):
                s3 = strips(images[3], "3"+suffix, group, threshold)
                s4 = strips(images[4], "4"+suffix, group, threshold)
                for local in (False, True):
                    cols = time_columns("4"+suffix, local)
                    for distance in (6, 10):
                        result = compare(cols, s3, s4, distance)
                        if len(result) == 0:
                            raise ValueError("No resolved pairs of traces")
                        delta = np.abs(result[:, 3])
                        kind = "local" if local else "endpoints"
                        print(f"{kind:10} {threshold:3d}   {distance:2d}   "
                              f"{len(result):3d}/{len(cols):3d}            "
                              f"{np.median(delta):.3f}            {max(delta):.3f}     "
                              f"{int(result[:, 4].sum()):3d}")
                        if (threshold, local, distance) == (90, False, 6):
                            base = result
                            # Recheck the exact Figure 4 columns that deviate at base settings.
                            local_cols = {x4: (t, x3) for t, x3, x4 in time_columns("4"+suffix, True)}
                            for t, x3, x4 in cols:
                                one = compare([(t, x3, x4)], s3, s4, distance)
                                if len(one) and one[0][4]:
                                    changed = compare([(*local_cols[x4], x4)], s3, s4, distance)
                                    status = ("unresolved" if not len(changed) else
                                              "disjoint" if changed[0][4] else "overlap")
                                    print(f"  base disjoint at {t:.1f} ms, x4={x4} | local {status}")
            t, g3, g4, dif, _, h3, l3, h4, l4 = base[np.argmin(abs(base[:, 0]-500))]
            print(f"Base, nearest visible to 500 ms: {t:.1f} ms | "
                  f"Figure 3 upper, lower {h3:+.2f}, {l3:+.2f} | "
                  f"Figure 4 upper, lower {h4:+.2f}, {l4:+.2f}")
            print(f"Separations {g3:.2f}, {g4:.2f} | gap3-gap4 {dif:+.2f} | "
                  f"implied standard from upper, lower {h3-h4:+.2f}, {l3-l4:+.2f}")



def read_standard(path):
    with zipfile.ZipFile(io.BytesIO(source(path, DOCX_SHA))) as docx:
        with Image.open(io.BytesIO(docx.read("word/media/image2.jpeg"))) as im:
            if im.size != (1280, 720):
                raise ValueError("Unexpected Figure 2s size")
            return np.asarray(im.convert("RGB"), dtype=np.int16)


def standard_strips(im, group, threshold):
    # Narrow lines at enhanced vertical scale. Use only the plotted area.
    pixels = ink(im[190:475, 650:971], group, threshold)
    out = {}
    for i in range(pixels.shape[1]):
        rows = np.flatnonzero(pixels[:, i]) + 190
        if len(rows) and np.ptp(rows) <= 10:
            out[650+i] = rows
    return out


def limits(low_row, high_row, y0, yref, voltage):
    # Allow the line center anywhere across the retained ink. Vary both
    # vertical calibration anchors by up to two pixels. The range of this
    # linear-fractional expression is attained at the corners of that box.
    u = [voltage * (a-y)/(a-b)
         for a in (y0-2, y0+2) for b in (yref-2, yref+2)
         for y in (low_row, high_row)]
    return min(u), max(u)


def main_average(panel, strip):
    _, center, _, (hi, lo) = strip
    y0, y12 = WAVES[panel][2:4]
    low = (hi[0] + lo[0])/2
    high = (hi[-1] + lo[-1])/2
    return np.mean(center), *limits(low, high, y0, y12, 12)


def compare_standard(cols, s3, s4, same, other, distance, offset=0):
    def discrepancy(ink_rows, implied, a, b):
        lo, hi = limits(ink_rows[0], ink_rows[-1], 344.5, 165.5, 2)
        actual = (344.5 - np.median(ink_rows))/89.5
        return actual, abs(actual-implied), max(lo-b, a-hi, 0)
    values = []
    for t, x3, x4 in cols:
        xs = round(495+(970-495)*t/400) + offset
        if x3 not in s3 or x4 not in s4 or xs not in same or xs not in other:
            continue
        if min(s3[x3][0], s4[x4][0]) < distance:
            continue
        av3, l3, u3 = main_average("3a", s3[x3])
        av4, l4, u4 = main_average("4a", s4[x4])
        implied, a, b = av3-av4, l3-u4, u3-l4
        v, err, gap = discrepancy(same[xs], implied, a, b)
        alt, err_alt, gap_alt = discrepancy(other[xs], implied, a, b)
        values.append((t, implied, v, alt, err, err_alt, gap, gap_alt, a, b))
    return np.asarray(values)


def audit_standard(images, im):
    print("\nSupplement Figure 2s | SHA-256 of DOCX " + DOCX_SHA)
    print("FCz standard comparison 150–400 ms | estimates in uV")
    print("Color order within each pair of columns is same vs opposite.")
    print("The implied standard is half the sum of Figure 3a traces minus half")
    print("the sum of Figure 4a traces. Each comparison needs BOTH 2s colors.")
    print("Counts are adjacent image columns, not independent observations.")
    for group, other in [("NH", "CI"), ("CI", "NH")]:
        print(f"\nMain {group} | compare supplement {group}, {other}")
        print("x scale   hue 2s edge   n/all    med abs error   mean abs error   disjoint")
        for th in (90,60,120):
            s3 = strips(images[3], "3a", group, th)
            s4 = strips(images[4], "4a", group, th)
            for th2 in (30,15,45):
                same = standard_strips(im, group, th2)
                alt = standard_strips(im, other, th2)
                for local in (False, True):
                    cols = time_columns("4a", local, 150, 400)
                    for edge in (6,10):
                        res = compare_standard(cols, s3, s4, same, alt, edge)
                        kind = "local" if local else "endpoints"
                        print(f"{kind:9} {th:3d} {th2:2d}  {edge:2d}  {len(res):3d}/{len(cols):3d}",end=" ")
                        if not len(res):
                            print("  unresolved")
                            continue
                        med = np.median(res[:,4:6],axis=0)
                        mae = np.mean(res[:,4:6],axis=0)
                        bad = np.sum(res[:,6:8]>0,axis=0)
                        print(f"  {med[0]:.3f}  {med[1]:.3f}     {mae[0]:.3f}  {mae[1]:.3f}    "
                              f"{bad[0]:3d}  {bad[1]:3d}")
                        if (th, th2, local, edge) == (90,30,False,6):
                            base = res
        print("Base 150–400 ms | t  implied [low,high]   same   other    "
              "uncovered gap (same, other)")
        for t, est, v, alt, _, _, gap, gap_alt, a, b in base:
            print(f" {t:5.1f}  {est:+5.2f}  [{a:+5.2f},{b:+5.2f}]   {v:+5.2f}  {alt:+5.2f}      "
                  f"{gap:.3f}  {gap_alt:.3f}")


def shift_sensitivity(images, im):
    print("\nHorizontal sensitivity | 150–400 ms | base color and edge settings")
    print("All integer shifts of -2 to 2 pixels applied independently to 3a, 4a, 2s")
    for group, other in [("NH", "CI"), ("CI", "NH")]:
        s3 = strips(images[3], "3a", group, 90)
        s4 = strips(images[4], "4a", group, 90)
        same = standard_strips(im, group, 30)
        alt = standard_strips(im, other, 30)
        cols = time_columns("4a", False, 150, 400)
        summary = []
        for a, b, c in itertools.product(range(-2, 3), repeat=3):
            shifted = [(t, x3+a, x4+b) for t, x3, x4 in cols]
            res = compare_standard(shifted, s3, s4, same, alt, 6, offset=c)
            if len(res):
                errors = res[:, 4:6]
                summary.append([len(res), *np.mean(errors, axis=0), *np.median(errors, axis=0)])
        grid = np.asarray(summary)
        print(f"{group} | readable shifts {len(grid)}/125 | columns per shift "
              f"{int(grid[:,0].min())} to {int(grid[:,0].max())}")
        for index, metric in [(1, "mean"), (3, "median")]:
            left, right = grid[:, index], grid[:, index+1]
            print(f"  {metric} absolute error (uV) | same [{min(left):.3f}, {max(left):.3f}] | "
                  f"opposite [{min(right):.3f}, {max(right):.3f}] | "
                  f"opposite smaller {np.sum(left > right)}/{len(grid)}")


def contrast(red, blue, pixel_span, voltage):
    """Red minus blue, using one shared vertical axis. Its intercept cancels."""
    dy = np.mean([np.median(r) for r in blue]) - np.mean([np.median(r) for r in red])
    dy_min = np.mean([r[0] for r in blue]) - np.mean([r[-1] for r in red])
    dy_max = np.mean([r[-1] for r in blue]) - np.mean([r[0] for r in red])
    corners = [d*voltage/s for d in (dy_min, dy_max)
               for s in (pixel_span-4, pixel_span+4)]
    return dy*voltage/pixel_span, min(corners), max(corners)


def joint_display(images, im):
    print("\nAll colors and both traces jointly resolved | 150–400 ms")
    print("Red minus blue, uV | intervals vary ink centers and vertical calibration")
    print("x scale    hue 2s   time   x3   x4   x2s      implied [low, high]    "
          "supplement [low, high]")
    for th in (90, 60, 120):
        pairs = []
        for group in ("NH", "CI"):
            pairs.append((strips(images[3], "3a", group, th),
                          strips(images[4], "4a", group, th),
                          standard_strips(im, group, 30)))
        (r3, r4, rs), (b3, b4, bs) = pairs
        for local in (False, True):
            kind = "local" if local else "endpoints"
            count = 0
            for t, x3, x4 in time_columns("4a", local, 150, 400):
                xs = round(495+(970-495)*t/400)
                if not (x3 in r3 and x3 in b3 and x4 in r4 and x4 in b4 and xs in rs and xs in bs):
                    continue
                if min(r3[x3][0], b3[x3][0], r4[x4][0], b4[x4][0]) < 6:
                    continue
                count += 1
                def delta(panel, red, blue):
                    z, ref = WAVES[panel][2:4]
                    return contrast(red[3], blue[3], z-ref, 12)
                m3, a3, bnd3 = delta("3a", r3[x3], b3[x3])
                m4, a4, bnd4 = delta("4a", r4[x4], b4[x4])
                ms, low, high = contrast([rs[xs]], [bs[xs]], 344.5-165.5, 2)
                print(f"{kind:10} {th:3d} 30  {t:5.1f} {x3:4d} {x4:4d} {xs:4d}   "
                      f"{m3-m4:+5.2f} [{a3-bnd4:+5.2f},{bnd3-a4:+5.2f}]     "
                      f"{ms:+5.2f} [{low:+5.2f},{high:+5.2f}]")
            if not count:
                print(f"{kind:10} {th:3d} 30  unresolved")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("supplement", type=Path)
    args = parser.parse_args()
    figures = read_images(args.pdf)
    audit(figures)
    supplement = read_standard(args.supplement)
    audit_standard(figures, supplement)
    joint_display(figures, supplement)
    shift_sensitivity(figures, supplement)
