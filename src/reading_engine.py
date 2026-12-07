"""Khitan small script reading-proposal engine with leave-one-out validation.

For a target grapheme g (value hidden), every candidate value v from Kane's phonetic inventory is scored by:
  S_lm(v)   : sum over word types containing g (all other graphemes phonetically known) of
              log P_LM(s_v) - log P_uni(s_v), with s_v = word transcribed with v substituted for g;
              P_LM = interpolated character 4-gram trained ONLY on word types not containing g.
  S_hom(v)  : number of such word types whose transcription s_v equals a transcription attested in words
              without g (spelling-variant / homophone match).
  S_cls(v)  : log-probability of v's sound classes (initV, finalV, back) under the distributional kNN
              (position + neighbour profile), computed with g's own label excluded.
Score = S_lm + a*S_hom + b*S_cls, weights tuned on half of the graphemes, evaluated on the other half (2-fold).
Accuracy reported at full-value level and diacritic-insensitive base level."""
import json,math,random,unicodedata,collections,sys,re
random.seed(7)
C=json.load(open('data/kss_corpus.json')); TOK=[w for v in C.values() for w in v['words']]
kane={x['glyph']:x['value'] for x in json.load(open('data/raw/kane2009_list.json'))}
def phon(v): return bool(v) and not re.search('[A-Z0-9/ ]',v) and not any(0x18B00<=ord(c)<=0x18CFF for c in v)
def base(v): return ''.join(ch for ch in unicodedata.normalize('NFD',v) if not unicodedata.combining(ch)).lower()
VAL={g:unicodedata.normalize('NFC',v) for g,v in kane.items() if phon(v)}
wf=collections.Counter(tuple(w) for w in TOK)            # word types with token counts
freq=collections.Counter(c for w in TOK for c in w)
CANDS=sorted(set(VAL.values()))
print('word types',len(wf),'phonetic graphemes',len(VAL),'candidate values',len(CANDS),'distinct base values',len(set(map(base,CANDS))))
# ---------- distributional kNN (same features as distributional_test.py)
pos=collections.defaultdict(lambda:[0,0,0,0]); L=collections.defaultdict(collections.Counter); R=collections.defaultdict(collections.Counter)
for w in TOK:
    for i,c in enumerate(w):
        k=3 if len(w)==1 else (0 if i==0 else (2 if i==len(w)-1 else 1)); pos[c][k]+=1
        L[c][w[i-1] if i>0 else '<']+=1; R[c][w[i+1] if i<len(w)-1 else '>']+=1
def ppmi(M):
    tot=sum(sum(v.values()) for v in M.values()); col=collections.Counter()
    for v in M.values(): col.update(v)
    return {g:{k:max(0.0,math.log(c*tot/(sum(v.values())*col[k]))) for k,c in v.items()} for g,v in M.items()}
PL,PR=ppmi(L),ppmi(R)
def vec(g):
    d={('L',k):x for k,x in PL[g].items()}; d.update({('R',k):x for k,x in PR[g].items()}); s=sum(pos[g])
    for i in range(4): d[('P',i)]=3.0*pos[g][i]/s
    return d
VEC={g:vec(g) for g in freq}; NRM={g:math.sqrt(sum(x*x for x in VEC[g].values())) for g in freq}
def cos(a,b):
    A,B=VEC[a],VEC[b]
    if len(A)>len(B): A,B=B,A
    return sum(x*B.get(k,0) for k,x in A.items())/(NRM[a]*NRM[b]+1e-12)
VOW=set('aeiouüö')
def classes(v):
    b=base(v).replace('ŋ','N'); back=any(ch in 'aou' for ch in b); front='e' in b
    return dict(initV=b[0] in VOW, finalV=b[-1] in VOW, back=(back if back!=front else None))
LAB={g:classes(v) for g,v in VAL.items() if freq[g]>=1}
def class_logprob(g,k=7):
    nb=sorted((b for b in LAB if b!=g and freq[b]>=3),key=lambda b:-cos(g,b))[:k]
    probs={}
    for t in ('initV','finalV','back'):
        vs=[LAB[b][t] for b in nb if LAB[b][t] is not None]
        p1=(sum(vs)+1)/(len(vs)+2); probs[t]=p1
    def lp(v):
        c=classes(v); s=0.0
        for t,p1 in probs.items():
            if c[t] is None: continue
            s+=math.log(p1 if c[t] else 1-p1)
        return s
    return lp
# ---------- character LM
def train_lm(strings,n=4):
    cnt=[collections.Counter() for _ in range(n+1)]; ctx=[collections.Counter() for _ in range(n+1)]
    for s in strings:
        s='^'*(n-1)+s+'$'
        for i in range(n-1,len(s)):
            for k in range(1,n+1):
                g=s[i-k+1:i+1]; cnt[k][g]+=1; ctx[k][g[:-1]]+=1
    V=len(set(ch for s in strings for ch in s))+1
    uni=cnt[1]; U=sum(uni.values())
    def p(h,c):
        pr=(uni[c]+0.5)/(U+0.5*V)
        for k in range(2,n+1):
            hh=h[-(k-1):]; g=hh+c
            if ctx[k][hh]: lam=ctx[k][hh]/(ctx[k][hh]+2.0); pr=lam*cnt[k][g]/ctx[k][hh]+(1-lam)*pr
        return pr
    def lp(s):
        s2='^'*(n-1)+s+'$'; return sum(math.log(p(s2[i-n+1:i],s2[i])) for i in range(n-1,len(s2)))
    def lpu(s): return sum(math.log((uni[c]+0.5)/(U+0.5*V)) for c in s+'$')
    return lp,lpu
def transcribe(w,sub=None):
    out=[]
    for c in w:
        if sub and c==sub[0]: out.append(sub[1])
        elif c in VAL: out.append(VAL[c])
        else: return None
    return ''.join(out)
def score_grapheme(g):
    """component scores for every candidate, with g hidden"""
    train=[w for w in wf if g not in w]
    strs=[transcribe(w) for w in train]; strs=[s for s in strs if s]
    lp,lpu=train_lm(strs); attested=set(strs)
    targets=[w for w in wf if g in w and all((c==g) or (c in VAL) for c in w)]
    clp=class_logprob(g)
    comp={}
    for v in CANDS:
        slm=0.0; hom=0
        for w in targets:
            s=transcribe(w,(g,v)); wt=math.log(1+wf[w])
            slm+=wt*(lp(s)-lpu(s)); hom+=(s in attested)
        comp[v]=(slm,hom,clp(v))
    return comp,len(targets)
if __name__=='__main__':
    MINF=int(sys.argv[1]) if len(sys.argv)>1 else 3
    evalG=[g for g in VAL if freq[g]>=MINF]
    allcomp={}
    for i,g in enumerate(evalG):
        comp,nt=score_grapheme(g)
        if nt==0: continue
        allcomp[g]=dict(comp=comp,n_target_words=nt)
        if i%25==0: print('scored',i,len(evalG),flush=True)
    json.dump({g:dict(n=d['n_target_words'],comp={v:list(x) for v,x in d['comp'].items()}) for g,d in allcomp.items()},open(f'results/engine_components_minf{MINF}.json','w'),ensure_ascii=False)
    print('graphemes with evaluable words',len(allcomp))
