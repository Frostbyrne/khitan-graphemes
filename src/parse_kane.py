"""Parse BabelStone's 'List of Khitan Small Script characters in Kane 2009' into data/raw/kane2009_list.json."""
import re,html,json
t=open('data/raw/kane2009list.html',encoding='utf-8',errors='ignore').read()
tab=[]
for r in re.findall(r'<tr[^>]*>(.*?)</tr>',t,re.S)[1:]:
    c=[html.unescape(re.sub('<[^>]+>','',x)).strip() for x in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>',r,re.S)]
    if len(c)>=3: tab.append(dict(no=c[0],glyph=c[1],value=c[2],notes=c[3] if len(c)>3 else ''))
json.dump(tab,open('data/raw/kane2009_list.json','w'),ensure_ascii=False,indent=0); print(len(tab))
