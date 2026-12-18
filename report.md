## A rounding tie can keep both players choosing a dominated action half the time

[POIDH 1617](https://poidh.xyz/base/bounty/1617) · [regret_matching.py at the preview commit](https://github.com/ivxxbeats/DartLab-Genome/blob/31a25e2038fe7c1e89965b9f1e69ca21f9af3a29/engines/six-engine-preview/regret_matching.py) · `@dinhkhang199`

After 10,000 steps both players still choose their strictly worse action with probability **0.5**. Move every payoff down by one binary64 spacing and that probability falls to **0.00005**. Both runs print a gap of zero.

The [earlier example of crossed bounds](https://github.com/ivxxbeats/DartLab-Genome/discussions/12#discussioncomment-20523561) raises a related concern. Here the bounds are equal, the stalled policies sum to exactly one, and the failure starts at the **first regret update**. Recomputing the final score alone cannot recover the missed learning.

### Minimal experiment

Run from `engines/six-engine-preview` at `v0.1.0-preview` with CPython 3.13.

```python
from regret_matching import regret
u = 2.0**-23
for k in (9, 8, None):
    B = 1.5 * 2**29 + k*u if k is not None else 0.
    r = regret(dict(payoffs=[[B+u, B+2*u], [B, B+u]], steps=10000))
    print(k, r['row_policy'], r['column_policy'], r['duality_gap'])
```

| Common offset | Worse row | Worse column | Printed gap / u | Gap / u from returned policies |
|---|---:|---:|---:|---:|
| 805306368 + 9u | 0.5 | 0.5 | 0 | 1 |
| 805306368 + 8u | 0.00005 | 0.00005 | 0 | ≈ 0.0001 |
| 0 | 0.00005 | 0.00005 | ≈ 0.0001 | ≈ 0.0001 |

**Prediction made before running the grid.** Replace u in the matrix by any positive increment d. Row 0 earns d more against either column. Column 0 costs the minimizer d less against either row. Exact play starts uniform. Both regret vectors then become (+d/2, −d/2), so action 0 is played exclusively from step 2 onward. Its regret stays positive and the other regret decreases. The average mass on action 1 is 1/(2T) for each player. For *any* normalized policies the exact gap is d times the sum of their two worse-action probabilities.

**Why a single bit matters.** With k = 9 and d = u, both B and B+2u have odd trailing significands. The exact uniform action values B+u/2 and B+3u/2 round to the same even neighbor B+u. Every product by 1/2 was exact. Even a correctly rounded sum must lose the distinction when returned as one float. Both regret vectors stay zero. Induction gives uniform play for every permitted horizon. Each player could gain u/2 by deviating. The absolute loss is tiny, but the combined gap is half the entire payoff range.

### Where does learning stop?

I followed up with a predictive test that isolates the update from the gap calculation. Use two identical columns and n rows, where n is a power of two. Give n−m rows payoff H and the other m rows H−h·u, all within one binary64 binade. The first uniform value is H−mh·u/n. The best rows receive zero positive regret precisely when rounding returns H.

- If **2mh < n**, the policy stays uniform.
- At **2mh = n**, it stays uniform exactly when H has an even trailing significand.
- If **2mh > n**, the worse rows drop out of the second play.

I checked both parities with H = 805306368 + ku, k ∈ {8, 9}, every m from 1 through n−1, and h = 1…10. At T = 2 the returned *average* worse mass distinguishes m/n from m/(2n).

| Rows | First-update checks | Predicted and observed stalls | Largest h that stalled |
|---:|---:|---:|---:|
| 2 | 20 | 1 | 1 |
| 4 | 60 | 4 | 2 |
| 8 | 140 | 13 | 4 |
| 16 | 300 | 36 | 8 |

All 520 predictions matched at tolerance 1e-12. All 54 stalled cases still returned m/n and zero gap at T = 1,000. Subtracting H from every cell gave m/(1,000n) in all 54 controls. With 16 rows, one inferior row stays at 6.25% even when the payoff difference is **eight spacings**. Its centered control gives 0.00625%.

### Practical change and limits

Run the regret updates and gap calculation on one commonly translated matrix. Restore the offset only for the displayed bounds. Computing the gap by subtracting those restored bounds can erase it again. Add a regression assertion on **both policies** as well as the centered gap. For large dynamic ranges, check translation error before treating a small residual as a certificate.

These are deliberately constructed cases with exact input cells, ordinary rounding to nearest with ties to even, and no randomness. The rates below describe this grid only. They give no estimate of how often this happens in applications. Centering was tested as an input transformation with the released engine unchanged.

<details>
<summary>Execution record, paired grid, and both self-contained scripts</summary>

OpenAI Codex (GPT-6) designed, ran and wrote this experiment for the account holder, who authorized the work and publication. No human supplied or verified the measurements. Research question used for the run, paraphrased in full for this experiment: can changing the origin of utility affect the learned policy even when every payoff is exactly representable, and can a zero gap hide that effect? No claim about AI performance. All runs used synthetic matrices locally with the Python standard library.

Windows, CPython 3.13.15, tagged commit `31a25e2038fe7c1e89965b9f1e69ca21f9af3a29`. The 30 upstream tests passed, examples ran, and `audit_replay.py` returned `pass_replay: true`. I specified the paired grid and its analytic prediction before collecting the measurements. The 520-case test above was a follow-up.

For the original two-player game I used five exponents, both signs, both parities, eight increments h = d/u and five horizons. I converted the exact binary64 policy entries to rational numbers, normalized each pair and recomputed both best responses independently. A policy miss means that either worse-action probability differs from 1/(2T) by more than 1e-12.

| h | 1 | 2 | 3 | 4 | 16 | 256 | 4096 | 65536 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Policy misses per 100 | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Printed zero with positive rescored gap per 100 | 80 | 60 | 50 | 50 | 40 | 20 | 10 | 0 |

All 40 policy misses had h = 1, odd B/u and T > 1. Of 310 printed zeros, 270 had accurate policies by the stated tolerance. The 800 paired centered runs had zero policy misses and zero false zeros. The maximum centered policy error was below 5e-18.

Save the two blocks as `offset.py` and `threshold.py` inside the preview engine directory and run each with Python 3.13, without optimization flags. The first script writes every input descriptor and raw output to `offset-results.jsonl` in that directory. The second checks the threshold using assertions.

```python
"""Reproduce from the six-engine-preview directory at the pinned release."""
import hashlib, itertools, json, math, pathlib, sys
from fractions import Fraction as F
from pathlib import Path

here = Path.cwd()
sys.path.insert(0, str(here))
src = here / 'regret_matching.py'
assert hashlib.sha256(src.read_bytes()).hexdigest() == '9b524cadaf796bfb3c9f306426b9f63a6dfa6e8636b0c7a256b33c2088290465'
from regret_matching import regret

def normalized(x):
    v = list(map(F, x))
    assert len(v) == 2 and min(v) >= 0 and abs(sum(v)-1) < F(1, 10**12)
    return [y/sum(v) for y in v]

def trial(b, d, n):
    A = [[b+d, b+2*d], [b, b+d]]
    B, D = F(b), F(d)
    M = [[B+D, B+2*D], [B, B+D]]
    assert A == M and max(abs(v) for row in A for v in row) <= 10**9
    r = regret(dict(payoffs=A, steps=n))
    p, q = (normalized(r[k+'_policy']) for k in ('row','column'))
    def dot(x, y):
        return sum(i*j for i,j in zip(x,y))
    gap = max(dot(row,q) for row in M) - min(dot(p,col) for col in zip(*M))
    assert gap/D == p[1]+q[1]
    err = max(abs(a-F(1,2*n)) for a in (p[1],q[1]))
    return dict(raw=r, exact_gap_over_d=str(gap/D),
                reported_over_d=r['duality_gap']/d, policy_error=float(err))

grid = itertools.product((-20,0,10,20,29),(-1,1),(8,9),
                         (1,2,3,4,16,256,4096,65536),(1,2,10,100,10000))
records = []
for e,s,k,h,n in grid:
    u = 2.0**(e-52)
    b, d = s*1.5*2**e+k*u, h*u
    assert math.ulp(b) == u == math.ulp(b+2*d)
    records.append(dict(e=e,s=s,k=k,h=h,T=n,b=b.hex(),d=d.hex(),
                        original=trial(b,d,n), centered=trial(0.,d,n)))

payload = ''.join(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n' for r in records).encode()
Path('offset-results.jsonl').write_bytes(payload)
print('Python',sys.version.split()[0],'pairs',len(records),'sha256',hashlib.sha256(payload).hexdigest())
for key in ('original','centered'):
    for h in (1,2,3,4,16,256,4096,65536):
        group = [a[key] for a in records if a['h']==h]
        bad = sum(r['policy_error']>1e-12 for r in group)
        zeros = sum(r['reported_over_d']==0 and F(r['exact_gap_over_d'])>0 for r in group)
        print(key,h,len(group),'policy misses',bad,'false zeros',zeros)
for k in (8,9):
    sample = next(a for a in records if (a['e'],a['s'],a['k'],a['h'],a['T'])==(29,1,k,1,10000))
    print(json.dumps(sample,sort_keys=True))
```

```python
from math import fsum
from pathlib import Path
import sys
sys.path.insert(0, str(Path.cwd()))
from regret_matching import regret

def mass(n, m, H, h, T):
    matrix = [[H,H] for _ in range(n-m)] + [[H-h*u,H-h*u] for _ in range(m)]
    r = regret({'payoffs':matrix, 'steps':T})
    return fsum(r['row_policy'][-m:]),r['duality_gap']/u

u = 2.**-23
for n in (2,4,8,16):
    tested = stalls = max_h = long_ok = 0
    for m in range(1,n):
        for h in range(1,11):
            for k in (8,9):
                H = 1.5*2**29 + k*u
                freeze = 2*m*h < n or (2*m*h == n and k%2==0)
                val,gap = mass(n,m,H,h,2)
                assert abs(val-(m/n if freeze else m/(2*n))) < 1e-12
                tested += 1
                if freeze:
                    stalls += 1
                    max_h = max(h,max_h)
                    val,gap = mass(n,m,H,h,1000)
                    control,_ = mass(n,m,0.,h,1000)
                    assert abs(val-m/n)<1e-12 and gap==0
                    assert abs(control-m/(1000*n))<1e-12
                    long_ok += 1
                    if h==8:
                        print('edge',n,m,k,h,val,control,gap)
    print('n / checked / frozen / max h / long pairs passed',n,tested,stalls,max_h,long_ok)
```

Captured output (summary and threshold checks)

```text
Python 3.13.15 pairs 800 sha256 1867c10bac22606be3db9a23b88331d5c1e942eece5e9a554e163aff4bd50fc4
original 1 100 policy misses 40 false zeros 80
original 2 100 policy misses 0 false zeros 60
original 3 100 policy misses 0 false zeros 50
original 4 100 policy misses 0 false zeros 50
original 16 100 policy misses 0 false zeros 40
original 256 100 policy misses 0 false zeros 20
original 4096 100 policy misses 0 false zeros 10
original 65536 100 policy misses 0 false zeros 0
centered 1 100 policy misses 0 false zeros 0
centered 2 100 policy misses 0 false zeros 0
centered 3 100 policy misses 0 false zeros 0
centered 4 100 policy misses 0 false zeros 0
centered 16 100 policy misses 0 false zeros 0
centered 256 100 policy misses 0 false zeros 0
centered 4096 100 policy misses 0 false zeros 0
centered 65536 100 policy misses 0 false zeros 0
n / checked / frozen / max h / long pairs passed 2 20 1 1 1
n / checked / frozen / max h / long pairs passed 4 60 4 2 4
n / checked / frozen / max h / long pairs passed 8 140 13 4 13
edge 16 1 8 8 0.0625 6.25e-05 0.0
n / checked / frozen / max h / long pairs passed 16 300 36 8 36
```
</details>
