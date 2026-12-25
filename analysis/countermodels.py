"""Check aggregate countermodels for the Badarni-Zahalka et al. (2025) audit.

Run with Python, NumPy and SciPy. Inputs below are hypotheses chosen to
stress-test readings of the published tables. No individual records are used.
Feasibility witnesses only test the specified subset of aggregate constraints.
"""

from fractions import Fraction as Q
from itertools import combinations
from math import sqrt

import numpy as np
from scipy.stats import chi2, f, t


def verify(condition, label):
    if not condition:
        raise ArithmeticError(label)


def near(values, printed, places):
    """Strictly inside nearest-rounding cells with a floating-point guard."""
    errors = np.abs(np.asarray(values) - printed)
    verify(np.all(errors < .5 * 10 ** (-places) - 1e-9), f"{printed} vs {values}")


def show(label, values):
    print(label, " ".join(f"{x:.9g}" for x in np.atleast_1d(values)))


# Three entries in order novel, target, standard. Rows are NH then CI.
# Each hypothetical pooled S is determined by diagonal variances from the
# group's SDs and the three off-diagonals listed in order 12, 13, 23.
FCZ = (
    [26, 24],
    [[10.54500112, 2.79591241, 2.01964700],
     [6.40063651, 3.56382427, 2.61499891]],
    [[4.40040991, 3.89041026, 1.78996833],
     [4.93040993, 3.40041024, 1.58996841]],
    [10.60186086, 3.37581413, 2.59323997],
)
PZ = (
    [27, 25],
    [[8.46849990, 11.36630341, 2.13423516],
     [8.86133446, 9.50949990, 2.59350015]],
    [[5.28205837, 4.95475516, 1.75197518],
     [4.44207278, 4.46024056, 1.48923618]],
    [4.18397500, 3.02458445, 2.75662690],
)


def site(name, inputs, change_ci=False):
    n, means, sd, offdiag = map(np.asarray, inputs)
    print(f"\n{name} model, NH {n[0]}, CI {n[1]}")
    k = n.sum() - 2
    h = sum(1 / n)
    v = (n - 1) @ (sd ** 2) / k
    if change_ci:
        sd[0, 1] = 5.28
        sd[1, 1] = sqrt((k * v[1] - (n[0]-1) * sd[0, 1]**2) / (n[1]-1))
        show("Alternative CI target SD", sd[1, 1])
    # Assign equal off-diagonal covariances in both groups.
    upper = np.zeros((3, 3))
    upper[np.triu_indices(3, 1)] = offdiag
    groups = np.array([np.diag(row ** 2) + upper + upper.T for row in sd])
    mins = np.linalg.eigvalsh(groups)[:, 0]
    verify(np.all(mins > .1), "Covariance not positive definite")
    show("Minimum eigenvalues by group", mins)
    S = np.einsum("i,ijk->jk", n-1, groups) / k
    a, d = means.sum(axis=0), means[0]-means[1]
    P = np.eye(3) - 1/3
    C = np.array([[1, 0, -1], [0, 1, -1]])
    B = P @ S @ P
    trace = np.trace(B)
    eps = trace**2 / (2*np.trace(B @ B))
    fg = d.sum()**2 / (h*S.sum())
    uni = np.array([x @ P @ x for x in [a, d]]) / (h * trace)
    V = C @ S @ C.T
    multi = np.array([(C @ x) @ np.linalg.solve(V, C @ x) for x in [a, d]])
    multi *= (k-1) / (2*k*h)
    wilks = 1 / (1 + 2*multi/(k-1))
    se = np.sqrt(h * v)
    probs = 2 * t.sf(np.abs(d/se), k)
    show("Group F and p", [fg, f.sf(fg, 1, k)])
    show("Univariate F stimulus and interaction", uni)
    show("Uncorrected univariate p", f.sf(uni, 2, 2*k))
    show("GG degrees of freedom", [2*eps, 2*k*eps])
    show("GG p", f.sf(uni, 2*eps, 2*k*eps))
    show("Multivariate F", multi)
    show("Wilks lambda", wilks)
    show("NH minus CI", d)
    show("Pooled SE", se)
    show("Two-sided p", probs)
    if name == "FCz":
        near(means, [[10.55, 2.80, 2.02], [6.40, 3.56, 2.61]], 2)
        near(sd, [[4.40, 3.89, 1.79], [4.93, 3.40, 1.59]], 2)
        near(fg, 1.356, 3)
        near(uni, [77.498, 13.554], 3)
        near(multi, [61.001, 11.288], 3)
        near(wilks, [.278, .676], 3)
        near(d, [4.144, -.768, -.595], 3)
        near(probs, [.003, .463, .221], 3)
        widths = np.array([2.739, 1.631, 1.087])
    else:
        near(means, [[8.468, 11.366, 2.134], [8.861, 9.509, 2.594]], 3)
        near(sd[:, [0, 2]], [[5.28, 1.75], [4.44, 1.49]], 2)
        near(sd[0, 1] if change_ci else sd[1, 1], 5.28 if change_ci else 4.46, 2)
        near(fg, .190, 3)
        near(uni, [71.937, 1.736], 3)
        near(f.sf(uni[1], 2, 2*k), .181, 3)
        near(wilks[0], .161, 3)
        near(2*eps, 1.65, 2)
        near(d, [-.393, 1.857, -.459], 3)
        near(se, [1.359, 1.311, .453], 3)
        near(probs, [.774, .163, .315], 3)
        widths = np.array([2.695, 2.5985, .903])
    if name == "Pz":
        target_max = Q("2.5995")/Q("1.310")
        standard_min = Q(".902")/Q(".454")
        verify(target_max < standard_min, "Common CI multiplier")
        show("Target max and standard min multipliers", [float(target_max), float(standard_min)])
    show("Printed 95% half-widths", widths)
    show("Model 95% half-widths", se*t.ppf(.975, k))
    show("Implied multipliers", widths/se)


def pz_bounds():
    print("\nPz bounds with all printed SDs retained")
    # Exact rational enclosures. Each entry may move by one full unit
    # in either direction, covering both rounding and truncation.
    # Means are in thousandths, SDs in hundredths.
    a = [17329, 20875, 4728]
    d = [-393, 1857, -460]
    def numerator(x):
        return sum(Q(abs(i-j)+4, 1000)**2 for i, j in combinations(x, 2)) / 3
    for n, m in [(27, 25), (28, 24)]:
        tr_lower = ((n-1) * sum(Q(x-1, 100)**2 for x in [528, 528, 175])
                    + (m-1) * sum(Q(x-1, 100)**2 for x in [444, 446, 149])) / 50
        den = (Q(1,n) + Q(1,m))*tr_lower - Q(1010,1000)**2/(3*Q(189,1000))
        verify(den > 0 and numerator(a)/den < Q('69.08')
               and numerator(d)/den < Q('1.674'), "Pz univariate bounds")
        show(f"Upper F at {n}/{m}", [float(numerator(z)/den) for z in [a, d]])


def memory():
    print("\nTable 1 integer-score hypothesis")
    # Each printed pair gives n, mean in hundredths and SD in hundredths.
    moments = []
    for n, a, b in [(25,908,191), (28,1175,205), (25,932,256), (28,1018,200)]:
        sums = [i for i in range(n*a//100-1, n*a//100+3) if abs(200*i-2*n*a) <= n]
        verify(len(sums) == 1, "Integer sum")
        s = sums[0]
        bounds = [Q(s*s,n)+(n-1)*Q(2*b+i,200)**2 for i in [-1,1]]
        squares = [j for j in range(int(bounds[0]), int(bounds[1])+1)
                   if j%2 == s%2 and bounds[0] <= j <= bounds[1]]
        verify(len(squares) == 1, "Integer squares")
        moments.append((s, squares[0]))
    print("Integer sums and sums of squares", moments)
    h = Q(1,25) + Q(1,28)
    differences, variances = [], []
    for i in [0,2]:
        (u, u2), (v, v2) = moments[i:i+2]
        x, s = Q(u,25), Q(v,28)
        differences.append(x-s)
        variances.append((u2+v2-u*x-v*s)/51)
    base = Q(moments[0][0]*moments[2][0],25) + Q(moments[1][0]*moments[3][0],28)
    x,y = differences
    task = Q(moments[0][0]-moments[2][0],25) + Q(moments[1][0]-moments[3][0],28)
    total = sum(variances)
    # Invert the rounded interaction F interval for an integer raw cross-product.
    bounds = [base + 51*(total-(x-y)**2/(h*Q(z,1000)))/2 for z in [10655,10665]]
    verify(5593 < bounds[0] < 5594 < bounds[1] < 5595, "Cross-product")
    show("Sum of cross-products bounds", [float(b) for b in bounds])
    cov = (5594-base)/51
    verify(cov**2 < variances[0]*variances[1], "Pooled covariance")
    for i,(label, a, v) in enumerate(zip(
            ["Forward","Backward","Task","Interaction","Group"],
            [x,y,task,x-y,x+y], variances+[total-2*cov, total-2*cov, total+2*cov])):
        F = float(a**2/(h*v))
        p = f.sf(F,1,51)
        show(label+" F and p", [F, p])
        near(F, [23.88,1.87,5.76,10.66,11.55][i], 2)
        if i < 2:
            half = t.ppf(.975,51)*sqrt(h*v)
            ci = [float(a)-half, float(a)+half]
            near(ci, [[-3.767,-1.573],[-2.119,.402]][i], 3)
            show("95% limits",ci)


def raw():
    print("\nCommon-case Welch tests with the nominal 28/25, means only")
    for label,D,x,y,a,b in [
            ("Amplitude",2.293,4.40,5.28,4.93,4.46),
            ("Table latency",27.40,48.19,65.80,67.27,65.04),
            ("Text latency",25.66,48.19,65.58,67.27,70.82)]:
        for r in [0,.8]:
            u = (x*x+y*y-2*r*x*y)/28
            v = (a*a+b*b-2*r*a*b)/25
            z = D/sqrt(u+v)
            df = (u+v)**2/(u*u/27+v*v/24)
            p = 2*t.sf(z,df)
            show(f"{label} rho {r}, |t| df p", [z,df,p])
            verify((p < .05) == (r > 0), "Raw contrast")


def waves():
    print("\nSupplemental Table 4")
    for n,m,x,y,d in [(27,25,5.560,5.47,7.412),(27,24,4.534,3.054,2.003)]:
        h = 1/n+1/m
        k = n+m-2
        se = sqrt(h * ((n-1)*x*x+(m-1)*y*y)/k)
        half = se*t.ppf(.975,k)
        p = 2*t.sf(d/se,k)
        z = [d/se,d/se*sqrt(h),d-half,d+half]
        show(f"Witness {n}/{m} t d limits p", z+[p])
        near(z,[4.84,1.34,4.34,10.49] if m==25 else [1.83,.51,-.20,4.21],2)
        if m==24:
            near(p,.074,3)
    # Here use the printed counts, not the hypothesized 27/24 adjustment.
    delta = .35
    s = sqrt(27/26 * (4.53**2 - 28*delta**2))
    for rho in [0.,-.98]:
        u = (5.56**2+s**2-2*rho*5.56*s)/27
        v = (5.47**2+3.05**2-2*rho*5.47*3.05)/25
        df = (u+v)**2/(u*u/26+v*v/24)
        z = (5.41-delta)/sqrt(u+v)
        p = 2*t.sf(z, df)
        show(f"Common cases, rho {rho} t df p", [z,df,p])
        verify((p < .05) == (rho == 0), "Common-case contrast")
    # One unit in the last printed place, either direction, for means and SDs.
    lo = 5.41-.04-4.54/sqrt(28)
    hi = sqrt((5.57**2 + 27/26*4.54**2)/27 + (5.48**2 + 3.06**2)/25)
    show("Nonnegative correlations, lower magnitude, upper SE, lower t", [lo,hi,lo/hi])
    verify(lo/hi > 2.3 and t.ppf(.975,24) < 2.07, "Nonnegative correlation bound")


def other_checks():
    print("\nOther competing explanations")
    z = 53*(9*16-16*12)**2/(25*28*21*32)
    near(z,.26,2)
    near(chi2.sf(z,1),.610,3)
    show("Alternative NH 12/16, chi-square and p", [z,chi2.sf(z,1)])
    counts = [10,22,16,5]
    a,b = (sum(c*j**k for j,c in enumerate(counts)) for k in [1,2])
    show("Interpolation hypothesis, mean and SD", [a/53,sqrt((b-a*a/53)/52)])
    show("If 13 total across 53, maximum SD bound",sqrt((3*13-13**2/53)/52))
    for r in [.553,.5534]:
        raw = 2*t.sf(r*sqrt(23/(1-r*r)),23)
        show(f"r {r} raw and BH rank 1 without later reduction", [raw,4*raw])
        if r > .553:
            near([raw,4*raw],[.004,.016],3)
    # Nominal r and a conservative upper bound on p for n in 50..53.
    raw_max = 2*t.sf(.367*sqrt(48/(1-.367**2)),48)
    show("Speech FCz, maximum t-reference raw p and twice this", [raw_max,2*raw_max])
    verify(2*raw_max < .024, "Speech BH bound")
    # Constructive sensitivity only. Hypothetical larger family, with ten
    # unobserved probabilities chosen to demonstrate non-identifiability.
    target = 2*t.sf(.400*sqrt(51/(1-.400**2)),51)
    novel = 2*t.sf(.368*sqrt(48/(1-.368**2)),48)
    ordered = np.array([target,.00308,.003125,novel,1/96]+[.5]*7)
    verify(np.all(np.diff(ordered)>=0), "Ordering of example family")
    bh = np.minimum.accumulate((12*ordered/np.arange(1,13))[::-1])[::-1]
    show("Hypothetical 12-test BH raw and adjusted values", [target,novel,bh[0],bh[3]])
    near([bh[0],bh[3]],[.0125,.0250],4)
    lower = .552*sqrt((24*4.45**2+27*5.27**2)/(24*1.92**2+27*2.06**2+25*28/53*2.69**2))
    show("OLS slope lower bounds, CI and pooled", [.552*4.45/1.92,lower])
    verify(lower > 1.1, "Slope bound")


if __name__ == "__main__":
    site("FCz",FCZ)
    site("Pz",PZ)
    site("Pz",PZ,change_ci=True)
    pz_bounds()
    memory()
    raw()
    waves()
    other_checks()
    print("\nAll aggregate countermodel checks passed.")
