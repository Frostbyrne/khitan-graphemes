"""Khitan small script corpus from Wikisource (CC BY-SA 4.0; transcriptions based on Kane 2009).
Word = space-separated block of KSS graphemes (U+18B00-U+18CFF) in Unicode reading order.
Words containing damage marks (□, ?, etc.) or any non-KSS character are dropped from 'clean'."""
import re,glob,json,os,collections
KSS=lambda c: 0x18B00<=ord(c)<=0x18CFF
texts={}
for f in sorted(glob.glob('data/raw/wikisource/*.wiki')):
    t=open(f,encoding='utf-8').read()
    t=re.sub(r'<!--.*?-->','',t,flags=re.S)
    t=re.sub(r'\{\{header.*?\n\}\}','',t,flags=re.S)          # header notes contain names: skip
    chunks=re.findall(r'\{\{KhitanSmall\|([^}]*)\}\}',t)
    words=[]; dam=0
    for ch in chunks:
        for w in ch.split():
            if all(KSS(c) for c in w): words.append(list(w))
            else: dam+=1
    texts[os.path.basename(f)[:-5]]=dict(words=words,damaged_or_mixed=dam)
json.dump(texts,open('data/kss_corpus.json','w'),ensure_ascii=False)
allw=[w for v in texts.values() for w in v['words']]
g=collections.Counter(c for w in allw for c in w)
print({k:(len(v['words']),v['damaged_or_mixed']) for k,v in texts.items()})
print('clean words',len(allw),'graphemes',sum(g.values()),'types',len(g),'distinct words',len(set(''.join(w) for w in allw)))
L=collections.Counter(len(w) for w in allw); print('block length dist',sorted(L.items()))
kane=json.load(open('data/raw/kane2009_list.json'))
known={x['glyph']:x['value'] for x in kane}
print('corpus types in Kane list',sum(1 for c in g if c in known),'of',len(g),'; token coverage',sum(v for c,v in g.items() if c in known)/sum(g.values()))
print('types with blank value',sum(1 for c in g if known.get(c)=='' ),'tokens',sum(v for c,v in g.items() if known.get(c)==''))
