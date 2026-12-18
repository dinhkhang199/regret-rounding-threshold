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
