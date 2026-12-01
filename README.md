# Lucas numbers that are differences of consecutive cubes

Computational companion to Jon Grantham's manuscript. The computation
classifies the integer triples with $z,t>0$ satisfying $4z=3t^2+1$ and
$z^2-5y^2=\pm4$, as used in the proof of the Lucas classification.

## Files

| File | Contents |
| --- | --- |
| `solve.gp` | Original GP source for the conic identities, quartics, all 100 Thue calls, filtering and the return to Lucas indices. |
| `verify.py` | Original exact arithmetic auditor. It reads the next two files from its own directory. |
| `solve.txt` | GP/PARI 2.11.4 computational transcript with every call and result. |
| `solve.time` | Normalized exit receipt with the stack-size warning and actual successful exit status. |
| `thue_calls.txt` | All 100 `THUE case=` lines from `solve.txt`, including 77 empty lists. |
| `irreducibility.py` | Exact factor checks for the three quartics. |
| `SHA256SUMS` | SHA-256 hashes of this README, the scripts and the retained data. |

In the code, `m,n` stand for the manuscript's conic parameters `m,r`,
and the third quadratic form `C` stands for `W_j`.

## Check the retained computation

From the extracted directory, use Python 3.8 or later with the standard
library and assertions enabled. The checks were run with Python 3.9.25.

```sh
sha256sum -c SHA256SUMS
python3 -B irreducibility.py
python3 -B verify.py
```

The former checks irreducibility over the rationals. The latter verifies the
conic and Bézout identities, the quartic expansions, the exact set of 100
calls, the arithmetic of all 58 returned pairs, the filter, and the original
solutions `[(1, 0), (4, 1), (17, 34)]`. Completeness of each Thue list,
including the empty lists, comes from PARI/GP's documented unconditional
algorithm and its implementation. The run uses `thueinit(f,1)` followed
by `thue` without a supplied norm-solution list. [PARI reference](https://pari.math.u-bordeaux.fr/dochtml/html/Polynomials_and_power_series.html#thue)

## Recompute the Thue lists

Use GP/PARI 2.11.4 to reproduce the bundled output. A previous GP/PARI 2.17.4
run also returned the same 100 call lines. Run the following from the
extracted directory. It uses one low-priority GP process with one thread and
writes the replay to a new scratch directory. Standard shell utilities
provide the file operations and comparison.

```sh
set -eu
reference=$(pwd -P)
replay=$(mktemp -d)
cp solve.gp verify.py irreducibility.py "$replay/"
cd "$replay"
if nice -n 19 gp -fq -D nbthreads=1 solve.gp > solve.txt 2> solve.time; then
    printf 'Exit status: 0\n' >> solve.time
else
    status=$?
    printf 'Exit status: %s\n' "$status" >> solve.time
    exit "$status"
fi
python3 -B irreducibility.py
python3 -B verify.py
grep '^THUE case=' solve.txt > thue_calls.txt
cmp "$reference/thue_calls.txt" thue_calls.txt
```

Compare the call lines because the transcript also records GP version and
timing. The retained low-priority runs took about 2 seconds of CPU time and
used less than 60 MB of memory.
