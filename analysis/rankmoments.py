"""Two hypothetical aggregate distributions for Table 3, CI FCz.

Match the marginal means, sample SDs, midranks and 350 to 650 ms window.
No attempt to match grid restrictions, the figures, U, or the NH sample.
Run after the second-round rankcheck.py. No child-level data are imported.
"""
from math import sqrt
from fractions import Fraction
from rankcheck import distributions, inside, MOD, W, SIZE

# Centered ranks for each of six strict orderings, in N, T, S order.
patterns = [(1,0,-1),(-1,0,1),(0,1,-1),(0,-1,1),(1,-1,0),(-1,1,0)]
summary = [(501.80,67.27),(502.72,65.58),(464.32,79.58)]

def tails():
    spans = inside(14**2 + 14**2)
    for i,j,k,poly in distributions():
        if i in (15,25) and j == k == 0:
            buf = poly.to_bytes(W*W*SIZE, 'little')
            interior = sum(int.from_bytes(buf[a:b],'little') % MOD for a,b in spans)
            yield i, 1 - Fraction(interior, 6**i)
            if i == 25:
                break

def verify(freq):
    # Assign any complete ties the same 470 ms on all three outcomes.
    # Among untied observations, separately rescale each rank column to
    # hit its remaining sum and centered sum of squares. Then check order.
    n = sum(freq)
    k = 25-n
    c = 470
    def total(column):
        return sum(f*v for f,v in zip(freq,column))
    columns = []
    for (mu,sd),r,goal in zip(summary,zip(*patterns),(7,0,-7)):
        assert total(r) == goal
        center = (25*mu-k*c)/n
        ss = 24*sd**2-25*k/n*(mu-c)**2
        dx = [x-goal/n for x in r]
        scale = sqrt(ss/total([v*v for v in dx]))
        z = [center+scale*v for v in dx]
        assert min(z) >= 350 and max(z) <= 650
        assert abs((total(z)+k*c)/25-mu) < 1e-9
        assert abs((total([(v-mu)**2 for v in z])+k*(c-mu)**2)/24-sd**2) < 1e-8
        columns.append(z)
    for rank,z in zip(patterns,zip(*columns)):
        assert all((z[i]-z[j])*(rank[i]-rank[j])>0
                   for i in range(3) for j in range(i))
    return n

p = dict(tails())
assert p[verify([8,1,2,2,1,1])] < Fraction(1,20) < p[verify([10,3,3,3,3,3])]
print('Hypothetical CI FCz configurations fit rank sums and moments on opposite sides of .05.')
for n in [15,25]:
    print(n,'untied,',25-n,'completely tied, p =',p[n],format(float(p[n]),'.12g'))
