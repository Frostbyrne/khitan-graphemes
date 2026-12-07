"""Evaluate the reading engine: LOO ranks of the true Kane value among 213 candidates."""
import json,math,random,sys,collections,unicodedata,itertools
sys.path.insert(0,'src')
random.seed(11)
MINF=int(sys.argv[1]) if len(sys.argv)>1 else 3
D=json.load(open(f'results/engine_components_minf{MINF}.json'))
kane={x['glyph']:unicodedata.normalize('NFC',x['value']) for x in json.load(open('data/raw/kane2009_list.json'))}
def base(v): return ''.join(ch for ch in unicodedata.normalize('NFD',v) if not unicodedata.combining(ch)).lower()
G=sorted(D); CANDS=sorted(next(iter(D.values()))['comp'])
truth={g:kane[g] for g in G}
valcount=collections.Counter(kane[g] for g in kane if kane[g] in CANDS)
def ranks(g,w,true=None):
    a,b,c,f=w; comp=D[g]['comp']; t=true or truth[g]
    def sc(v):
        slm,hom,cls=comp[v]; prior=math.log(valcount[v]-(1 if kane.get(g)==v else 0)+0.5)
        return c*slm+a*hom+b*cls+f*prior
    order=sorted(CANDS,key=lambda v:-sc(v))
    rf=order.index(t)+1
    rb=next(i for i,v in enumerate(order) if base(v)==base(t))+1
    return rf,rb
def metrics(rs):
    n=len(rs); return dict(n=n,top1=sum(r<=1 for r in rs)/n,top5=sum(r<=5 for r in rs)/n,top10=sum(r<=10 for r in rs)/n,mrr=sum(1/r for r in rs)/n,median_rank=sorted(rs)[n//2])
GRID=[(a,b,c,f) for a in (0,1,3,10) for b in (0,1,3) for c in (0,1) for f in (0,1) if (a,b,c,f)!=(0,0,0,0)]
idx=G[:]; random.shuffle(idx); folds=[idx[::2],idx[1::2]]
def best_w(train):
    return max(GRID,key=lambda w: sum(1/ranks(g,w)[0] for g in train))
out={}
rf_all=[];rb_all=[];chosen=[]
for k in (0,1):
    w=best_w(folds[1-k]); chosen.append(w)
    for g in folds[k]:
        rf,rb=ranks(g,w); rf_all.append(rf); rb_all.append(rb)
out['combined_cv']=dict(weights_chosen=chosen,full=metrics(rf_all),base=metrics(rb_all))
for name,w in [('lm_only',(0,0,1,0)),('homophone_only',(1,0,0,0)),('class_prior_only',(0,1,0,0)),('frequency_prior_only',(0,0,0,1))]:
    R=[ranks(g,w) for g in G]; out[name]=dict(full=metrics([r[0] for r in R]),base=metrics([r[1] for r in R]))
# chance (uniform random ordering)
nb=len(set(map(base,CANDS)))
out['chance']=dict(full_top1=1/len(CANDS),full_top5=5/len(CANDS),full_top10=10/len(CANDS))
rb_chance=[]
for g in G:
    o=CANDS[:]; random.shuffle(o); rb_chance.append(next(i for i,v in enumerate(o) if base(v)==base(truth[g]))+1)
out['chance']['base']=metrics(rb_chance)
# permutation null: score each grapheme's (CV-chosen) ranking against a shuffled other grapheme's true value
gw={g:chosen[0] if g in folds[0] else chosen[1] for g in G}
obs=out['combined_cv']['full']['top10']; null=[]
for _ in range(300):
    perm=G[:]; random.shuffle(perm)
    rs=[ranks(g,gw[g],true=truth[p])[0] for g,p in zip(G,perm)]
    null.append(sum(r<=10 for r in rs)/len(rs))
out['permutation_null_top10']=dict(obs=obs,null_mean=sum(null)/len(null),null_95=sorted(null)[284],p=(1+sum(x>=obs for x in null))/301)
json.dump(out,open(f'results/engine_eval_minf{MINF}.json','w'),indent=1)
for k,v in out.items(): print(k,v)
