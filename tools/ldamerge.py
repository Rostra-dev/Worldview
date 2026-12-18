import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,re,collections,unicodedata
p=DATA;D=json.load(open(p));E={e['id']:e for e in D['entities']}
R=json.load(open('lda.json'))
SM={'FOR','THE','OF','AND','TO','IN','ON','AT','BY','A','AN','CO','COM'}
def tc(n):
  n=re.sub(r'\s*\((?:FKA|F/K/A|FORMERLY)[^)]*\)\s*','',n or '').strip(' ,.')
  def w(x):
    X=x.upper()
    if X in SM:return x.lower() if X in {'FOR','THE','OF','AND','TO','IN','ON','AT','BY','A','AN'} else X.capitalize()
    if len(x)<=3 and x.isalpha() and X not in {'LAW','WAY','NEW','ONE','TWO','KEY','TOP','RED','OAK','SKY','BAY','ACE'}:return X
    return X.capitalize()
  o=re.sub(r"[A-Za-z]+",lambda m:w(m.group(0)),n)
  return o[:1].upper()+o[1:]
def asc(s):return unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode()
# politicians index by surname
POL=collections.defaultdict(list)
for e in D['entities']:
  if e['type']=='politician':
    w=[x for x in re.sub(r'[^A-Za-z\- ]',' ',asc(e['name'])).split() if x.lower() not in('jr','sr','ii','iii','iv')]
    if w:POL[w[-1].lower()].append(e)
def polmatch(cov):
  if not cov:return None
  m=re.findall(r"(?:Senator|Sen\.?|Rep\.?|Representative|Congressman|Congresswoman|Leader|Speaker|Whip)\s+((?:[A-Z][a-zA-Z\.'\-]+\s){0,3}[A-Z][a-zA-Z'\-]+)",asc(cov))
  for nm in m:
    parts=nm.split();last=parts[-1].lower();first=parts[0].lower() if len(parts)>1 else None
    c=POL.get(last,[])
    if first:c=[e for e in c if asc(e['name']).lower().split()[0]==first] or ([] if len(c)!=1 else c)
    if len(c)==1:return c[0]['id']
  return None
def bg(cov):
  if not cov:return 'none'
  c=asc(cov)
  if re.match(r"\s*(Former\s+)?(U\.?S\.?\s+)?(Senator|Member of Congress|Member,? U\.?S\.? House|U\.?S\.? Representative|Representative|Congressman|Congresswoman)\b",c,re.I) and not re.match(r'.{0,40}(staff|chief|director|counsel|assistant|aide|advisor|adviser)',c[:60],re.I):return 'member'
  s=c.lower()
  if re.search(r'senat|\bsen\b|\bsen\.',s):return 'senate'
  if re.search(r'\bhouse\b|\brep\b|\brep\.|representative|congressman|congresswoman|speaker|cong\.|congressional',s):return 'house'
  return 'exec'
LOB={};FIRM={};OUT={}
for co,rows in R.items():
  if co not in E or not rows:continue
  best={}
  for r in rows:
    if not re.match(r'^(Q[1-4]|[1-4]A)$',r['type']):continue
    k=(r['regid'],r['yr'],r['per'])
    if k not in best or 'A' in r['type']:best[k]=r
  inh=collections.Counter();firms=collections.defaultdict(lambda:[0,0,0]);iss=collections.Counter();gov=collections.Counter();doc=None;lastp=''
  for (regid,yr,per),r in best.items():
    pid=f"{yr}-{per}"
    if r['self']:
      inh[yr]+=float(r['exp'] or 0)
    else:
      fid='lf-%d'%regid;f=FIRM.setdefault(fid,{'name':tc(r['reg']),'clients':collections.defaultdict(float),'lob':set(),'issues':collections.Counter()})
      f['clients'][co]+=float(r['income'] or 0);x=firms[fid];x[0 if yr==2025 else 1]+=float(r['income'] or 0);x[2]+=1
    if pid>lastp:lastp=pid;doc=r['doc']
    for a in r['acts']:
      iss[(a['code'],a['issue'])]+=1
      for g in a['gov']:gov[g]+=1
      for lid,fn,ln,cov in a['lob']:
        L=LOB.setdefault(lid,{'name':f"{fn} {ln}".strip(),'cov':None,'clients':set(),'firms':set()})
        if cov and (not L['cov'] or len(cov)>len(L['cov'])):L['cov']=cov
        L['clients'].add(co);L['firms'].add(co if r['self'] else 'lf-%d'%regid)
        if not r['self']:FIRM['lf-%d'%regid]['lob'].add(lid);FIRM['lf-%d'%regid]['issues'][a['issue']]+=1
  OUT[co]={'inh':{str(k):round(v) for k,v in inh.items()},'firms':sorted([[f,round(v[0]),round(v[1]),v[2]] for f,v in firms.items()],key=lambda x:-(x[1]+x[2])),
    'issues':[[c,l,n] for (c,l),n in iss.most_common(12)],'gov':[[g,n] for g,n in gov.most_common(10)],'doc':doc}
# choose lobbyists to include: covered position or >=2 clients
keep={k:v for k,v in LOB.items() if v['cov'] or len(v['clients'])>=2}
D['entities']=[e for e in D['entities'] if e['type'] not in('lobbyist','firm')]
for fid,f in FIRM.items():
  D['entities'].append({'id':fid,'name':f['name'],'type':'firm','lf':{'clients':sorted([[c,round(v)] for c,v in f['clients'].items()],key=lambda x:-x[1]),'n':len(f['lob']),'issues':[i for i,_ in f['issues'].most_common(6)]}})
seen=set()
for lid,L in keep.items():
  nm=re.sub(r"\bMc([a-z])",lambda m:'Mc'+m.group(1).upper(),L['name'].title() if L['name'].isupper() else L['name'])
  D['entities'].append({'id':'lb-%d'%lid,'name':nm,'type':'lobbyist','lb':{'cov':L['cov'],'bg':bg(L['cov']),'clients':sorted(L['clients']),'firms':sorted(L['firms']),'pol':polmatch(L['cov'])}})
D['lobby2']=OUT;D['lobbyOther']=len(LOB)-len(keep)
json.dump(D,open(p,'w'),ensure_ascii=False,separators=(',',':'))
b=collections.Counter(bg(L['cov']) for L in keep.values())
print('companies',len(OUT),'firms',len(FIRM),'lobbyists kept',len(keep),'of',len(LOB),b)
print('pol links',sum(1 for L in keep.values() if polmatch(L['cov'])))
multi=sorted(keep.items(),key=lambda kv:-len(kv[1]['clients']))[:8]
for lid,L in multi:print(L['name'],len(L['clients']),sorted(L['clients'])[:6],(L['cov'] or '')[:80])
