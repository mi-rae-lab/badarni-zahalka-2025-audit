#!/usr/bin/env python3
"""Aggregate geometric sensitivity of isolated marks, one source panel at a time.

Run with the adjacent figcheck.py. No mark coordinates are printed or saved.
"""
import argparse
from pathlib import Path
import sys

import numpy as np

sys.dont_write_bytecode = True
from figcheck import PDF_HASH, groups, ink, read_images

# Panel rectangle, local to the embedded JPEG. Coordinates delimit axes, not observations.
WINDOWS = {
    "5b": (1130,1818,59,512),
    "5c": (1136,1818,628,1045),
    "1b": (1200,1940,155,842),
}

# Area, width and height limits (pixels). Never subdivide joined shapes.
FILTERS = {
    "strict": ((70,125),(9,13),(9,14)),
    "central": ((60,140),(8,14),(8,15)),
    "broad": ((40,140),(7,14),(6,15)),
    "oval": ((100,165),(8,14),(14,21)),
}


def select(crop, color, threshold, profile):
    mask = ink(crop, "CI" if color=="blue" else "NH", threshold)
    if profile=="oval":
        mask &= crop[:,:,0] < 100
    limits = FILTERS[profile]
    centers = []
    for c in groups(mask):
        shape = [len(c),np.ptp(c[:,1])+1,np.ptp(c[:,0])+1]
        if all(lo<=v<=hi for v,(lo,hi) in zip(shape,limits)):
            # Right is positive. The ordinate increases upwards.
            centers.append((c[:,1].mean(),-c[:,0].mean()))
    return np.array(centers,dtype=float)


def midrank(a, tolerance):
    """Pool adjacent x marks up to tolerance from the leftmost one in a tie block."""
    order = np.argsort(a,kind="stable")
    rank = np.empty(len(a))
    i = 0
    while i < len(a):
        end = i+1
        while end<len(a) and a[order[end]]-a[order[i]]<=tolerance:
            end += 1
        rank[order[i:end]] = (i+end+1)/2
        i = end
    return rank


def measure(z,tolerance=2):
    # Correlations do not require a conversion from pixels to clinical units.
    x,y = z.T
    return (len(z),float(np.corrcoef(x,y)[0,1]),
            float(np.corrcoef(midrank(x,tolerance),midrank(y,0))[0,1]))


def bounds(seq):
    return f"[{min(seq):+.3f},{max(seq):+.3f}]"


def report(panel,image):
    left,right,top,bottom = WINDOWS[panel]
    crop = image[top:bottom,left:right,:]
    if panel=="1b":
        profiles = ["oval"]
        colors = ["blue"]
        default_filter = "oval"
    else:
        profiles = ["central","strict","broad"]
        colors = ["blue","red"]
        default_filter = "central"
    summary = {}
    for threshold in [80,100,120]:
        for profile in profiles:
            subsets = {c:select(crop,c,threshold,profile) for c in colors}
            if panel!="1b":
                subsets["pooled"] = np.vstack(list(subsets.values()))
            for label,z in subsets.items():
                stats = summary.setdefault(label,{"full":[],"raw":[]})
                stats["full"].append(measure(z))
                stats["raw"].append(measure(z,0)[2])
                if profile==default_filter and threshold==100:
                    stats["primary"] = measure(z)
                    stats["drop"] = [measure(np.delete(z,i,axis=0)) for i in range(len(z))]
    for label,stats in summary.items():
        n,r,s = stats["primary"]
        k,p,q = zip(*stats["full"])
        _,d,e = zip(*stats["drop"])
        print(f"{panel} {label:6s} | primary marks={n:2d}  Pearson={r:+.3f}  Spearman={s:+.3f}")
        print(f"          | mask grid marks={min(k):2d}-{max(k):2d}  Pearson={bounds(p)}  Spearman={bounds(q)}")
        print(f"          | ungrouped x ranks, mask grid Spearman={bounds(stats['raw'])}")
        print(f"          | remove one primary mark  Pearson={bounds(d)}  Spearman={bounds(e)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path)
    args = parser.parse_args()
    images = read_images(args.pdf)
    print("Geometric checks on isolated printed marks only | PMC12569192.1.pdf")
    print("SHA-256 " + PDF_HASH)
    print("5b and 5c: blue=CI and red=NH. 1b: blue marks only, population unspecified.")
    print("Each panel stands alone. No linking, significance tests or inferential intervals.")
    print("Primary: threshold 100, central (1b oval), Spearman x ties within 2 pixels.")
    print("Mask grid: thresholds 80/100/120 with strict, central, broad filters (1b oval only).")
    for panel in WINDOWS:
        report(panel,images[int(panel[0])])


if __name__=="__main__":
    main()
