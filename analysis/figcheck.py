#!/usr/bin/env python3
"""Replay aggregate panel checks on PMC12569192.1.pdf. No individual values emitted."""
from pathlib import Path
import argparse
import hashlib
import subprocess
import tempfile

import numpy as np
from PIL import Image

PDF_HASH = "8d3166f56aa48e0418baf1f8b54a0df89abf70b6a92ce9937d044ce5c34b1a7a"
SIZES = [(2008, y) for y in (969,1153,1228,1061,1140)]


def read_images(pdf):
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != PDF_HASH:
        raise ValueError("Expected pinned PMC12569192.1.pdf (SHA-256 " + PDF_HASH + ")")
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp) / "panel"
        subprocess.run(["pdfimages", "-f", "3", "-l", "8", "-j",
                        str(pdf.resolve()), str(output)], check=True)
        paths = sorted(Path(tmp).glob("panel-*.jpg"))
        if len(paths) != 5:
            raise ValueError("Expected one embedded JPEG for each of five figures")
        images = {}
        for k, (path, size) in enumerate(zip(paths, SIZES), start=1):
            with Image.open(path) as im:
                if im.size != size:
                    raise ValueError("Unexpected figure dimensions")
                images[k] = np.array(im.convert("RGB"), dtype=np.int16)
    return images


def groups(mask):
    """Yield compact pixel components with 8-neighbor connectivity."""
    seen = mask.copy()
    h, w = seen.shape
    for y, x in zip(*np.where(mask)):
        if not seen[y, x]:
            continue
        stack = [(int(y), int(x))]
        seen[y, x] = False
        region = []
        while stack:
            a, b = stack.pop()
            region.append((a, b))
            for i in range(max(0, a-1), min(h, a+2)):
                for j in range(max(0, b-1), min(w, b+2)):
                    if seen[i, j]:
                        seen[i, j] = False
                        stack.append((i, j))
        yield np.asarray(region)


def ink(im, group, threshold):
    r, g, b = im.transpose(2,0,1)
    if group == "CI":
        return (b-r > threshold) & (b-g > threshold)
    if group == "NH":
        return (r-b > threshold) & (r-g > threshold)
    raise ValueError(group)


def count_marks(im):
    # The fit and any overlapping blobs are excluded by the isolated-size criterion.
    half = im[:, 1004:]
    print("1b | isolated blue components of area 100-165 pixels, red < 100")
    for t in [80,100,120]:
        mask = ink(half, "CI", t) & (half[:,:,0] < 100)
        n = sum(100 <= len(c) <= 165 for c in groups(mask))
        print(f"  color threshold {t:3d} | {n} isolated dot-sized regions")
    print("These are visible isolated marks, not a count of participants.")


def affine(px, labels):
    """Least-squares tick calibration from raster pixels to labeled units."""
    return np.poly1d(np.polyfit(px, labels, 1))


# Coordinates are for the original embedded JPEGs, origin top left.
# tuple = tick y positions, corresponding labels, approximate black marker search centers.
BLACK = {
    "1a": ([202.4,325,446.3,569.1,691.8,814], [20,16,12,8,4,0],
           [(323,537),(711,455)]),
    "2a": ([110.5,194.9,279.9,364,449.4], [20,15,10,5,0],
           [(174,406),(292,411),(479,393),(596,396),(771,345),(889,275)]),
    "2b": ([81.5,213,343.1,474.5], [700,600,500,400],
           [(1216,391),(1333,454),(1522,340),(1641,361),(1811,342),(1931,354)]),
    "2c": ([665,745,824.5,904,983.5], [20,15,10,5,0],
           [(191,943),(328,948),(465,933),(601,937),(737,883),(874,817)]),
    "2d": ([625.1,755.1,885.1,1014.5], [700,600,500,400],
           [(1215,986),(1331,1010),(1517,810),(1637,860),(1801,841),(1920,820)]),
    "5a": ([259.6,434.4,610.4,785,959.5], [90,80,70,60,50],
           [(329,662),(735,360)])
}
# Table comparison order CI, NH for standard, target, novel. In 5a use caption estimates.
REF = {
    "1a":[9.08,11.75],
    "2a":[2.61,2.02,3.56,2.80,6.40,10.55],
    "2b":[464.32,415.81,502.72,486.79,501.80,492.07],
    "2c":[2.594,2.134,9.509,11.366,8.861,8.468],
    "2d":[422.72,404.50,554.72,517.59,532.16,547.11],
    "5a":[65,85]
}


def markers(images):
    print("\nBlack marker centers | group order CI, NH. Printed reference is Table 1, 2 or 3, or the approximate caption in 5a.")
    print("panel measure     group   read      ref   delta   read range*")
    print("*Sensitivity only: RGB thresholds and +/-2 px each on y centroid and common tick origin")
    values = {}
    for panel, (ticks, labels, anchors) in BLACK.items():
        a = affine(ticks, labels)
        im = images[int(panel[0])]
        values[panel] = []
        for i, ((x, y), ref) in enumerate(zip(anchors, REF[panel])):
            roi = im[y-20:y+21,x-17:x+18,:]
            estimates = []
            for threshold in [45,65,90]:
                blobs = groups(roi.max(axis=2) < threshold)
                blob = max(blobs, key=len)
                if len(blob) < 80:
                    raise ValueError("Black marker not found")
                center = y - 20 + blob[:,0].mean()
                estimates.append(a(center))
            z = estimates[1]
            values[panel].append(z)
            low, high = min(estimates)-4*abs(a[1]), max(estimates)+4*abs(a[1])
            measure = {"1a":"digit score","5a":"speech % "}.get(panel,["standard","target","novel"][i//2])
            group = ("CI","NH")[i%2]
            print(f"{panel:5s} {measure:11s} {group} {z:8.2f} {ref:8.3f} {z-ref:+7.2f}  [{low:.2f},{high:.2f}]")
    print("2a vs 2c maximum absolute difference across six plotted means (uV) = "
          f"{max(abs(x-y) for x,y in zip(values['2a'],values['2c'])):.3f}")
    print("2b,2d latency panels: any group-colored ink above 660 ms in the six violin strips?")
    for panel in ["2b","2d"]:
        ticks, labels, anchors = BLACK[panel]
        a = affine(ticks, labels)
        upper = 90 if panel=="2b" else 610
        lower = int((660-a[0])/a[1])
        hits = [ink(images[2][upper:lower, x-33:x+34], ("CI","NH")[i%2], 80).sum()>20
                for i,(x,_) in enumerate(anchors)]
        print(f"  {panel} | any={any(hits)} | strips with >20 colored pixels above 660 ms = {sum(hits)}/6")


def fitted_lines(images):
    # Axis tick calibrations and region enclosing line, away from legend and axes.
    checks = [
        ("1b", [1187.5,1342.5,1498,1652.5,1806.5,1962], [0,4,8,12,16,20],
         [222,384,545,706], [20,15,10,5], (1200,1940,155,842)),
        ("5b", [1133.5,1299,1465,1630,1796], [50,60,70,80,90],
         [101,189,276.5,363.5,451.5], [20,15,10,5,0], (1130,1818,59,512)),
        ("5c", [1139.5,1305,1470.5,1635.5,1801], [50,60,70,80,90],
         [665,764.5,864.5,963], [20,15,10,5], (1136,1818,628,1045))
    ]
    print("\nPrinted fit lines | slopes in uV per score unit or percentage point")
    for panel, xx, xl, yy, yl, (l,r,t,b) in checks:
        xmap, ymap = affine(xx,xl), affine(yy,yl)
        im = images[int(panel[0])][t:b,l:r]
        slopes = []
        for th in [80,100,120]:
            if panel == "1b":
                mask = ink(im,"CI",th) & (im[:,:,0]<100)
                # Retain the long connected line. Column medians reduce effects of crossings.
                long = max(groups(mask), key=lambda c: np.ptp(c[:,1]))
                if np.ptp(long[:,1]) < 350:
                    raise ValueError("Cannot locate line")
                mask = np.zeros_like(mask)
                mask[long[:,0], long[:,1]] = True
            else:
                mask = im.max(axis=2)<th
            cols = np.where(mask.any(axis=0))[0]
            rows = np.array([np.median(np.where(mask[:,col])[0]) for col in cols])
            x,y = xmap(cols+l),ymap(rows+t)
            slope, intercept = np.polyfit(x,y,1)
            keep = np.abs(y - (slope*x+intercept)) < 4*abs(ymap[1])
            slopes.append(np.polyfit(x[keep],y[keep],1)[0])
        print(f"  {panel} | slope {slopes[1]:.3f} | threshold range [{min(slopes):.3f},{max(slopes):.3f}]")
    print(f"  1b | conditional raw OLS slope if CI-only r=.553 and Table 1/2 SDs apply: {.553*4.46/1.91:.3f}")


# x positions at 0 and 600 ms, y positions at 0 and 12 uV, green edges.
WAVES = {
    "3a": (449,1266,406,160.4,932,1332),
    "3b": (449,1266,975,729.4,932,1332),
    "4a": (212,772,429.5,140,541,820),
    "4b": (1259,1786,429,144.5,1570,1838)
}
# Locally identifiable excursions only. Each window is visually selected
# to separate a named line from other lines in that hue. Not a peak finder on EEG.
# panel, group, named trace, interval in ms, amplitude band in uV, direction.
EXCURSIONS = [
    ("3a","NH","novel",470,590,4.0,11,1),
    ("3a","CI","novel",500,600,1.1,5,1),
    ("3a","NH","target",410,500,-9,-3,-1),
    ("3a","CI","target",400,500,-4,-.5,-1),
    ("3b","NH","target",455,580,7,12,1),
    ("3b","CI","target",480,545,5.4,9,1),
    ("4a","NH","novel-std",440,560,8,14,1),
    ("4a","CI","novel-std",510,605,4,7,1),
    ("4a","NH","target-std",478,565,1,4,1),
    ("4a","CI","target-std",515,575,1,3.5,1),
    ("4b","NH","target-std",480,590,6,11,1)
]


def waves(images):
    print("\nGrand-average traces | approximate time/voltage of selected local excursions only")
    for key,(x0,x600,y0,y12,left,right) in WAVES.items():
        print(f"  {key} | green edges ~{(left-x0)*600/(x600-x0):.0f} to {(right-x0)*600/(x600-x0):.0f} ms")
    print("panel group trace        center ms   uV    near-extreme span ms")
    for key,group,label,ta,tb,lo,hi,direction in EXCURSIONS:
        x0,x600,y0,y12,_,_ = WAVES[key]
        xscale = (x600-x0)/600
        yscale = (y0-y12)/12
        xa,xb = round(x0+xscale*ta),round(x0+xscale*tb)
        ya,yb = round(y0-yscale*hi),round(y0-yscale*lo)
        box = images[int(key[0])][ya:yb,xa:xb]
        timings, extremes, spans = [],[],[]
        for threshold in [60,90,120]:
            mask = ink(box,group,threshold)
            cols = np.flatnonzero(mask.sum(axis=0)>=2)
            amp = (y0-ya-np.array([np.median(np.flatnonzero(mask[:,c])) for c in cols]))/yscale
            ms = (cols+xa-x0)/xscale
            peak = np.max(direction*amp)*direction
            near = np.abs(amp-peak)<=.25
            timings.append(np.median(ms[near]))
            extremes.append(np.median(amp[near]))
            spans.extend(ms[near])
        print(f"  {key}  {group}   {label:11s} {np.median(timings):6.0f}    {np.median(extremes):+5.1f}   [{min(spans):.0f},{max(spans):.0f}]")
    # No condition label for the pooled blue band in 4b because the lines merge.
    x0,x600,y0,y12,_,_ = WAVES["4b"]
    left,right = (round(x0+(x600-x0)*t/600) for t in (565,635))
    both = ink(images[4][240:380,left:right],"CI",90)
    mag = (y0-240-np.where(both)[0])*12/(y0-y12)
    q10,q90 = np.percentile(mag,[10,90])
    print(f"4b CI colored band from 565 to 635 ms | pixel 10th-90th percentiles [{q10:.1f},{q90:.1f}] uV")
    print("4b CI target-standard and novel-standard overlap near the crest. No separate CI peak assigned.")
    print("Timing spans reflect ink within 0.25 uV of a local extreme and three color thresholds, not statistical intervals.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path)
    args = parser.parse_args()
    images = read_images(args.pdf)
    print("Source PMC12569192.1.pdf | SHA-256 " + PDF_HASH)
    print("PDF pp. 3, 5, 6, 7 and 8. Figure readings are approximate. No individual data reported.")
    count_marks(images[1])
    markers(images)
    fitted_lines(images)
    waves(images)


if __name__=="__main__":
    main()
