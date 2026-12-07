"""Falsifiable internal test: does a grapheme's distribution (block position + left/right neighbours) predict
properties of its Kane-2009 phonetic value?  Leave-one-out kNN over labelled graphemes; null = labels permuted
across graphemes (same class balance), 1000 permutations; statistic = balanced accuracy."""
import json,math,random,unicodedata,collections,sys,re
random.seed(2026)
C=json.load(open('data/kss_corpus.json')); W=[w for v in C.values() for w in v['words']]
kane={x['glyph']:x['value'] for x in json.load(open('data/raw/kane2009_list.json'))}
freq=collections.Counter(c for w in W for c in w)
MINF=int(sys.argv[1]) if len(sys.argv)>1 else 3
G=[g for g in freq if freq[g]>=MINF]
# ---- features
pos={g:[0,0,0,0] for g in G}; L={g:collections.Counter() for g in G}; R={g:collections.Counter() for g in G}
for w in W:
    for i,c in enumerate(w):
        if c not in pos: continue
        k=3 if len(w)==1 else (0 if i==0 else (2 if i==len(w)-1 else 1)); pos[c][k]+=1
        L[c][w[i-1] if i>0 else '<']+=1; R[c][w[i+1] if i<len(w)-1 else '>']+=1
def ppmi(M):
    tot=sum(sum(v.values()) for v in M.values()); col=collections.Counter()
    for v in M.values(): col.update(v)
    out={}
    for g,v in M.items():
        rs=sum(v.values()); out[g]={k:max(0.0,math.log((c*tot)/(rs*col[k]))) for k,c in v.items()}
    return out
PL=ppmi(L); PR=ppmi(R)
def vec(g):
    d={('L',k):x for k,x in PL[g].items()}; d.update({('R',k):x for k,x in PR[g].items()})
    s=sum(pos[g]); 
    for i in range(4): d[('P',i)]=3.0*pos[g][i]/s
    return d
V={g:vec(g) for g in G}; N={g:math.sqrt(sum(x*x for x in V[g].values())) for g in G}
def cos(a,b):
    A,B=V[a],V[b]
    if len(A)>len(B): A,B=B,A
    return sum(x*B.get(k,0) for k,x in A.items())/(N[a]*N[b]+1e-12)
S={a:{b:cos(a,b) for b in G if b!=a} for a in G}
# ---- labels from Kane values
VOW=set('aeiouüö')   # y = palatal glide (consonant) in Kane's transcription
def base(v): return ''.join(ch for ch in unicodedata.normalize('NFD',v) if not unicodedata.combining(ch)).lower()
def phon(v):
    return v and not re.search('[A-Z0-9]',v) and not any(0x18B00<=ord(c)<=0x18CFF for c in v) and '/' not in v and ' ' not in v
labels={}
for g in G:
    v=kane.get(g,'')
    if not phon(v): continue
    b=base(v).replace('ŋ','N')
    if not b: continue
    lab=dict(initV=b[0] in VOW, finalV=b[-1] in VOW, pureV=all(ch in VOW for ch in b))
    back=any(ch in 'aou' for ch in b); front=('e' in b)
    if back!=front: lab['back']=back
    labels[g]=lab
def loo(task,lab,k=5):
    gs=[g for g in lab]; ok=collections.Counter(); n=collections.Counter()
    for g in gs:
        nb=sorted((b for b in gs if b!=g),key=lambda b:-S[g][b])[:k]
        votes=collections.Counter(lab[b] for b in nb); pred=votes.most_common(1)[0][0]
        n[lab[g]]+=1; ok[lab[g]]+=(pred==lab[g])
    return sum(ok[c]/n[c] for c in n)/len(n)
res={}
for task in ('initV','finalV','pureV','back'):
    lab={g:l[task] for g,l in labels.items() if task in l}
    obs=loo(task,lab); vals=list(lab.values()); null=[]
    for _ in range(1000):
        random.shuffle(vals); null.append(loo(task,dict(zip(lab.keys(),vals))))
    p=(1+sum(x>=obs for x in null))/1001
    res[task]=dict(n=len(lab),positives=sum(lab.values()),balanced_acc=obs,null_mean=sum(null)/len(null),null_95=sorted(null)[950],p=p)
    print(task,res[task],flush=True)
json.dump(dict(min_freq=MINF,n_graphemes=len(G),results=res),open(f'results/distributional_test_minf{MINF}.json','w'),indent=1)

# ---------------- predictions (only after the validation above) ----------------
def predict(g,task,k=5):
    lab={b:l[task] for b,l in labels.items() if task in l and b!=g}
    nb=sorted(lab,key=lambda b:-S[g][b])[:k]
    votes=collections.Counter(lab[b] for b in nb); p,c=votes.most_common(1)[0]
    return dict(pred=p,vote_share=c/k,neighbors=[(b,kane.get(b,'')) for b in nb])
unknown=[g for g in G if kane.get(g,None)=='']
preds={g:{t:predict(g,t) for t in ('initV','finalV','pureV','back')} for g in unknown}
disputed={'066':('𘭔','tủ','e'),'160':('𘲻','giỏ','pæt/pa'),'282':('𘮚','fẻi','ku'),'320':('𘯌','yỏ','bul')}
disp={}
for no,(g,kv,pv) in disputed.items():
    if g in S: disp[no]=dict(glyph=g,kane=kv,peng2023=pv,freq=freq[g],model={t:predict(g,t) for t in ('initV','finalV','pureV','back')})
json.dump(dict(min_freq=MINF,unknown_predictions=preds,disputed=disp),open(f'results/predictions_minf{MINF}.json','w'),ensure_ascii=False,indent=1)
print('unknown graphemes predicted',len(preds))
for no,d in disp.items(): print(no,d['glyph'],'Kane',d['kane'],'Peng',d['peng2023'],{t:(v['pred'],v['vote_share']) for t,v in d['model'].items()})
