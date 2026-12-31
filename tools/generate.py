#!/usr/bin/env python3
"""Make 300 original puzzles (100 per level), graded by the logic needed. Run: python3 tools/generate.py"""
import random, itertools, json, os
U=[[r*9+c for c in range(9)] for r in range(9)]+[[r*9+c for r in range(9)] for c in range(9)]+[[(br+i)*9+bc+j for i in range(3) for j in range(3)] for br in (0,3,6) for bc in (0,3,6)]
P=[set(x for u in U if i in u for x in u)-{i} for i in range(81)]
def solve(g,limit,rnd=None):
    g=g[:]; out=[]
    def go():
        best=None
        for i in range(81):
            if not g[i]:
                c=[d for d in range(1,10) if all(g[p]!=d for p in P[i])]
                if best is None or len(c)<len(best[1]): best=(i,c)
                if len(c)<2: break
        if best is None: out.append(g[:]); return len(out)>=limit
        i,c=best
        if rnd: rnd.shuffle(c)
        for d in c:
            g[i]=d
            if go(): return True
        g[i]=0
        return False
    go(); return out
def logic(puz,level):
    """level 1: singles. level 2: adds locked candidates and naked/hidden pairs."""
    g=puz[:]
    c=[set() if g[i] else set(range(1,10))-{g[p] for p in P[i]} for i in range(81)]
    def place(i,d):
        g[i]=d; c[i]=set()
        for p in P[i]: c[p].discard(d)
    while 0 in g:
        hit=next(((i,next(iter(c[i]))) for i in range(81) if len(c[i])==1),None)
        if not hit:
            for u in U:
                for d in range(1,10):
                    w=[i for i in u if d in c[i]]
                    if len(w)==1: hit=(w[0],d); break
                if hit: break
        if hit: place(*hit); continue
        if level<2: return False
        ch=False
        for u in U:
            for d in range(1,10):
                w={i for i in u if d in c[i]}
                if not w: continue
                for v in U:
                    if v is not u and w<=set(v):
                        for i in set(v)-w:
                            if d in c[i]: c[i].discard(d); ch=True
            for a,b in itertools.combinations(u,2):
                if len(c[a])==2 and c[a]==c[b]:
                    for i in u:
                        if i not in (a,b) and c[i]&c[a]: c[i]-=c[a]; ch=True
            for x,y in itertools.combinations(range(1,10),2):
                wx=[i for i in u if x in c[i]]; wy=[i for i in u if y in c[i]]
                if len(wx)==2 and wx==wy:
                    for i in wx:
                        if c[i]-{x,y}: c[i]&={x,y}; ch=True
        if not ch: return False
    return True
def make(kind,rnd):
    while True:
        sol=solve([0]*81,1,rnd)[0]; g=sol[:]
        target={'easy':rnd.randint(38,42),'medium':rnd.randint(30,33),'hard':24}[kind]
        order=list(range(41)); rnd.shuffle(order)
        for i in order:
            if sum(map(bool,g))<=target: break
            saved=(g[i],g[80-i]); g[i]=g[80-i]=0
            ok=logic(g,2 if kind=='hard' else 1)
            if not ok: g[i],g[80-i]=saved
        n=sum(map(bool,g))
        if kind=='hard':
            if logic(g,1) or n>30: continue
        elif n>target+1: continue
        return ''.join(map(str,g)),''.join(map(str,sol))
if __name__=='__main__':
    rnd=random.Random(2026); data={}; seen=set()
    for k in ('easy','medium','hard'):
        data[k]=[]
        while len(data[k])<100:
            p,s=make(k,rnd)
            if p not in seen: seen.add(p); data[k].append([p,s])
        print(k,flush=True)
    open(os.path.join(os.path.dirname(__file__),'..','levels.js'),'w').write('const LEVELS='+json.dumps(data,separators=(',',':'))+';\n')
