# Mark people's and families' stakes that rest on secondary sources (re-runnable; run last in rebuild).
# Press figures (Forbes, Bloomberg...) stay but show as estimates ("about X%").
# Wikipedia-only figures lose the exact number: "controlled by" if over 50%, otherwise a plain owner link.
import os,sys,json,re;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from common import *
D=json.load(open(DATA));E={e['id']:e for e in D['entities']};S=D['sources']
html=open(os.path.join(os.path.dirname(DATA),'index.html'),encoding='utf-8').read()
SECQ=re.compile(html.split('const SECQ=/')[1].split('/i')[0],re.I)
sec=lambda k:S.get(k,{}).get('q')=='s' or bool(SECQ.search(S.get(k,{}).get('url','')))
wiki=lambda k:bool(re.search(r'wiki(pedia|wand)',S.get(k,{}).get('url',''),re.I))
nw=ne=0
for l in D['links']:
    if l['kind'] not in('shares','votes') or E[l['from']]['type'] not in('person','family') or not sec(l['src']) or l.get('pct') is None:continue
    if wiki(l['src']):
        if l['pct']>50:l['maj']=True
        l['pct']=None;l.pop('est',None);nw+=1
    else:l['est']=True;ne+=1
json.dump(D,open(DATA,'w'),ensure_ascii=False,separators=(',',':'))
print('wikipedia figures removed',nw,'press figures marked as estimates',ne)
