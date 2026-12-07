"""Apply the calibrated, class-filtered alternation rule to graphemes Kane (2009) left unread.
Each proposal carries the leave-one-out calibrated accuracies of the rule (results/rule_refine.json)."""
import json,sys,hashlib
sys.path.insert(0,'src')
import reading_engine as E, alternation_rule as AR, rule_refine as RR
cal=json.load(open('results/rule_refine.json'))
out=[]
for g in [g for g in E.freq if E.kane.get(g,None)=='']:
    alt,ev=AR.alternants(g)
    y=AR.decide(alt,1)
    if not y: continue
    kp=RR.kpred(g); cy=E.classes(E.VAL[y])
    consistent=not any(kp[t] is not None and cy[t] is not None and kp[t]!=cy[t] for t in ('initV','finalV','back'))
    m=3 if alt[y]>=3 else (2 if alt[y]>=2 else 1)
    c=cal[f'm{m}_filter{int(consistent)}']
    out.append(dict(grapheme=g,codepoint='U+%X'%ord(g),corpus_freq=E.freq[g],proposed_value=E.VAL[y],proposed_onset=RR.onset(E.VAL[y]),proposed_nucleus=RR.nucleus(E.VAL[y]),
        via_alternant=y,alternant_codepoint='U+%X'%ord(y),word_pairs=alt[y],class_consistent=consistent,
        calibrated_accuracy=dict(exact=round(c['exact']['obs'],3),onset=round(c['onset']['obs'],3),nucleus=round(c['nucleus']['obs'],3),n_calibration=c['coverage']),
        evidence_word_pairs=ev[y][:6],other_alternants=[(a,E.VAL.get(a,E.kane.get(a,'')),n) for a,n in alt.most_common(5) if a!=y]))
out.sort(key=lambda r:(-r['class_consistent'],-r['word_pairs'],-r['corpus_freq']))
doc=dict(created='2026-12-07',rule='class-filtered grapheme-alternation rule; see docs',proposals=out)
s=json.dumps(doc,ensure_ascii=False,indent=1,sort_keys=True); open('PROPOSED_READINGS.json','w').write(s)
print('sha256',hashlib.sha256(s.encode()).hexdigest())
for r in out: print(r['codepoint'],r['grapheme'],'f',r['corpus_freq'],'->',r['proposed_value'],'(nucleus',r['proposed_nucleus'],') pairs',r['word_pairs'],'consistent',r['class_consistent'],r['calibrated_accuracy'],r['evidence_word_pairs'][:2])
