"""Calibrated 'alternation' reading rule.
Rule: hide grapheme g; for each candidate value v (Kane inventory), count word types containing g whose transcription
with v equals a transcription attested in words without g. Propose v* if it is the UNIQUE maximiser with count >= m.
Calibration: precision and coverage of the rule on the deciphered graphemes (leave-one-out, all frequencies),
plus a permutation null for precision. Then apply the identical rule to graphemes Kane left unread."""
import json,sys,random,unicodedata,collections
sys.path.insert(0,'src')
import reading_engine as E
random.seed(5)
def rule_scores(g):
    train=[w for w in E.wf if g not in w]
    att=collections.defaultdict(list)
    for w in train:
        s=E.transcribe(w)
        if s: att[s].append(w)
    targets=[w for w in E.wf if g in w and all((c==g) or (c in E.VAL) for c in w)]
    cnt=collections.Counter(); ev=collections.defaultdict(list)
    for v in E.CANDS:
        for w in targets:
            s=E.transcribe(w,(g,v))
            if s in att: cnt[v]+=1; ev[v].append((''.join(w),s,[''.join(x) for x in att[s][:3]]))
    return cnt,ev,len(targets)
def decide(cnt,m):
    if not cnt: return None
    top=cnt.most_common(2)
    if top[0][1]<m: return None
    if len(top)>1 and top[1][1]==top[0][1]: return None
    return top[0][0]
known=[g for g in E.VAL if E.freq[g]>=1]
S={g:rule_scores(g) for g in known}
res={}
for m in (1,2,3,4):
    dec={g:decide(S[g][0],m) for g in known}; made=[g for g in known if dec[g]]
    corr=sum(dec[g]==E.VAL[g] for g in made); corr_base=sum(E.base(dec[g])==E.base(E.VAL[g]) for g in made)
    # null: does decision equal a random other grapheme's value?
    nulls=[]
    for _ in range(1000):
        perm=known[:]; random.shuffle(perm); tv=dict(zip(known,[E.VAL[p] for p in perm]))
        nulls.append(sum(dec[g]==tv[g] for g in made)/max(1,len(made)))
    res[m]=dict(coverage=len(made),correct=corr,precision=corr/max(1,len(made)),precision_base=corr_base/max(1,len(made)),
                null_precision_mean=sum(nulls)/len(nulls),null_precision_99=sorted(nulls)[989],p=(1+sum(x>=corr/max(1,len(made)) for x in nulls))/1001,
                errors=[(g,E.VAL[g],dec[g]) for g in made if dec[g]!=E.VAL[g]])
    print(m,{k:v for k,v in res[m].items() if k!='errors'}); print('   errors:',res[m]['errors'][:10])
# apply to unread graphemes
unread=[g for g in E.freq if E.kane.get(g,None)=='' ]
props=[]
for g in unread:
    cnt,ev,nt=rule_scores(g)
    for m in (3,2,1):
        v=decide(cnt,m)
        if v: props.append(dict(grapheme=g,codepoint='U+%X'%ord(g),corpus_freq=E.freq[g],n_testable_words=nt,proposal=v,matches=cnt[v],threshold_met=m,
                                runner_up=(cnt.most_common(2)[1] if len(cnt)>1 else None),evidence=ev[v][:5],
                                allograph_of=[x for x,val in E.VAL.items() if val==v])); break
json.dump(dict(calibration=res,proposals=props),open('results/allograph_rule.json','w'),ensure_ascii=False,indent=1)
print('unread graphemes',len(unread),'proposals',len(props))
for p in props: print(p['codepoint'],p['grapheme'],'f',p['corpus_freq'],'->',p['proposal'],'matches',p['matches'],'m',p['threshold_met'],'runner',p['runner_up'],'ex',p['evidence'][:2])
