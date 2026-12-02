#!/usr/bin/env python3
"""Recompute the surviving Thue cases in the paper using only residues."""

from collections import defaultdict
from functools import lru_cache


# Coefficients of A_j and B_j in the order m^2, mr, r^2.
FORMS = {
    1: ((180, 360, 177), (-300, -720, -425)),
    2: ((-3, 0, 1), (0, 6, 8)),
    3: ((-7, 18, -12), (-53, 138, -90)),
}
BOUNDS = {1: 12600, 2: 78, 3: 78}
CONTENTS = {1: 20, 2: 1, 3: -4}
# For each prime p, add this amount to the exponent of p in G_j.
DEPTHS = {2: 4, 3: 3, 5: 2, 7: 2, 13: 2}
SURVIVORS = {
    (1, 20): (1, 4, 15, 21, 35, 60, 84, 140),
    (2, 5): (3, 39),
    (2, 20): (6, 78),
    (3, -5): (2, 26),
    (3, -20): (1, 13),
}


def valuation_at_most(number, prime, limit):
    """Return the valuation capped at limit, including for zero."""
    for exponent in range(limit):
        if number % prime:
            return exponent
        number //= prime
    return limit


def evaluate(form, m, r):
    return form[0] * m * m + form[1] * m * r + form[2] * r * r


@lru_cache(None)
def projective_values(j, prime):
    exponent = valuation_at_most(BOUNDS[j], prime, BOUNDS[j].bit_length())
    modulus = prime ** (exponent + DEPTHS[prime])
    a_form, b_form = FORMS[j]
    # Every pair with a unit coordinate is a unit times a representative
    # of one of these two charts modulo modulus.
    charts = [(m, 1) for m in range(modulus)]
    charts += [(1, r) for r in range(0, modulus, prime)]
    by_scale = defaultdict(set)
    for m, r in charts:
        a, b = evaluate(a_form, m, r), evaluate(b_form, m, r)
        v = min(valuation_at_most(a, prime, exponent + 1),
                valuation_at_most(b, prime, exponent + 1))
        if v > exponent:
            raise ValueError(f"common valuation exceeds the bound for j={j}, p={prime}")
        scale = prime ** v
        value = 5 * (a // scale) ** 2 - (b // scale) ** 2
        by_scale[scale].add(value % (modulus // scale))
    return modulus, by_scale


@lru_cache(None)
def fourth_powers(prime, modulus):
    return {pow(unit, 4, modulus) for unit in range(modulus) if unit % prime}


def passes_prime(j, d, q, prime):
    modulus, by_scale = projective_values(j, prime)
    v = valuation_at_most(q, prime, modulus.bit_length())
    scale = prime ** v
    reduced_modulus = modulus // scale
    values = by_scale.get(scale, set())
    target = d * (q // scale) ** 2
    # Projective scaling multiplies the quartic by a unit fourth power.
    # The set of such powers is closed under inversion.
    return any(target * fourth % reduced_modulus in values
               for fourth in fourth_powers(prime, reduced_modulus))


def check():
    survivors = {}
    cases = 0
    equations = set()
    for j, d in SURVIVORS:
        bound, content = BOUNDS[j], CONTENTS[j]
        candidates = [q for q in range(1, bound + 1)
                      if bound % q == 0 and d * q * q % content == 0]
        allowed = tuple(q for q in candidates
                        if all(passes_prime(j, d, q, p) for p in DEPTHS))
        survivors[j, d] = allowed
        cases += len(candidates)
        equations.update((j, d * q * q // content) for q in allowed)
    if survivors != SURVIVORS or cases != 100 or len(equations) != 14:
        raise ValueError(f"unexpected congruence sieve result: {survivors}")
    for (j, d), allowed in survivors.items():
        print(f"CONGRUENCE_CASES j={j} D={d} q={allowed}")
    print("CONGRUENCES_COMPLETE: excluded 84 of 100 cases; 16 cases, 14 equations remain.")


if __name__ == "__main__":
    check()
