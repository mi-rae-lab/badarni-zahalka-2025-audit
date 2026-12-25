"""Independent finite-polynomial check of all conditional Friedman bounds.

Run from the audit root. This uses directed, unsorted coordinates throughout.
The inputs below are the published Table 3 midranks in hundredths, ordered
novel, target, standard. Only results/friedman.csv is read.
"""
import csv
from fractions import Fraction
from itertools import product

TABLE = {('FCz', 'CI'): (25, 228, 200, 172),
         ('FCz', 'NH'): (28, 238, 223, 139),
         ('Pz', 'CI'): (25, 244, 240, 116),
         ('Pz', 'NH'): (28, 261, 232, 107)}

# Coordinates x,y are twice the centered rank sums. The third is -x-y.
# Pack coefficients of a bivariate generating function in one integer.
# A step (u,v) multiplies by X^u Y^v via a signed shift. The origin has
# enough padding that no possible term can cross a row boundary or be lost.
N = max(v[0] for v in TABLE.values())
R = 2 * N
W = 2 * R + 1
SIZE = 10
BITS = 8 * SIZE
MOD = (1 << BITS) - 1
assert 6**N < MOD  # No carries even when all terms are added.

def offset(x, y):
    return W * (R + x) + R + y

# Offsets in coefficient slots. An untied block has six outcomes.
# A tie of the low ranks has one high stimulus, one of three choices.
# A tie of the high ranks reverses the signs. Triple ties shift nothing.
UNTIED = (2, -2, 2*W, -2*W, 2*W-2, 2-2*W)
LOW = (2*W-1, 2-W, -W-1)
HIGH = tuple(-j for j in LOW)

def multiply(f, shifts):
    return sum((f << (BITS*i)) if i > 0 else (f >> (-BITS*i)) for i in shifts)

def distributions():
    a = 1 << (BITS * offset(0, 0))
    for i in range(N+1):
        b = a
        for j in range(N-i+1):
            f = b
            for k in range(N-i-j+1):
                yield i, j, k, f
                if i+j+k < N:
                    f = multiply(f, HIGH)
            if i+j < N:
                b = multiply(b, LOW)
        if i < N:
            a = multiply(a, UNTIED)

def norm(x, y):
    return x*x + y*y + (x+y)**2

def inside(q):
    # For fixed x the strict interior consists of consecutive y values.
    spans = []
    for x in range(-R, R+1):
        ys = [y for y in range(-R, R+1) if norm(x, y) < q]
        if ys:
            assert ys == list(range(ys[0], ys[-1]+1))
            spans.append((SIZE*offset(x,ys[0]), SIZE*(offset(x,ys[-1])+1)))
    return spans

def observed():
    for (site, group), (n, *printed) in TABLE.items():
        for rule in ('nearest', 'truncate'):
            options = []
            for rank in printed:
                # True rank = 2 + d/(2n). Compare exactly at closed limits.
                lower, upper = (-n, n) if rule == 'nearest' else (0, 2*n)
                options.append([d for d in range(-2*n,2*n+1)
                                if lower <= 100*d - 2*n*(rank-200) <= upper])
            candidates = [r for r in product(*options) if sum(r) == 0]
            assert len(candidates) <= 1
            yield (site, group, rule), n, next(iter(candidates), None)

def solve():
    targets = list(observed())
    vectors = {d:n for _, n, d in targets if d}
    spans = {d:inside(norm(*d[:2])) for d in vectors}
    records = {d:{} for d in vectors}
    for i,j,k,poly in distributions():
        m = i+j+k
        total = 6**i * 3**(j+k)
        # Since 2^BITS = 1 mod MOD, reducing a packed sum gives the
        # exact total of all coefficients. This works for any byte slice
        # aligned to complete coefficient slots.
        assert poly % MOD == total
        buf = poly.to_bytes(W*W*SIZE, 'little')
        for d,n in vectors.items():
            if m > n:
                continue
            ix = SIZE * offset(*d[:2])
            if not int.from_bytes(buf[ix:ix+SIZE], 'little'):
                continue
            interior = sum(int.from_bytes(buf[a:b], 'little') % MOD
                           for a,b in spans[d])
            p = Fraction(total - interior, total)
            q = Fraction(norm(*d[:2]), 4*i + 3*(j+k))
            assert 0 < p <= 1
            records[d][i,j,k,n-m] = p,q
    return targets, records

def check():
    targets, records = solve()
    with open('results/friedman.csv', newline='') as stream:
        rows = list(csv.DictReader(stream))
    indexed = {(r['site'],r['group'],r['rule']):r for r in rows}
    assert len(rows) == len(indexed) == len(targets)
    for key,n,d in targets:
        row = indexed[key]
        assert int(row['n']) == n
        if not d:
            assert row['compatible_configs'] == '0'
            assert all(not v for v in list(row.values())[5:])
            continue
        obs = [Fraction(z) for z in row['rank_sums_N_T_S'].split()]
        assert obs == [2*n + Fraction(z,2) for z in d]
        outcomes = records[d]
        assert len(outcomes) == int(row['compatible_configs'])
        ps, qs = zip(*outcomes.values())
        for side, bound in [('min',min), ('max',max)]:
            ties = tuple(map(int, row['types_at_'+side].split()))
            tail = bound(ps)
            assert tail == Fraction(row[side+'_p_fraction']) == outcomes[ties][0]
            assert format(float(tail), '.12g') == row[side+'_p']
        for field, q in [('Q_no_correction', Fraction(norm(*d[:2]), 4*n)),
                         ('Q_low', min(qs)), ('Q_high', max(qs))]:
            assert format(float(q), '.12g') == row[field]
    print('Directed generating functions verified all Friedman rows, counts, exact tails and witnesses.')

if __name__ == '__main__':
    check()
