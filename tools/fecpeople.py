import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *
import json,re,time,urllib.request,urllib.error,urllib.parse,unicodedata,sys,os
K=FECKEY()
d=json.load(open(DATA));E={e['id']:e for e in d['entities']}
out='fec_people.json';R=json.load(open(out)) if os.path.exists(out) else {}
STOP={'the','of','and','inc','company','companies','corporation','corp','co','group','holdings','holding','plc','llc','ltd','sa','ag','nv','se','international','incorporated','limited','brands','&'}
GEN={'bank','general','american','united','first','national','state','global','new','royal'}
def asc(s):return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()
def kw(name):
  w=[x for x in re.sub(r"[^a-z0-9 ]",' ',asc(name).lower().replace("'",'').replace('’','')).split() if x not in STOP]
  if not w:return None
  return ' '.join(w[:2]) if w[0] in GEN and len(w)>1 else w[0]
NICK=[{'james','jamie','jim','jimmy'},{'william','bill','will','billy'},{'robert','bob','rob','bobby'},{'richard','rick','dick','rich'},{'michael','mike'},{'elizabeth','beth','liz','betsy','betty'},{'katherine','kathryn','catherine','kate','kathy','cathy','kat'},{'thomas','tom'},{'charles','chuck','charlie'},{'joseph','joe'},{'john','jack'},{'edward','ed','ted','eddie'},{'christopher','chris'},{'daniel','dan','danny'},{'david','dave'},{'stephen','steven','steve'},{'anthony','tony'},{'margaret','peggy','maggie','meg'},{'patricia','pat','patty','trish'},{'jennifer','jen','jenny'},{'gregory','greg'},{'andrew','andy','drew'},{'kenneth','ken'},{'ronald','ron'},{'douglas','doug'},{'lawrence','larry'},{'samuel','sam'},{'timothy','tim'},{'frederick','fred'},{'alexander','alex'},{'nicholas','nick'},{'benjamin','ben'},{'jeffrey','jeff'},{'matthew','matt'},{'gerald','jerry'},{'susan','sue'},{'deborah','debra','deb','debbie'},{'rebecca','becky'},{'theodore','ted'},{'abigail','abby'},{'judith','judy'},{'cynthia','cindy'},{'kimberly','kim'},{'pamela','pam'},{'philip','phil'},{'donald','don'},{'raymond','ray'},{'walter','walt'},{'harold','hal'},{'henry','hank'}]
def fok(a,b):
  if a==b or (len(a)>2 and len(b)>2 and (a.startswith(b) or b.startswith(a))):return True
  return any(a in s and b in s for s in NICK)
SUF={'jr','sr','ii','iii','iv','md','phd','mr','mrs','ms','dr'}
def split(nm):
  w=[x for x in re.sub(r"[^a-z ]",' ',asc(nm).lower()).split() if x not in SUF]
  return w
def get(q):
  u='https://api.open.fec.gov/v1/schedules/schedule_a/?'+urllib.parse.urlencode(q,doseq=True)
  for t in range(4):
    try:
      with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Worldview research corrections@rostralabs.app'}),timeout=60) as r:return json.load(r)
    except urllib.error.HTTPError as e:
      print('err',e.code,q.get('contributor_name'),q.get('contributor_employer'),file=sys.stderr)
      if e.code in (400,422):return None
      time.sleep(30*(t+1))
    except Exception as e:
      print('err',e,file=sys.stderr);time.sleep(20*(t+1))
  return None
persons=[e for e in d['entities'] if e['type']=='person']
roles={};[roles.setdefault(r['person'],[]).append(r) for r in d['roles']]
n=0
for p in persons:
  if p['id'] in R:continue
  w=split(p['name'])
  if len(w)<2:R[p['id']]={'skip':'name'};continue
  first,last=w[0],w[-1]
  orgs=[];
  for r in sorted(roles.get(p['id'],[]),key=lambda r:not r.get('current')):
    nm=E[r['org']]['name'] if r.get('org') in E else r.get('orgName')
    k=kw(nm) if nm else None
    if k and k not in orgs:orgs.append(k)
  orgs=orgs[:3]
  rows=[];seen=set()
  for k in orgs:
    pg=None
    for _ in range(3):
      q={'api_key':K,'contributor_name':last,'contributor_employer':k,'two_year_transaction_period':[CYCLE-2,CYCLE],'per_page':100,'is_individual':'true','sort':'-contribution_receipt_date'}
      if pg:q.update(pg)
      j=get(q);n+=1;time.sleep(3.7)
      if not j:break
      for x in j['results']:
        cn=x.get('contributor_last_name') or (x.get('contributor_name') or '').split(',')[0]
        cf=x.get('contributor_first_name') or ((x.get('contributor_name') or '').split(',')+[''])[1]
        cl=split(cn);cfw=split(cf)
        if not cl or cl[-1]!=last or not cfw or not fok(cfw[0],first):continue
        if x.get('memo_code')=='X':continue
        if x.get('sub_id') in seen:continue
        seen.add(x.get('sub_id'))
        c=x.get('committee') or {}
        rows.append({'amt':x.get('contribution_receipt_amount'),'date':x.get('contribution_receipt_date'),'cmte':c.get('name'),'cid':x.get('committee_id'),'party':c.get('party'),'cands':c.get('candidate_ids') or [],'type':c.get('committee_type'),'emp':x.get('contributor_employer'),'occ':x.get('contributor_occupation'),'st':x.get('contributor_state'),'img':x.get('pdf_url'),'sub':x.get('sub_id')})
      li=j['pagination'].get('last_indexes')
      if not li or len(j['results'])<100:break
      pg=li
  R[p['id']]={'orgs':orgs,'rows':rows}
  json.dump(R,open(out,'w'))
  print(p['name'],orgs,len(rows),n,flush=True)
print('DONE',n)
