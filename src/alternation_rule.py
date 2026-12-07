"""Grapheme-level alternation rule: words containing g that are identical to an attested word except g -> Y at the
same position (all words, any frequency). Propose value(Y) of the most frequent alternant Y (unique, >= m word pairs).
Calibrated by leave-one-out on deciphered graphemes; permutation null on precision; then applied to unread graphemes."""
import json,sys,random,collections
sys.path.insert(0,'src')
import reading_engine as E
random.seed(9)
types=set(E.wf)
def alternants(g):
    alt=collections.Counter(); ev=collections.defaultdict(list)
    for w in types:
        if g not in w: continue
        for i,c in enumerate(w):
            if c!=g: continue
            for w2 in types:
                if len(w2)==len(w) and w2[i]!=g and all(w2[j]==w[j] for j in range(len(w)) if j!=i) and g not in w2:
                    alt[w2[i]]+=1; ev[w2[i]].append((''.join(w),''.join(w2)))
    return alt,ev
def decide(alt,m,known_only=True):
    a=[(y,n) for y,n in alt.most_common() if (y in E.VAL)]
    if not a or a[0][1]<m or (len(a)>1 and a[1][1]==a[0][1]): return None
    return a[0][0]
known=[g for g in E.VAL]; A={g:alternants(g) for g in known}
res={}
for m in (1,2,3):
    dec={g:decide(A[g][0],m) for g in known}; made=[g for g in known if dec[g]]
    corr=sum(E.VAL[dec[g]]==E.VAL[g] for g in made); cb=sum(E.base(E.VAL[dec[g]])==E.base(E.VAL[g]) for g in made)
    nulls=[]
    for _ in range(1000):
        perm=known[:]; random.shuffle(perm); tv=dict(zip(known,[E.VAL[p] for p in perm]))
        nulls.append(sum(E.VAL[dec[g]]==tv[g] for g in made)/max(1,len(made)))
    res[m]=dict(coverage=len(made),correct=corr,precision=corr/max(1,len(made)),precision_base=cb/max(1,len(made)),null_mean=sum(nulls)/len(nulls),p=(1+sum(x>=corr/max(1,len(made)) for x in nulls))/1001,
               examples=[(g,E.VAL[g],dec[g],E.VAL[dec[g]],A[g][0][dec[g]]) for g in made][:25])
    print(m,{k:v for k,v in res[m].items() if k!='examples'})
    print('   ',[(E.VAL[g],E.VAL[dec[g]],A[g][0][dec[g]]) for g in made][:30])
unread=[g for g in E.freq if E.kane.get(g,None)=='']
props=[]
for g in unread:
    alt,ev=alternants(g)
    for m in (3,2,1):
        y=decide(alt,m)
        if y: props.append(dict(grapheme=g,codepoint='U+%X'%ord(g),corpus_freq=E.freq[g],alternant=y,alternant_value=E.VAL[y],pairs=alt[y],threshold_met=m,all_alternants=[(a,E.VAL.get(a,E.kane.get(a,'')),n) for a,n in alt.most_common(6)],evidence=ev[y][:6])); break
json.dump(dict(calibration=res,proposals=props),open('results/alternation_rule.json','w'),ensure_ascii=False,indent=1)
print('proposals',len(props))
for p in props: print(p['codepoint'],p['grapheme'],'f',p['corpus_freq'],'->',p['alternant_value'],'pairs',p['pairs'],'m',p['threshold_met'],p['all_alternants'][:4])
