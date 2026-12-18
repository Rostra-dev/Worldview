# Merge duplicate person records: same surname, nickname-compatible first names, and at least one shared organisation.
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,collections
from boardmerge_names import words,fok
D=json.load(open(DATA));E={e['id']:e for e in D['entities']}
orgs=collections.defaultdict(set)
for r in D['roles']:
    if r.get('org'):orgs[r['person']].add(r['org'])
for l in D['links']:
    if E.get(l['from'],{}).get('type')=='person':orgs[l['from']].add(l['to'])
by=collections.defaultdict(list)
for e in D['entities']:
    if e['type']=='person':
        w=words(e['name'])
        if len(w)>=2:by[w[-1]].append(e['id'])
score=lambda i:(sum(1 for r in D['roles'] if r['person']==i)+(100 if not E[i].get('cik') else 0))
merge={}
for last,ids in by.items():
    for a in ids:
        for b in ids:
            if a>=b or a in merge or b in merge:continue
            wa,wb=words(E[a]['name']),words(E[b]['name'])
            if not fok(wa[0],wb[0]):continue
            if not (orgs[a]&orgs[b]):continue
            keep,drop=(a,b) if score(a)>=score(b) else (b,a)
            merge[drop]=keep
for r in D['roles']:
    if r['person'] in merge:r['person']=merge[r['person']]
for l in D['links']:
    if l['from'] in merge:l['from']=merge[l['from']]
    if l['to'] in merge:l['to']=merge[l['to']]
seen=set();D['roles']=[r for r in D['roles'] if not((r['person'],r.get('org'),r.get('title')) in seen or seen.add((r['person'],r.get('org'),r.get('title'))))]
for k in ('give','pay','hold'):
    for d,kp in merge.items():
        if d in D.get(k,{}):
            if kp not in D[k]:D[k][kp]=D[k][d]
            del D[k][d]
for d,kp in merge.items():
    if not E[kp].get('cik') and E[d].get('cik'):E[kp]['cik']=E[d]['cik']
D['money']=D.get('money',[])
D['entities']=[e for e in D['entities'] if e['id'] not in merge]
json.dump(D,open(DATA,'w'),ensure_ascii=False,separators=(',',':'))
print('merged',len(merge),[ (E[d]['name'],E[k]['name']) for d,k in list(merge.items())[:25]])
