# Lucas numbers that are differences of consecutive cubes

Computational companion to Jon Grantham's manuscript. The computation
classifies the integer triples with $z,t>0$ satisfying $4z=3t^2+1$ and
$z^2-5y^2=\pm4$, as used in the proof of the Lucas classification.

## Files

| File | Contents |
| --- | --- |
| `check_congruences.py` | Exact residue check for the congruence lemma and its table. |
| `audit.py` | Entry point for the congruence, irreducibility, and exact arithmetic checks. |
| `solve.gp` | PARI/GP program for the conic identities, quartics, all 100 Thue calls, filtering, and the return to Lucas indices. |
| `verify.py` | Exact arithmetic audit of the reduction and filtering. |
| `irreducibility.py` | Exact factor checks for the three quartics. |
| `check_receipt.py` | Checks the reported polynomials, result lists, other run output, and successful exit. |
| `solve.txt` | GP/PARI 2.11.4 computational transcript with every call and result. |
| `solve.time` | Normalized exit receipt with the GP stack warning and process exit status. |
| `thue_calls.txt` | All 100 `THUE case=` lines from `solve.txt`, including 77 empty lists. |
| `LICENSE` | MIT license. |
| `SHA256SUMS` | SHA-256 hashes of the files listed above and this README. |

In `solve.gp` and `verify.py`, `m,n` stand for the manuscript's conic
parameters `m,r`, and the third quadratic form `C` stands for `W_j`.

## Check the retained computation

From the checkout or extracted directory, use Python 3.8 or later with
the standard library. Run the arithmetic checks through `audit.py`,
which refuses to run when assertions are disabled. The `-E` flag ignores
Python environment settings such as `PYTHONOPTIMIZE`. On macOS, you can use
`shasum -a 256 -c SHA256SUMS` in place of the checksum command.

```sh
sha256sum -c SHA256SUMS
python3 -E -B check_receipt.py
python3 -E -B audit.py
```

The congruence check uses only integer arithmetic and the parameters
stated in the paper. It rules out 84 of 100 indexed cases, leaving
16 cases covering 14 distinct equations. The arithmetic
auditors verify irreducibility, the conic and Bézout identities, the
quartic expansions, all indexed right-hand sides, all 58 returned pairs,
and the filter to `[(1, 0), (4, 1), (17, 34)]`. The proof needs complete
solution lists for the 16 surviving cases, including two empty lists.
Completeness relies on PARI/GP's Thue implementation. The PARI/GP 2.11.4
run used `thueinit(f,1)` and the two-argument form of `thue`, for which the
user documentation gives completeness without assuming GRH.
[PARI/GP 2.11.4 and its documentation](https://pari.math.u-bordeaux.fr/pub/pari/OLD/2.11/)

The receipt checker compares all fixed stdout lines against a fingerprint
of the retained run, including the polynomials, flag marker, subtotals,
and solution summaries. It also checks the version banner, the projection
of all Thue rows, and the GP diagnostic and exit record. Elapsed times may
vary.

## Recompute the Thue lists

Use GP/PARI 2.11.4 to reproduce the bundled output. A macOS replay
with GP/PARI 2.17.2 also matched all fixed output and all 100 call lines.
For that version, set `D26_GP_VERSION=2.17.2` in the shell before
running the commands below. The value specifies the expected banner.

Run from the checkout or extracted directory. The commands request low
priority and use one GP process with one thread. If the system refuses
to lower the priority, its diagnostic goes to your terminal. GP's own
diagnostics go into the scratch receipt. The GP setting `recover=0`
makes a GP error fatal, and the receipt checker also checks the captured
diagnostics and result lines.

```sh
set -eu
if command -v sha256sum >/dev/null 2>&1; then
    sha256sum -c SHA256SUMS
else
    shasum -a 256 -c SHA256SUMS
fi
replay=$(mktemp -d)
cp solve.gp check_receipt.py audit.py check_congruences.py irreducibility.py verify.py "$replay/"
cd "$replay"
printf 'Replay directory: %s\n' "$replay"
if nice -n 19 sh -c 'exec gp -fq -D nbthreads=1 -D recover=0 solve.gp 2> solve.time' > solve.txt; then
    printf 'Exit status: 0\n' >> solve.time
else
    status=$?
    printf 'Exit status: %s\n' "$status" >> solve.time
    exit "$status"
fi
grep '^THUE case=' solve.txt > thue_calls.txt
python3 -E -B check_receipt.py --gp-version "${D26_GP_VERSION:-2.11.4}"
python3 -E -B audit.py
```

## Copyright and license

© Institute for Defense Analyses (IDA), 2026. The code was developed by the IDA Center for Computing Sciences operating as a Federally Funded Research and Development Center using U.S. Government funds.

The code is available under the [MIT license](LICENSE).
