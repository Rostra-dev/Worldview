# Rename internal ids that clash with a better-known page's name (re-runnable).
import os,sys,json;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from common import *
REN={'kia':'kuwait-ia'}
D=json.load(open(DATA));E={e['id']:e for e in D['entities']}
for a,b in REN.items():
    if a not in E or b in E:continue
    E[a]['id']=b
    for l in D['links']:
        if l['from']==a:l['from']=b
        if l['to']==a:l['to']=b
    for r in D['roles']:
        if r.get('person')==a:r['person']=b
        if r.get('org')==a:r['org']=b
    print('renamed',a,'->',b)
json.dump(D,open(DATA,'w'),ensure_ascii=False,separators=(',',':'))
