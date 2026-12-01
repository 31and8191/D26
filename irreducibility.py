#!/usr/bin/env python3
"""Exact, independent irreducibility checks for the three D26 quartics."""
from itertools import product

POLYS = [
    [-1199, 1260, 9660, 10800, 3600],
    [-59, -96, -66, 0, 45],
    [1845, -5670, 6531, -3342, 641],
]

def divisible_mod_p(f, g, p):
    r = [v % p for v in f]
    inverse = pow(g[-1], -1, p)
    for d in range(len(f) - len(g), -1, -1):
        c = r[d + len(g) - 1] * inverse % p
        for i, v in enumerate(g):
            r[d + i] = (r[d + i] - c * v) % p
    return not any(r)

def proper_divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]

# f1 has no rational root because its leading coefficient is nonzero modulo
# 13 and its reduction has no root in F_13.
f1 = POLYS[0]
assert f1[-1] % 13
assert all(sum(c * pow(x, i, 13) for i, c in enumerate(f1)) % 13
           for x in range(13))

# Gauss's lemma: any remaining proper factorization consists of integer
# quadratics (aX^2+bX+c)(dX^2+eX+g). We may take a,d>0. Their products are
# ad=3600 and cg=-1199. The X^3 and X coefficients determine b,e uniquely;
# dc-ag cannot vanish because c and g have opposite signs.
quadratic_candidates = 0
for a in proper_divisors(3600):
    d = 3600 // a
    for unsigned_c in proper_divisors(1199):
        for c in (unsigned_c, -unsigned_c):
            g = -1199 // c
            det = d * c - a * g
            assert det
            b_num = 10800 * c - 1260 * a
            e_num = 1260 * d - 10800 * g
            if b_num % det or e_num % det:
                continue
            b, e = b_num // det, e_num // det
            quadratic_candidates += 1
            assert a * g + b * e + c * d != 9660
print('f1: no root modulo 13; no integer quadratic factor;',
      quadratic_candidates, 'integral middle-coefficient candidates rejected')

# For f2 and f3, reduction modulo 7 has degree four and no monic factor
# of degree one or two. Any reducible quartic has a factor of such a degree.
for k in (1, 2):
    f, p = POLYS[k], 7
    assert f[-1] % p
    assert all(not divisible_mod_p(f, [a, 1], p) for a in range(p))
    assert all(not divisible_mod_p(f, [a, b, 1], p)
               for a, b in product(range(p), repeat=2))
    print(f'f{k+1}: irreducible modulo 7')
print('IRREDUCIBILITY_COMPLETE')
