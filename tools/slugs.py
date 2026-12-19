import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,re,unicodedata,sys
f=sys.argv[1] if len(sys.argv)>1 else DATA
d=json.load(open(f))
def sl(n):
  n=unicodedata.normalize('NFKD',n).encode('ascii','ignore').decode().lower().replace('&',' and ').replace("'",'').replace('’','')
  return re.sub(r'[^a-z0-9]+','-',n).strip('-')[:70].strip('-')
PRI={'company':0,'financial':1,'family':2,'state':3,'trust':4,'person':5,'brand':6,'crowd':7,'politician':8}
used={'pro','map','council','about','owners','money','lobbying','og','img','api','admin','o','sitemap-xml','robots-txt','data-json'}
es=sorted(d['entities'],key=lambda e:(PRI.get(e['type'],9),-(e.get('rev') or 0),e['id']))
ids={e['id'] for e in es}
for e in es:
  used2=used|(ids-{e['id']})
  b=sl(e['name']) or e['id'].lower();s=b
  if s in used2: s=f"{b}-{e['type']}"
  k=2
  while s in used2: s=f"{b}-{k}";k+=1
  used.add(s);e['s']=s
json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'))
print(len(es),'slugged')
