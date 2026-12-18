import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,re,unicodedata
p=DATA;D=json.load(open(p));E={e['id']:e for e in D['entities']}
P=json.load(open('pay.json'))
def a(s):return unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()
roles={}
for r in D['roles']:
  if r.get('org'):roles.setdefault(r['org'],[]).append(r)
PAY={};log=[]
for co,v in P.items():
  if not v or not v['peo']:continue
  seen=set();peo=[]
  for x in v['peo']:
    if not x['total'] or x['total']<=0:continue
    k=(round(x['total']),x['fy'])
    if k in seen:continue
    seen.add(k);peo.append(x)
  rs=roles.get(co,[])
  SUF={'jr','sr','ii','iii','iv'}
  def sur(n):
    w=[t.strip('.,').lower() for t in a(n).split()];w=[t for t in w if t not in SUF];return w[-1] if w else ''
  def fst(n):return a(n).split()[0].strip('.,').lower()
  NICK=[{'james','jim','jamie'},{'william','bill'},{'robert','bob','rob'},{'charles','chuck'},{'douglas','doug'},{'christopher','chris'},{'michael','mike'},{'andrew','andy'},{'jennifer','jen'},{'edward','ed'},{'donald','donnie','don'}]
  def fok(x,key):
    f=fst(x)
    return f in key or any(f in st and any(o in key for o in st) for st in NICK)
  CEO=re.compile(r'^(?:(?:Chair(?:man)?|President|Founder|Co-founder)(?:,| and) )*(?:Chief Executive Officer|CEO)(?: and (?:director|Chair(?:man)?|President))?$',re.I)
  for x in peo:
    key=a((x['name'] or '')+' '+(x['mem'] or '')).replace(' ','').replace('.','')
    cands=[r for r in rs if len(sur(E[r['person']]['name']))>2 and sur(E[r['person']]['name']).replace('-','') in key.replace('-','')]
    if len({r['person'] for r in cands})>1:
      c2=[r for r in cands if fok(E[r['person']]['name'],key)]
      if c2:cands=c2
    if len({r['person'] for r in cands})>1:
      cands=[r for r in cands if re.search(r'\bCEO\b|Chief Executive',r['title'])]
    if not cands and not x['name'] and not x['mem'] and len(peo)==1:
      cands=[r for r in rs if r.get('current') and CEO.match(r['title'].strip())]
    pids={r['person'] for r in cands}
    if len(pids)!=1:log.append((co,x['name'],x['mem'],round(x['total']/1e6,1),[E[i]['name'] for i in pids]));continue
    pid=pids.pop()
    PAY.setdefault(pid,[]).append([co,round(x['total']),round(x['cap']) if x['cap'] is not None else None,x['fy'],v['url']])
D['pay']=PAY;json.dump(D,open(p,'w'),ensure_ascii=False,separators=(',',':'))
print(len(PAY),'people with pay');print('unmatched:');[print(' ',l) for l in log]
for pid,xs in list(PAY.items())[:12]:print(E[pid]['name'],[(x[0],round(x[1]/1e6,1),x[3]) for x in xs])
