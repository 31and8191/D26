#!/usr/bin/env python3
"""Exact audit of the reduction and every returned Thue pair.

This audits coverage and filtering. Completeness of each Thue solution list
is supplied by PARI's documented unconditional thueinit(f, 1)/thue algorithm.
No numerical approximation or bounded search is used here.
"""
import ast
import math
import re
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def add(a, b):
    out = [0] * max(len(a), len(b))
    for i, x in enumerate(a):
        out[i] += x
    for i, x in enumerate(b):
        out[i] += x
    return out

def scale(a, c):
    return [c * x for x in a]

def mul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out

def hom(a, m, n):
    d = len(a) - 1
    return sum(x * m**i * n**(d-i) for i, x in enumerate(a))

def determinant(s):
    return (s[0][0]*(s[1][1]*s[2][2]-s[1][2]*s[2][1])
            - s[0][1]*(s[1][0]*s[2][2]-s[1][2]*s[2][0])
            + s[0][2]*(s[1][0]*s[2][1]-s[1][1]*s[2][0]))

# Ascending polynomial coefficients, so A stands for A(m,n).
cases = {
    1: dict(A=[177, 360, 180], B=[-425, -720, -300],
            C=[-213, -390, -180], p=[35, 0, 9], g=60,
            c=20, f=[-1199, 1260, 9660, 10800, 3600], G=12600,
            Ds=[20], det=75600,
            bez_m=[23495, 30175, 14055, 12567],
            bez_n=[-18000, -23700, -10800, -9900]),
    2: dict(A=[1, 0, -3], B=[8, 6, 0], C=[1, 8, 3],
            p=[15, -40, 5], g=15,
            c=1, f=[-59, -96, -66, 0, 45], G=78,
            Ds=[5, 20], det=156,
            bez_m=[-26, 8, 4, -1], bez_n=[0, -18, -9, 12]),
    3: dict(A=[-12, 18, -7], B=[-90, 138, -53], C=[6, -2, -2],
            p=[15, -40, 5], g=-15,
            c=-4, f=[1845, -5670, 6531, -3342, 641], G=78,
            Ds=[-5, -20], det=-156,
            bez_m=[-738, 540, 96, -72], bez_n=[106, -329, -14, 43]),
}

expected_calls = set()
for k, case in cases.items():
    A, B, C = case['A'], case['B'], case['C']
    p, g, G = case['p'], case['g'], case['G']
    lhs = add(add(scale(mul(A,A), p[0]), scale(mul(A,B), p[1])),
              scale(mul(B,B), p[2]))
    assert lhs == scale(mul(C,C), g), (k, 'conic identity')
    S = [a[::-1] for a in [A, B, C]]
    assert determinant(S) == case['det'] != 0
    F = add(scale(mul(A,A), 5), scale(mul(B,B), -1))
    assert F == scale(case['f'], case['c']), (k, 'quartic identity')
    bases = [[0]+A, A+[0], [0]+B, B+[0]]
    for label, target in [('bez_m', [0, 0, 0, G]),
                          ('bez_n', [G, 0, 0, 0])]:
        result = [0] * 4
        for coefficient, basis in zip(case[label], bases):
            result = add(result, scale(basis, coefficient))
        assert result == target, (k, label)
    for D in case['Ds']:
        for q in range(1, G+1):
            if G % q == 0 and D*q*q % case['c'] == 0:
                expected_calls.add((k, D, q, D*q*q//case['c']))
    print(f'EXACT_CERTIFICATES case={k} determinant={case["det"]} G={G}')

transcript = (ROOT / 'solve.txt').read_text()
stderr = (ROOT / 'solve.time').read_text()
assert 'THUEINIT_FLAG 1' in transcript
assert transcript.count('THUEINIT_COMPLETE case=') == 3
assert transcript.count('CASE_COMPLETE ') == 3
assert 'COMPLETE total_calls=100 total_raw_pairs=58 ' in transcript
for line in stderr.splitlines():
    if '***' in line:
        assert 'Warning: new maximum stack size = 512000000' in line, line
assert 'Exit status: 0' in stderr

actual_calls = set()
raw_pairs = 0
all_points = set()
primitive_data = {k: set() for k in cases}
pattern = re.compile(r'^THUE case=(\d+) D=(-?\d+) q=(\d+) rhs=(\d+) solutions=(\[.*\])$')
for line in transcript.splitlines():
    if not line.startswith('THUE case='):
        continue
    match = pattern.fullmatch(line)
    assert match, line
    k, D, q, rhs = map(int, match.groups()[:4])
    key = (k, D, q, rhs)
    assert key not in actual_calls
    actual_calls.add(key)
    sols = ast.literal_eval(match.group(5))
    assert len({tuple(s) for s in sols}) == len(sols)
    raw_pairs += len(sols)
    case = cases[k]
    for m, n in sols:
        assert hom(case['f'], m, n) == rhs
        if math.gcd(m, n) != 1:
            continue
        a = Fraction(hom(case['A'], m, n), q)
        b = Fraction(hom(case['B'], m, n), q)
        if a.denominator != 1 or b.denominator != 1:
            continue
        a, b = int(a), int(b)
        if math.gcd(a, b) != 1:
            continue
        assert 5*a*a-b*b == D
        primitive_data[k].add((D, q, m, n, a, b))
        if k == 1:
            z = Fraction(2*(5*a*a+b*b), D)
            y = Fraction(-4*a*b, D)
            sign = 1
        else:
            z = Fraction(5*a*a-10*a*b+b*b, D)
            y = Fraction(-5*a*a+2*a*b-b*b, D)
            sign = -1
        if z.denominator != 1 or y.denominator != 1 or z <= 0:
            continue
        z, y = int(z), int(y)
        assert z*z - 5*y*y == 4*sign
        t2 = Fraction(4*z-1, 3)
        if t2.denominator != 1 or t2 <= 0:
            continue
        t = math.isqrt(int(t2))
        if t*t != t2 or t % 2 != 1:
            continue
        all_points.add((z, abs(y), t))

assert actual_calls == expected_calls, (expected_calls-actual_calls, actual_calls-expected_calls)
assert len(actual_calls) == 100 and raw_pairs == 58
assert all_points == {(1,1,1), (7,3,3), (3571,1597,69)}
for k in cases:
    print(f'PRIMITIVE_DATA case={k} {sorted(primitive_data[k])}')
print(f'ALL_POINTS {sorted(all_points)}')

# Direct recurrence checks; no general Pell-to-Lucas sufficiency is assumed.
L, F = [2, 1], [0, 1]
while len(L) <= 18:
    L.append(L[-1]+L[-2])
    F.append(F[-1]+F[-2])
solutions = []
for z, y, t in sorted(all_points):
    indices = [n for n, ln in enumerate(L) if ln == z and F[n] == y]
    assert len(indices) == 1
    n = indices[0]
    x = (t-1)//2
    assert L[n] == (x+1)**3-x**3
    solutions.append((n,x))
assert L[18] > max(p[0] for p in all_points)
assert solutions == [(1,0), (4,1), (17,34)]
print(f'ORIGINAL_SOLUTIONS {solutions}')
print('VERIFY_COMPLETE: 3 conic maps; 6 Bezout identities; 100 required Thue calls; 58 returned pairs; exact filtering.')
