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
