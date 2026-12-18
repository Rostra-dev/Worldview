import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,re,unicodedata
p=DATA;D=json.load(open(p));E={e['id']:e for e in D['entities']}
R=json.load(open('insiders2.json'))
def a(s):return unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()
SUF={'jr','sr','ii','iii','iv','md','phd','dr','mr','ms','mrs'}
NICK=[{'james','jim','jamie'},{'william','bill','will'},{'robert','bob','rob'},{'richard','rick','dick'},{'michael','mike'},{'elizabeth','beth','liz'},{'katherine','kathryn','catherine','kate','kathy'},{'thomas','tom'},{'charles','chuck','charlie'},{'joseph','joe'},{'john','jack'},{'edward','ed','ted'},{'christopher','chris'},{'daniel','dan'},{'david','dave'},{'stephen','steven','steve'},{'anthony','tony'},{'andrew','andy'},{'douglas','doug'},{'gregory','greg'},{'jeffrey','jeff'},{'kenneth','ken'},{'ronald','ron'},{'timothy','tim'},{'samuel','sam'},{'kelly','robert'},{'carl','c'},{'jen-hsun','jensen'},{'alexander','alex'},{'matthew','matt'},{'nicholas','nick'},{'patricia','pat'},{'margaret','peggy'},{'deborah','debra','deb'},{'susan','sue'},{'judith','judy'}]
def words(s):return [w for w in re.sub(r'[^a-z\- ]',' ',a(s)).split() if w not in SUF]
def fok(x,y):return x==y or (len(x)>2 and len(y)>2 and (x.startswith(y) or y.startswith(x))) or any(x in s and y in s for s in NICK)
roles={}
for r in D['roles']:
  if r.get('org'):roles.setdefault(r['org'],set()).add(r['person'])
H={};miss=0;hit=0
for co,v in R.items():
  if not v or 'owners' not in v:continue
  so=v.get('so');so=so['val'] if so and so['end']>=SINCE else None
  for o in v['owners']:
    w=words(o['name'])
    if len(w)<2:continue
    last,first=w[0],w[1]
    c=[pid for pid in roles.get(co,()) if words(E[pid]['name']) and words(E[pid]['name'])[-1]==last]
    if len(c)>1:c=[pid for pid in c if fok(words(E[pid]['name'])[0],first)]
    elif len(c)==1 and not fok(words(E[c[0]]['name'])[0],first) and words(E[c[0]]['name'])[0][0]!=first[0]:c=[]
    if len(c)!=1:miss+=1;continue
    tot=sum(r[3] for r in o['rows'] if re.search(r'common|class [ab]|ordinary|stock',r[0],re.I))
    if tot<=0:continue
    hit+=1
    H.setdefault(c[0],[]).append([co,round(tot),round(tot/so*100,3) if so else None,o['date'],o['url'].replace('/xslF345X05/','/').replace('/xslF345X06/','/')])
D['hold']=H;json.dump(D,open(p,'w'),ensure_ascii=False,separators=(',',':'))
print('matched',hit,'unmatched owners',miss,'people',len(H))
for pid,xs in sorted(H.items(),key=lambda kv:-max((x[2] or 0) for x in kv[1]))[:12]:print(E[pid]['name'],[(x[0],x[1],x[2],x[3]) for x in xs])
