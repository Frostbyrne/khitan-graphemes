"""Refinements of the alternation rule (leave-one-out on deciphered graphemes):
 (1) class-consistency filter: keep a proposal only if the alternant's value agrees with g's distributional
     kNN class predictions (initV, finalV, back where defined) -- computed with g's own label excluded;
 (2) partial-credit metrics: same onset segment, same vowel nucleus (diacritic-insensitive), vs permutation null."""
import json,sys,random,collections,re
sys.path.insert(0,'src')
import reading_engine as E
import alternation_rule as AR
random.seed(13)
def onset(v):
    b=E.base(v); m=re.match(r'([^aeiouüö]*)',b); return m.group(1)
def nucleus(v):
    b=E.base(v); m=re.search(r'[aeiouüö]+',b); return m.group(0) if m else ''
def kpred(g,k=7):
    nb=sorted((b for b in E.LAB if b!=g and E.freq[b]>=3),key=lambda b:-E.cos(g,b))[:k]
    out={}
    for t in ('initV','finalV','back'):
        vs=[E.LAB[b][t] for b in nb if E.LAB[b][t] is not None]
        out[t]=(sum(vs)/len(vs)>0.5) if vs else None
    return out
known=list(E.VAL)
res={}
for m in (1,2,3):
    dec={g:AR.decide(AR.A[g][0],m) for g in known}
    for filt in (False,True):
        made=[]
        for g in known:
            y=dec[g]
            if not y: continue
            if filt:
                kp=kpred(g); cy=E.classes(E.VAL[y])
                if any(kp[t] is not None and cy[t] is not None and kp[t]!=cy[t] for t in ('initV','finalV','back')): continue
            made.append((g,y))
        def stats(tv):
            n=max(1,len(made))
            return dict(exact=sum(E.VAL[y]==tv[g] for g,y in made)/n, onset=sum(onset(E.VAL[y])==onset(tv[g]) for g,y in made)/n,
                        nucleus=sum(nucleus(E.VAL[y])==nucleus(tv[g]) for g,y in made)/n)
        obs=stats({g:E.VAL[g] for g in known}); nulls=collections.defaultdict(list)
        for _ in range(1000):
            perm=known[:]; random.shuffle(perm); s=stats(dict(zip(known,[E.VAL[p] for p in perm])))
            for k,v in s.items(): nulls[k].append(v)
        res[f'm{m}_filter{int(filt)}']=dict(coverage=len(made),**{k:dict(obs=obs[k],null_mean=sum(nulls[k])/1000,p=(1+sum(x>=obs[k] for x in nulls[k]))/1001) for k in obs})
        print(f'm{m} filter={filt}',res[f'm{m}_filter{int(filt)}'])
json.dump(res,open('results/rule_refine.json','w'),indent=1)
