#!/usr/bin/env python3
"""Check every puzzle: one solution, matches the answer, correct grade."""
import json,os
from generate import solve,logic
d=json.loads(open(os.path.join(os.path.dirname(__file__),'..','levels.js')).read()[13:-2])
n=0
for k,L in d.items():
    assert len(L)==100
    for p,s in L:
        g=list(map(int,p)); out=solve(g,2)
        assert len(out)==1 and ''.join(map(str,out[0]))==s
        assert logic(g,2 if k=='hard' else 1)
        if k=='hard': assert not logic(g,1)
        n+=1
    c=[81-p.count('0') for p,_ in L]; print(k,'givens',min(c),max(c))
assert len({p for L in d.values() for p,_ in L})==300
print('OK',n)
